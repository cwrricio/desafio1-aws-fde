## Parte 0: setup

Bucket: `desafio1-fde-2ab229ade2d68dd5bfe78436d9`. Prefixos: `raw/`, `trusted/` e `refined/`.

### Política do papel `desafio1-fde-lambda`, lida da AWS

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Action": "s3:GetObject",
      "Effect": "Allow",
      "Resource": "arn:aws:s3:::desafio1-fde-2ab229ade2d68dd5bfe78436d9/raw/*",
      "Sid": "LerZonaRaw"
    },
    {
      "Action": "s3:ListBucket",
      "Condition": {
        "StringEquals": {
          "s3:prefix": [
            "raw/",
            "trusted/chunks/"
          ]
        }
      },
      "Effect": "Allow",
      "Resource": "arn:aws:s3:::desafio1-fde-2ab229ade2d68dd5bfe78436d9",
      "Sid": "ListarRawEChunks"
    },
    {
      "Action": "s3:PutObject",
      "Effect": "Allow",
      "Resource": [
        "arn:aws:s3:::desafio1-fde-2ab229ade2d68dd5bfe78436d9/trusted/documentos/*",
        "arn:aws:s3:::desafio1-fde-2ab229ade2d68dd5bfe78436d9/trusted/chunks/*"
      ],
      "Sid": "GravarTabelasTrusted"
    },
    {
      "Action": "s3:DeleteObject",
      "Effect": "Allow",
      "Resource": "arn:aws:s3:::desafio1-fde-2ab229ade2d68dd5bfe78436d9/trusted/chunks/*",
      "Sid": "RemoverChunksObsoletos"
    },
    {
      "Action": [
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Effect": "Allow",
      "Resource": "arn:aws:logs:us-east-1:<id-da-conta>:log-group:/aws/lambda/desafio1-fde:*",
      "Sid": "EscreverLogs"
    }
  ]
}
```

### Justificativa de cada permissão

| Permissão | Recurso | Por que é necessária | O que quebra sem ela |
|---|---|---|---|
| `s3:GetObject` | `raw/*` | Ler `metadados.csv` e os documentos. | Nenhum arquivo é processado. |
| `s3:ListBucket` | o bucket, só com os prefixos `raw/` e `trusted/chunks/` | Saber se `metadados.csv` já chegou, reprocessar todos os documentos quando ele chega e achar chunks obsoletos. | Nenhum arquivo é processado: a função lista `raw/` antes de tudo. |
| `s3:PutObject` | `trusted/documentos/*` e `trusted/chunks/*` | Gravar as duas tabelas em Parquet. | A zona trusted fica vazia. |
| `s3:DeleteObject` | `trusted/chunks/*` | Remover o chunk antigo quando um documento muda de `status` ou sai do `metadados.csv`. | O documento apareceria nas duas partições. |
| `logs:CreateLogStream`, `logs:PutLogEvents` | um único grupo de logs | Registrar cada arquivo recebido. | Não há evidência de execução. |

### Teste de acesso negado, com o mesmo papel

```json
{
  "acao": "s3:DeleteObject em raw/_teste_acesso_negado.txt",
  "resultado": "AccessDenied",
  "mensagem": "User: arn:aws:sts::<id-da-conta>:assumed-role/desafio1-fde-lambda/desafio1-fde-acesso-negado is not authorized to perform: s3:DeleteObject on resource: \"arn:aws:s3:::desafio1-fde-2ab229ade2d68dd5bfe78436d9/raw/_teste_acesso_negado.txt\" because no identity-based policy allows the s3:DeleteObject action"
}
```
