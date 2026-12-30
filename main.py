"""Roda as Partes 0 a 4 do assistente de políticas internas, em ordem."""

import argparse
from pathlib import Path

import pandas as pd

from assistente.chunking import criar_chunks
from assistente.corpus import REGRA_CONTAGEM_PALAVRAS, carregar_documentos, tabela_palavras
from assistente.indexacao import construir_indice
from assistente.recuperacao import buscar
from assistente.resposta import THRESHOLD, responder

PASTA_INSUMOS_PADRAO = Path(__file__).resolve().parent / "data"


def ler_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--insumos",
        type=Path,
        default=PASTA_INSUMOS_PADRAO,
        help="pasta com corpus/, metadados.csv e perguntas_gabarito.csv (padrão: data/)",
    )
    return parser.parse_args()


def main() -> None:
    argumentos = ler_argumentos()

    print("## Parte 0: Setup e leitura do corpus\n")
    documentos = carregar_documentos(argumentos.insumos)
    print(tabela_palavras(documentos).to_string(index=False))
    print(f"\n{REGRA_CONTAGEM_PALAVRAS}")

    print("\n## Parte 1: Chunking por seção\n")
    chunks = criar_chunks(documentos)
    print(f"Total de chunks: {len(chunks)}")
    print(chunks.groupby("doc_id").size().to_string())
    print(f"\nExemplo de chunk:\n{chunks.iloc[0].to_string()}")

    print("\n## Parte 2: Indexação com TF-IDF\n")
    indice = construir_indice(chunks)
    print(f"Forma da matriz: {indice.matriz.shape}")

    gabarito = pd.read_csv(argumentos.insumos / "perguntas_gabarito.csv", encoding="utf-8")
    perguntas = gabarito.set_index("pergunta_id")["pergunta"]

    print("\n## Parte 3: Recuperação top-k\n")
    for pergunta_id in ["P01", "P02", "P10"]:
        print(f"{pergunta_id}: {perguntas[pergunta_id]}")
        resultado = buscar(perguntas[pergunta_id], indice)[["doc_id", "secao", "score"]]
        print(resultado.to_string(index=False, float_format="%.2f"), end="\n\n")

    print("## Parte 4: Resposta extrativa\n")
    print(f"Threshold: {THRESHOLD}\n")
    for pergunta in perguntas:
        print(responder(pergunta, indice), end="\n\n")


if __name__ == "__main__":
    main()
