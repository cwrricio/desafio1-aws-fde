# Preparar um computador novo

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
