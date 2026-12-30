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
