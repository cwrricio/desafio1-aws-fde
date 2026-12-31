"""Parte 3: verificações de qualidade e reconciliação entre raw e trusted.

Com `--teste-falha`, envia antes um documento fictício sem linha em metadados.csv, para mostrar a
detecção e o tratamento; no fim, remove o documento e confere tudo de novo.
"""

import argparse
import io

import boto3
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from ambiente import (
    REGIAO,
    enviar_e_esperar,
    eventos_log,
    gravar_evidencia,
    saidas_terraform,
    tabela_markdown,
)
from ingestao import CHUNKS, CORPUS, DOCUMENTOS, METADADOS, ler, listar
from regras import ESQUEMA_CHUNKS, ESQUEMA_DOCUMENTOS, verificar

# Contagens declaradas no enunciado: conferem a origem, e não só raw contra trusted.
TOTAL_DOCUMENTOS = 12
TOTAL_SECOES = 46

DOCUMENTO_TESTE = f"{CORPUS}POL-999_teste_sem_metadados.md"
CONTEUDO_TESTE = """# POL-999 Documento fictício de teste
Empresa: Horizonte Tech Ltda. (empresa fictícia)

## Seção de teste
Este documento não tem linha em metadados.csv e deve ser rejeitado.
"""


def ler_parquet(s3, bucket: str, chave: str) -> pa.Table:
    # ParquetFile não acrescenta a coluna de partição deduzida do caminho.
    return pq.ParquetFile(io.BytesIO(ler(s3, bucket, chave))).read()


def verificacoes(s3, bucket: str) -> list[dict]:
    arquivos = [chave for chave in listar(s3, bucket, CHUNKS) if chave.endswith(".parquet")]
    tabelas = {
        "documentos": (
            ler_parquet(s3, bucket, DOCUMENTOS),
            ESQUEMA_DOCUMENTOS,
            ["doc_id"],
            TOTAL_DOCUMENTOS,
        ),
        "chunks": (
            pa.concat_tables([ler_parquet(s3, bucket, chave) for chave in arquivos]),
            ESQUEMA_CHUNKS,
            ["doc_id", "secao"],
            TOTAL_SECOES,
        ),
    }
    return [
        {
            "tabela": nome,
            "verificação": verificacao,
            "resultado": "reprovada" if problema else "aprovada",
            "detalhe": problema or f"{argumentos[0].num_rows} linhas conferidas",
        }
        for nome, argumentos in tabelas.items()
        for verificacao, problema in verificar(*argumentos).items()
    ]


def reconciliacao(s3, bucket: str) -> list[dict]:
    """Uma linha por documento de raw ou trusted, contando seções dos dois lados."""
    metadados = pd.read_csv(io.BytesIO(ler(s3, bucket, METADADOS)), dtype=str)
    doc_por_arquivo = dict(zip(metadados["arquivo"], metadados["doc_id"], strict=True))
    catalogados = set(ler_parquet(s3, bucket, DOCUMENTOS)["doc_id"].to_pylist())

    trusted = {}
    for chave in listar(s3, bucket, CHUNKS):
        if chave.endswith(".parquet"):
            doc_id = chave.rsplit("/", 1)[1].removesuffix(".parquet")
            trusted[doc_id] = trusted.get(doc_id, 0) + ler_parquet(s3, bucket, chave).num_rows

    # Conta as linhas "## " direto no texto, sem usar o código que gerou a zona trusted.
    raw = {}
    for chave in listar(s3, bucket, CORPUS):
        if chave.endswith(".md"):
            arquivo = chave.removeprefix(CORPUS)
            linhas = ler(s3, bucket, chave).decode("utf-8").splitlines()
            raw[doc_por_arquivo.get(arquivo, arquivo)] = sum(x.startswith("## ") for x in linhas)

    resultado = []
    for documento in sorted(raw.keys() | trusted.keys() | catalogados):
        na_origem, no_destino = raw.get(documento, 0), trusted.get(documento, 0)
        if documento not in catalogados:
            explicacao = "rejeitado na ingestão: sem linha em metadados.csv"
        elif na_origem != no_destino:
            explicacao = "DIVERGÊNCIA: ver documento_rejeitado no log"
        else:
            explicacao = "sem diferença"
        resultado.append(
            {
                "documento": documento,
                "seções em raw": na_origem,
                "linhas em trusted": no_destino,
                "explicação": explicacao,
            }
        )
    fora = [linha["documento"] for linha in resultado if linha["explicação"] != "sem diferença"]
    resultado.append(
        {
            "documento": f"TOTAL: {len(raw)} em raw, {len(catalogados)} em trusted",
            "seções em raw": sum(raw.values()),
            "linhas em trusted": sum(trusted.values()),
            "explicação": f"a diferença vem de {', '.join(fora)}" if fora else "sem diferença",
        }
    )
    return resultado


def relatorio(s3, bucket: str) -> str:
    return (
        f"#### Verificações\n\n{tabela_markdown(verificacoes(s3, bucket))}\n\n"
        f"#### Reconciliação raw x trusted\n\n{tabela_markdown(reconciliacao(s3, bucket))}"
    )


def teste_falha(s3, logs, saidas: dict) -> str:
    bucket = saidas["bucket"]
    try:
        enviar_e_esperar(s3, logs, saidas, {DOCUMENTO_TESTE: CONTEUDO_TESTE.encode()})
        rejeicoes = [
            evento
            for evento in eventos_log(logs, saidas["grupo_logs"])
            if evento["evento"] == "documento_rejeitado" and evento["chave"] == DOCUMENTO_TESTE
        ]
        if not rejeicoes:
            raise SystemExit("O documento de teste não foi rejeitado.")
        durante = relatorio(s3, bucket)
    finally:
        s3.delete_object(Bucket=bucket, Key=DOCUMENTO_TESTE)
    return f"""### Falha provocada de propósito

Os insumos não têm defeito. Para testar a detecção, foi enviado `{DOCUMENTO_TESTE}`, um documento
fictício sem linha em `metadados.csv`.

Registro no log: `{rejeicoes[-1]["motivo"]}`.

Tratamento: a função não grava nada em trusted, e o arquivo de teste é removido de raw.

{durante}"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--teste-falha", action="store_true")
    argumentos = parser.parse_args()

    ambiente = saidas_terraform()
    s3 = boto3.client("s3", region_name=REGIAO)
    partes = ["## Parte 3: qualidade e reconciliação"]
    if argumentos.teste_falha:
        logs = boto3.client("logs", region_name=REGIAO)
        partes.append(teste_falha(s3, logs, ambiente))
    partes.append(f"### Estado final\n\n{relatorio(s3, ambiente['bucket'])}")
    gravar_evidencia("parte3.md", "\n\n".join(partes))
