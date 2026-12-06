import pandas as pd

# Leer los dos Excel
partidos = pd.read_excel("partidosWC26.xlsx")
estadios = pd.read_excel("estadios_coordenadas.xlsx")

# Limpiar los nombres de los estadios
partidos["estadio"] = partidos["estadio"].str.strip()
estadios["Estadio"] = estadios["Estadio"].str.strip()

# Unir los partidos con las coordenadas
datos = partidos.merge(
    estadios,
    left_on="estadio",
    right_on="Estadio"
)

# Mostrar el resultado
print(datos.head())
print("\nNúmero de partidos:", len(datos))
print("Número de estadios:", datos["Estadio"].nunique())


# Calcular los goles de cada partido
datos["Goles"] = (
    datos["marcador_local"] + datos["marcador_visitante"]
)

# Agrupar los partidos por estadio
resumen = datos.groupby(
    ["Estadio", "Ciudad", "Pais", "Latitud", "Longitud"]
).agg(
    Partidos=("index_partido", "count"),
    Goles=("Goles", "sum")
).reset_index()

# Mostrar el resumen
print("\nResumen por estadio:")
print(resumen)

print("\nTotal de partidos:", resumen["Partidos"].sum())
print("Total de goles:", resumen["Goles"].sum())

import plotly.express as px

# Crear el mapa
fig = px.scatter_map(
    resumen,
    lat="Latitud",
    lon="Longitud",
    size="Partidos",
    color="Goles",
    hover_name="Estadio",
    hover_data=["Ciudad", "Pais", "Partidos", "Goles"],
    zoom=2.5,
    map_style="open-street-map",
    title="Estadios del Mundial 2026"
)

# Mostrar el mapa
fig.show()
