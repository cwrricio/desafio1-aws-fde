## Parte 3: qualidade e reconciliação

### Falha provocada de propósito

Os insumos não têm defeito. Para testar a detecção, foi enviado `raw/corpus/POL-999_teste_sem_metadados.md`, um documento
fictício sem linha em `metadados.csv`.

Registro no log: `0 linhas em metadados.csv para este arquivo`.

Tratamento: a função não grava nada em trusted, e o arquivo de teste é removido de raw.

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
| TOTAL: 13 em raw, 12 em trusted | 47 | 46 |  |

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
| TOTAL: 12 em raw, 12 em trusted | 46 | 46 |  |
