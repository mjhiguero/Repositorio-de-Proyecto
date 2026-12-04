import requests
import pandas as pd
import plotly.express as px
from getpass import getpass


# ejercicio 4: análisis de las cinco grandes ligas

api_key = getpass("Introduce tu API Token: ")  # solicitar el token

headers = {"X-Auth-Token": api_key}  # autenticación
params = {"season": 2025}  # temporada 2025/2026

ligas = {"PD": "La Liga", "PL": "Premier League", "BL1": "Bundesliga", "SA": "Serie A", "FL1": "Ligue 1"}  # identificadores de las cinco grandes ligas


# extracción de los jugadores de las cinco grandes ligas

filas = []  # lista para almacenar los jugadores

for codigo, liga in ligas.items():  # recorrer las cinco ligas
    url = f"https://api.football-data.org/v4/competitions/{codigo}/teams"
    response = requests.get(url, headers=headers, params=params, timeout=30)  # realizar la petición

    response.raise_for_status()  # comprobar posibles errores HTTP
    datos = response.json()  # convertir la respuesta en un diccionario

    print(liga, len(datos["teams"]), "equipos")

    for equipo in datos["teams"]:  # recorrer los equipos
        for jugador in equipo["squad"]:  # recorrer los jugadores
            filas.append({"id_jugador": jugador["id"], "nombre_jugador": jugador["name"], "club_jugador": equipo["name"], "liga": liga})

jugadores_ligas = pd.DataFrame(filas)  # crear el dataframe

print(jugadores_ligas.head())  # visualizar las primeras filas
print("Total de registros:", len(jugadores_ligas))
print(jugadores_ligas["liga"].value_counts())  # contar jugadores por liga
print("Identificadores repetidos:", jugadores_ligas["id_jugador"].duplicated().sum())


# extracción de los jugadores del mundial

url = "https://api.football-data.org/v4/competitions/WC/teams"

params = {"season": 2026}  # temporada del mundial

response = requests.get(url, headers=headers,
                        params=params, timeout=30)  # realizar la petición

response.raise_for_status()  # comprobar posibles errores HTTP
datos = response.json()  # convertir la respuesta en un diccionario

filas = []  # lista para almacenar los jugadores del mundial

for equipo in datos["teams"]:  # recorrer las selecciones
    for jugador in equipo["squad"]:  # recorrer los jugadores
        filas.append({"id_jugador": jugador["id"], "nombre_jugador": jugador["name"], "seleccion_nacional": equipo["name"]})

jugadores_mundial = pd.DataFrame(filas)  # crear el dataframe

jugadores_mundial = jugadores_mundial[jugadores_mundial["nombre_jugador"] != "Pape Thiaw"].copy()  # eliminar el registro adicional de senegal
print("Jugadores del Mundial:", len(jugadores_mundial))


# relacionar los jugadores del mundial con las cinco grandes ligas

jugadores_mundial = pd.merge(jugadores_mundial, jugadores_ligas[["id_jugador", "liga"]], on="id_jugador", how="left")  # relacionar los dataframes mediante el identificador
print(jugadores_mundial.head())  # visualizar las primeras filas
print(jugadores_mundial["liga"].value_counts())  # contar jugadores por liga

print("Jugadores sin liga asignada:", jugadores_mundial["liga"].isna().sum())


# comprobación de los clubes con el excel del bloque 1

jugadores_excel = pd.read_excel("BLOQUE 2/DATOS_CORRECTOS/jugadoresWC26.xlsx")  # cargar el excel

# correspondencias de los nombres de los clubes
equivalencias = {
    "AS Monaco": "AS Monaco FC",
    "Atalanta Bergamo": "Atalanta BC",
    "Atlético De Madrid": "Club Atlético de Madrid",
    "Bologna FC": "Bologna FC 1909",
    "Cagliari": "Cagliari Calcio",
    "Como": "Como 1907",
    "FC St. Pauli": "FC St. Pauli 1910",
    "Olympique Marseille": "Olympique de Marseille",
    "Paris Saint-Germain": "Paris Saint-Germain FC",
    "Parma": "Parma Calcio 1913",
    "Pisa SC": "AC Pisa 1909",
    "RC Celta Vigo": "RC Celta de Vigo",
    "RC Lens": "Racing Club de Lens",
    "RC Strasbourg": "RC Strasbourg Alsace",
    "RCD Espanyol": "RCD Espanyol de Barcelona",
    "Rayo Vallecano": "Rayo Vallecano de Madrid",
    "Real Betis": "Real Betis Balompié",
    "Real Madrid C. F.": "Real Madrid CF",
    "Real Sociedad": "Real Sociedad de Fútbol",
    "Stade Rennais FC": "Stade Rennais FC 1901",
    "TSG Hoffenheim": "TSG 1899 Hoffenheim",
    "US Sassuolo": "US Sassuolo Calcio",
    "Udinese": "Udinese Calcio"}  # equivalencias entre los nombres del excel y de la api

