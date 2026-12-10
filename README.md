# TrelliDion

Agente de IA que organiza as tarefas do dia num quadro do Trello, a partir de uma conversa. Feito com Python e Google ADK (Agent Development Kit) com o Gemini, para o desafio de projeto da DIO (base: `agents/agent04`).

## O que o agente faz

O TrelliDion trabalha no quadro **DIO** do Trello, com as listas **A fazer**, **Em andamento** e **Concluído**. Ao iniciar a conversa, ele cumprimenta, informa a data de hoje e pergunta quais são as tarefas do dia. Depois, cria, lista e move os cards conforme você conta o que vai fazer ou o que já fez.

## Ferramentas

Cada função Python do `agent.py` vira uma ferramenta do agente:

- `criar_tarefa_trello`: cria um card na lista "A fazer" com nome, descrição e data.
- `listar_tarefas_trello`: lista as tarefas do quadro, todas ou filtradas por status.
- `mover_tarefa_trello`: move um card entre "A fazer", "Em andamento" e "Concluído".

## Estrutura do projeto

- `trellidion_agent/`: pacote do agente (`__init__.py` e `agent.py`)
- `.env.exemplo`: modelo das variáveis de ambiente (sem credenciais reais)
- `.gitignore`: proteção de arquivos sensíveis e pastas locais
- `requirements.txt`: dependências do projeto
- `teste_conexao.py`, `listar_quadros.py` e `criar_cartao.py`: scripts auxiliares para testar a conexão com o Trello

## Como configurar

### 1. Trello

1. Crie um quadro chamado **DIO** com as listas **A fazer**, **Em andamento** e **Concluído**. Se o seu quadro tiver outro nome, altere `NOME_QUADRO` no `agent.py`.
2. No portal de Power-Ups do Trello (https://trello.com/power-ups/admin), registre um aplicativo.
3. Gere a **API Key**, o **API Secret** e o **Token**.

### 2. Gemini

Crie uma chave gratuita no Google AI Studio (https://aistudio.google.com). A chave gratuita tem limite diário de uso.

### 3. Ambiente

Use Python 3.10 ou superior.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Credenciais

Copie o arquivo `.env.exemplo` para `.env` e preencha com as suas chaves:

```
GOOGLE_API_KEY=
TRELLO_API_KEY=
TRELLO_API_SECRET=
TRELLO_TOKEN=
```

O `.env` está no `.gitignore` e nunca deve ser enviado ao GitHub.

### 5. Executar

Interface web:

```bash
adk web
```

Ou no terminal:

```bash
adk run trellidion_agent
```

## Melhorias feitas

Partindo do agente base, fiz estas melhorias:

- **Status com variações e acento:** o mapa `LISTAS_PADRAO` aceita "concluido" e "concluído", além de "a fazer" e "em andamento" em qualquer combinação de maiúsculas e minúsculas.
- **Tratamento de erros:** todas as ferramentas usam `try/except` e devolvem uma mensagem de erro clara em vez de quebrar o agente.
- **Conexão única com o Trello:** a função `_conectar_trello()` concentra a leitura das credenciais e a conexão, em vez de repetir o código em cada ferramenta.
- **Data da tarefa:** a data vai no texto da descrição do card, o que evita o problema de a data chegar ao Trello com um dia a menos.
- **Instrução alinhada às ferramentas:** a instrução do agente só promete o que as ferramentas realmente fazem.

## Como testei

Rodei o agente com `adk web` e conversei com ele no quadro DIO:

1. Pedi para criar uma tarefa com nome, descrição e data e conferi o card na lista "A fazer".
2. Pedi para listar todas as tarefas e depois só as de um status.
3. Pedi para mover uma tarefa para "Em andamento" e para "Concluído" (com acento) e conferi no Trello.

Conversa no `adk web`:

![Conversa no adk web](prints/adk-web.png)

Quadro do Trello:

![Quadro DIO no Trello](prints/trello.png)
