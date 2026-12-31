# Evidências do Desafio 1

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

## Parte 2: catálogo e consultas

### Tabela `desafio1_fde.documentos`

| coluna | tipo | partição |
| --- | --- | --- |
| doc_id | string | não |
| titulo | string | não |
| area_responsavel | string | não |
| vigencia_inicio | date | não |
| versao | string | não |
| status | string | não |
| arquivo | string | não |

### Tabela `desafio1_fde.chunks`

| coluna | tipo | partição |
| --- | --- | --- |
| doc_id | string | não |
| secao | string | não |
| texto | string | não |
| status | string | sim |

### `sql/01_documentos_por_area.sql`

```sql
-- Quantos documentos cada área mantém e quantos estão revogados.
SELECT area_responsavel,
       count(*) AS documentos,
       count_if(status = 'revogada') AS revogados
FROM documentos
GROUP BY area_responsavel
ORDER BY documentos DESC, area_responsavel;
```

| area_responsavel | documentos | revogados |
| --- | --- | --- |
| Pessoas e Cultura | 9 | 1 |
| Compliance | 1 | 0 |
| Financeiro | 1 | 0 |
| Segurança da Informação | 1 | 0 |

Dados varridos: 268 bytes.

### `sql/02_secoes_por_documento.sql`

```sql
-- Junta as duas tabelas: seções vigentes por documento, com título e versão.
SELECT d.doc_id,
       d.titulo,
       d.versao,
       count(*) AS secoes
FROM chunks c
JOIN documentos d ON d.doc_id = c.doc_id
WHERE c.status = 'vigente'
GROUP BY d.doc_id, d.titulo, d.versao
ORDER BY d.doc_id;
```

| doc_id | titulo | versao | secoes |
| --- | --- | --- | --- |
| FAQ-001 | Perguntas Frequentes de Novos Colaboradores | 1.2 | 6 |
| POL-001 | Política de Onboarding | 2.0 | 3 |
| POL-002 | Política de Férias | 3.1 | 4 |
| POL-003 | Política de Benefícios | 4.0 | 4 |
| POL-005 | Política de Trabalho Híbrido (versão 2) | 2.0 | 3 |
| POL-006 | Política de Reembolso de Despesas | 2.2 | 4 |
| POL-007 | Política de Avaliação de Desempenho | 1.3 | 4 |
| POL-008 | Política de Desligamento | 1.1 | 4 |
| POL-009 | Política de Segurança da Informação | 3.0 | 4 |
| POL-010 | Política de Treinamento e Desenvolvimento | 2.0 | 3 |
| POL-011 | Código de Conduta e Canal de Denúncias | 1.0 | 4 |

Dados varridos: 1588 bytes.

### `sql/03_historico_trabalho_remoto.sql`

```sql
-- Junta as duas tabelas: como a regra de trabalho remoto mudou entre a versão revogada e a vigente.
SELECT d.doc_id,
       d.vigencia_inicio,
       c.status,
       c.texto
FROM chunks c
JOIN documentos d ON d.doc_id = c.doc_id
WHERE c.secao = 'Regra de trabalho remoto'
ORDER BY d.vigencia_inicio;
```

| doc_id | vigencia_inicio | status | texto |
| --- | --- | --- | --- |
| POL-004 | 2024-03-01 | revogada | O colaborador pode trabalhar de forma remota em até 2 dias por semana. Os dias remotos são combinados com o gestor direto. |
| POL-005 | 2026-01-01 | vigente | O colaborador pode trabalhar de forma remota em até 3 dias por semana. Os dias presenciais obrigatórios são terça-feira e quinta-feira. |

Dados varridos: 2637 bytes.

### `sql/04_medicao_sem_particao.sql`

```sql
-- Mesma consulta da 05, sem o filtro de partição: lê todos os arquivos.
SELECT doc_id, secao, texto
FROM chunks;
```

Dados varridos: 12443 bytes.

### `sql/05_medicao_com_particao.sql`

```sql
-- Mesma consulta da 04, com o filtro de partição: só documentos vigentes, como na 02.
SELECT doc_id, secao, texto
FROM chunks
WHERE status = 'vigente';
```

Dados varridos: 11626 bytes.

### Dados varridos por consulta

| consulta | linhas | bytes varridos |
| --- | --- | --- |
| 01_documentos_por_area.sql | 4 | 268 |
| 02_secoes_por_documento.sql | 11 | 1588 |
| 03_historico_trabalho_remoto.sql | 2 | 2637 |
| 04_medicao_sem_particao.sql | 46 | 12443 |
| 05_medicao_com_particao.sql | 43 | 11626 |

