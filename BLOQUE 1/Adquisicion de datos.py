import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
import os
import re

# BLOQUE 1 - EXPLORACIÓN Y PREPARACIÓN DE LOS DATASETS

# APARTADO 1
# Importar los archivos CSV y realizar una exploración inicial

carpeta = r"BLOQUE 1\DATOS"
archivos = os.listdir(carpeta)

# Diccionario donde guardaremos los DataFrames originales
datasets = {}

# Comprobamos si todos tienen el mismo separador
for archivo in archivos:
    ruta = os.path.join(carpeta, archivo)
    
    try:
        datasets[archivo] = pd.read_csv(ruta)
        print(archivo, "→ OK")

    except Exception as e:
        print(archivo, "→ ERROR")
        print(e)


# Cargar todos los .csv
# La mayoría de los archivos utilizan ',' como separador.
# Estos archivos utilizan ';':
#   - 2026match_lineups.csv
#   - matches_mundial2026.csv
#   - 2026match_register.csv 
#   - 2026player_stats.csv

archivos_separador_puntoycoma = [
    '2026match_lineups.csv',
    'matches_mundial2026.csv', 
    '2026match_register.csv' , 
    '2026player_stats.csv'
]

for archivo in archivos:
    ruta = os.path.join(carpeta, archivo)

    if archivo in archivos_separador_puntoycoma:
        datasets[archivo] = pd.read_csv(ruta, sep=";")
    else:
        datasets[archivo] = pd.read_csv(ruta)

# Analisis de los .csv

print("=" * 70)
print("EXPLORACIÓN INICIAL DE LOS DATASETS")
print("=" * 70)

for nombre, df in datasets.items():

    print("\n" + "-" * 70)
    print("DATASET:", nombre)
    print("-" * 70)

    # Tipos de datos
    print("\nTipos de datos:")
    print(df.dtypes)

    # Descripcion
    print("\nDescripción:")
    print(df.describe())


# Tabla resumen de todos los datasets
resumen = []

for nombre, df in datasets.items():

    resumen.append({
        "dataset": nombre,
        "filas": df.shape[0],
        "columnas": df.shape[1],
        "valores_nulos": df.isnull().sum().sum(),
        "duplicados": df.duplicated().sum()
    })

resumen = pd.DataFrame(resumen)

print("\n" + "=" * 70)
print("RESUMEN DE LOS DATASETS")
print("=" * 70)
print(resumen.to_string(index=False))


# APARTADO 2
# Crear los DataFrames partidos, eventos y jugadores

# En este apartado se construirán los tres DataFrames definitivos a partir de los datasets originales.
# Las columnas definitivas se añadirán en los siguientes pasos siguiendo exactamente las indicaciones del enunciado.

#PARTIDOS
ruta_mm = os.path.join(carpeta, "matches_mundial2026.csv")
partidos = pd.read_csv(ruta_mm, sep=";")

#añadimos a partidos la ronda:
ruta_stages = os.path.join(carpeta, "tournament_stages.csv")
stages = pd.read_csv(ruta_stages)

partidos = partidos.merge(stages[["stage_id", "stage_name"]], on="stage_id", how="left")

#añadimos a partidos el estadio, la ciudad y el país:
ruta_venues = os.path.join(carpeta, "worldcup_venues.csv")
venues = pd.read_csv(ruta_venues, sep=";")

partidos = partidos.merge(venues[["venue_id", "stadium_name", "city", "country"]], on="venue_id", how="left")


#añadimos el nombre de las selecciones (local y visitante):
ruta_teams = os.path.join(carpeta, "2026nationalteams.csv")
teams = pd.read_csv(ruta_teams)

partidos = partidos.merge(teams[["team_id", "team_name"]], left_on="home_team_id", right_on="team_id", how="left")
partidos.rename(columns={"team_name":"seleccion_local"}, inplace=True)

partidos = partidos.merge(teams[["team_id", "team_name"]], left_on="away_team_id", right_on="team_id", how="left")
partidos.rename(columns={"team_name":"seleccion_visitante"}, inplace=True)

#añadimos si hubo prórroga o no en el partido:
def prorroga(fila):
    if fila["result_type"] == "Regular":
        return "No"
    else:
        return "Sí"

partidos["prorroga"] = partidos.apply(prorroga, axis=1)

#ponemos en 0 los penaltis de los partidos que no hayan llegado a penaltis (rellenamos nulos)
partidos["home_penalty_score"] = partidos["home_penalty_score"].fillna(0)
partidos["away_penalty_score"] = partidos["away_penalty_score"].fillna(0)


#añadimos a partidos el nombre del árbitro:
ruta_referee = os.path.join(carpeta, "index_referees.csv")
referee = pd.read_csv(ruta_referee, sep=";")

