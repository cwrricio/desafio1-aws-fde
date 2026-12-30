from pathlib import Path

import pandas as pd
import pytest

from assistente.chunking import criar_chunks, dividir_secoes
from assistente.corpus import carregar_documentos
from assistente.indexacao import construir_indice
from assistente.recuperacao import buscar
from assistente.resposta import MENSAGEM_NAO_ENCONTRADO, responder

PASTA_INSUMOS = Path(__file__).resolve().parent.parent / "data"
GABARITO = pd.read_csv(PASTA_INSUMOS / "perguntas_gabarito.csv").set_index("pergunta_id")
P02, P10 = GABARITO.loc["P02", "pergunta"], GABARITO.loc["P10", "pergunta"]


@pytest.fixture(scope="module")
def indice():
    return construir_indice(criar_chunks(carregar_documentos(PASTA_INSUMOS)))


def test_chunks_seguem_as_secoes_e_excluem_o_cabecalho(indice):
    chunks = indice.chunks
    assert len(chunks) == indice.matriz.shape[0] == 46
    assert chunks["doc_id"].value_counts()[["POL-001", "POL-004", "FAQ-001"]].tolist() == [3, 3, 6]
    assert not chunks["texto"].str.contains("Empresa:").any()
    assert (chunks["politica_origem"] != "").equals(chunks["doc_id"] == "FAQ-001")


def test_dividir_secoes_aceita_quebra_de_linha_do_windows():
    assert dividir_secoes("# T\r\nEmpresa: X\r\n\r\n## A\r\num\r\ndois\r\n") == [("A", "um\ndois")]


def test_buscar_respeita_a_vigencia_e_ordena_por_score(indice):
    padrao = buscar(P02, indice, k=46)
    assert len(padrao) == 43
    assert "POL-004" not in padrao["doc_id"].tolist()
    assert padrao["score"].is_monotonic_decreasing
    assert "POL-004" in buscar(P02, indice, incluir_revogados=True)["doc_id"].tolist()


@pytest.mark.parametrize("pergunta_id", GABARITO.index)
def test_responder_acerta_o_gabarito(indice, pergunta_id):
    linha = GABARITO.loc[pergunta_id]
    saida = responder(linha["pergunta"], indice).split("\n")
    assert [campo.split(":")[0] for campo in saida] == [
        "PERGUNTA", "RESPOSTA", "FONTE", "SCORE", "STATUS",
    ]  # fmt: skip
    if linha["doc_esperado"] == "nao_encontrado":
        assert saida[1:3] == [f"RESPOSTA: {MENSAGEM_NAO_ENCONTRADO}", "FONTE: nenhuma"]
        assert saida[4] == "STATUS: nao_encontrado"
    else:
        fonte = f"FONTE: {linha['doc_esperado']} | "
        assert saida[2].startswith(fonte)
        assert saida[2].endswith(f"Seção: {linha['secao_esperada']}")
        assert saida[4] == "STATUS: encontrado"


def test_fonte_da_faq_cita_a_politica_de_origem(indice):
    saida = responder("Até quantos dias remotos por semana a regra vigente permite?", indice)
    assert "FONTE: FAQ-001 | " in saida
    assert "| Política de origem: POL-005\n" in saida
