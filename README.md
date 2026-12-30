# Desafio 1: do dado ao assistente na nuvem

Pipeline serverless na AWS e assistente de políticas internas da Horizonte Tech (empresa fictícia), com resposta gerada
pelo Amazon Bedrock e fonte sempre citada. Continua o [Desafio Bootcamp](docs/Desafio_Bootcamp_SEP26.md).

```text
metadados.csv + 12 .md
        |
     S3 raw/  --evento-->  Lambda  -->  S3 trusted/ (Parquet)  -->  Glue Data Catalog  -->  Athena
        |                     |
        |                     +-->  CloudWatch Logs
        +-->  buscar() (TF-IDF, só vigentes)  -->  responder()  -->  Bedrock (Nova Lite)
```

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `infra/` | Terraform, [política IAM](infra/politica-lambda.json.tftpl) e [justificativa das permissões](infra/PERMISSOES.md) |
| `src/` | Função Lambda (`ingestao.py`) e scripts de carga, consultas, qualidade e comparação |
| `assistente/` | Assistente do Bootcamp, com a geração pelo Bedrock em `bedrock.py` |
| `sql/` | Consultas do Athena |
| [`saidas.md`](saidas.md) e [`reflexao.md`](reflexao.md) | Evidências de cada Parte e reflexão por escrito |
| `docs/` | [PRD](docs/PRD.md) e [passo a passo na AWS](docs/guia-aws.md) |

## Como rodar

