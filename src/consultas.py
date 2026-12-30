"""Parte 2: roda as consultas de sql/ no Athena e mede os dados varridos."""

import time

import boto3

from ambiente import RAIZ, REGIAO, gravar_evidencia, saidas_terraform, tabela_markdown


def justificativa_particao(sem_filtro: int, com_filtro: int) -> str:
    return f"""### Efeito e justificativa da partição

Sem o filtro: {sem_filtro} bytes. Com `status = 'vigente'`: {com_filtro} bytes, uma redução de
{(sem_filtro - com_filtro) / sem_filtro:.1%}.

A partição é `status` porque a regra de vigência faz o uso normal dos dados filtrar por documentos
vigentes. Só 3 das 46 seções são revogadas, então a redução medida é pequena. Ela cresce a cada
política substituída, porque a versão antiga vai para a partição que essas consultas não leem.
O Athena cobra no mínimo 10 MB por consulta, então, neste volume, o custo das duas é igual."""


def executar(athena, saidas: dict, sql: str) -> tuple[list[dict], int]:
    """Devolve as linhas do resultado e os bytes varridos."""
    identificador = athena.start_query_execution(
        QueryString=sql,
        QueryExecutionContext={"Database": saidas["banco"]},
        WorkGroup=saidas["workgroup"],
    )["QueryExecutionId"]
    while True:
        execucao = athena.get_query_execution(QueryExecutionId=identificador)["QueryExecution"]
        if execucao["Status"]["State"] not in ("QUEUED", "RUNNING"):
            break
        time.sleep(1)
    if execucao["Status"]["State"] != "SUCCEEDED":
        raise SystemExit(f"Consulta falhou: {execucao['Status'].get('StateChangeReason')}\n{sql}")

    paginas = athena.get_paginator("get_query_results").paginate(QueryExecutionId=identificador)
    linhas = [
        [celula.get("VarCharValue", "") for celula in linha["Data"]]
        for pagina in paginas
        for linha in pagina["ResultSet"]["Rows"]
    ]
    varridos = execucao["Statistics"]["DataScannedInBytes"]
    return [dict(zip(linhas[0], linha, strict=True)) for linha in linhas[1:]], varridos


def esquema(glue, banco: str, tabela: str) -> str:
    definicao = glue.get_table(DatabaseName=banco, Name=tabela)["Table"]
    colunas = [
        {"coluna": c["Name"], "tipo": c["Type"], "partição": particao}
        for lista, particao in (
            (definicao["StorageDescriptor"]["Columns"], "não"),
            (definicao["PartitionKeys"], "sim"),
        )
        for c in lista
    ]
    return f"### Tabela `{banco}.{tabela}`\n\n{tabela_markdown(colunas)}"


if __name__ == "__main__":
    ambiente = saidas_terraform()
    athena = boto3.client("athena", region_name=REGIAO)
    glue = boto3.client("glue", region_name=REGIAO)

    partes = ["## Parte 2: catálogo e consultas"]
    partes += [esquema(glue, ambiente["banco"], tabela) for tabela in ("documentos", "chunks")]
    medidas = []
    for caminho in sorted((RAIZ / "sql").glob("*.sql")):
        sql = caminho.read_text(encoding="utf-8").strip()
        linhas, varridos = executar(athena, ambiente, sql)
        medidas.append(
            {"consulta": caminho.name, "linhas": len(linhas), "bytes varridos": varridos}
        )
        partes.append(f"### `sql/{caminho.name}`\n\n```sql\n{sql}\n```")
        # As duas consultas de medição devolvem dezenas de linhas; o que importa nelas são os bytes.
        if "medicao" not in caminho.name:
            partes.append(tabela_markdown(linhas) if linhas else "Nenhuma linha.")
        partes.append(f"Dados varridos: {varridos} bytes.")
    partes.append(f"### Dados varridos por consulta\n\n{tabela_markdown(medidas)}")
    varridos = {medida["consulta"]: medida["bytes varridos"] for medida in medidas}
    partes.append(
        justificativa_particao(
            varridos["04_medicao_sem_particao.sql"], varridos["05_medicao_com_particao.sql"]
        )
    )
    gravar_evidencia("parte2.md", "\n\n".join(partes))
