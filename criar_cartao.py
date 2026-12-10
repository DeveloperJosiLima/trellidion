import os
from dotenv import load_dotenv
import requests

load_dotenv()

api_key = os.getenv("TRELLO_API_KEY")
token = os.getenv("TRELLO_TOKEN")
board_id = "6b107b3f30a96288dd9e3fca"

# 1. Busca as listas do quadro DIO
url_listas = f"https://api.trello.com/1/boards/{board_id}/lists?key={api_key}&token={token}"
resposta_listas = requests.get(url_listas)

if resposta_listas.status_code == 200:
    listas = resposta_listas.json()
    if not listas:
        print("Nenhuma lista encontrada no quadro DIO.")
    else:
        primeira_lista = listas[0]
        print(f"Criando cartao na lista: {primeira_lista['name']}")

        # 2. Cria um cartao na primeira lista
        url_cartao = "https://api.trello.com/1/cards"
        parametros = {
            "idList": primeira_lista["id"],
            "name": "Teste TrelliDion via Python",
            "desc": "Cartao criado automaticamente pela integracao com a API do Trello.",
            "key": api_key,
            "token": token,
        }
        resposta_cartao = requests.post(url_cartao, params=parametros)

        if resposta_cartao.status_code == 200:
            cartao = resposta_cartao.json()
            print("Cartao criado com sucesso!")
            print("Link:", cartao.get("shortUrl"))
        else:
            print("Erro ao criar cartao. Codigo:", resposta_cartao.status_code)
else:
    print("Erro ao buscar listas. Codigo:", resposta_listas.status_code)
    