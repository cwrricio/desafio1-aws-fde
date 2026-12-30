"""Schema das tabelas da zona trusted e as quatro verificações de qualidade."""

import pyarrow as pa
import pyarrow.compute as pc

ESQUEMA_DOCUMENTOS = pa.schema(
    [
        ("doc_id", pa.string()),
        ("titulo", pa.string()),
        ("area_responsavel", pa.string()),
        ("vigencia_inicio", pa.date32()),
        ("versao", pa.string()),
        ("status", pa.string()),
        ("arquivo", pa.string()),
    ]
)
# A coluna `status` de chunks é a partição: fica no caminho do arquivo, e não dentro dele.
ESQUEMA_CHUNKS = pa.schema(
    [("doc_id", pa.string()), ("secao", pa.string()), ("texto", pa.string())]
)


def verificar(
    tabela: pa.Table, esquema: pa.Schema, chave: list[str], esperado: int
) -> dict[str, str]:
    """Devolve {verificação: problema}; problema vazio significa aprovada."""
    if not tabela.schema.equals(esquema):
        return {"schema": f"esperado {esquema.to_string()}; recebido {tabela.schema.to_string()}"}

    vazios = [
        nome
        for nome in tabela.column_names
        if tabela[nome].null_count
        or (pa.types.is_string(tabela[nome].type) and pc.any(pc.equal(tabela[nome], "")).as_py())
    ]
    repetidos = tabela.num_rows - tabela.group_by(chave).aggregate([]).num_rows
    linhas = tabela.num_rows
    contagem_errada = linhas != esperado or linhas == 0
    return {
        "schema": "",
        "contagem": f"esperados {esperado}, recebidos {linhas}" if contagem_errada else "",
        "nulos": f"valores vazios em {vazios}" if vazios else "",
        "duplicidade": f"{repetidos} repetidos por {chave}" if repetidos else "",
    }
