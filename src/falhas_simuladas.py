"""Parte 3: mostra cada verificação reprovando um arquivo com defeito, em um S3 simulado.

Usa a mesma função da Lambda e não acessa a AWS. Imprime a tabela que está em evidencias/parte3.md.
"""

import contextlib
import io
import json
import os

import boto3
from moto import mock_aws

import ingestao
from ambiente import REGIAO, tabela_markdown
from carga import arquivos_locais, retrato_trusted

BUCKET = "bucket-simulado"
FERIAS = "raw/corpus/POL-002_ferias.md"
METADADOS = ingestao.METADADOS


def enviar(s3, chave: str, conteudo: bytes) -> list[dict]:
    """Grava o objeto, entrega o evento à função e devolve o que ela registrou no log."""
    s3.put_object(Bucket=BUCKET, Key=chave, Body=conteudo)
    objeto = {"key": chave, "size": len(conteudo)}
    registro = {"eventTime": "simulado", "s3": {"bucket": {"name": BUCKET}, "object": objeto}}
    with contextlib.redirect_stdout(io.StringIO()) as log:
        ingestao.handler({"Records": [registro]}, None)
    return [json.loads(linha) for linha in log.getvalue().splitlines()]


def simular() -> list[dict]:
    arquivos = arquivos_locais()
    linhas = arquivos[METADADOS].splitlines()
    repetido = b"\n".join([*linhas, linhas[-1]]) + b"\n"
    defeitos = [
        ("contagem", "documento sem nenhuma seção", FERIAS, b"# Titulo\n\nTexto solto\n"),
        ("nulos", "seção sem texto", FERIAS, b"# Titulo\n\n## A\n\n## B\ntexto\n"),
        ("duplicidade", "metadados.csv com uma linha repetida", METADADOS, repetido),
        ("schema", "metadados.csv só com 2 colunas", METADADOS, b"doc_id,titulo\nPOL-001,X\n"),
    ]
    resultado = []
    with mock_aws():
        s3 = boto3.client("s3", region_name=REGIAO)
        s3.create_bucket(Bucket=BUCKET)
        for chave, conteudo in arquivos.items():
            enviar(s3, chave, conteudo)
        bom = retrato_trusted(s3, BUCKET)
        for verificacao, defeito, chave, conteudo in defeitos:
            rejeicao = next(
                r for r in enviar(s3, chave, conteudo) if r["evento"].endswith("_rejeitado")
            )
            resultado.append(
                {
                    "verificação": verificacao,
                    "defeito enviado": defeito,
                    "evento no log": rejeicao["evento"],
                    "motivo no log": rejeicao["motivo"],
                    "trusted mudou": "não" if retrato_trusted(s3, BUCKET) == bom else "sim",
                }
            )
            enviar(s3, chave, arquivos[chave])
    return resultado


if __name__ == "__main__":
    os.environ.update(AWS_ACCESS_KEY_ID="simulado", AWS_SECRET_ACCESS_KEY="simulado")
    os.environ.pop("AWS_PROFILE", None)
    print(tabela_markdown(simular()))
