import pandas as pd
import requests
import time

import os

if os.path.exists("estadios_coordenadas.xlsx"):
    estadios = pd.read_excel("estadios_coordenadas.xlsx")
else:
    estadios = pd.read_excel("estadios.xlsx")
    estadios["Latitud"] = None
    estadios["Longitud"] = None

# URL de OpenStreetMap
url = "https://nominatim.openstreetmap.org/search"

# Identificación del programa
cabeceras = { "User-Agent": "ProyectoMundial2026/1.0"}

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
# Recorrer todos los estadios
for indice, fila in estadios.iterrows():

    # Si ya tiene coordenadas, no repetir la búsqueda
    if pd.notna(fila["Latitud"]) and pd.notna(fila["Longitud"]):
        continue

    busqueda = nombres_busqueda[fila["Estadio"]]

    parametros = {
        "q": busqueda,
        "format": "json",
        "limit": 1
    }

    respuesta = requests.get(
        url,
        params=parametros,
        headers=cabeceras
    )

    datos = respuesta.json()

    if len(datos) > 0:
        estadios.at[indice, "Latitud"] = float(datos[0]["lat"])
        estadios.at[indice, "Longitud"] = float(datos[0]["lon"])

        print("Encontrado:", fila["Estadio"])

    else:
        if fila["Estadio"] == "Kansas City Stadium (Arrowhead Stadium)":

            url_lookup = "https://nominatim.openstreetmap.org/lookup"

            parametros_lookup = {
                "osm_ids": "W65960012",
                "format": "json"
            }

            respuesta = requests.get(
                url_lookup,
                params=parametros_lookup,
                headers=cabeceras
            )

            datos = respuesta.json()

            if len(datos) > 0:
                estadios.at[indice, "Latitud"] = float(datos[0]["lat"])
                estadios.at[indice, "Longitud"] = float(datos[0]["lon"])
                print("Encontrado:", fila["Estadio"])
            else:
                print("No encontrado:", fila["Estadio"])

    

    time.sleep(1)


# Guardar el resultado
estadios.to_excel("estadios_coordenadas.xlsx", index=False)

print("\nCoordenadas guardadas correctamente")
print(estadios)
print("\nEstadios sin coordenadas:")
print(estadios[estadios["Latitud"].isna()])

print("\nTotal de estadios:", len(estadios))
print("Estadios con coordenadas:", estadios["Latitud"].notna().sum())