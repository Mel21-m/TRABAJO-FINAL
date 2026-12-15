import glob
import pandas as pd
import matplotlib.pyplot as plt
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

REGION = "La Libertad"
CARPETA = "libertad"

# 1. CLIMA (CSV por hora de SENAMHI -> una fila por mes)

archivos = glob.glob(f"data_{CARPETA}/*.csv")
print("Estaciones encontradas:", len(archivos))

lista_clima = []

for archivo in archivos:
    df = pd.read_csv(archivo)

    # "S/D" (sin dato) pasan a NaN y pandas los ignora
    df["TEMPERATURA (°C)"] = pd.to_numeric(df["TEMPERATURA (°C)"], errors="coerce")
    df["PRECIPITACIÓN (mm/h)"] = pd.to_numeric(df["PRECIPITACIÓN (mm/h)"], errors="coerce")

    df["FECHA"] = pd.to_datetime(df["FECHA"], format="%d/%m/%Y")
    df["anio"] = df["FECHA"].dt.year
    df["mes"] = df["FECHA"].dt.month

    # temperatura = promedio del mes, lluvia = suma del mes
    resumen = df.groupby(["anio", "mes"]).agg({
        "TEMPERATURA (°C)": "mean",
        "PRECIPITACIÓN (mm/h)": "sum"
    }).reset_index()
    resumen.columns = ["anio", "mes", "temperatura", "lluvia_mm"]

    lista_clima.append(resumen)

# juntar todas las estaciones y sacar el promedio de cada mes
clima = pd.concat(lista_clima)
clima = clima.groupby(["anio", "mes"]).mean().reset_index()


# 2. ICEN (índice oficial de El Niño)

# Las líneas que empiezan con % son comentarios del archivo
icen = pd.read_csv("ICEN.txt", sep=r"\s+", comment="%", names=["anio", "mes", "icen"])
icen = icen[icen["anio"] == 2026]

# 3. TURISMO (arribos a hospedajes de Cusco)

hospedajes = pd.read_csv("datos-completos-turismo-ocupabilidad.csv", sep=";")
region = hospedajes[hospedajes["DES_DEPA"] == REGION]

# Separar 2025 y 2026. Comparar cada mes de 2026 con el mismo mes de 2025
# porque el turismo cambia por temporada (agosto siempre es alto).
t2025 = region[region["anio"] == 2025][["mes", "N_ARRIMES", "N_ARRIMESEXT"]]
t2025.columns = ["mes", "total_2025", "extranjeros_2025"]

t2026 = region[region["anio"] == 2026][["mes", "N_ARRIMES", "N_ARRIMESEXT"]]
t2026.columns = ["mes", "total_2026", "extranjeros_2026"]

turismo = pd.merge(t2025, t2026, on="mes")

# Cambio porcentual respecto a 2025
turismo["cambio_total_%"] = (turismo["total_2026"] - turismo["total_2025"]) / turismo["total_2025"] * 100
turismo["cambio_extranjeros_%"] = (turismo["extranjeros_2026"] - turismo["extranjeros_2025"]) / turismo["extranjeros_2025"] * 100


# 4. UNIR TODO (por mes)

datos = pd.merge(clima, icen, on=["anio", "mes"])
datos = pd.merge(datos, turismo, on="mes")

print("Meses analizados:", len(datos))
print(datos[["mes", "temperatura", "lluvia_mm", "icen", "cambio_total_%", "cambio_extranjeros_%"]].round(1))


# 5. CORRELACIONES (de -1 a 1, cerca de 0 = casi sin relación)

print("\nICEN vs cambio de turistas totales:", round(datos["icen"].corr(datos["cambio_total_%"]), 2))
print("ICEN vs cambio de turistas extranjeros:", round(datos["icen"].corr(datos["cambio_extranjeros_%"]), 2))
print("ICEN vs lluvia:", round(datos["icen"].corr(datos["lluvia_mm"]), 2))
print("Lluvia vs cambio de turistas totales:", round(datos["lluvia_mm"].corr(datos["cambio_total_%"]), 2))
print("Lluvia vs cambio de turistas extranjeros:", round(datos["lluvia_mm"].corr(datos["cambio_extranjeros_%"]), 2))


# 6. GRÁFICO

plt.figure(figsize=(8, 9))

plt.subplot(3, 1, 1)
plt.plot(datos["mes"], datos["icen"], marker="o", color="red")
plt.title(f"El Niño, lluvia y turismo en {REGION} - 2026")
plt.ylabel("ICEN")

plt.subplot(3, 1, 2)
plt.bar(datos["mes"], datos["lluvia_mm"], color="steelblue")
plt.ylabel("Lluvia (mm)")

plt.subplot(3, 1, 3)
plt.plot(datos["mes"], datos["cambio_total_%"], marker="o", color="green")
plt.axhline(0, color="gray", linestyle="--")
plt.ylabel("Turistas vs 2025 (%)")
plt.xlabel("Mes de 2026")

plt.tight_layout()
plt.savefig(f"grafico_{CARPETA}_2026.png")
plt.show()


# 7. GUARDAR

datos.to_csv(f"resultado_{CARPETA}_2026.csv", index=False)
print(f"\nListo: resultado_{CARPETA}_2026.csv y grafico_{CARPETA}_2026.png")


datos["region"] = REGION
datos.to_csv(f"resultado_{CARPETA}_2026.csv", index=False)