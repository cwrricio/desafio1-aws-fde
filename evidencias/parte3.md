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