Requer [uv](https://docs.astral.sh/uv/), Terraform e AWS CLI. O roteiro completo está em [docs/guia-aws.md](docs/guia-aws.md).

```bash
uv sync
uv run pytest                             # não acessa a AWS
terraform -chdir=infra init
terraform -chdir=infra test               # não acessa a AWS
terraform -chdir=infra apply
uv run python src/carga.py                # Partes 0 e 1
uv run python src/consultas.py            # Parte 2
uv run python src/qualidade.py --teste-falha   # Parte 3
uv run python src/falhas_simuladas.py     # Parte 3, não acessa a AWS
uv run python src/comparar.py             # Parte 4
terraform -chdir=infra destroy            # Parte 5
uv run python src/montar_saidas.py        # junta as evidências em saidas.md
```

Cada script grava a evidência em `evidencias/`, sem o ID da conta.

## Decisões e trade-offs

| Decisão | Ganho | Perda |
|---|---|---|
| Um Parquet por documento, em chave fixa | Reenviar sobrescreve em vez de duplicar, e documentos diferentes podem ser processados ao mesmo tempo. | Muitos arquivos pequenos: ruim para milhares de documentos, irrelevante para 12. |
| Tabelas declaradas no Terraform, sem crawler | Custo zero, schema versionado e revisável. | Coluna nova exige mudar o código; o crawler a descobriria. |
| Partition projection em `status` | Nenhum `MSCK REPAIR` depois da carga. | Um `status` novo precisa ser acrescentado à lista. |
| Partição por `status` | A regra de vigência faz a consulta comum pedir só `vigente`, como a 02: ela deixa de ler a versão revogada (6,6% a menos, da 04 para a 05). | Só 3 das 46 linhas são revogadas: a economia hoje é pequena e cresce com o histórico. |
| Resposta gerada, e não extrativa | Responde de forma direta e recusa quando o trecho não serve. | 621 ms contra 2 ms, custo por pergunta e risco de omitir ou inventar. Neste corpus, a extrativa é tão boa quanto e mais segura. |
| Lambda, e não Glue Job | Dispara por evento e custa frações de centavo. | Limite de 15 minutos e de memória: não serve para volumes grandes. |
| Nova Lite | Barato, roda na própria região e não exige assinatura no Marketplace. | Menos capaz que modelos maiores; a pergunta e o trecho são simples o bastante. |
| Só o melhor chunk vai para o modelo | A fonte citada é exatamente a que gerou a resposta. | Não responde a perguntas que dependem de duas seções. |
| A resposta gerada começa pelo que foi perguntado e completa com o restante do trecho | Traz consequências e condições que a primeira versão das instruções omitia (P04, P05, P08). | Custa 44% mais por pergunta, repete a extrativa em 5 das 9 respostas e omite o portal na P01 e na P04; na P04, a primeira versão o citava. |
| Assistente como script local | Nenhuma permissão nem recurso a mais. | Usa as permissões do autor, e não um papel mínimo próprio. |
| State local do Terraform | Nada para criar antes do primeiro `apply`. | Não serve para trabalho em equipe; perder o arquivo dificulta o `destroy`. |

O threshold de 0,27 vem do Bootcamp e prioriza não inventar. Perguntas muito curtas, como "Quem é o meu buddy?", podem cair
em `nao_encontrado` ([detalhes](docs/phases/04-resposta-extrativa.md)).

## Onde ficam os logs

| Componente | Local |
|---|---|
| Lambda (ingestão e teste de acesso negado) | CloudWatch Logs, grupo `/aws/lambda/desafio1-fde`, retenção de 7 dias |
| Athena | Histórico de consultas do workgroup `desafio1-fde` |
| Assistente | Roda no computador e não envia log à AWS: as medições de cada pergunta ficam em `evidencias/parte4.md` |
| Bedrock | Métricas no CloudWatch, em `AWS/Bedrock`. O log de cada chamada (model invocation logging) não foi ativado |

## Custo estimado

**0,14 dólar por mês** em `us-east-1`, pelo [AWS Pricing Calculator](https://calculator.aws/#/estimate?id=aa126738be23c2efce3edb69384da4dc218314e5). As premissas
e a conferência manual, de 0,154, estão em [evidencias/parte5.md](evidencias/parte5.md). O desafio em si gastou menos de 0,01 dólar, para um limite de 5.

## Como usei IA

Usei o **Claude Code**, liberado para a turma, em todas as Partes: planejamento, código, testes, documentação, revisão e o
texto da reflexão. Também foi com ele que completei as Fases 1 a 4 do Bootcamp, que são a base deste desafio. Defini as
condições (Terraform, Parquet, teto de gasto), respondi às perguntas de planejamento que viraram o [PRD](docs/PRD.md),
fiz o login na AWS e rodei o `apply` e o `destroy`.

| Parte | O que pedi | Como o resultado foi validado |
|---|---|---|
| 0. Setup | Terraform com política mínima, justificativa das permissões e um passo a passo para quem nunca abriu o console | `terraform test`, leitura do `plan` antes do `apply`, política lida de volta da AWS e teste de acesso negado |
| 1. Ingestão | Lambda disparada pelo S3 e script de carga; depois, a causa da primeira carga sem registro no log | Testes com S3 simulado, log de cada arquivo e comparação dos ETags antes e depois do reenvio |
| 2. Catálogo | Tabelas no Terraform e consultas SQL | Execução no Athena; os totais (43 + 3 = 46 seções) batem com a origem |
| 3. Qualidade | Quatro verificações, reconciliação e uma falha provocada | Rejeição do documento de teste no log, 46 seções dos dois lados e cada verificação reprovando em S3 simulado |
| 4. Assistente | Geração pelo Bedrock, comparação das versões e melhora das instruções | 10 perguntas do gabarito, perguntas extras e comparação de cada resposta com o trecho da fonte |
| 5. Custo | Premissas, preenchimento da calculadora e conferência da remoção | Conta manual com a lista de preços (0,154 contra 0,14) e busca por recursos restantes na conta |

**Sugestão aceita: um Parquet por documento.** A primeira proposta da IA era regravar um arquivo único a cada evento, e ela
afirmou que execuções simultâneas dariam sempre o mesmo resultado. Depois, ela mesma apontou que isso estava errado: uma
execução atrasada poderia sobrescrever o arquivo com dados incompletos. Aceitei a correção porque ela mantém a carga
idempotente sem custo a mais.

**Sugestão rejeitada: pedir ao modelo "o que acontece se não cumprir".** A IA propôs essa instrução para deixar as respostas
mais completas. No teste, o modelo inventou regras: na pergunta sobre o plano de saúde, citou "perda de cobertura" por um
prazo que não existe na política. A instrução foi descartada, porque o assistente só pode responder pelo corpus. A saída está
na Parte 4 do [saidas.md](saidas.md).