partidos = partidos.merge(referee[["referee_id", "name"]], on="referee_id", how="left")
partidos = partidos.drop(columns="referee_id")
partidos.rename(columns={"name":"arbitro_partido"}, inplace=True)

#eliminamos las columnas que no se piden y renombramos las columnas:
partidos = partidos.drop(columns=["venue_id", "stage_id", "kickoff_time_utc",'home_team_id', 'away_team_id', 'status', 'result_type',
'home_xg', 'away_xg', 'player_of_the_match_id', 'capacidad_estadio_pct', 'clima', 'team_id_x', 'team_id_y'])
partidos.rename(columns={"match_id":"index_partido", "date":"fecha_partido", "stage_name":"ronda", "stadium_name":"estadio", "city":"ciudad_partido", "country":"pais_partido", "home_score":"marcador_local", "away_score":"marcador_visitante", "home_penalty_score":"penalty_local", "away_penalty_score":"penalty_visitante"}, inplace=True)

partidos = partidos.set_index("index_partido")




#JUGADORES
ruta_j = os.path.join(carpeta, "2026player_stats.csv")
jugadores = pd.read_csv(ruta_j, sep=";")
copia_jugadores = jugadores.copy() #para utilizarlo en "eventos"


#añadimos el nombre de la selección y eliminamos el id:
jugadores = jugadores.merge(teams[["team_id", "team_name"]], on="team_id", how="left")
jugadores.rename(columns={"team_name":"seleccion_nacional"}, inplace=True)


#añadimos su club y su valor en el mercado:
ruta_squads = os.path.join(carpeta, "2026squads_and_players.csv")
squads = pd.read_csv(ruta_squads, sep=";")
jugadores = jugadores.merge(squads[["player_name", "club_team","market_value_eur", "caps"]], on="player_name", how="left")
jugadores.rename(columns={"club_team":"club_jugador", "market_value_eur": "valor_mercado", "caps": "partidos_seleccion", 'player_name': "nombre_jugador", 'position': "posicion", 'matches_played':"partidos_jugados", 'minutes_played':"minutos_jugados", 'goals':"goles",'assists': "asistencias", 'shots':"tiros", 'yellow_cards':"tarjetas_amarillas", 'red_cards':"tarjetas_rojas", 'saves':"paradas",'goals_conceded': "goles_concedidos", 'average_rating':"calificacion_media"}, inplace=True)
jugadores.drop(columns=["player_id","team_id","matches_started","shots_on_target", "penalty_goals", "own_goals", "clean_sheets", "Unnamed: 18"], inplace=True)

jugadores = jugadores.set_index("nombre_jugador")


#EVENTOS
ruta_eventos = os.path.join(carpeta, "2026match_register.csv")
eventos = pd.read_csv(ruta_eventos, sep=";")

eventos = eventos.merge(copia_jugadores[["player_id", "player_name"]], on="player_id", how="left")
eventos = eventos.merge(teams[["team_id", "team_name"]], on="team_id", how="left")
eventos.drop(columns=["player_id", "team_id"], inplace=True)
eventos.rename(columns={"team_name":"seleccion_evento", "player_name": "nombre_jugador", "minute": "minuto_evento", "event_id": "index_evento", "match_id": "index_partido", "event_type": "tipo_evento"}, inplace=True)

eventos = eventos.set_index("index_evento")


#APARTADO 3

#PARTIDOS:
#cambios de nombres y limpieza de penaltis
#Los valores negativos se sustituyen por 0, los positivos se dividen entre 10

partidos.loc[partidos["penalty_local"] < 0, "penalty_local"] = 0
partidos.loc[partidos["penalty_visitante"] < 0, "penalty_visitante"] = 0

partidos.loc[partidos["penalty_local"] > 0, "penalty_local"] = (partidos.loc[partidos["penalty_local"] > 0, "penalty_local"] / 10)
partidos.loc[partidos["penalty_visitante"] > 0, "penalty_visitante"] = (partidos.loc[partidos["penalty_visitante"] > 0, "penalty_visitante"] / 10)

# Convertimos a enteros
partidos["penalty_local"] = partidos["penalty_local"].astype(int)
partidos["penalty_visitante"] = partidos["penalty_visitante"].astype(int)


#JUGADORES:
#Convertimos el valor del mercado en millones de euros:
jugadores["valor_mercado"] = jugadores["valor_mercado"] * 1_000_000

#Convertimos a enteros las columnas necesarias:
convertir = ["goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas","paradas", "goles_concedidos", "partidos_seleccion", "valor_mercado"]
jugadores[convertir] = jugadores[convertir].fillna(0)
jugadores[convertir] = jugadores[convertir].astype(int)


#EVENTOS:
eventos[["index_partido", "minuto_evento"]] = eventos[["index_partido", "minuto_evento"]].fillna(0)
eventos[["index_partido", "minuto_evento"]] = eventos[["index_partido", "minuto_evento"]].astype(int)


