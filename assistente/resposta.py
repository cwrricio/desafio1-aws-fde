"""Fase 4: resposta extrativa no modelo de saída acessível."""

from assistente.indexacao import Indice
from assistente.recuperacao import buscar

# Ponto médio entre a P10 (0,21) e o menor score de uma resposta correta (P07, 0,33).
# Justificativa em docs/phases/04-resposta-extrativa.md.
THRESHOLD = 0.27

MENSAGEM_NAO_ENCONTRADO = (
    "Não encontrei essa informação nas políticas vigentes. Procure a área de Pessoas e Cultura."
)


def responder(pergunta: str, indice: Indice) -> str:
    """Devolve os cinco campos, um por linha."""
    melhor = buscar(pergunta, indice, k=1).iloc[0]
    if melhor["score"] < THRESHOLD:
        resposta, fonte, status = MENSAGEM_NAO_ENCONTRADO, "nenhuma", "nao_encontrado"
    else:
        # Quebras de linha internas viram espaço para manter um campo por linha.
        resposta, status = melhor["texto"].replace("\n", " "), "encontrado"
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
