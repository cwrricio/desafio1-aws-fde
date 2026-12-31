"""Fase 4: resposta extrativa ou gerada, no modelo de saída acessível."""

from collections.abc import Callable

from assistente.indexacao import Indice
from assistente.recuperacao import buscar

# Ponto médio entre a P10 (0,21) e o menor score de uma resposta correta (P07, 0,33).
# Justificativa em docs/phases/04-resposta-extrativa.md.
THRESHOLD = 0.27

MENSAGEM_NAO_ENCONTRADO = (
    "Não encontrei essa informação nas políticas vigentes. Procure a área de Pessoas e Cultura."
)


def responder(
    pergunta: str, indice: Indice, gerar: Callable[[str, str], str | None] | None = None
) -> str:
    """Devolve os cinco campos, um por linha.

    `gerar(pergunta, trecho)` escreve a RESPOSTA e devolve None se o trecho não responder. Sem ela,
    a resposta é extrativa. FONTE e SCORE vêm sempre da busca.
    """
    melhor = buscar(pergunta, indice, k=1).iloc[0]
    # Quebras de linha internas viram espaço para manter um campo por linha.
    resposta = melhor["texto"].replace("\n", " ")
    encontrado = melhor["score"] >= THRESHOLD
    if encontrado and gerar:
        resposta = gerar(pergunta, resposta)
        encontrado = resposta is not None

    if not encontrado:
        resposta, fonte, status = MENSAGEM_NAO_ENCONTRADO, "nenhuma", "nao_encontrado"
    else:
        status = "encontrado"
        fonte = f"{melhor['doc_id']} | {melhor['titulo']} | Seção: {melhor['secao']}"
        if melhor["politica_origem"]:
            fonte += f" | Política de origem: {melhor['politica_origem']}"
    return "\n".join(
        [
            f"PERGUNTA: {pergunta}",
            f"RESPOSTA: {resposta}",
            f"FONTE: {fonte}",
            f"SCORE: {melhor['score']:.2f}",
            f"STATUS: {status}",
        ]
    )
