import requests
from getpass import getpass

# EJERCICIO 2: Conexión con API-Football

api_key = getpass("Introduce tu API Key: ")

url = "https://v3.football.api-sports.io/status"

headers = {"x-apisports-key": api_key}

response = requests.get(url, headers=headers, timeout=30)

print(response.status_code)
print(response.json())