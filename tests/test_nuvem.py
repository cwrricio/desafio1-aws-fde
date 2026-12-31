"""Pipeline e assistente contra um S3 simulado: o que entra em raw e o que aparece em trusted."""

import io
import json
from urllib.parse import quote_plus

import boto3
import pyarrow.parquet as pq
import pytest
from moto import mock_aws

import carga
import comparar
import ingestao
import qualidade
from assistente.bedrock import MODELO_PADRAO, criar_gerador
from assistente.resposta import MENSAGEM_NAO_ENCONTRADO
from montar_saidas import montar

BUCKET = "bucket-teste"
ARQUIVOS = carga.arquivos_locais()
FERIAS = "raw/corpus/POL-002_ferias.md"


@pytest.fixture
def s3(monkeypatch):
    for nome in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(nome, "teste")
    monkeypatch.delenv("AWS_PROFILE", raising=False)
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    with mock_aws():
        cliente = boto3.client("s3")
        cliente.create_bucket(Bucket=BUCKET)
        yield cliente


def enviar(s3, chave: str, conteudo: bytes) -> None:
    """Grava o objeto e entrega à função o evento que o S3 mandaria."""
    s3.put_object(Bucket=BUCKET, Key=chave, Body=conteudo)
    objeto = {"key": quote_plus(chave), "size": len(conteudo), "eTag": "x"}
    registro = {"eventTime": "2026-12-30T12:00:00Z", "s3": {"bucket": {"name": BUCKET}}}
    registro["s3"]["object"] = objeto
    ingestao.handler({"Records": [registro]}, None)


def enviar_tudo(s3, ordem=tuple(ARQUIVOS)) -> list[dict]:
    for chave in ordem:
        enviar(s3, chave, ARQUIVOS[chave])
    return carga.retrato_trusted(s3, BUCKET)


def registros(capsys) -> list[dict]:
    return [json.loads(linha) for linha in capsys.readouterr().out.splitlines()]


def test_carga_completa_publica_documentos_e_chunks_particionados(s3, capsys):
    trusted = enviar_tudo(s3)
    linhas = {objeto["objeto"]: objeto["linhas"] for objeto in trusted}
    assert linhas.pop("trusted/documentos/documentos.parquet") == 12
    assert len(linhas) == 12 and sum(linhas.values()) == 46
    assert [c for c in linhas if "status=revogada" in c] == [
        "trusted/chunks/status=revogada/POL-004.parquet"
    ]
    recebidos = [r for r in registros(capsys) if r["evento"] == "arquivo_recebido"]
    assert {r["chave"]: r["tamanho_bytes"] for r in recebidos} == {
        chave: len(conteudo) for chave, conteudo in ARQUIVOS.items()
    }


def test_reenvio_e_ordem_de_chegada_nao_mudam_o_resultado(s3):
    primeiro = enviar_tudo(s3)
    enviar(s3, FERIAS, ARQUIVOS[FERIAS])
    assert carga.retrato_trusted(s3, BUCKET) == primeiro
    s3.delete_objects(
        Bucket=BUCKET,
        Delete={"Objects": [{"Key": c} for c in ingestao.listar(s3, BUCKET, "")]},
    )
    assert enviar_tudo(s3, reversed(ARQUIVOS)) == primeiro


def test_mudanca_de_status_move_o_documento_de_particao(s3):
    enviar_tudo(s3)
    novo = ARQUIVOS["raw/metadados.csv"].replace(b"3.1,vigente", b"3.1,revogada")
    enviar(s3, "raw/metadados.csv", novo)
    chaves = [c for c in ingestao.listar(s3, BUCKET, "trusted/chunks/") if "POL-002" in c]
    assert chaves == ["trusted/chunks/status=revogada/POL-002.parquet"]


@pytest.mark.parametrize(
    ("chave", "conteudo", "motivo"),
    [
        ("raw/corpus/POL-999_x.md", b"# T\n\n## A\nb\n", "0 linhas em metadados.csv"),
        (FERIAS, b"# T\n\nsem secao\n", "contagem"),
        (FERIAS, b"# T\n\n## A\n\n## B\nb\n", "nulos"),
        (FERIAS, b"# T\n\n## A\nb\n\n## A\nc\n", "duplicidade"),
        (FERIAS, b"## A\n\xff\n", "UTF-8"),
        ("raw/metadados.csv", b"doc_id,titulo\nPOL-001,X\n", "colunas inesperadas"),
        (
            "raw/metadados.csv",
            ARQUIVOS["raw/metadados.csv"].replace(b"2026-02-01", b"01/02/2026"),
            "nulos",
        ),
        (
            "raw/metadados.csv",
            ARQUIVOS["raw/metadados.csv"].replace(b"revogada", b"outra"),
            "status",
        ),
        ("raw/metadados.csv", ARQUIVOS["raw/metadados.csv"] * 2, "duplicidade"),
    ],
)
def test_arquivo_invalido_e_rejeitado_sem_mudar_trusted(s3, capsys, chave, conteudo, motivo):
    antes = enviar_tudo(s3)
    capsys.readouterr()
    enviar(s3, chave, conteudo)
    assert carga.retrato_trusted(s3, BUCKET) == antes
    rejeicao = next(r for r in registros(capsys) if r["evento"].endswith("rejeitado"))
    assert motivo in rejeicao["motivo"]


