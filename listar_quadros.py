import os
from dotenv import load_dotenv
import requests

load_dotenv()

api_key = os.getenv("TRELLO_API_KEY")
token = os.getenv("TRELLO_TOKEN")

url = f"https://api.trello.com/1/members/me/boards?key={api_key}&token={token}"
resposta = requests.get(url)

if resposta.status_code == 200:
    quadros = resposta.json()
    print(f"Total de quadros encontrados: {len(quadros)}\n")
    for quadro in quadros:
        print(f"- {quadro['name']} (ID: {quadro['id']})")
else:
    print("Erro ao buscar quadros. Codigo:", resposta.status_code)