jugadores_excel["club_jugador"] = jugadores_excel["club_jugador"].replace(equivalencias)  # homogeneizar los nombres


# asignación de las ligas según los clubes del mundial

# se utiliza el club del excel para evitar posibles discrepancias
# provocadas por cambios en las plantillas posteriores al mundial

clubes_ligas = jugadores_ligas[["club_jugador", "liga"]].drop_duplicates()  # obtener los clubes y sus ligas
jugadores_excel = pd.merge(jugadores_excel, clubes_ligas, on="club_jugador", how="left")  # relacionar cada jugador con la liga de su club

print("Jugadores de las cinco ligas según el Excel:", jugadores_excel["liga"].notna().sum())
print("Jugadores de las cinco ligas según la API:", jugadores_mundial["liga"].notna().sum())


# clasificación de los jugadores de otras ligas

jugadores_excel["liga"] = jugadores_excel["liga"].fillna("Otras ligas")  # clasificar el resto de jugadores

distribucion_ligas = jugadores_excel["liga"].value_counts()  # contar jugadores por liga

print(distribucion_ligas)
print("Total de jugadores:", len(jugadores_excel))


# primer gráfico: representación general de las ligas

fig = px.bar(x=distribucion_ligas.index, y=distribucion_ligas.values, title="Representación de las ligas en el Mundial 2026", labels={"x": "Liga", "y": "Número de jugadores"}, text_auto=True)  # crear el gráfico de barras

fig.show()  # mostrar el gráfico


# segundo gráfico: distribución de las ligas por selección

distribucion_selecciones = jugadores_excel.groupby(["seleccion_nacional", "liga"]).size().reset_index(name="num_jugadores")  # contar jugadores por selección y liga

fig2 = px.bar(distribucion_selecciones, x="seleccion_nacional", y="num_jugadores", color="liga", title="Distribución de jugadores por liga y selección", labels={"seleccion_nacional": "Selección nacional", "num_jugadores": "Número de jugadores", "liga": "Liga"}, barmode="stack")  # crear el gráfico de barras apiladas
fig2.show()  # mostrar el gráfico

# tercer gráfico: comparación con los mundiales anteriores

historico = pd.DataFrame({"mundial": ["2018", "2022", "2026"], "total_jugadores": [736, 831, len(jugadores_excel)], "jugadores_cinco_ligas": [385, 417, (jugadores_excel["liga"] != "Otras ligas").sum()]})  # crear el dataframe con los datos históricos
historico["porcentaje"] = (historico["jugadores_cinco_ligas"] / historico["total_jugadores"] * 100).round(2)  # calcular el porcentaje de representación
print(historico)  # visualizar los resultados

fig3 = px.bar(historico, x="mundial", y="porcentaje", title="Representación de las cinco grandes ligas por Mundial", labels={"mundial": "Mundial", "porcentaje": "Porcentaje de jugadores (%)"}, text_auto=True)  # crear el gráfico comparativo
fig3.update_yaxes(range=[0, 100])  # establecer la escala porcentual
fig3.show()  # mostrar el gráfico

# conclusiones del primer gráfico:
# la premier league es la liga más representada en el mundial 2026,
# con 163 jugadores, seguida de la bundesliga con 101.
# la serie a es la menos representada de las cinco grandes ligas,
# con 66 jugadores.


# conclusiones del segundo gráfico:
# selecciones como españa, inglaterra y alemania presentan una
# elevada representación de jugadores de sus propias ligas.
# otras selecciones presentan una mayor presencia de jugadores
# pertenecientes a ligas distintas de las cinco grandes.


# conclusiones del tercer gráfico:
# aunque el número de jugadores de las cinco grandes ligas aumenta
# de 385 en 2018 a 487 en 2026, su representación porcentual disminuye
# del 52,31 % al 39,02 %.
# la ampliación del mundial a 48 selecciones parece haber favorecido
# una mayor diversidad de ligas, aunque los datos no permiten
# asegurar que sea la única causa de esta disminución.