## Parte 1: ingestão por evento

### Configuração do evento

```json
[
  {
    "Id": "tf-s3-lambda-20261230215116103300000001",
    "LambdaFunctionArn": "arn:aws:lambda:us-east-1:<id-da-conta>:function:desafio1-fde-ingestao",
    "Events": [
      "s3:ObjectCreated:*"
    ],
    "Filter": {
      "Key": {
        "FilterRules": [
          {
            "Name": "Prefix",
            "Value": "raw/"
          }
        ]
      }
    }
  }
]
```

### Registro de cada arquivo: 13 de 13

| chave | tamanho_bytes | data_hora |
| --- | --- | --- |
| raw/corpus/FAQ-001_perguntas_frequentes.md | 913 | 2026-12-30T22:09:52.929Z |
| raw/corpus/POL-001_onboarding.md | 1000 | 2026-12-30T22:09:53.245Z |
| raw/corpus/POL-002_ferias.md | 820 | 2026-12-30T22:10:19.055Z |
| raw/corpus/POL-003_beneficios.md | 823 | 2026-12-30T22:09:53.873Z |
| raw/corpus/POL-004_home_office_v1_REVOGADA.md | 618 | 2026-12-30T22:09:54.187Z |
| raw/corpus/POL-005_trabalho_hibrido_v2.md | 753 | 2026-12-30T22:09:54.513Z |
| raw/corpus/POL-006_reembolso.md | 777 | 2026-12-30T22:09:54.832Z |
| raw/corpus/POL-007_avaliacao_desempenho.md | 741 | 2026-12-30T22:09:55.148Z |
| raw/corpus/POL-008_desligamento.md | 740 | 2026-12-30T22:09:55.469Z |
| raw/corpus/POL-009_seguranca_informacao.md | 983 | 2026-12-30T22:09:55.783Z |
| raw/corpus/POL-010_treinamento.md | 628 | 2026-12-30T22:09:56.100Z |
| raw/corpus/POL-011_codigo_conduta.md | 728 | 2026-12-30T22:09:56.417Z |
| raw/metadados.csv | 1402 | 2026-12-30T22:09:56.732Z |

### Trecho do log: `raw/corpus/POL-002_ferias.md` enviado duas vezes

```text
{"evento": "arquivo_recebido", "chave": "raw/corpus/POL-002_ferias.md", "tamanho_bytes": 820, "data_hora": "2026-12-30T22:09:53.559Z", "etag": "909aa0c3d676341ea0919cd417ba9a50"}
{"evento": "arquivo_concluido", "chave": "raw/corpus/POL-002_ferias.md", "resultado": "publicado"}
{"evento": "arquivo_recebido", "chave": "raw/corpus/POL-002_ferias.md", "tamanho_bytes": 820, "data_hora": "2026-12-30T22:10:19.055Z", "etag": "909aa0c3d676341ea0919cd417ba9a50"}
{"evento": "arquivo_concluido", "chave": "raw/corpus/POL-002_ferias.md", "resultado": "publicado"}
```

### Primeira tentativa, sem evento

A primeira carga, às 21:53 UTC, terminou com `Sem registro no log após 180 s` para os 13 arquivos. Eles estavam em raw e a
configuração do evento estava correta, mas as métricas da Lambda no CloudWatch não tinham nenhuma execução, erro ou
bloqueio por limite. O bucket e o evento tinham sido criados menos de 2 minutos antes, então a causa provável é que o
evento ainda não estava valendo. O mesmo comando, repetido às 22:09 UTC sem nenhuma mudança, processou os 13 arquivos. É o
resultado registrado acima.

### Resultado do reprocessamento

| | antes do reenvio | depois do reenvio |
| --- | --- | --- |
| objetos em trusted/ | 13 | 13 |
| linhas somadas | 58 | 58 |

Objetos, linhas e ETags idênticos: sim.

| objeto | linhas | etag |
| --- | --- | --- |
| trusted/chunks/status=revogada/POL-004.parquet | 3 | d26cd97b4a8493c030b0ed8b054fa4ba |
| trusted/chunks/status=vigente/FAQ-001.parquet | 6 | 7719b045af1b33f8fbcc805032c41440 |
| trusted/chunks/status=vigente/POL-001.parquet | 3 | ccb8498fe1db17dbb259a129c49208f6 |
| trusted/chunks/status=vigente/POL-002.parquet | 4 | 9dd0dbdab9051a2f30e8a772ee8df682 |
| trusted/chunks/status=vigente/POL-003.parquet | 4 | d0e33280ef5aa4aedf5ac3d33353de11 |
| trusted/chunks/status=vigente/POL-005.parquet | 3 | 81bd13686dca6adc9a5753333faf2ced |
| trusted/chunks/status=vigente/POL-006.parquet | 4 | 48d44e6d7067e73033e358ed087a90af |
| trusted/chunks/status=vigente/POL-007.parquet | 4 | f9d782aea6c7b0ed9b62f5fa8711b548 |
| trusted/chunks/status=vigente/POL-008.parquet | 4 | 759a54c56833b2a7993c3a06000db1ef |
| trusted/chunks/status=vigente/POL-009.parquet | 4 | b00f9ffcd8f418f80c99088bcac6e4e0 |
| trusted/chunks/status=vigente/POL-010.parquet | 3 | 53c155ca6ccc62408a364503cee3727b |
| trusted/chunks/status=vigente/POL-011.parquet | 4 | 0ce3e5eb4d5612470c117a1272659ef2 |
| trusted/documentos/documentos.parquet | 12 | c6610edf130fe6994d5e980e6b321f71 |
