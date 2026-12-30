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
uv run python src/comparar.py             # Parte 4
terraform -chdir=infra destroy            # Parte 5
uv run python src/montar_saidas.py        # junta as evidências em saidas.md
```

Cada script grava a evidência em `evidencias/`, sem o ID da conta.

## Decisões e trade-offs

| Decisão | Ganho | Perda |
|---|---|---|
| Um Parquet por documento, em chave fixa | Reenviar sobrescreve em vez de duplicar, e execuções simultâneas não se atropelam. | Muitos arquivos pequenos: ruim para milhares de documentos, irrelevante para 12. |
| Tabelas declaradas no Terraform, sem crawler | Custo zero, schema versionado e revisável. | Coluna nova exige mudar o código; o crawler a descobriria. |
| Partition projection em `status` | Nenhum `MSCK REPAIR` depois da carga. | Um `status` novo precisa ser acrescentado à lista. |
| Partição por `status` | O assistente só usa `vigente`, então o filtro segue o padrão real de consulta. | Só 3 das 46 linhas são revogadas: a economia hoje é pequena e cresce com o histórico. |
| Lambda, e não Glue Job | Dispara por evento e custa frações de centavo. | Limite de 15 minutos e de memória: não serve para volumes grandes. |
| Nova Lite | Barato, roda na própria região e não exige assinatura no Marketplace. | Menos capaz que modelos maiores; a pergunta e o trecho são simples o bastante. |
| Só o melhor chunk vai para o modelo | A fonte citada é exatamente a que gerou a resposta. | Não responde a perguntas que dependem de duas seções. |
| A resposta gerada começa pelo que foi perguntado e completa com o restante do trecho | Traz consequências e condições que a primeira versão das instruções omitia (P04, P05, P08). | Usa cerca de 33% mais tokens, fica parecida com a extrativa e ainda pode omitir um detalhe, como o portal na P01 e na P04. |
| Assistente como script local | Nenhuma permissão nem recurso a mais. | Usa as permissões do autor, e não um papel mínimo próprio. |
| State local do Terraform | Nada para criar antes do primeiro `apply`. | Não serve para trabalho em equipe; perder o arquivo dificulta o `destroy`. |

O threshold de 0,27 vem do Bootcamp e prioriza não inventar. Perguntas muito curtas, como "Quem é o meu buddy?", podem cair
em `nao_encontrado` ([detalhes](docs/phases/04-resposta-extrativa.md)).

## Onde ficam os logs

| Componente | Local |
|---|---|
| Lambda (ingestão e teste de acesso negado) | CloudWatch Logs, grupo `/aws/lambda/desafio1-fde`, retenção de 7 dias |
| Athena | Histórico de consultas do workgroup `desafio1-fde` |
| Assistente e Bedrock | `evidencias/parte4.md`, com tokens, custo e latência por pergunta |

## Custo estimado

**0,14 dólar por mês** em `us-east-1`, pelo [AWS Pricing Calculator](https://calculator.aws/#/estimate?id=aa126738be23c2efce3edb69384da4dc218314e5). As premissas
e a conferência manual, de 0,154, estão em [evidencias/parte5.md](evidencias/parte5.md).
