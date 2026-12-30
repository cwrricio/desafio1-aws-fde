"""Lambda disparada pelo S3: registra cada arquivo de raw/ e publica Parquet em trusted/."""

import io
import json
import re
from urllib.parse import unquote_plus

import boto3
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from assistente.chunking import dividir_secoes
from regras import ESQUEMA_CHUNKS, ESQUEMA_DOCUMENTOS, verificar

METADADOS = "raw/metadados.csv"
CORPUS = "raw/corpus/"
DOCUMENTOS = "trusted/documentos/documentos.parquet"
CHUNKS = "trusted/chunks/"
STATUS_VALIDOS = {"vigente", "revogada"}


def handler(evento, contexto):
    s3 = boto3.client("s3")
    for registro in evento["Records"]:
        bucket = registro["s3"]["bucket"]["name"]
        objeto = registro["s3"]["object"]
        chave = unquote_plus(objeto["key"])
        registrar(
            "arquivo_recebido",
            chave=chave,
            tamanho_bytes=objeto["size"],
            data_hora=registro["eventTime"],
            etag=objeto.get("eTag"),
        )
        registrar("arquivo_concluido", chave=chave, resultado=processar(s3, bucket, chave))


def registrar(evento: str, **campos) -> None:
    print(json.dumps({"evento": evento, **campos}, ensure_ascii=False))


def processar(s3, bucket: str, chave: str) -> str:
    """Relê o estado atual do bucket, então repetir ou trocar a ordem dos eventos não muda o fim.

    shortcut: dois envios do mesmo arquivo com conteúdos diferentes em sequência imediata podem
    terminar com a versão antiga; se isso virar um caso real, usar o `sequencer` do evento.
    """
    eh_documento = chave.startswith(CORPUS) and chave.endswith(".md")
    if chave != METADADOS and not eh_documento:
        return "ignorado"

    recebidos = listar(s3, bucket, "raw/")
    if METADADOS not in recebidos:
        return "aguardando_metadados"
    metadados = ler_metadados(s3, bucket)
    if metadados is None:
        return "rejeitado"
    if eh_documento:
        return publicar_chunks(s3, bucket, chave, metadados)

    gravar(s3, bucket, DOCUMENTOS, metadados)
    for documento in recebidos:
        if documento.startswith(CORPUS) and documento.endswith(".md"):
            publicar_chunks(s3, bucket, documento, metadados)
    remover_obsoletos(s3, bucket, metadados)
    return "publicado"


def listar(s3, bucket: str, prefixo: str) -> list[str]:
    paginas = s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefixo)
    return [objeto["Key"] for pagina in paginas for objeto in pagina.get("Contents", [])]


def ler(s3, bucket: str, chave: str) -> bytes:
    return s3.get_object(Bucket=bucket, Key=chave)["Body"].read()


def gravar(s3, bucket: str, chave: str, tabela: pa.Table) -> None:
    saida = io.BytesIO()
    pq.write_table(tabela, saida)
    s3.put_object(Bucket=bucket, Key=chave, Body=saida.getvalue())


def ler_metadados(s3, bucket: str) -> pa.Table | None:
    """Devolve a tabela validada ou registra a rejeição, mantendo a última versão boa em trusted."""
    try:
        dados = pd.read_csv(io.BytesIO(ler(s3, bucket, METADADOS)), dtype=str, encoding="utf-8")
        if list(dados.columns) != ESQUEMA_DOCUMENTOS.names:
            raise ValueError(f"colunas inesperadas: {list(dados.columns)}")
        # Data inválida vira nulo e cai na verificação de nulos.
        dados["vigencia_inicio"] = pd.to_datetime(
            dados["vigencia_inicio"], format="%Y-%m-%d", errors="coerce"
        ).dt.date
        tabela = pa.Table.from_pandas(dados, schema=ESQUEMA_DOCUMENTOS, preserve_index=False)
        tabela = tabela.replace_schema_metadata(None)
        problemas = verificar(tabela, ESQUEMA_DOCUMENTOS, ["doc_id"], esperado=len(dados))
        motivos = [f"{nome}: {problema}" for nome, problema in problemas.items() if problema]
        if not set(dados["status"].dropna()) <= STATUS_VALIDOS:
            motivos.append(f"status fora de {sorted(STATUS_VALIDOS)}")
        # O doc_id compõe a chave do objeto em trusted/.
        if not dados["doc_id"].dropna().map(lambda i: bool(re.fullmatch(r"[A-Z]+-\d+", i))).all():
            motivos.append("doc_id fora do formato LETRAS-NÚMEROS")
        if motivos:
            raise ValueError("; ".join(motivos))
    except ValueError as erro:
        registrar("metadados_rejeitado", chave=METADADOS, motivo=str(erro))
        return None
    return tabela


def chave_chunks(documento: dict) -> str:
    return f"{CHUNKS}status={documento['status']}/{documento['doc_id']}.parquet"


def publicar_chunks(s3, bucket: str, chave: str, metadados: pa.Table) -> str:
    arquivo = chave.removeprefix(CORPUS)
    linhas = [linha for linha in metadados.to_pylist() if linha["arquivo"] == arquivo]
    if len(linhas) != 1:
        motivo = f"{len(linhas)} linhas em metadados.csv para este arquivo"
        registrar("documento_rejeitado", chave=chave, motivo=motivo)
        return "rejeitado"

    documento = linhas[0]
    try:
        texto = ler(s3, bucket, chave).decode("utf-8")
    except UnicodeDecodeError as erro:
        registrar("documento_rejeitado", chave=chave, motivo=f"não é UTF-8: {erro}")
        return "rejeitado"

    chunks = pa.Table.from_pylist(
        [
            {"doc_id": documento["doc_id"], "secao": secao, "texto": corpo}
            for secao, corpo in dividir_secoes(texto)
        ],
        schema=ESQUEMA_CHUNKS,
    )
    esperado = len(re.findall(r"^## ", texto, flags=re.MULTILINE))
    problemas = verificar(chunks, ESQUEMA_CHUNKS, ["doc_id", "secao"], esperado)
    motivos = [f"{nome}: {problema}" for nome, problema in problemas.items() if problema]
    if motivos:
        registrar("documento_rejeitado", chave=chave, motivo="; ".join(motivos))
        return "rejeitado"

    gravar(s3, bucket, chave_chunks(documento), chunks)
    return "publicado"


def remover_obsoletos(s3, bucket: str, metadados: pa.Table) -> None:
    """Apaga chunks de documento que saiu do metadados.csv ou mudou de status."""
    validas = {chave_chunks(documento) for documento in metadados.to_pylist()}
    for chave in listar(s3, bucket, CHUNKS):
        if chave.endswith(".parquet") and chave not in validas:
            s3.delete_object(Bucket=bucket, Key=chave)
            registrar("chunk_obsoleto_removido", chave=chave)