### Efeito e justificativa da partição

Sem o filtro: 12443 bytes. Com `status = 'vigente'`: 11626 bytes, uma redução de
6.6%.

A partição é `status` porque a regra de vigência faz o uso normal dos dados filtrar por documentos
vigentes. Só 3 das 46 seções são revogadas, então a redução medida é pequena. Ela cresce a cada
política substituída, porque a versão antiga vai para a partição que essas consultas não leem.
O Athena cobra no mínimo 10 MB por consulta, então, neste volume, o custo das duas é igual.

## Parte 3: qualidade e reconciliação

### Falha provocada de propósito

Os insumos não têm defeito. Para testar a detecção, foi enviado `raw/corpus/POL-999_teste_sem_metadados.md`, um documento
fictício sem linha em `metadados.csv`.

Registro no log: `0 linhas em metadados.csv para este arquivo`.

Tratamento: a função não grava nada em trusted, e o arquivo de teste é removido de raw.

As oito verificações abaixo continuam aprovadas durante a falha porque olham a zona trusted, e a rejeição impediu que o
documento chegasse lá. Quem mostra a diferença é a reconciliação.

#### Verificações

| tabela | verificação | resultado | detalhe |
| --- | --- | --- | --- |
| documentos | schema | aprovada | 12 linhas conferidas |
| documentos | contagem | aprovada | 12 linhas conferidas |
| documentos | nulos | aprovada | 12 linhas conferidas |
| documentos | duplicidade | aprovada | 12 linhas conferidas |
| chunks | schema | aprovada | 46 linhas conferidas |
| chunks | contagem | aprovada | 46 linhas conferidas |
| chunks | nulos | aprovada | 46 linhas conferidas |
| chunks | duplicidade | aprovada | 46 linhas conferidas |

#### Reconciliação raw x trusted

| documento | seções em raw | linhas em trusted | explicação |
| --- | --- | --- | --- |
| FAQ-001 | 6 | 6 | sem diferença |
| POL-001 | 3 | 3 | sem diferença |
| POL-002 | 4 | 4 | sem diferença |
| POL-003 | 4 | 4 | sem diferença |
| POL-004 | 3 | 3 | sem diferença |
| POL-005 | 3 | 3 | sem diferença |
| POL-006 | 4 | 4 | sem diferença |
| POL-007 | 4 | 4 | sem diferença |
| POL-008 | 4 | 4 | sem diferença |
| POL-009 | 4 | 4 | sem diferença |
| POL-010 | 3 | 3 | sem diferença |
| POL-011 | 4 | 4 | sem diferença |
| POL-999_teste_sem_metadados.md | 1 | 0 | rejeitado na ingestão: sem linha em metadados.csv |
| TOTAL: 13 em raw, 12 em trusted | 47 | 46 | a diferença vem de POL-999_teste_sem_metadados.md |

### Estado final

#### Verificações

| tabela | verificação | resultado | detalhe |
| --- | --- | --- | --- |
| documentos | schema | aprovada | 12 linhas conferidas |
| documentos | contagem | aprovada | 12 linhas conferidas |
| documentos | nulos | aprovada | 12 linhas conferidas |
| documentos | duplicidade | aprovada | 12 linhas conferidas |
| chunks | schema | aprovada | 46 linhas conferidas |
| chunks | contagem | aprovada | 46 linhas conferidas |
| chunks | nulos | aprovada | 46 linhas conferidas |
| chunks | duplicidade | aprovada | 46 linhas conferidas |

#### Reconciliação raw x trusted

| documento | seções em raw | linhas em trusted | explicação |
| --- | --- | --- | --- |
| FAQ-001 | 6 | 6 | sem diferença |
| POL-001 | 3 | 3 | sem diferença |
| POL-002 | 4 | 4 | sem diferença |
| POL-003 | 4 | 4 | sem diferença |
| POL-004 | 3 | 3 | sem diferença |
| POL-005 | 3 | 3 | sem diferença |
| POL-006 | 4 | 4 | sem diferença |
| POL-007 | 4 | 4 | sem diferença |
| POL-008 | 4 | 4 | sem diferença |
| POL-009 | 4 | 4 | sem diferença |
| POL-010 | 3 | 3 | sem diferença |
| POL-011 | 4 | 4 | sem diferença |
| TOTAL: 12 em raw, 12 em trusted | 46 | 46 | sem diferença |

### Cada verificação reprovando, em S3 simulado

