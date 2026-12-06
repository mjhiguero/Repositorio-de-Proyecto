# importación de librerías
import requests
import pandas as pd
import plotly.express as px
from getpass import getpass
import time
import os
import streamlit as st


# ejercicio 2: conexión con football-data

# se utiliza football-data porque permite consultar el mundial 2026 gratuitamente

api_key = getpass("Introduce tu API Token: ")  # solicitar el token de forma segura

url = "https://api.football-data.org/v4/competitions/WC/teams"  # endpoint de selecciones

headers = {"X-Auth-Token": api_key}  # autenticación
params = {"season": 2026}  # temporada del mundial

response = requests.get(url, headers=headers, params=params, timeout=30)  # realizar la petición HTTP

response.raise_for_status()  # comprobar posibles errores HTTP

datos = response.json()  # convertir la respuesta JSON en un diccionario


# ejercicio 3: distribución de fechas de nacimiento

filas = []  # lista para almacenar los datos de los jugadores

for equipo in datos["teams"]:  # recorrer las selecciones
    for jugador in equipo["squad"]:  # recorrer los jugadores de cada selección

        filas.append({"id_jugador": jugador["id"], "nombre_jugador": jugador["name"], "seleccion_nacional": equipo["name"], "fecha_nacimiento": jugador["dateOfBirth"]})

jugadores_api = pd.DataFrame(filas)  # crear el dataframe

print(jugadores_api.head())  # visualizar las primeras filas
print("Total de jugadores:", len(jugadores_api))  # número de jugadores
print("Total de selecciones:", jugadores_api["seleccion_nacional"].nunique())  # número de selecciones distintas
print("Jugadores duplicados:", jugadores_api["id_jugador"].duplicated().sum())  # comprobar duplicados
print("Fechas de nacimiento nulas:", jugadores_api["fecha_nacimiento"].isna().sum())  # comprobar valores nulos

# identificar jugadores con fechas de nacimiento nulas
jugadores_nulos = jugadores_api[jugadores_api["fecha_nacimiento"].isna()]
print(jugadores_nulos.to_string(index=False))

# completar la fecha de nacimiento faltante según el listado oficial de la fifa
jugadores_api.loc[(jugadores_api["id_jugador"] == 270697) & (jugadores_api["fecha_nacimiento"].isna()), "fecha_nacimiento"] = "2006-06-09"

print("Fechas de nacimiento nulas:", jugadores_api["fecha_nacimiento"].isna().sum())  # comprobar la corrección


# buscamos el jugador que está de más y que pertenece a senegal
jugadores_excel = pd.read_excel("BLOQUE 2/DATOS_CORRECTOS/jugadoresWC26.xlsx")  # cargar el excel
senegal_excel = jugadores_excel[jugadores_excel["seleccion_nacional"] == "Senegal"]
senegal_api = jugadores_api[jugadores_api["seleccion_nacional"] == "Senegal"]

print("Jugadores de Senegal en el Excel:")
print(senegal_excel["nombre_jugador"].to_string(index=False))

print("Jugadores de Senegal en la API:")
print(senegal_api["nombre_jugador"].to_string(index=False))


# eliminar el jugador adicional de senegal identificado al comparar las listas
jugadores_api = jugadores_api[jugadores_api["nombre_jugador"] != "Pape Thiaw"].copy()
print("Total de jugadores:", len(jugadores_api))  # comprobar el total


# tratamiento de las fechas de nacimiento
jugadores_api["fecha_nacimiento"] = pd.to_datetime(jugadores_api["fecha_nacimiento"])  # convertir las fechas a formato datetime

jugadores_api["mes_nacimiento"] = jugadores_api["fecha_nacimiento"].dt.month  # extraer el mes
distribucion = jugadores_api["mes_nacimiento"].value_counts().sort_index()  # contar jugadores por mes
print(distribucion)


# gráfico de distribución de fechas de nacimiento

meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

distribucion = distribucion.reindex(range(1, 13), fill_value=0)  # incluir todos los meses

fig = px.bar(x=meses, y=distribucion.values, title="Distribución de fechas de nacimiento - Mundial 2026", labels={"x": "Mes de nacimiento", "y": "Número de jugadores"}, text_auto=True)  # crear el gráfico de barras
fig.show()  # mostrar el gráfico