#APARTADO 4
#Limpieza de partidos, jugadores y eventos
#Comprobación y trato de nulos, comprobación y eliminación 
# de duplicados y Valores anómalos


print("\n" + "=" * 70)
print("VALORES NULOS")
print("=" * 70)

print("\nPARTIDOS:")
print(partidos.isnull().sum())

print("\nJUGADORES:")
print(jugadores.isnull().sum())

print("\nEVENTOS:")
print(eventos.isnull().sum())

#Duplicados
print("\n" + "=" * 70)
print("VALORES DUPLICADOS")
print("=" * 70)

print("Duplicados en partidos:", partidos.duplicated().sum())
print("Duplicados en jugadores:", jugadores.duplicated().sum())
print("Duplicados en eventos:", eventos.duplicated().sum())

# Hay que tener en cuenta los nombres de jugadores repetidos 
print("Jugadores con nombres repetidos:", jugadores.index.duplicated().sum())

partidos = partidos.drop_duplicates()
jugadores = jugadores.drop_duplicates()
eventos = eventos.drop_duplicates()

#Comprobamos los valores que se encuentran lejos del común
# estos valores influyen negativamente a la hora de hacer la media
#y demás medidas estadísticas

print("\n" + "=" * 70)
print("ANÁLISIS DE VALORES ANÓMALOS")
print("=" * 70)

print("\nPARTIDOS:")
print(partidos.describe())

print("\nJUGADORES:")
print(jugadores.describe())

print("\nEVENTOS:")
print(eventos.describe())

#En eventos hay anomalos, se lidiara con ellos en el 
#proximo apartado

# con este histograma podemos comprobar penaltis
plt.figure(figsize=(8, 5))

plt.hist(partidos["penalty_local"], bins=10, alpha=0.7, label="Local")
plt.hist(partidos["penalty_visitante"], bins=10, alpha=0.7, label="Visitante")

plt.xlabel("Penaltis")
plt.ylabel("Número de partidos")
plt.title("Distribución de penaltis por partido")
plt.legend()
plt.grid(axis="y", alpha=0.3)

plt.show()

# Además hay que tener en cuenta la posibilidad de valores negativos
# en partidos ya se han cambiado previamente
print("\nValores negativos en jugadores:")
print("Minutos negativos:", (jugadores["minutos_jugados"] < 0).sum())
print("Goles negativos:", (jugadores["goles"] < 0).sum())
print("Asistencias negativas:", (jugadores["asistencias"] < 0).sum())
print("Tiros negativos:", (jugadores["tiros"] < 0).sum())

#como dice la salida en jugadores no hay negativos, veamos en eventos
print("\nValores negativos en EVENTOS:")
print("Minuto:", (eventos["minuto_evento"] < 0).sum())

#como hay negativos se modifican por 0
eventos.loc[eventos["minuto_evento"] < 0, "minuto_evento"] = 0



#APARTADO 5
#Se buscan y cambian los minutos anomalos y se une la variable Review VAR con VAR Review

print("Tipos de evento:")
print(eventos["tipo_evento"].value_counts())

print("\nMinutos anómalos:")
print(eventos[(eventos["minuto_evento"] < 0) | (eventos["minuto_evento"] > 120)])

print("\nEventos con minuto 999:")
print(eventos[eventos["minuto_evento"] == 999])

print("\nEventos con minuto -45:")
print(eventos[eventos["minuto_evento"] == -45])

eventos.loc[(eventos["minuto_evento"] <= 0) | (eventos["minuto_evento"] > 120),"minuto_evento"] = np.nan
eventos["tipo_evento"] = eventos["tipo_evento"].replace("Review VAR", "VAR Review")



#APARTADO 6
# Determinamos los distintos tipos de expresión de la fecha en partidos y ponemos todo en el mismo formato:

