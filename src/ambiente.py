"""Apoio aos scripts que rodam no seu computador contra a AWS."""

import json
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REGIAO = "us-east-1"


def saidas_terraform() -> dict[str, str]:
    retorno = subprocess.run(
        ["terraform", f"-chdir={RAIZ / 'infra'}", "output", "-json"],
        check=True,
        capture_output=True,
        encoding="utf-8",
    )
    saidas = {nome: saida["value"] for nome, saida in json.loads(retorno.stdout).items()}
    if not saidas:
        raise SystemExit("A infraestrutura não existe. Rode `terraform apply` na pasta infra/.")
    return saidas


def gravar_evidencia(nome: str, texto: str) -> None:
    """Grava em evidencias/ sem o ID da conta AWS e mostra na tela."""
    texto = re.sub(r"(?<!\d)\d{12}(?!\d)", "<id-da-conta>", texto).strip() + "\n"
    destino = RAIZ / "evidencias" / nome
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(texto, encoding="utf-8")
    print(texto)
    print(f"Evidência gravada em {destino}")


def tabela_markdown(linhas: list[dict]) -> str:
    colunas = list(linhas[0])
    celulas = [[str(linha[c]).replace("|", "\\|") for c in colunas] for linha in linhas]
    return "\n".join(
        f"| {' | '.join(linha)} |" for linha in [colunas, ["---"] * len(colunas), *celulas]
    )


def eventos_log(logs, grupo: str) -> list[dict]:
    """Eventos em JSON que a Lambda de ingestão registrou, em ordem."""
    paginas = logs.get_paginator("filter_log_events").paginate(logGroupName=grupo)
    mensagens = [e["message"].strip() for pagina in paginas for e in pagina["events"]]
    return [json.loads(m) for m in mensagens if m.startswith('{"evento"')]


def concluidos(logs, grupo: str) -> Counter:
    return Counter(
        e["chave"] for e in eventos_log(logs, grupo) if e["evento"] == "arquivo_concluido"
    )


def enviar_e_esperar(s3, logs, saidas: dict, arquivos: dict[str, bytes], limite_s=180) -> None:
    """Envia os arquivos e espera o log mostrar que cada um foi processado mais uma vez."""
    antes = concluidos(logs, saidas["grupo_logs"])
    for chave, conteudo in arquivos.items():
        s3.put_object(Bucket=saidas["bucket"], Key=chave, Body=conteudo)
    fim = time.monotonic() + limite_s
    while True:
        agora = concluidos(logs, saidas["grupo_logs"])
        faltam = [chave for chave in arquivos if agora[chave] <= antes[chave]]
        if not faltam:
            return
        if time.monotonic() > fim:
            raise SystemExit(f"Sem registro no log após {limite_s} s: {faltam}")
        time.sleep(3)
