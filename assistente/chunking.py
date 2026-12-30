"""Fase 1: um chunk por seção `##` de cada documento."""

import re

import pandas as pd

TOTAL_CHUNKS = 46


def dividir_secoes(texto: str) -> list[tuple[str, str]]:
    """Devolve (seção, texto) na ordem; o que vem antes do primeiro `##` fica de fora."""
    partes = re.split(r"^## ", texto.replace("\r\n", "\n"), flags=re.MULTILINE)[1:]
    secoes = [parte.partition("\n") for parte in partes]
    return [(secao.strip(), corpo.strip()) for secao, _, corpo in secoes]


def criar_chunks(documentos: pd.DataFrame) -> pd.DataFrame:
    """Monta os chunks e confere a contagem e os campos obrigatórios."""
    chunks = pd.DataFrame(
        [
            {
                "doc_id": documento.doc_id,
                "titulo": documento.titulo,
                "secao": secao,
                "status": documento.status,
                "texto": texto,
            }
            for documento in documentos.itertuples()
            for secao, texto in dividir_secoes(documento.texto)
        ]
    )
    # Só a FAQ resume regras de outras políticas; nas demais, "Consulte a POL-00X" é só referência.
    chunks["politica_origem"] = (
        chunks["texto"]
        .str.extract(r"Veja a (POL-\d{3})\.$", expand=False)
        .where(chunks["doc_id"].str.startswith("FAQ"), "")
        .fillna("")
    )

    if len(chunks) != TOTAL_CHUNKS:
        raise ValueError(f"Esperados {TOTAL_CHUNKS} chunks, mas foram gerados {len(chunks)}.")
    vazios = chunks[(chunks[["doc_id", "secao", "status", "texto"]] == "").any(axis=1)]
    if not vazios.empty:
        raise ValueError(f"Chunks com campo vazio: {vazios[['doc_id', 'secao']].values.tolist()}")
    return chunks