def convertir_fecha(fila):
    fecha = str(fila["fecha_partido"])
    traduccion_meses = {"junio": "06", "julio": "07", "jun": "06", "jul": "07", "Jun": "06", "Jul": "07", "June": "06", "July": "07"}
    
    if re.fullmatch(r"(0[1-9]|[12][0-9]|3[01])/(0[1-9]|1[0-2])/\d{4}", fecha): #dia/mes/año
       return fecha
    
    elif re.fullmatch(r"(0[1-9]|1[0-2])/(0[1-9]|[12][0-9]|3[01])/\d{4}", fecha): #mes/día/año
        lista = fecha.split("/")
        return lista[1] + "/" + lista[0] + "/" + lista[2]

    elif re.fullmatch(r"\d{1,2} [A-Za-z]+ \d{4}", fecha): # day Month 2026
        lista = fecha.split()
        lista[1] = traduccion_meses[lista[1]]
        return lista[0] + "/" + lista[1] + "/" + lista[2]

    elif re.fullmatch(r"[A-Za-z]+ \d{1,2}, \d{4}", fecha): # Month day, 2026
        lista = fecha.split()
        lista[0] = traduccion_meses[lista[0]]
        dia = lista[1][:-1]
        return dia + "/" + lista[0] + "/" + lista[2]

    elif re.fullmatch(r"\d{1,2}-[A-Za-z]{3}-\d{2}", fecha): # día-mes(acortado)-26
        lista = fecha.split("-")
        lista[1] = traduccion_meses[lista[1]]
        return lista[0] + "/" + lista[1] + "/" + "20" + lista[2] 

    elif re.fullmatch(r"\d{4}-\d{2}-\d{2}T.*Z", fecha):# 2026-mes-diaTxx:xx:xxZ
        fuera_hora = fecha.split("T")
        lista = fuera_hora[0].split("-")
        return lista[2] + "/" + lista[1] + "/" + lista[0]

    elif re.fullmatch(r"\d{1,2}\.\d{2}\.\d{4}", fecha): # dia.mes.2026
        lista = fecha.split(".")
        return lista[0] + "/" + lista[1] + "/" + lista[2]

    elif re.fullmatch(r"[A-Za-z]{3} \d{1,2} \d{4}", fecha): # Mes (acortado) día 2026
        lista = fecha.split()
        lista[0] = traduccion_meses[lista[0]]
        return lista[1] + "/" + lista[0] + "/" + lista[2]
    
    elif re.fullmatch(r"\d{8}", fecha): # 2026díames
        return fecha[5:7] + "/" + fecha[7:] + "/" + fecha[:5]

    elif re.fullmatch(r"\d{1,2} de [A-Za-z]+ de \d{4}", fecha): # día de mes de 2026
        lista = fecha.split()
        if len(lista[0]) == 1:
            lista[0] = "0" + lista[0]
        lista[2] = traduccion_meses[lista[2]]
        return lista[0] + "/" + lista[2] + "/" + lista[4]
     
    elif re.fullmatch(r"\d{2}-\d{2}-\d{4}", fecha): # mes-día-2026
        lista = fecha.split("-")
        return lista[1] + "/" + lista[0] + "/" + lista[2]

partidos["fecha_partido"] = partidos.apply(convertir_fecha, axis=1)
print(partidos["fecha_partido"])

#APARTADO 7 - IMPUTACIÓN:
#Valor del mercado: Imputación por la media
jugadores.loc[(jugadores["valor_mercado"] <= 0),"valor_mercado"] = np.nan

medias_vm = jugadores.groupby("seleccion_nacional", as_index=False)["valor_mercado"].mean()
medias_vm = medias_vm.rename(columns={"valor_mercado": "media_seleccion"})
jugadores = jugadores.merge(medias_vm[["seleccion_nacional", "media_seleccion"]], on="seleccion_nacional", how="left")
jugadores["valor_mercado"] = jugadores["valor_mercado"].fillna(jugadores["media_seleccion"])
jugadores = jugadores.drop(columns="media_seleccion")


#Calificación media: Imputación por regresión
porteros = jugadores["posicion"] == "GK"
campo = jugadores["posicion"] != "GK"

#Primero los porteros:
col_porteros = ["tarjetas_amarillas","tarjetas_rojas", "paradas", "goles_concedidos"]
porteros_no_nulos = jugadores[porteros & jugadores["calificacion_media"].notna()]
modelo_porteros = LinearRegression() #creamos el modelo
modelo_porteros.fit(porteros_no_nulos[col_porteros],porteros_no_nulos["calificacion_media"]) #entrenamos el modelo
nulos_porteros = porteros & jugadores["calificacion_media"].isna()
jugadores.loc[nulos_porteros, "calificacion_media"] = modelo_porteros.predict(jugadores.loc[nulos_porteros, col_porteros])

#Después los jugadores del campo:
col_campo = ["tarjetas_amarillas","tarjetas_rojas", "goles", "asistencias"]
campo_no_nulos = jugadores[campo & jugadores["calificacion_media"].notna()]
modelo_campo = LinearRegression() 
modelo_campo.fit(campo_no_nulos[col_campo], campo_no_nulos["calificacion_media"]) 
nulos_campo = campo & jugadores["calificacion_media"].isna()
jugadores.loc[nulos_campo, "calificacion_media"] = modelo_campo.predict(jugadores.loc[nulos_campo, col_campo])

#Minuto_evento: Imputación por interpolación
eventos = eventos.sort_values(["index_partido", "index_evento"]) #ordenamos los eventos por partido y dentro de ellos por minuto

def interpolar(serie):
    return serie.interpolate()

eventos["minuto_evento"] = (eventos.groupby("index_partido")["minuto_evento"].transform(interpolar))