# conclusiones:
# se observa una mayor representación de jugadores nacidos durante
# los primeros meses del año, con un 55,21 % de jugadores nacidos
# en el primer semestre frente a un 44,79 % en el segundo.
# estos resultados son compatibles con la hipótesis planteada en
# el enunciado, aunque no permiten establecer una relación causal
# entre la fecha de nacimiento y el éxito deportivo.


# ejercicio 4: análisis de las 5 ligas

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


# reutilizar los jugadores del mundial obtenidos en el ejercicio 3
jugadores_mundial = jugadores_api[["id_jugador", "nombre_jugador", "seleccion_nacional"]].copy()
print("Jugadores del Mundial:", len(jugadores_mundial))


# relacionar los jugadores del mundial con las cinco grandes ligas

jugadores_mundial = pd.merge(jugadores_mundial, jugadores_ligas[["id_jugador", "liga"]], on="id_jugador", how="left")  # relacionar los dataframes mediante el identificador
print(jugadores_mundial.head())  # visualizar las primeras filas
print(jugadores_mundial["liga"].value_counts())  # contar jugadores por liga

print("Jugadores sin liga asignada:", jugadores_mundial["liga"].isna().sum())


# comprobación de los clubes con el excel del bloque 1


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


# ejercicio 5: preparación de datos de los estadios

partidos = pd.read_excel("partidosWC26.xlsx")  # leer los partidos
estadios = partidos[["estadio", "ciudad_partido", "pais_partido"]].drop_duplicates()  # seleccionar los estadios sin duplicados
estadios = estadios.rename(columns={"estadio": "Estadio", "ciudad_partido": "Ciudad", "pais_partido": "Pais"})  # cambiar los nombres de las columnas
estadios["Pais"] = estadios["Pais"].str.strip().str.upper()  # normalizar los países
estadios["Pais"] = estadios["Pais"].replace({"USA": "United States", "MEX": "Mexico", "CAN": "Canada"})  # sustituir los códigos por nombres completos


estadios.to_excel("estadios.xlsx", index=False)  # guardar el resultado
print(estadios)
print("Número de estadios:", len(estadios))


# ejercicio 6: obtención de coordenadas con openstreetmap

if os.path.exists("estadios_coordenadas.xlsx"):
    estadios = pd.read_excel("estadios_coordenadas.xlsx")
else:
    estadios["Latitud"] = None  # inicializar la latitud
    estadios["Longitud"] = None  # inicializar la longitud

url = "https://nominatim.openstreetmap.org/search"  # url de openstreetmap
cabeceras = {"User-Agent": "ProyectoMundial2026/1.0"}  # identificar el programa

nombres_busqueda = {
    "Mexico City Stadium (Estadio Azteca)": "Estadio Azteca, Ciudad de Mexico, Mexico",
    "Guadalajara Stadium (Estadio Akron)": "Estadio Akron, Zapopan, Mexico",
    "Toronto Stadium (BMO Field)": "BMO Field, Toronto, Canada",
    "Los Angeles Stadium (SoFi Stadium)": "SoFi Stadium, Inglewood, United States",
    "Boston Stadium (Gillette Stadium)": "Gillette Stadium, Foxborough, United States",
    "New York New Jersey Stadium (MetLife Stadium)": "MetLife Stadium, East Rutherford, United States",
    "Philadelphia Stadium (Lincoln Financial Field)": "Lincoln Financial Field, Philadelphia, United States",
    "Seattle Stadium (Lumen Field)": "Lumen Field, Seattle, United States",
    "Atlanta Stadium (Mercedes-Benz Stadium)": "Mercedes-Benz Stadium, Atlanta, United States",
    "San Francisco Bay Area Stadium (Levi's Stadium)": "Levi's Stadium, Santa Clara, United States",
    "Houston Stadium (NRG Stadium)": "NRG Stadium, Houston, United States",
    "Kansas City Stadium (Arrowhead Stadium)": "GEHA Field at Arrowhead Stadium, Kansas City, Missouri, United States",
    "Miami Stadium (Hard Rock Stadium)": "Hard Rock Stadium, Miami Gardens, United States",
    "Dallas Stadium (AT&T Stadium)": "AT&T Stadium, Arlington, United States",
    "Monterrey Stadium (Estadio BBVA)": "Estadio BBVA, Guadalupe, Mexico",
    "Vancouver Stadium (BC Place)": "BC Place, Vancouver, Canada"
}

