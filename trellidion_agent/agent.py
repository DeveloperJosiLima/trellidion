from datetime import date
import os
from pathlib import Path
from dotenv import load_dotenv
from trello import TrelloClient
from google.adk.agents import Agent

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

NOME_QUADRO = "DIO"

LISTAS_PADRAO = {
    "a fazer": "A fazer",
    "em andamento": "Em andamento",
    "concluido": "Concluído",
    "concluído": "Concluído",
}


def _conectar_trello() -> TrelloClient:
    api_key = os.getenv("TRELLO_API_KEY")
    token = os.getenv("TRELLO_TOKEN")
    api_secret = os.getenv("TRELLO_API_SECRET")

    if not api_key or not token:
        raise ValueError("As variáveis TRELLO_API_KEY e TRELLO_TOKEN precisam estar no arquivo .env.")

    return TrelloClient(
        api_key=api_key,
        token=token,
        api_secret=api_secret if api_secret else None,
    )


def _obter_quadro(client: TrelloClient):
    for board in client.list_boards():
        if not board.closed and board.name.strip().lower() == NOME_QUADRO.strip().lower():
            return board
    raise ValueError(f"Quadro '{NOME_QUADRO}' não encontrado na conta do Trello.")


def criar_tarefa_trello(nome: str, descricao: str = "", data_entrega: str = "") -> str:
    """Cria um novo cartão na lista 'A fazer' do quadro DIO com nome, descrição e data."""
    try:
        client = _conectar_trello()
        quadro = _obter_quadro(client)

        lista_a_fazer = None
        for lista in quadro.list_lists():
            if not lista.closed and lista.name.strip().lower() == "a fazer":
                lista_a_fazer = lista
                break

        if not lista_a_fazer:
            return "Erro: a lista 'A fazer' não foi encontrada no quadro DIO."

        texto_desc = descricao.strip()
        if data_entrega.strip():
            info_data = f"Data da tarefa: {data_entrega.strip()}"
            texto_desc = f"{texto_desc}\n\n{info_data}" if texto_desc else info_data

        cartao = lista_a_fazer.add_card(name=nome.strip(), desc=texto_desc)
        return f"Cartão '{cartao.name}' criado na lista 'A fazer' (ID: {cartao.id})."
    except Exception as erro:
        return f"Erro ao criar tarefa no Trello: {erro}"


def listar_tarefas_trello(status: str = "") -> str:
    """Lista as tarefas do quadro DIO. Pode filtrar por status ('A fazer', 'Em andamento', 'Concluído') ou deixar vazio para listar todas."""
    try:
        client = _conectar_trello()
        quadro = _obter_quadro(client)

        filtro_normalizado = status.strip().lower()
        alvo_lista = LISTAS_PADRAO.get(filtro_normalizado, "").lower() if filtro_normalizado else ""

        if filtro_normalizado and not alvo_lista:
            alvo_lista = filtro_normalizado

        linhas = []
        for lista in quadro.list_lists():
            if lista.closed:
                continue
            if alvo_lista and lista.name.strip().lower() != alvo_lista:
                continue

            cartoes = lista.list_cards()
            linhas.append(f"### {lista.name} ({len(cartoes)})")
            if not cartoes:
                linhas.append("- Nenhuma tarefa nesta lista.")
            else:
                for cartao in cartoes:
                    linhas.append(f"- {cartao.name} [ID: {cartao.id}]")

        if not linhas:
            return f"Nenhuma lista encontrada para o status '{status}'."

        return "\n".join(linhas)
    except Exception as erro:
        return f"Erro ao listar tarefas do Trello: {erro}"


def mover_tarefa_trello(nome_tarefa: str, novo_status: str) -> str:
    """Move um cartão existente para 'A fazer', 'Em andamento' ou 'Concluído'."""
    try:
        client = _conectar_trello()
        quadro = _obter_quadro(client)

        status_limpo = novo_status.strip().lower()
        nome_lista_destino = LISTAS_PADRAO.get(status_limpo)
        if not nome_lista_destino:
            return "Status inválido. Use 'A fazer', 'Em andamento' ou 'Concluído'."

        lista_destino = None
        for lista in quadro.list_lists():
            if not lista.closed and lista.name.strip().lower() == nome_lista_destino.lower():
                lista_destino = lista
                break

        if not lista_destino:
            return f"Lista de destino '{nome_lista_destino}' não encontrada no quadro DIO."

        termo_busca = nome_tarefa.strip().lower()
        cartao_encontrado = None
        lista_origem_nome = ""

        for lista in quadro.list_lists():
            if lista.closed:
                continue
            for cartao in lista.list_cards():
                if cartao.name.strip().lower() == termo_busca or termo_busca in cartao.name.strip().lower():
                    cartao_encontrado = cartao
                    lista_origem_nome = lista.name
                    break
            if cartao_encontrado:
                break

        if not cartao_encontrado:
            return f"Não encontrei nenhuma tarefa com o nome '{nome_tarefa}' no quadro DIO."

        cartao_encontrado.change_list(lista_destino.id)
        return f"Tarefa '{cartao_encontrado.name}' movida de '{lista_origem_nome}' para '{lista_destino.name}'."
    except Exception as erro:
        return f"Erro ao mover tarefa no Trello: {erro}"


root_agent = Agent(
    name="trellidion_agent",
    model="gemini-3.5-flash-lite",
    description="Assistente que organiza tarefas no quadro DIO do Trello por conversa.",
    instruction=(
        f"Hoje é {date.today().isoformat()}. "
        "Você é um assistente de organização de tarefas integrado ao quadro 'DIO' do Trello, "
        "com as listas 'A fazer', 'Em andamento' e 'Concluído'. "
        "Ao iniciar uma conversa, cumprimente de forma amigável e pergunte quais são as tarefas do dia, "
        "já informando a data de hoje. "
        "Use suas ferramentas para criar tarefas (com nome, descrição e data), listar tarefas "
        "(todas ou filtradas por status) e mover tarefas entre 'A fazer', 'Em andamento' e 'Concluído' "
        "quando a pessoa disser o que já fez ou o que está fazendo. "
        "Responda sempre em português do Brasil, de forma clara e objetiva."
    ),
    tools=[criar_tarefa_trello, listar_tarefas_trello, mover_tarefa_trello],
)