def test_objeto_fora_do_padrao_e_ignorado(s3, capsys):
    enviar(s3, "raw/", b"")
    assert registros(capsys)[-1]["resultado"] == "ignorado"


def test_qualidade_aprova_e_reconcilia(s3):
    enviar_tudo(s3)
    verificacoes = qualidade.verificacoes(s3, BUCKET)
    assert len(verificacoes) == 8
    assert {v["resultado"] for v in verificacoes} == {"aprovada"}
    *documentos, total = qualidade.reconciliacao(s3, BUCKET)
    assert {d["explicação"] for d in documentos} == {"sem diferença"}
    assert (total["seções em raw"], total["linhas em trusted"]) == (46, 46)


def test_reconciliacao_explica_rejeitado_e_acusa_divergencia(s3):
    enviar_tudo(s3)
    enviar(s3, qualidade.DOCUMENTO_TESTE, qualidade.CONTEUDO_TESTE.encode())
    s3.delete_object(Bucket=BUCKET, Key="trusted/chunks/status=vigente/POL-002.parquet")
    por_documento = {d["documento"]: d for d in qualidade.reconciliacao(s3, BUCKET)}
    assert "rejeitado" in por_documento["POL-999_teste_sem_metadados.md"]["explicação"]
    assert "DIVERGÊNCIA" in por_documento["POL-002"]["explicação"]
    reprovadas = [v for v in qualidade.verificacoes(s3, BUCKET) if v["resultado"] == "reprovada"]
    assert [(v["tabela"], v["verificação"]) for v in reprovadas] == [("chunks", "contagem")]


class BedrockFalso:
    def __init__(self, texto: str, parada: str = "end_turn"):
        self.texto, self.parada, self.pedidos = texto, parada, []

    def converse(self, **pedido):
        self.pedidos.append(pedido)
        return {
            "output": {"message": {"content": [{"text": self.texto}]}},
            "stopReason": self.parada,
            "usage": {"inputTokens": 1_000_000, "outputTokens": 1_000_000},
            "metrics": {"latencyMs": 5},
        }


def test_comparacao_le_do_bucket_e_so_chama_o_modelo_acima_do_threshold(s3):
    enviar_tudo(s3)
    bedrock = BedrockFalso("São 99 dias\nno total.")
    indice = comparar.indice_do_bucket(s3, BUCKET)
    linhas, saidas = comparar.comparar(indice, bedrock, MODELO_PADRAO)
    assert len(bedrock.pedidos) == 9
    p01, p10 = linhas[0], linhas[-1]
    assert (p01["fonte"], p01["status gerada"], p01["números sem apoio"]) == (
        "POL-002", "encontrado", "99",
    )  # fmt: skip
    assert float(p01["custo gerada (USD)"]) == pytest.approx(0.30)
    assert (p10["status gerada"], p10["chamou o modelo"]) == ("nao_encontrado", "não")
    assert "RESPOSTA: São 99 dias no total.\nFONTE: POL-002 | " in saidas[0]


def test_modelo_sem_resposta_vira_nao_encontrado(s3):
    enviar_tudo(s3)
    indice = comparar.indice_do_bucket(s3, BUCKET)
    linhas, saidas = comparar.comparar(indice, BedrockFalso("SEM_RESPOSTA"), MODELO_PADRAO)
    assert {linha["status gerada"] for linha in linhas} == {"nao_encontrado"}
    assert saidas[0].count(f"RESPOSTA: {MENSAGEM_NAO_ENCONTRADO}\nFONTE: nenhuma") == 1


@pytest.mark.parametrize("falso", [BedrockFalso(" "), BedrockFalso("cortada", "max_tokens")])
def test_resposta_vazia_ou_cortada_para_com_erro(falso):
    with pytest.raises(ValueError):
        criar_gerador(falso, MODELO_PADRAO, [])("p", "t")


def test_parquet_de_chunks_nao_repete_a_coluna_de_particao(s3):
    enviar_tudo(s3)
    corpo = s3.get_object(Bucket=BUCKET, Key="trusted/chunks/status=vigente/POL-002.parquet")
    assert pq.read_schema(io.BytesIO(corpo["Body"].read())).names == ["doc_id", "secao", "texto"]


def test_saidas_so_e_montado_com_as_seis_partes_preenchidas(tmp_path):
    for numero in range(5):
        (tmp_path / f"parte{numero}.md").write_text(f"## Parte {numero}", encoding="utf-8")
    with pytest.raises(SystemExit, match="parte5.md"):
        montar(tmp_path)
    (tmp_path / "parte5.md").write_text("## Parte 5\nPREENCHER", encoding="utf-8")
    with pytest.raises(SystemExit, match="PREENCHER"):
        montar(tmp_path)
    (tmp_path / "parte5.md").write_text("## Parte 5", encoding="utf-8")
    assert montar(tmp_path).split("\n\n")[1:] == [f"## Parte {n}" for n in range(5)] + [
        "## Parte 5\n"
    ]
