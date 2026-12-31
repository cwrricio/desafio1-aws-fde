"""Partes 0 e 1: acesso negado, carga por evento e reprocessamento."""

import io
import json

import boto3
import pyarrow.parquet as pq

from ambiente import (
    RAIZ,
    REGIAO,
    enviar_e_esperar,
    eventos_log,
    gravar_evidencia,
    saidas_terraform,
    tabela_markdown,
)

REENVIADO = "raw/corpus/POL-002_ferias.md"


def arquivos_locais() -> dict[str, bytes]:
    corpus = sorted((RAIZ / "data" / "corpus").glob("*.md"))
    arquivos = {f"raw/corpus/{caminho.name}": caminho.read_bytes() for caminho in corpus}
    return arquivos | {"raw/metadados.csv": (RAIZ / "data" / "metadados.csv").read_bytes()}


def retrato_trusted(s3, bucket: str) -> list[dict]:
    paginas = s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix="trusted/")
    objetos = [objeto for pagina in paginas for objeto in pagina.get("Contents", [])]
    return [
        {
            "objeto": objeto["Key"],
            "linhas": pq.read_metadata(
                io.BytesIO(s3.get_object(Bucket=bucket, Key=objeto["Key"])["Body"].read())
            ).num_rows,
            "etag": objeto["ETag"].strip('"'),
        }
        for objeto in objetos
        if objeto["Key"].endswith(".parquet")
    ]


def bloco_json(dados) -> str:
    return f"```json\n{json.dumps(dados, ensure_ascii=False, indent=2)}\n```"


def parte_0(saidas: dict) -> str:
    politicas = boto3.client("iam").get_role_policy(
        RoleName=saidas["papel_lambda"], PolicyName="minimo-necessario"
    )
    retorno = boto3.client("lambda", region_name=REGIAO).invoke(
        FunctionName=saidas["funcao_acesso_negado"]
    )
    teste = json.load(retorno["Payload"])
    if teste.get("resultado") != "AccessDenied":
        raise SystemExit(f"O teste de acesso negado não foi negado: {teste}")
    # Mesmo texto da documentação, sem o título, para a evidência trazer cada justificativa.
    permissoes = (RAIZ / "infra" / "PERMISSOES.md").read_text(encoding="utf-8")
    justificativa = permissoes[permissoes.index("| Permissão") : permissoes.index("\n## ")].strip()
    return f"""## Parte 0: setup

Bucket: `{saidas["bucket"]}`. Prefixos: `raw/`, `trusted/` e `refined/`.

### Política do papel `{saidas["papel_lambda"]}`, lida da AWS

{bloco_json(politicas["PolicyDocument"])}

### Justificativa de cada permissão

{justificativa}

### Teste de acesso negado, com o mesmo papel

{bloco_json(teste)}
"""


def parte_1(s3, logs, saidas: dict) -> str:
    bucket = saidas["bucket"]
    configuracao = s3.get_bucket_notification_configuration(Bucket=bucket)
    arquivos = arquivos_locais()

    enviar_e_esperar(s3, logs, saidas, arquivos)
    antes = retrato_trusted(s3, bucket)
    enviar_e_esperar(s3, logs, saidas, {REENVIADO: arquivos[REENVIADO]})
    depois = retrato_trusted(s3, bucket)

    eventos = eventos_log(logs, saidas["grupo_logs"])
    ultimos = {e["chave"]: e for e in eventos if e["evento"] == "arquivo_recebido"}
    recebidos = [
        {campo: ultimos[chave][campo] for campo in ("chave", "tamanho_bytes", "data_hora")}
        for chave in arquivos
    ]
    do_reenviado = [e for e in eventos if e.get("chave") == REENVIADO]
    linhas_log = "\n".join(json.dumps(e, ensure_ascii=False) for e in do_reenviado)
    return f"""## Parte 1: ingestão por evento

### Configuração do evento

{bloco_json(configuracao["LambdaFunctionConfigurations"])}

### Registro de cada arquivo: {len(recebidos)} de {len(arquivos)}

{tabela_markdown(recebidos)}

### Trecho do log: `{REENVIADO}` enviado duas vezes

```text
{linhas_log}
```

### Resultado do reprocessamento

| | antes do reenvio | depois do reenvio |
| --- | --- | --- |
| objetos em trusted/ | {len(antes)} | {len(depois)} |
| linhas somadas | {sum(o["linhas"] for o in antes)} | {sum(o["linhas"] for o in depois)} |

Objetos, linhas e ETags idênticos: {"sim" if antes == depois else "não"}.

{tabela_markdown(depois)}
"""


if __name__ == "__main__":
    ambiente = saidas_terraform()
    gravar_evidencia("parte0.md", parte_0(ambiente))
    clientes = boto3.client("s3", region_name=REGIAO), boto3.client("logs", region_name=REGIAO)
    gravar_evidencia("parte1.md", parte_1(*clientes, ambiente))
