"""Fase 2: índice TF-IDF sobre todos os chunks, revogados incluídos."""

from dataclasses import dataclass

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer, strip_accents_unicode

# Palavras de pergunta, artigos e preposições que puxavam a P10 para chunks sem relação.
STOPWORDS = [
    "os",
    "as",
    "um",
    "uma",
    "de",
    "da",
    "do",
    "das",
    "dos",
    "em",
    "no",
    "na",
    "nos",
    "nas",
    "por",
    "para",
    "com",
    "que",
    "qual",
    "quais",
    "quanto",
    "quantos",
    "quantas",
    "quando",
    "como",
    "posso",
    "devo",
    "ser",
    "meu",
    "minha",
    "meus",
    "minhas",
    "após",
]


@dataclass(frozen=True)
class Indice:
    chunks: pd.DataFrame
    vetorizador: TfidfVectorizer
    matriz: object  # matriz esparsa: chunks x vocabulário


def construir_indice(
    chunks: pd.DataFrame,
    titulo_no_texto: bool = False,
    remover_acentos: bool = False,
    stopwords: list[str] | None = STOPWORDS,
) -> Indice:
    """Os padrões são a configuração vencedora em docs/phases/02-indexacao-tfidf.md."""
    if remover_acentos and stopwords:
        stopwords = [strip_accents_unicode(palavra) for palavra in stopwords]
    vetorizador = TfidfVectorizer(
        lowercase=True,
        strip_accents="unicode" if remover_acentos else None,
        stop_words=stopwords,
    )
    textos = chunks["secao"] + " " + chunks["texto"] if titulo_no_texto else chunks["texto"]
    return Indice(chunks, vetorizador, vetorizador.fit_transform(textos))