Para mostrar que as quatro verificações também reprovam, `src/falhas_simuladas.py` envia um arquivo com defeito de cada vez à
mesma função da Lambda. Este teste roda no computador, com o S3 simulado pela biblioteca `moto`, e não na conta da AWS. Em
todos os casos, a função registra o motivo no log e mantém a última versão boa em trusted.

| verificação | defeito enviado | evento no log | motivo no log | trusted mudou |
| --- | --- | --- | --- | --- |
| contagem | documento sem nenhuma seção | documento_rejeitado | contagem: esperados 0, recebidos 0 | não |
| nulos | seção sem texto | documento_rejeitado | nulos: valores vazios em ['texto'] | não |
| duplicidade | metadados.csv com uma linha repetida | metadados_rejeitado | duplicidade: 1 repetidos por ['doc_id'] | não |
| schema | metadados.csv só com 2 colunas | metadados_rejeitado | colunas inesperadas: ['doc_id', 'titulo'] | não |

## Parte 4: assistente no Bedrock

Corpus lido de `s3://desafio1-fde-2ab229ade2d68dd5bfe78436d9/raw/`. Modelo: `amazon.nova-lite-v1:0`. Threshold: 0.27. Custo total: 0.0002000 dólar.

### Comparação

| pergunta | fonte | status extrativa | status gerada | números sem apoio | tokens | custo gerada (USD) | latência extrativa (ms) | latência gerada (ms) | chamou o modelo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P01 | POL-002 | encontrado | encontrado | nenhum | 283 | 0.0000242 | 2 | 1054 | sim |
| P02 | POL-005 | encontrado | encontrado | nenhum | 257 | 0.0000212 | 2 | 627 | sim |
| P03 | POL-003 | encontrado | encontrado | nenhum | 258 | 0.0000212 | 2 | 690 | sim |
| P04 | POL-006 | encontrado | encontrado | nenhum | 277 | 0.0000240 | 2 | 538 | sim |
| P05 | POL-009 | encontrado | encontrado | nenhum | 268 | 0.0000229 | 2 | 515 | sim |
| P06 | POL-007 | encontrado | encontrado | nenhum | 229 | 0.0000172 | 2 | 460 | sim |
| P07 | POL-008 | encontrado | encontrado | nenhum | 268 | 0.0000218 | 2 | 609 | sim |
| P08 | POL-009 | encontrado | encontrado | nenhum | 300 | 0.0000263 | 2 | 575 | sim |
| P09 | POL-010 | encontrado | encontrado | nenhum | 257 | 0.0000212 | 2 | 518 | sim |
| P10 | nenhuma | nao_encontrado | nao_encontrado | nenhum | 0 | 0.0000000 | 2 | 2 | não |

### Resumo

| | extrativa | gerada |
| --- | --- | --- |
| latência média, P01 a P09 | 2 ms | 621 ms |
| custo médio do modelo, P01 a P09 | zero | 0,0000222 dólar |
| afirmações sem apoio no trecho | nenhuma, porque é uma cópia | nenhuma |
| informação útil omitida | nenhuma | o portal, na P01 e na P04 |

Em 5 das 9 respostas (P02, P03, P05, P06 e P09), o texto gerado é idêntico ao extrativo. Neste corpus, de seções curtas e
bem escritas, a versão gerada custa mais e demora mais sem ganhar em qualidade. O que ela traz é flexibilidade: responde
"Não é permitido" à P08 e, no teste abaixo, reconhece quando o trecho recuperado não responde à pergunta.

### Versões das instruções

As instruções foram ajustadas com 9 perguntas do gabarito e outras fora dele, com o corpus local, igual ao do bucket.

| versão | resultado | decisão |
| --- | --- | --- |
| 1: no máximo duas frases | Fiel, mas omitia o não reembolso (P04), como pedir a aprovação (P08) e repetia a pergunta (P09). | substituída |
| 2: acrescentar "o que acontece se não cumprir" | Inventou regras. | rejeitada |
| 3: resposta direta e, depois, as demais frases do trecho | Fiel e mais completa. Na P04, ganhou o aviso de não reembolso e perdeu o portal, que a versão 1 citava. | adotada |

Saída da versão rejeitada para "O plano de saúde inclui dependentes?":

```text
Trecho: O plano de saúde está disponível a partir do primeiro dia de trabalho. A inclusão de dependentes tem coparticipação de 30 por cento sobre o valor da mensalidade do dependente.
Resposta: O plano de saúde inclui dependentes, com uma coparticipação de 30 por cento sobre o valor da mensalidade do dependente. Para mais informações, entre em contato com o departamento de recursos humanos. Não cumprir o prazo para a inclusão de dependentes pode resultar em perda de cobertura.
```

