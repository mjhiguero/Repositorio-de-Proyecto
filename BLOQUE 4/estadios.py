import pandas as pd

# Leer los partidos
partidos = pd.read_excel("partidosWC26.xlsx")

# Seleccionar las columnas necesarias
estadios = partidos[["estadio", "ciudad_partido", "pais_partido"]]

# Eliminar estadios repetidos
estadios = estadios.drop_duplicates()

# Cambiar nombres de columnas
estadios = estadios.rename(columns={"estadio": "Estadio", "ciudad_partido": "Ciudad", "pais_partido": "Pais"})

# Normalizar los países
estadios["Pais"] = estadios["Pais"].str.strip().str.upper()

# Sustituir los códigos por nombres completos
estadios["Pais"] = estadios["Pais"].replace({"USA": "United States", "MEX": "Mexico", "CAN": "Canada"})



# Guardar el resultado
estadios.to_excel("estadios.xlsx", index=False)
print(estadios)
print("Número de estadios:", len(estadios))