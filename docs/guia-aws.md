# Passo a passo na AWS

Para quem nunca abriu o console. Siga na ordem. Cada passo diz o que fazer, o que deve aparecer e o que fazer se der
errado. Os nomes dos botões podem variar um pouco, porque a AWS muda as telas com frequência.

**Tempo:** cerca de 1h30. **Gasto esperado:** centavos. **Sessão:** dura 4 horas; para renovar, veja "Se algo der errado".

Todos os comandos são para o **PowerShell**, dentro da pasta do projeto. Em um computador novo, prepare tudo antes com
[continuar.md](./continuar.md).

**Faça os passos 6 a 12 no mesmo computador.** A lista do que foi criado fica só nele (`infra/terraform.tfstate`); em outro
computador, o `destroy` não saberia o que apagar.

## 1. Conferir as ferramentas

Feche o terminal, abra outro (é isso que ativa os programas recém-instalados) e rode:

```powershell
terraform -version
aws --version
uv --version
```

**Deve aparecer:** uma versão para cada um. "Não é reconhecido" significa que o terminal é antigo: feche todas as janelas
dele, inclusive a do VS Code, e abra de novo.

## 2. Entrar no console

1. Abra o portal de acesso da turma. O link está no guia de primeiro acesso do programa.
2. Entre com o seu e-mail institucional do programa, a senha e o MFA do celular.
   Não use o e-mail que aparece ao lado do nome da conta.
3. Na aba **Contas**, clique no nome da sua conta e depois em **AlunoAdmin**. O console abre.
4. No topo, à direita, confira a **região**: precisa ser **Norte da Virgínia, us-east-1**. Se for outra, clique nela e troque.

"Acesso negado" no menu da conta ou no quadro Security é esperado.

## 3. Conferir o gasto inicial

1. Na barra de pesquisa do topo, digite `Billing` e abra **Gerenciamento de cobrança e custos**.
2. Em **Cost summary**, anote o **Month-to-date cost**. Se já estiver perto de 5 dólares, pare e fale com o time de L&E.

## 4. Conectar o computador à conta

Aqui você cria credenciais **temporárias**. Nenhuma chave fica no projeto.

1. Volte à aba do portal. Ao lado de **AlunoAdmin**, clique em **Chaves de acesso**.
2. Procure os valores **SSO start URL** e **SSO Region**. Deixe a janela aberta. Não copie as chaves em si.
3. No PowerShell, rode:

   ```powershell
   aws configure sso --profile desafio1
   ```

4. Responda a cada pergunta e tecle Enter:

   | Pergunta | Resposta |
   |---|---|
   | SSO session name | `fellowship` |
   | SSO start URL | o valor do portal |
   | SSO region | o valor do portal; **pode não ser** us-east-1 |
   | SSO registration scopes | só Enter |

5. O navegador abre. Clique em **Permitir** e volte ao terminal.
6. Se ele perguntar a conta e o papel, escolha a sua conta e **AlunoAdmin**. Depois:

   | Pergunta | Resposta |
   |---|---|
   | Default client Region | `us-east-1` |
   | CLI default output format | `json` |

7. Ative o perfil. **Repita este comando sempre que abrir um terminal novo:**

   ```powershell
   $env:AWS_PROFILE = "desafio1"
   ```

8. Confira:

   ```powershell
   aws sts get-caller-identity
   ```

**Deve aparecer:** `Account` com o mesmo número de 12 dígitos do portal e `Arn` contendo `AlunoAdmin`.

## 5. Conferir se o modelo está liberado

```powershell
aws bedrock-runtime converse --model-id amazon.nova-lite-v1:0 --messages "role=user,content=[{text=Diga oi}]"
```

**Deve aparecer:** um JSON com uma resposta curta. Custa muito menos de um centavo.

Se der `AccessDeniedException`, troque `nova-lite` por `nova-micro` e tente de novo. Se só o Micro funcionar, use no passo 9
`uv run python src/comparar.py --modelo amazon.nova-micro-v1:0`. Se nenhum funcionar, copie a mensagem e avise o L&E hoje.

## 6. Criar a infraestrutura

```powershell
terraform -chdir=infra init
terraform -chdir=infra plan
```

O `plan` só mostra o que seria criado, sem criar nada. **Confira a linha final:** `Plan: 16 to add, 0 to change, 0 to destroy`.

```powershell
terraform -chdir=infra apply
```

Digite `yes` quando ele pedir. Leva cerca de um minuto. **Deve aparecer:** `Apply complete!` e uma lista com `bucket`, `banco`
e outros nomes.

**Não apague o arquivo `infra/terraform.tfstate`.** É por ele que o Terraform sabe o que remover no fim.

Veja no console o que foi criado (use a barra de pesquisa):

- **S3:** o bucket `desafio1-fde-...`, com as pastas `raw/`, `trusted/` e `refined/`.
- **Lambda:** as funções `desafio1-fde-ingestao` e `desafio1-fde-acesso-negado`. Na primeira, o diagrama mostra o S3 como gatilho.
- **IAM**, em Funções (Roles): `desafio1-fde-lambda`, com a política `minimo-necessario`.

## 7. Partes 0 e 1: acesso negado e carga

