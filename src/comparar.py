"""Parte 4: roda as 10 perguntas nas versões extrativa e gerada, com o corpus lido do bucket."""

import argparse
import io
import re
import shutil
import tempfile
import time
from pathlib import Path

import boto3
import pandas as pd

from ambiente import RAIZ, REGIAO, gravar_evidencia, saidas_terraform, tabela_markdown
from assistente.bedrock import MODELO_PADRAO, PRECOS, criar_gerador
from assistente.chunking import criar_chunks
from assistente.corpus import carregar_documentos
from assistente.indexacao import Indice, construir_indice
from assistente.recuperacao import buscar
from assistente.resposta import THRESHOLD, responder
from ingestao import ler, listar

GABARITO = RAIZ / "data" / "perguntas_gabarito.csv"
COMPARATIVO = "refined/comparativo/comparativo.parquet"


def indice_do_bucket(s3, bucket: str) -> Indice:
    """Baixa raw/ para uma pasta temporária e reaproveita a leitura e as conferências da Fase 0."""
    with tempfile.TemporaryDirectory() as pasta:
        destino = Path(pasta)
        (destino / "corpus").mkdir()
        for chave in listar(s3, bucket, "raw/"):
            if not chave.endswith("/"):
                (destino / chave.removeprefix("raw/")).write_bytes(ler(s3, bucket, chave))
        # O gabarito não faz parte dos dados do assistente; a Fase 0 só confere que ele existe.
        shutil.copy(GABARITO, destino)
        return construir_indice(criar_chunks(carregar_documentos(destino)))


def campos(saida: str) -> dict[str, str]:
    return dict(linha.split(": ", 1) for linha in saida.split("\n"))


def numeros_sem_apoio(resposta: str, trecho: str) -> list[str]:
    """Números da resposta que não existem no trecho: sinal objetivo de falta de fidelidade."""
    return sorted(set(re.findall(r"\d+", resposta)) - set(re.findall(r"\d+", trecho)))


def comparar(indice: Indice, cliente_bedrock, modelo: str) -> tuple[list[dict], list[str]]:
    linhas, saidas = [], []
    for item in pd.read_csv(GABARITO, encoding="utf-8").itertuples():
        inicio = time.perf_counter()
        extrativa = responder(item.pergunta, indice)
        meio = time.perf_counter()
        chamadas = []
        gerada = responder(item.pergunta, indice, criar_gerador(cliente_bedrock, modelo, chamadas))
        fim = time.perf_counter()

        campos_gerada = campos(gerada)
        trecho = buscar(item.pergunta, indice, k=1).iloc[0]["texto"]
        encontrado = campos_gerada["STATUS"] == "encontrado"
        sem_apoio = numeros_sem_apoio(campos_gerada["RESPOSTA"], trecho) if encontrado else []
        linhas.append(
            {
                "pergunta": item.pergunta_id,
                "fonte": campos_gerada["FONTE"].split(" | ")[0],
                "status extrativa": campos(extrativa)["STATUS"],
                "status gerada": campos_gerada["STATUS"],
                "números sem apoio": ", ".join(sem_apoio) or "nenhum",
                "tokens": sum(c["tokens"] for c in chamadas),
                "custo gerada (USD)": f"{sum(c['custo_usd'] for c in chamadas):.7f}",
                "latência extrativa (ms)": round((meio - inicio) * 1000),
                "latência gerada (ms)": round((fim - meio) * 1000),
                "chamou o modelo": "sim" if chamadas else "não",
            }
        )
        saidas.append(
            f"### {item.pergunta_id}\n\nExtrativa:\n\n```text\n{extrativa}\n```\n\n"
            f"Gerada:\n\n```text\n{gerada}\n```"
        )
    return linhas, saidas


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modelo", choices=PRECOS, default=MODELO_PADRAO)
    modelo = parser.parse_args().modelo

    bucket = saidas_terraform()["bucket"]
    s3 = boto3.client("s3", region_name=REGIAO)
    indice = indice_do_bucket(s3, bucket)
    linhas, saidas = comparar(indice, boto3.client("bedrock-runtime", region_name=REGIAO), modelo)

    parquet = io.BytesIO()
    pd.DataFrame(linhas).to_parquet(parquet, index=False)
    s3.put_object(Bucket=bucket, Key=COMPARATIVO, Body=parquet.getvalue())

    total = sum(float(linha["custo gerada (USD)"]) for linha in linhas)
    gravar_evidencia(
        "parte4.md",
        f"## Parte 4: assistente no Bedrock\n\nCorpus lido de `s3://{bucket}/raw/`. "
        f"Modelo: `{modelo}`. Threshold: {THRESHOLD}. Custo total: {total:.7f} dólar.\n\n"
        f"### Comparação\n\n{tabela_markdown(linhas)}\n\n" + "\n\n".join(saidas),
    )