As duas últimas frases não têm apoio no trecho. A versão adotada respondeu: "O plano de saúde inclui dependentes. A inclusão
de dependentes tem coparticipação de 30 por cento sobre o valor da mensalidade do dependente."

Para "Qual é o valor da mensalidade do plano de saúde?", que recupera esse mesmo trecho, a versão adotada devolveu
`SEM_RESPOSTA`, que o assistente converte em `nao_encontrado`.

### Fidelidade ao documento

Comparação de cada resposta gerada com o trecho da fonte, que é o texto da resposta extrativa.

| pergunta | tudo o que ela afirma está no trecho | o que ela deixou de fora |
| --- | --- | --- |
| P01 | sim | onde pedir: o portal de Pessoas e Cultura |
| P02 | sim | nada |
| P03 | sim | nada |
| P04 | sim | onde enviar: o portal Financeiro |
| P05 | sim | nada |
| P06 | sim | nada |
| P07 | sim | monitor, cadeira e crachá, que a pergunta não cita |
| P08 | sim | dados pessoais e código-fonte, que a pergunta não cita |
| P09 | sim | nada |
| P10 | não se aplica: mensagem padrão, sem chamar o modelo | não se aplica |

### P01

Extrativa:

```text
PERGUNTA: Com quantos dias de antecedência devo solicitar minhas férias?
RESPOSTA: A solicitação é feita no portal de Pessoas e Cultura com antecedência mínima de 30 dias em relação ao início das férias. O gestor direto aprova ou recusa em até 5 dias úteis.
FONTE: POL-002 | Política de Férias | Seção: Como solicitar
SCORE: 0.40
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Com quantos dias de antecedência devo solicitar minhas férias?
RESPOSTA: Você deve solicitar suas férias com antecedência mínima de 30 dias em relação ao início das férias. O gestor direto aprova ou recusa em até 5 dias úteis.
FONTE: POL-002 | Política de Férias | Seção: Como solicitar
SCORE: 0.40
STATUS: encontrado
```

### P02

Extrativa:

```text
PERGUNTA: Quantos dias por semana posso trabalhar de forma remota?
RESPOSTA: O colaborador pode trabalhar de forma remota em até 3 dias por semana. Os dias presenciais obrigatórios são terça-feira e quinta-feira.
FONTE: POL-005 | Política de Trabalho Híbrido (versão 2) | Seção: Regra de trabalho remoto
SCORE: 0.52
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Quantos dias por semana posso trabalhar de forma remota?
RESPOSTA: O colaborador pode trabalhar de forma remota em até 3 dias por semana. Os dias presenciais obrigatórios são terça-feira e quinta-feira.
FONTE: POL-005 | Política de Trabalho Híbrido (versão 2) | Seção: Regra de trabalho remoto
SCORE: 0.52
STATUS: encontrado
```

### P03

Extrativa:

```text
PERGUNTA: Qual é o valor do vale-refeição por dia?
RESPOSTA: O valor do vale-refeição é de 40 reais por dia útil trabalhado. O crédito é feito no primeiro dia útil de cada mês.
FONTE: POL-003 | Política de Benefícios | Seção: Vale-refeição
SCORE: 0.54
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Qual é o valor do vale-refeição por dia?
RESPOSTA: O valor do vale-refeição é de 40 reais por dia útil trabalhado. O crédito é feito no primeiro dia útil de cada mês.
FONTE: POL-003 | Política de Benefícios | Seção: Vale-refeição
SCORE: 0.54
STATUS: encontrado
```

### P04

Extrativa:

```text
PERGUNTA: Qual é o prazo para enviar uma nota fiscal de reembolso?
RESPOSTA: A nota fiscal deve ser enviada no portal Financeiro em até 15 dias corridos após a data da despesa. Notas enviadas fora do prazo não são reembolsadas.
FONTE: POL-006 | Política de Reembolso de Despesas | Seção: Prazo para envio
SCORE: 0.39
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Qual é o prazo para enviar uma nota fiscal de reembolso?
RESPOSTA: O prazo para enviar uma nota fiscal de reembolso é de até 15 dias corridos após a data da despesa. Notas enviadas fora do prazo não são reembolsadas.
FONTE: POL-006 | Política de Reembolso de Despesas | Seção: Prazo para envio
SCORE: 0.39
STATUS: encontrado
```

### P05

Extrativa:

