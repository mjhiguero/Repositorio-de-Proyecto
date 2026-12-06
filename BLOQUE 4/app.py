import pandas as pd
import plotly.express as px
import streamlit as st

# Configuración de la página
st.set_page_config(
    page_title="Mundial 2026",
    layout="wide"
)

st.title("Estadios del Mundial 2026")
st.write("Visualización de los partidos y goles por estadio")

# Leer los Excel
partidos = pd.read_excel("partidosWC26.xlsx")
estadios = pd.read_excel("estadios_coordenadas.xlsx")

# Limpiar los nombres
partidos["estadio"] = partidos["estadio"].str.strip()
estadios["Estadio"] = estadios["Estadio"].str.strip()
partidos["ronda"] = partidos["ronda"].str.strip()

# Unir los datos
datos = partidos.merge(
    estadios,
    left_on="estadio",
    right_on="Estadio"
)

# Crear el selector de rondas
rondas = ["Todas"] + sorted(datos["ronda"].dropna().unique())

ronda_seleccionada = st.selectbox(
    "Selecciona una ronda:",
    rondas
)

# Filtrar los partidos según la ronda
if ronda_seleccionada == "Todas":
    datos_filtrados = datos.copy()
else:
    datos_filtrados = datos[
        datos["ronda"] == ronda_seleccionada
    ].copy()

# Calcular los goles de cada partido
datos_filtrados["Goles"] = (
    datos_filtrados["marcador_local"] +
    datos_filtrados["marcador_visitante"]
)

# Agrupar los partidos por estadio
resumen = datos_filtrados.groupby(
    ["Estadio", "Ciudad", "Pais", "Latitud", "Longitud"]
).agg(
    Partidos=("index_partido", "count"),
    Goles=("Goles", "sum")
).reset_index()

# Eliminar estadios sin coordenadas
resumen = resumen.dropna(
    subset=["Latitud", "Longitud"]
)

# Mostrar el resumen
st.subheader("Estadísticas por estadio")

st.write("Ronda seleccionada:", ronda_seleccionada)

col1, col2 = st.columns(2)

col1.metric(
    "Partidos jugados",
    int(resumen["Partidos"].sum())
)

col2.metric(
    "Goles marcados",
    int(resumen["Goles"].sum())
)

# Crear el mapa
fig = px.scatter_map(
    resumen,
    lat="Latitud",
    lon="Longitud",
    size="Partidos",
    color="Goles",
    hover_name="Estadio",
    hover_data=[
        "Ciudad",
        "Pais",
        "Partidos",
        "Goles"
    ],
    zoom=2.5,
    map_style="open-street-map",
    title="Estadios del Mundial 2026"
)

# Mostrar el mapa
st.plotly_chart(
    fig,
    use_container_width=True
)