# Continuar em outro computador

## 1. Preparar o computador

No PowerShell:

```powershell
winget install -e --id Git.Git
winget install -e --id GitHub.cli
winget install -e --id astral-sh.uv
winget install -e --id Hashicorp.Terraform
winget install -e --id Amazon.AWSCLI
```

Feche e abra o terminal. Depois:

```powershell
gh auth login
gh repo clone cwrricio/desafio1-aws-fde
cd desafio1-aws-fde
git checkout desafio-1
git config user.name "SEU NOME NO GITHUB"
git config user.email "SEU E-MAIL DO GITHUB"
```

Confira se está tudo certo, ainda sem acessar a AWS:

```powershell
uv sync
uv run pytest
terraform -chdir=infra init
terraform -chdir=infra test
```

**Deve aparecer:** todos os testes aprovados e `1 passed, 0 failed`. Agora siga o [guia da AWS](./guia-aws.md).

## 2. Onde o trabalho está

**Prazo: 31/12/2026, 23h59.** Nada foi criado na AWS até 30/12/2026.

- [x] Bootcamp, Fases 0 a 4 (`main`)
- [x] PRD, infraestrutura, Lambda, consultas, scripts e testes (`desafio-1`)
- [ ] Guia da AWS, passos 1 a 5: acesso e modelo
- [ ] Passos 6 a 9: criar, carregar, consultar e comparar
- [ ] Commit de `evidencias/` logo depois do passo 9, antes de destruir
- [ ] Passos 10 a 13: custo, `destroy` e `saidas.md`
- [ ] Custo estimado no `README.md`
- [ ] `reflexao.md`, escrita pelo autor
- [ ] Conferir a lista "O que entregar" do enunciado, item por item
- [ ] Pull Request de `desafio-1` para `main`, com o avaliador como colaborador do repositório

O enunciado, o guia de acesso e os insumos estão em [materiais](./materiais).

## 3. Regras combinadas

- Commits e Pull Request só com a identidade git do autor, sem linhas de coautoria.
- Dados gravados pelo pipeline em Parquet; infraestrutura só por Terraform; gasto abaixo de 5 dólares.
- `buscar()` não muda. As decisões e os motivos estão no [PRD](./PRD.md) e no [README](../README.md).
- Nunca versionar `terraform.tfstate`, chaves ou o ID da conta.
