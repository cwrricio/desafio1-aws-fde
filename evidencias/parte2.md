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
