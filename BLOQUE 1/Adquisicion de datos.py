import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression
import os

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
    print("\nDescripcion ç:")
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

# En este apartado se construirán los tres DataFrames
# definitivos a partir de los datasets originales.
# Las columnas definitivas se añadirán en los siguientes pasos
# siguiendo exactamente las indicaciones del enunciado.