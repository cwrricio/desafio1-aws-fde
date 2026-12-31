"""Junta evidencias/parte0.md a parte5.md em saidas.md, na ordem das Partes."""

from pathlib import Path

from ambiente import RAIZ


def montar(pasta: Path) -> str:
    partes = [pasta / f"parte{numero}.md" for numero in range(6)]
    faltando = [parte.name for parte in partes if not parte.exists()]
    if faltando:
        raise SystemExit(f"Falta gerar: {', '.join(faltando)}")
    textos = {parte.name: parte.read_text(encoding="utf-8").strip() for parte in partes}
    pendentes = [nome for nome, texto in textos.items() if "PREENCHER" in texto]
    if pendentes:
        raise SystemExit(f"Ainda há campos PREENCHER em: {', '.join(pendentes)}")
    return "# Evidências do Desafio 1\n\n" + "\n\n".join(textos.values()) + "\n"


if __name__ == "__main__":
    (RAIZ / "saidas.md").write_text(montar(RAIZ / "evidencias"), encoding="utf-8")
    print("saidas.md gravado.")
