# Reflexão do Desafio 1

## 1. Qual decisão técnica você mudaria se fizesse o desafio de novo? Por quê?

Eu mudaria a forma como a carga começa. O script `src/carga.py` parte do princípio de que, se o Terraform terminou, tudo
já está funcionando. Na prática, não foi assim. Rodei a primeira carga menos de dois minutos depois de criar a
infraestrutura. Os 13 arquivos chegaram à zona raw, mas o script esperou 180 segundos e terminou avisando que nenhum
deles tinha registro no log.

O que mais me chamou a atenção foi que não havia erro para ler. Os arquivos estavam no bucket, a configuração do evento
estava correta e a permissão para o S3 chamar a função existia. A pista veio das métricas da Lambda: zero execuções, zero
erros e zero bloqueios por limite. Ou seja, a função não tinha falhado, ela nunca tinha sido chamada. A explicação mais
provável é que a configuração do evento ainda não estava valendo em todo o S3, e o S3 não avisa depois sobre arquivos que
chegaram antes. Cerca de 17 minutos mais tarde, rodei o mesmo comando, sem mudar nada, e os 13 arquivos foram processados.
Isso combina com a hipótese, mas não a prova, porque não repeti o teste de forma controlada.

Se eu fizesse de novo, o script enviaria primeiro um arquivo de teste e só começaria a carga depois de ver esse arquivo no
log, reenviando-o de tempos em tempos. Em um ambiente real, eu iria além: compararia periodicamente a zona raw com a
trusted e reprocessaria o que estivesse faltando. A reconciliação da Parte 3 já compara as duas zonas, mas
depende de alguém rodar o script e só funciona quando a trusted já existe. Naquela primeira carga, com a trusted vazia, ela
pararia com erro. O que me salvou foi outra decisão, a de tornar a carga idempotente. Como cada documento grava
sempre o mesmo Parquet, na mesma chave, repetir a carga inteira não trouxe risco de duplicar nada.

Também mudaria, em segundo lugar, o lugar onde o assistente roda. Ele é um script no meu computador e usa as minhas
permissões de administrador da conta. Foi uma escolha consciente, porque o enunciado pede um script e assim havia menos
recursos para criar e justificar. Mas ela deixa uma diferença incômoda: a Lambda de ingestão segue o menor privilégio, e o
assistente não. Em uma próxima versão, ele teria um papel próprio, que só pudesse ler a zona raw e chamar um único modelo
do Bedrock.

## 2. Em qual pergunta a resposta gerada foi pior que a extrativa? O que explica a diferença?

Foi a P01: "Com quantos dias de antecedência devo solicitar minhas férias?". A extrativa responde que a solicitação é
feita no portal de Pessoas e Cultura, com antecedência mínima de 30 dias, e que o gestor aprova ou recusa em até 5 dias
úteis. A gerada traz o prazo de 30 dias e o prazo do gestor, mas não diz que o pedido é feito no portal. Tudo o que ela
afirma está no documento, então não é um caso de invenção. O problema é a omissão: a pessoa fica sabendo quando pedir, mas
não onde. A P04, sobre o prazo da nota fiscal, tem o mesmo defeito, porque não cita o portal Financeiro.

A explicação que me parece mais provável está na forma como o modelo reescreve o texto. No documento, o portal e os 30 dias
estão na mesma frase. A pergunta é "quantos dias", então o modelo refez essa frase em torno do número e deixou o portal
cair. A frase seguinte, sobre o gestor, foi copiada inteira. A versão extrativa não corre esse risco, porque não escolhe
nada: ela devolve a seção como está.

Esse resultado já é o de uma segunda tentativa. Na primeira versão das instruções, que pedia no máximo duas frases, as
omissões eram maiores. A P04 não avisava que notas fora do prazo não são reembolsadas, a P08 não dizia como pedir a
aprovação e a P09 repetia a pergunta antes de responder. A nova versão pede a resposta direta e, em seguida, as demais
frases do trecho. Ela corrigiu esses três pontos, com um custo 44% maior por pergunta, mas não resolveu a P01 e criou um
problema novo: na P04, a primeira versão citava o portal Financeiro, e a nova deixou de citar. Melhorar a instrução em um
ponto piorou outro, e isso só aparece quando se comparam as duas saídas.

O teste que mais me ensinou foi o de uma versão que ficou de fora. Quando a instrução pedia "o que acontece se não
cumprir", o modelo passou a inventar consequências e a mandar procurar o departamento de recursos humanos, que não aparece
nas políticas. Aprendi que pedir uma resposta mais completa pode empurrar o modelo para fora do documento. Também vi o
limite da minha checagem automática, que só procura números sem apoio no trecho: ela não perceberia essas invenções nem a
omissão da P01. Isso só apareceu na leitura de cada resposta ao lado da fonte. Em 5 das 9 respostas, o texto gerado
acabou idêntico ao extrativo. Para perguntas curtas e um corpus bem escrito como este, a extrativa é mais segura, responde
em 2 milissegundos, contra 621 da gerada, e não tem custo de modelo. A gerada ganha na forma direta de responder, como na
P08, em que a pergunta é de sim ou não e a resposta já começa por "Não é permitido".

## 3. Qual permissão você removeu ou reduziu durante o desafio? O que mudou?

A redução mais importante foi na escrita de logs. O caminho mais comum é anexar ao papel da Lambda a política pronta da
AWS, a `AWSLambdaBasicExecutionRole`. Ela funciona, mas permite criar grupos de logs e escrever em qualquer grupo da conta.
Deixei essa política de fora e concedi só `logs:CreateLogStream` e `logs:PutLogEvents`, em um único grupo. Para isso
funcionar, o grupo passou a ser criado pelo Terraform, e não pela função. Isso trouxe um ganho que eu não teria com a
política pronta: o grupo já nasce com retenção de 7 dias e é apagado junto com o resto no `terraform destroy`.

A segunda redução foi na listagem do bucket. A permissão `s3:ListBucket` vale para o bucket inteiro, então acrescentei uma
condição que só aceita os prefixos `raw/` e `trusted/chunks/`, os únicos que a função precisa listar. A terceira foi em
apagar arquivos. A função precisa remover chunks antigos quando um documento muda de status ou sai do `metadados.csv`, mas
essa permissão vale só para `trusted/chunks/`. Em `raw/` ela pode ler, e não pode gravar nem apagar.

Preciso ser exato em um ponto: essas reduções foram feitas no projeto, antes do primeiro `apply`. Não cheguei a ter uma
versão mais ampla no ar para comparar o antes e o depois. O que comprova o limite é o teste de acesso negado. Uma segunda
função, com o mesmo papel, tentou apagar um arquivo em `raw/` e recebeu `AccessDenied`, com a mensagem de que nenhuma
política permite `s3:DeleteObject` naquele recurso.

O que mudou na prática é o tamanho do estrago possível. Se o código da função tiver um defeito, ele pode comprometer as
tabelas da zona trusted, que são recriadas a partir da raw, mas não consegue destruir o dado original. Também mudou a minha
forma de pensar a política. Em vez de perguntar o que liberar para funcionar, passei a responder, para cada permissão, o
que quebra sem ela. Quando não havia resposta, a permissão não entrava.
