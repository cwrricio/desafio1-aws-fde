## Parte 4: assistente no Bedrock

Corpus lido de `s3://desafio1-fde-2ab229ade2d68dd5bfe78436d9/raw/`. Modelo: `amazon.nova-lite-v1:0`. Threshold: 0.27. Custo total: 0.0001392 dólar.

### Comparação

| pergunta | fonte | status extrativa | status gerada | números sem apoio | tokens | custo gerada (USD) | latência extrativa (ms) | latência gerada (ms) | chamou o modelo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P01 | POL-002 | encontrado | encontrado | nenhum | 211 | 0.0000159 | 7 | 1058 | sim |
| P02 | POL-005 | encontrado | encontrado | nenhum | 190 | 0.0000141 | 4 | 574 | sim |
| P03 | POL-003 | encontrado | encontrado | nenhum | 196 | 0.0000154 | 7 | 480 | sim |
| P04 | POL-006 | encontrado | encontrado | nenhum | 214 | 0.0000179 | 5 | 473 | sim |
| P05 | POL-009 | encontrado | encontrado | nenhum | 194 | 0.0000142 | 4 | 497 | sim |
| P06 | POL-007 | encontrado | encontrado | nenhum | 173 | 0.0000127 | 4 | 525 | sim |
| P07 | POL-008 | encontrado | encontrado | nenhum | 200 | 0.0000145 | 3 | 507 | sim |
| P08 | POL-009 | encontrado | encontrado | nenhum | 224 | 0.0000170 | 3 | 456 | sim |
| P09 | POL-010 | encontrado | encontrado | nenhum | 204 | 0.0000175 | 2 | 487 | sim |
| P10 | nenhuma | nao_encontrado | nao_encontrado | nenhum | 0 | 0.0000000 | 2 | 2 | não |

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
RESPOSTA: A solicitação deve ser feita com antecedência mínima de 30 dias.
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
RESPOSTA: Você pode trabalhar de forma remota em até 3 dias por semana.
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
RESPOSTA: O valor do vale-refeição é de 40 reais por dia útil trabalhado.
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
RESPOSTA: A nota fiscal deve ser enviada no portal Financeiro em até 15 dias corridos após a data da despesa.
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
RESPOSTA: As senhas devem ter no mínimo 12 caracteres.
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
RESPOSTA: A avaliação de desempenho ocorre nos meses de junho e dezembro.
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
RESPOSTA: Em até 5 dias úteis após o último dia de trabalho.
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
RESPOSTA: Não, é proibido sem aprovação prévia da área de Segurança da Informação.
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
RESPOSTA: Qual é o orçamento anual de treinamento por colaborador? Cada colaborador tem um orçamento anual de 2000 reais para treinamentos.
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