```text
PERGUNTA: Qual é o tamanho mínimo da senha corporativa?
RESPOSTA: As senhas devem ter no mínimo 12 caracteres, com letras, números e símbolos. A troca de senha é obrigatória a cada 180 dias.
FONTE: POL-009 | Política de Segurança da Informação | Seção: Senhas
SCORE: 0.38
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Qual é o tamanho mínimo da senha corporativa?
RESPOSTA: As senhas devem ter no mínimo 12 caracteres, com letras, números e símbolos. A troca de senha é obrigatória a cada 180 dias.
FONTE: POL-009 | Política de Segurança da Informação | Seção: Senhas
SCORE: 0.38
STATUS: encontrado
```

### P06

Extrativa:

```text
PERGUNTA: Em quais meses acontece a avaliação de desempenho?
RESPOSTA: A avaliação de desempenho ocorre duas vezes por ano, nos meses de junho e dezembro.
FONTE: POL-007 | Política de Avaliação de Desempenho | Seção: Ciclo
SCORE: 0.54
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Em quais meses acontece a avaliação de desempenho?
RESPOSTA: A avaliação de desempenho ocorre duas vezes por ano, nos meses de junho e dezembro.
FONTE: POL-007 | Política de Avaliação de Desempenho | Seção: Ciclo
SCORE: 0.54
STATUS: encontrado
```

### P07

Extrativa:

```text
PERGUNTA: Em quantos dias devo devolver o notebook após o desligamento?
RESPOSTA: O colaborador deve devolver notebook, monitor, cadeira e crachá em até 5 dias úteis após o último dia de trabalho. A devolução é agendada com o time de TI.
FONTE: POL-008 | Política de Desligamento | Seção: Devolução de equipamentos
SCORE: 0.33
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Em quantos dias devo devolver o notebook após o desligamento?
RESPOSTA: O colaborador deve devolver o notebook em até 5 dias úteis após o último dia de trabalho. A devolução é agendada com o time de TI.
FONTE: POL-008 | Política de Desligamento | Seção: Devolução de equipamentos
SCORE: 0.33
STATUS: encontrado
```

### P08

Extrativa:

```text
PERGUNTA: Posso colocar dados de clientes em uma ferramenta de inteligência artificial externa?
RESPOSTA: É proibido inserir dados de clientes, dados pessoais ou código-fonte proprietário em ferramentas de inteligência artificial externas sem aprovação prévia da área de Segurança da Informação. O pedido de aprovação é feito por chamado no portal de TI.
FONTE: POL-009 | Política de Segurança da Informação | Seção: Uso de ferramentas de inteligência artificial externas
SCORE: 0.48
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Posso colocar dados de clientes em uma ferramenta de inteligência artificial externa?
RESPOSTA: Não é permitido colocar dados de clientes em uma ferramenta de inteligência artificial externa sem aprovação prévia da área de Segurança da Informação. O pedido de aprovação é feito por chamado no portal de TI.
FONTE: POL-009 | Política de Segurança da Informação | Seção: Uso de ferramentas de inteligência artificial externas
SCORE: 0.48
STATUS: encontrado
```

### P09

Extrativa:

```text
PERGUNTA: Qual é o orçamento anual de treinamento por colaborador?
RESPOSTA: Cada colaborador tem um orçamento anual de 2000 reais para treinamentos. O saldo não utilizado não é transferido para o ano seguinte.
FONTE: POL-010 | Política de Treinamento e Desenvolvimento | Seção: Orçamento
SCORE: 0.36
STATUS: encontrado
```

Gerada:

```text
PERGUNTA: Qual é o orçamento anual de treinamento por colaborador?
RESPOSTA: Cada colaborador tem um orçamento anual de 2000 reais para treinamentos. O saldo não utilizado não é transferido para o ano seguinte.
FONTE: POL-010 | Política de Treinamento e Desenvolvimento | Seção: Orçamento
SCORE: 0.36
STATUS: encontrado
```

### P10

Extrativa:

```text
PERGUNTA: Qual é a política de estacionamento da empresa?
RESPOSTA: Não encontrei essa informação nas políticas vigentes. Procure a área de Pessoas e Cultura.
FONTE: nenhuma
SCORE: 0.21
STATUS: nao_encontrado
```

Gerada:

```text
PERGUNTA: Qual é a política de estacionamento da empresa?
RESPOSTA: Não encontrei essa informação nas políticas vigentes. Procure a área de Pessoas e Cultura.
FONTE: nenhuma
SCORE: 0.21
STATUS: nao_encontrado
```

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