for indice, fila in estadios.iterrows():  # recorrer todos los estadios

    if pd.notna(fila["Latitud"]) and pd.notna(fila["Longitud"]):  # no repetir la búsqueda si ya tiene coordenadas
        continue

    busqueda = nombres_busqueda[fila["Estadio"]]

    parametros = {"q": busqueda, "format": "json", "limit": 1}

    respuesta = requests.get(url, params=parametros, headers=cabeceras, timeout=30)

    respuesta.raise_for_status()
    datos = respuesta.json()

    if len(datos) == 0 and fila["Estadio"] == "Kansas City Stadium (Arrowhead Stadium)":  # búsqueda alternativa para kansas city
        time.sleep(1)  # esperar antes de realizar otra petición
        url_lookup = "https://nominatim.openstreetmap.org/lookup"
        parametros_lookup = {"osm_ids": "W65960012", "format": "json"}
        respuesta = requests.get(url_lookup, params=parametros_lookup, headers=cabeceras, timeout=30)
        respuesta.raise_for_status()
        datos = respuesta.json()

    if len(datos) > 0:
        estadios.at[indice, "Latitud"] = float(datos[0]["lat"])
        estadios.at[indice, "Longitud"] = float(datos[0]["lon"])
        print("Encontrado:", fila["Estadio"])
    else:
        print("No encontrado:", fila["Estadio"])

    time.sleep(1)


estadios.to_excel("estadios_coordenadas.xlsx", index=False)  # guardar el resultado

print("\nCoordenadas guardadas correctamente")
print(estadios)
print("\nEstadios sin coordenadas:")
print(estadios[estadios["Latitud"].isna()])

print("\nTotal de estadios:", len(estadios))
print("Estadios con coordenadas:", estadios["Latitud"].notna().sum())


partidos["estadio"] = partidos["estadio"].str.strip()  # limpiar los nombres de los estadios
estadios["Estadio"] = estadios["Estadio"].str.strip()

datos = partidos.merge(estadios, left_on="estadio", right_on="Estadio")  # unir los partidos con las coordenadas

print(datos.head())  # mostrar el resultado
print("\nNúmero de partidos:", len(datos))
print("Número de estadios:", datos["Estadio"].nunique())


datos["Goles"] = datos["marcador_local"] + datos["marcador_visitante"]  # calcular los goles de cada partido

resumen = datos.groupby(["Estadio", "Ciudad", "Pais", "Latitud", "Longitud"]).agg(Partidos=("index_partido", "count"), Goles=("Goles", "sum")).reset_index()  # agrupar los partidos por estadio

# mostrar el resumen
print("\nResumen por estadio:")
print(resumen)

print("\nTotal de partidos:", resumen["Partidos"].sum())
print("Total de goles:", resumen["Goles"].sum())


# ejercicio 7: dashboard

st.set_page_config(page_title="Mundial 2026", layout="wide")  # configurar la página

st.title("Estadios del Mundial 2026")
st.write("Visualización de los partidos y goles por estadio")

datos["ronda"] = datos["ronda"].str.strip()  # limpiar los nombres de las rondas

rondas = ["Todas"] + sorted(datos["ronda"].dropna().unique())  # crear el selector de rondas

ronda_seleccionada = st.selectbox("Selecciona una ronda:", rondas)

# filtrar los partidos según la ronda
if ronda_seleccionada == "Todas":
    datos_filtrados = datos.copy()
else:
    datos_filtrados = datos[datos["ronda"] == ronda_seleccionada].copy()


resumen = datos_filtrados.groupby(["Estadio", "Ciudad", "Pais", "Latitud", "Longitud"]).agg(Partidos=("index_partido", "count"), Goles=("Goles", "sum")).reset_index()  # agrupar los partidos por estadio

resumen = resumen.dropna(subset=["Latitud", "Longitud"])  # eliminar los estadios sin coordenadas

# mostrar el resumen
st.subheader("Estadísticas por estadio")
st.write("Ronda seleccionada:", ronda_seleccionada)

col1, col2 = st.columns(2)
col1.metric("Partidos jugados", int(resumen["Partidos"].sum()))

col2.metric("Goles marcados", int(resumen["Goles"].sum()))

# crear el mapa
fig = px.scatter_map(resumen, lat="Latitud", lon="Longitud", size="Partidos", color="Goles", hover_name="Estadio", hover_data=["Ciudad", "Pais", "Partidos", "Goles"], zoom=2.5, map_style="open-street-map", title="Estadios del Mundial 2026")

st.plotly_chart(fig, use_container_width=True)  # mostrar el mapa