Espere uns 5 minutos depois do `apply`: um gatilho novo do S3 pode demorar a valer, e arquivos enviados antes disso não
chamam a Lambda.

```powershell
uv run python src/carga.py
```

O script testa o acesso negado, envia os 13 arquivos, espera a Lambda registrar cada um e reenvia um deles.

**Deve aparecer:** `"resultado": "AccessDenied"`, `13 de 13` e `Objetos, linhas e ETags idênticos: sim`.

**Veja no console:** CloudWatch, **Grupos de logs**, `/aws/lambda/desafio1-fde`. Abra um fluxo e procure `arquivo_recebido`.

## 8. Partes 2 e 3: consultas e qualidade

```powershell
uv run python src/consultas.py
uv run python src/qualidade.py --teste-falha
```

**Deve aparecer:** na primeira, o resultado das consultas e os bytes varridos, com a `05` lendo menos que a `04`. Na segunda, o
documento `POL-999` rejeitado e, em "Estado final", 8 verificações aprovadas com 46 seções dos dois lados.

**Veja no console:** Athena, **Editor de consultas**. À direita, troque o **Workgroup** para `desafio1-fde`; à esquerda, escolha o
banco `desafio1_fde`. Cole uma das consultas de `sql/` e clique em **Executar**.

## 9. Parte 4: assistente no Bedrock

```powershell
uv run python src/comparar.py
```

**Deve aparecer:** uma tabela com 10 linhas, e a P10 com `nao_encontrado` e `chamou o modelo: não`.

Leia cada resposta gerada ao lado da extrativa. A coluna "números sem apoio" pega números inventados, mas só a sua leitura
pega uma frase que muda o sentido. Anote a pergunta em que a gerada ficou pior: a reflexão pede isso.

## 10. Parte 5: estimativa de custo

1. Abra <https://calculator.aws> e clique em **Criar estimativa**. Não precisa de login.
2. Escolha a região **US East (N. Virginia)** e adicione cada serviço com estas premissas:

   | Serviço | Premissa mensal |
   |---|---|
   | S3 Standard | 1 GB guardado, 1.000 PUT, 10.000 GET |
   | Lambda | 200 execuções, 512 MB, 3 segundos, arquitetura Arm |
   | Athena | 500 consultas de 10 MB cada (o mínimo cobrado) |
   | CloudWatch Logs | 0,1 GB |
   | Bedrock, Nova Lite (In-Region) | 1 pergunta por minuto, 1 hora por dia (1.800 por mês); 232 tokens de entrada e 35 de saída |

3. Anote o valor mensal total e o link em **Compartilhar**.
4. Preencha os campos `PREENCHER` da estimativa em `evidencias/parte5.md`. O arquivo já traz um valor de referência, de cerca
   de 0,15 dólar por mês. Se o seu der muito diferente, confira as unidades.

O Glue Data Catalog fica de fora porque duas tabelas cabem na faixa gratuita.

## 11. Antes de destruir

Os recursos somem no próximo passo. Confira se existem `parte0.md`, `parte1.md`, `parte2.md`, `parte3.md` e `parte4.md`:

```powershell
dir evidencias
```

Guarde também a lista do que existe, que vai para a Parte 5:

```powershell
terraform -chdir=infra state list
```

Copie a saída para o campo de recursos removidos em `evidencias/parte5.md`.

## 12. Destruir tudo

```powershell
terraform -chdir=infra destroy
```

Digite `yes`. **Deve aparecer:** `Destroy complete! Resources: 16 destroyed.` Preencha a data em
`evidencias/parte5.md`.

**Confira no console**, em `us-east-1`: S3, Lambda e CloudWatch (Grupos de logs) não devem mostrar nada com `desafio1-fde`. Não mexa em
recursos com `aws-controltower` no nome.

Volte ao Billing no dia seguinte, porque os custos aparecem com até 24 horas de atraso. No portal, clique em **Sair**.

## 13. Montar o saidas.md

```powershell
uv run python src/montar_saidas.py
```

Ele junta as seis partes e recusa se faltar alguma ou se sobrar um `PREENCHER`.

## Se algo der errado

| Mensagem | O que fazer |
|---|---|
| `Token has expired` ou `ExpiredToken` | A sessão de 4 horas acabou. Rode `aws sso login --profile desafio1`. |
| `Unable to locate credentials` ou `No valid credential sources` | Faltou `$env:AWS_PROFILE = "desafio1"` neste terminal. |
| `explicit deny in a service control policy` | A organização bloqueia a ação. Copie a mensagem inteira antes de tentar outra coisa. |
| `A infraestrutura não existe` | Rode o passo 6 antes. |
| `Sem registro no log após 180 s` | Rode de novo: repetir é seguro. Se persistir, veja o erro em CloudWatch. |
| `A pasta corpus/ deveria ter 12 arquivos` | Sobrou o documento de teste em raw. Rode `uv run python src/qualidade.py --teste-falha` de novo; ele limpa no fim. |
| O `apply` parou no meio | Corrija a causa e rode `apply` de novo: ele continua de onde parou. |

Ao pedir ajuda, cole a mensagem de erro em texto. Nunca cole chaves, senhas ou o conteúdo de "Chaves de acesso".
