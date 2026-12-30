## Parte 5: custo e operação

### Estimativa mensal

Região `us-east-1`. Valor do AWS Pricing Calculator: PREENCHER dólares por mês. Link: PREENCHER.

Conferência manual, com os preços da AWS Price List de dezembro de 2026 e sem descontar a faixa gratuita:

| Serviço | Premissa mensal | Conta | Dólares |
| --- | --- | --- | --- |
| S3 Standard | 1 GB, 1.000 PUT, 10.000 GET | 0,023 + 0,005 + 0,004 | 0,032 |
| Lambda (Arm, 512 MB) | 200 execuções de 3 s | 300 GB-s x 0,0000133334 | 0,004 |
| Athena | 500 consultas de 10 MB, o mínimo cobrado | 0,005 TB x 5 | 0,025 |
| CloudWatch Logs | 0,1 GB recebido e guardado | 0,05 + 0,003 | 0,053 |
| Bedrock, Nova Lite | 1.000 perguntas, 350 tokens de entrada e 60 de saída (suposição) | 0,021 + 0,0144 | 0,035 |
| **Total** | | | **0,149** |

Média de tokens por pergunta medida na Parte 4: PREENCHER.

### Onde ficam os logs

| Componente | Local |
| --- | --- |
| Lambda (ingestão e teste de acesso negado) | CloudWatch Logs, grupo `/aws/lambda/desafio1-fde`, retenção de 7 dias |
| Athena | Histórico de consultas do workgroup `desafio1-fde` |
| Assistente e Bedrock | `evidencias/parte4.md`, com tokens, custo e latência por pergunta |

### Recursos removidos

Removidos com `terraform destroy` em PREENCHER. Os arquivos do bucket foram apagados junto com ele.

```text
PREENCHER
```
