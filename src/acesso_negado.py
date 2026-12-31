"""Lambda de teste: com o mesmo papel da ingestão, tenta uma ação fora da política."""

import os

import boto3
from botocore.exceptions import ClientError

# A chave não existe: se a política estiver errada e permitir a ação, nada é perdido.
CHAVE = "raw/_teste_acesso_negado.txt"


def handler(evento, contexto):
    try:
        boto3.client("s3").delete_object(Bucket=os.environ["BUCKET"], Key=CHAVE)
    except ClientError as erro:
        resultado, mensagem = erro.response["Error"]["Code"], erro.response["Error"]["Message"]
    else:
        resultado, mensagem = "PERMITIDO", "A política deveria ter negado esta ação."
    saida = {"acao": f"s3:DeleteObject em {CHAVE}", "resultado": resultado, "mensagem": mensagem}
    print(saida)
    return saida
