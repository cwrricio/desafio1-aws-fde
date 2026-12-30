# PRD: do dado ao assistente na nuvem (Desafio 1)

## Problema

Os dados das políticas da Horizonte Tech e o assistente funcionam só no computador do autor. Não há carga
automática, catálogo, prova de qualidade nem custo conhecido, e a resposta é apenas uma cópia da seção.

## Solução

Um pipeline serverless na AWS, criado por Terraform, que reage à chegada de arquivos no S3, valida e grava
Parquet, e permite consulta por SQL. O assistente passa a ler o corpus do bucket e a gerar a resposta com o
Amazon Bedrock, sempre com a fonte citada. Tudo custa centavos e é removido no final.

**Prazo:** 31/12/2026. **Teto de gasto:** 5 dólares (o menor entre o enunciado e o guia de acesso).

## Histórias

### Ambiente e segurança
1. Como engenheiro, quero criar e remover toda a infraestrutura com um comando, para não esquecer recurso ligado.
2. Como engenheiro, quero um bucket com as zonas raw, trusted e refined, para separar o dado original do validado.
3. Como responsável por segurança, quero que o papel da Lambda tenha só as permissões justificadas, para limitar danos.
4. Como responsável por segurança, quero ver uma ação fora da política ser negada, para saber que o limite funciona.
5. Como engenheiro, quero credenciais temporárias, para nunca ter chave no repositório.

### Ingestão
6. Como engenheiro de dados, quero que a chegada de um arquivo dispare o processamento, para não rodar carga manual.
7. Como operador, quero nome, tamanho e data e hora de cada arquivo no log, para auditar a carga.
8. Como operador, quero reenviar um arquivo sem duplicar o resultado, para repetir a carga sem medo.
9. Como operador, quero enviar os arquivos em qualquer ordem, para não depender da ordem dos eventos do S3.

### Catálogo e consultas
10. Como analista, quero as tabelas `documentos` e `chunks` no catálogo, para consultar com SQL.
11. Como analista, quero juntar as duas tabelas, para ver as seções com os dados do documento.
12. Como analista, quero filtrar por `status` lendo menos dados, para pagar menos por consulta.

### Qualidade
13. Como engenheiro de dados, quero verificar contagem, nulos, duplicidade e schema, para confiar na zona trusted.
14. Como engenheiro de dados, quero comparar raw e trusted por documento, para explicar cada diferença.
15. Como operador, quero que um documento inválido seja rejeitado e registrado, para não contaminar a zona trusted.

### Assistente
16. Como colaborador, quero uma resposta escrita de forma direta, para não ler a seção inteira.
17. Como colaborador, quero ver a fonte vinda da busca, e não do modelo, para conferir a resposta.
18. Como colaborador, quero saber quando não há resposta, para não receber algo inventado.
19. Como colaborador, quero respostas só de documentos vigentes, para não seguir regra revogada.
20. Como avaliador, quero comparar as versões extrativa e gerada em fidelidade, custo e latência, para julgar a troca.

### Operação
21. Como responsável pelo orçamento, quero a estimativa mensal e suas premissas, para prever o gasto.
22. Como operador, quero saber onde fica o log de cada componente, para investigar falhas.
23. Como responsável pelo orçamento, quero a lista do que foi removido, para ter certeza de que nada ficou ligado.

## Decisões de implementação

- **Base:** o código do Bootcamp (Fases 0 a 4) fica na `main`; o desafio é um Pull Request da branch `desafio-1`.
- **Infraestrutura:** Terraform, região `us-east-1`, state local e fora do git.
- **Raw para trusted:** uma Lambda disparada pelo evento do S3. `metadados.csv` entra como CSV em raw, porque é o
  insumo original; tudo o que o pipeline grava é Parquet.
- **Idempotência:** cada documento gera um único Parquet, em uma chave que depende só do `doc_id` e do `status`.
  Reenviar sobrescreve. Um arquivo por documento também evita que execuções simultâneas se atropelem, o que
  aconteceria com um Parquet único. Limitar a concorrência da função não serve: contas novas têm cota reduzida.
- **Ordem de chegada:** documento que chega antes do `metadados.csv` só é registrado. A chegada do
  `metadados.csv` processa todos os documentos presentes e remove chunks que ficaram obsoletos.
- **Catálogo:** `documentos` (7 colunas) e `chunks` (`doc_id`, `secao`, `texto`, partição `status`) declaradas no
  Terraform, com partition projection. Sem crawler: custo zero e schema versionado.
- **Assistente:** script local que lê o corpus do bucket. `buscar()` não muda. `responder()` recebe, de forma
  opcional, a função que gera o texto; sem ela, continua extrativa.
- **Modelo:** Amazon Nova Lite, temperatura 0. Recebe só o chunk recuperado. Abaixo do threshold (0,27) não é chamado.
- **Teste de acesso negado:** uma segunda Lambda, com o mesmo papel, tenta apagar um objeto da zona raw.
- **Falha de qualidade:** teste proposital, com um documento fictício sem linha em `metadados.csv`.

## Decisões de teste

- Testa-se o comportamento visível: dado um conjunto de objetos em raw, o que aparece em trusted e no log.
- Há dois pontos de substituição: o S3 (simulado com `moto`) e o cliente do Bedrock (dublê simples).
- A infraestrutura é verificada com `terraform validate` e `terraform test`, sem acessar a AWS.
- Referência existente: os testes do Bootcamp, que usam os insumos reais.

## Fora do escopo

- API ou interface web, banco vetorial, embeddings e mudanças em `buscar()`.
- Crawler e Glue Job.
- Guardrail do Bedrock (Stretch): só se sobrar tempo.
