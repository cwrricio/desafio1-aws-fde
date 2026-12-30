# Permissões do papel da Lambda

A política está em [politica-lambda.json.tftpl](./politica-lambda.json.tftpl). Nenhuma ação ou recurso usa curinga
total, e isso é conferido por `terraform test`.

| Permissão | Recurso | Por que é necessária | O que quebra sem ela |
|---|---|---|---|
| `s3:GetObject` | `raw/*` | Ler `metadados.csv` e os documentos. | Nenhum arquivo é processado. |
| `s3:ListBucket` | o bucket, só com os prefixos `raw/` e `trusted/chunks/` | Saber se `metadados.csv` já chegou, reprocessar todos os documentos quando ele chega e achar chunks obsoletos. | Nenhum arquivo é processado: a função lista `raw/` antes de tudo. |
| `s3:PutObject` | `trusted/documentos/*` e `trusted/chunks/*` | Gravar as duas tabelas em Parquet. | A zona trusted fica vazia. |
| `s3:DeleteObject` | `trusted/chunks/*` | Remover o chunk antigo quando um documento muda de `status` ou sai do `metadados.csv`. | O documento apareceria nas duas partições. |
| `logs:CreateLogStream`, `logs:PutLogEvents` | um único grupo de logs | Registrar cada arquivo recebido. | Não há evidência de execução. |

## O que ficou de fora, de propósito

- **Apagar ou gravar em `raw/`:** o dado original nunca é alterado pela função. É a ação usada no teste de acesso negado.
- **Qualquer acesso a `refined/` e `athena-results/`:** quem grava ali é o autor, pelos scripts e pelo Athena.
- **`logs:CreateLogGroup`:** o grupo é criado pelo Terraform, com retenção de 7 dias.
- **Glue, Athena e Bedrock:** a função não usa esses serviços.
- **Política gerenciada `AWSLambdaBasicExecutionRole`:** permite escrever em qualquer grupo de logs da conta.
