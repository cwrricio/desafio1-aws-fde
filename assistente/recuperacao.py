"""Fase 3: recuperação top-k com a regra de vigência."""

import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from assistente.indexacao import Indice


def buscar(
    pergunta: str, indice: Indice, k: int = 3, incluir_revogados: bool = False
) -> pd.DataFrame:
    """Devolve os k chunks mais parecidos; `incluir_revogados` serve só para diagnóstico."""
    scores = cosine_similarity(indice.vetorizador.transform([pergunta]), indice.matriz)[0]
    ranking = indice.chunks.assign(score=scores)
    if not incluir_revogados:
        ranking = ranking[ranking["status"] == "vigente"]
    return ranking.sort_values("score", ascending=False, kind="stable").head(k)
