## Parte 5: custo e operação

### Estimativa mensal

Região `us-east-1`. Valor do AWS Pricing Calculator: 0,14 dólar por mês, 1,68 por ano. Link (vale por 1 ano):
<https://calculator.aws/#/estimate?id=aa126738be23c2efce3edb69384da4dc218314e5>. Ele arredonda cada serviço para centavos, por isso difere um pouco da conta abaixo.

Conferência manual, com os preços da AWS Price List de dezembro de 2026 e sem descontar a faixa gratuita:

| Serviço | Premissa mensal | Conta | Dólares |
| --- | --- | --- | --- |
| S3 Standard | 1 GB, 1.000 PUT, 10.000 GET | 0,023 + 0,005 + 0,004 | 0,032 |
| Lambda (Arm, 512 MB) | 200 execuções de 3 s | 300 GB-s x 0,0000133334 | 0,004 |
| Athena | 500 consultas de 10 MB, o mínimo cobrado | 0,005 TB x 5 | 0,025 |
| CloudWatch Logs | 0,1 GB recebido e guardado | 0,05 + 0,003 | 0,053 |
| Bedrock, Nova Lite | 1.800 perguntas, 232 tokens de entrada e 35 de saída (média da Parte 4) | 0,0251 + 0,0151 | 0,040 |
| **Total** | | | **0,154** |

Média medida na Parte 4, nas 9 perguntas que chamaram o modelo: 266 tokens (232 de entrada e 35 de saída, deduzidos do
custo). As 1.800 perguntas são o mínimo que a calculadora aceita: 1 por minuto, 1 hora por dia.

### Gasto do desafio

Pelo uso medido na conta (5 consultas no Athena, 17 execuções da Lambda e 199 chamadas ao Nova Lite, contando os testes das
instruções), o desafio gastou menos de 0,01 dólar. O limite é de 5 dólares por mês. O console mostrava 0,40 dólar antes de
qualquer recurso ser criado. O valor oficial aparece no Billing com até 24 horas de atraso.

### Onde ficam os logs

| Componente | Local |
| --- | --- |
| Lambda (ingestão e teste de acesso negado) | CloudWatch Logs, grupo `/aws/lambda/desafio1-fde`, retenção de 7 dias |
| Athena | Histórico de consultas do workgroup `desafio1-fde` |
| Assistente | Roda no computador e não envia log à AWS: as medições de cada pergunta ficam em `evidencias/parte4.md` |
| Bedrock | Métricas no CloudWatch, em `AWS/Bedrock`. O log de cada chamada (model invocation logging) não foi ativado |

### Recursos removidos

Removidos com `terraform destroy` em 30/12/2026: 16 recursos. Os arquivos do bucket foram apagados junto com ele.
Conferido depois pela AWS CLI: não restou bucket, função, grupo de logs, banco do Glue, workgroup nem papel do projeto.

```text
aws_athena_workgroup.dados
aws_cloudwatch_log_group.lambda
aws_glue_catalog_database.dados
aws_glue_catalog_table.chunks
aws_glue_catalog_table.documentos
aws_iam_role.lambda
aws_iam_role_policy.lambda
aws_lambda_function.acesso_negado
aws_lambda_function.ingestao
aws_lambda_permission.s3
aws_s3_bucket.dados
aws_s3_bucket_notification.raw
aws_s3_bucket_public_access_block.dados
aws_s3_object.zona["raw"]
aws_s3_object.zona["refined"]
aws_s3_object.zona["trusted"]
```
