import glob
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# Asegura que Python busque los archivos en la misma carpeta donde está este script
os.chdir(os.path.dirname(os.path.abspath(__file__)))

REGION = "Ica"
CARPETA = "ica"

# 1. EXTRACT & TRANSFORM: CLIMA (SENAMHI)
archivos = glob.glob(f"data_{CARPETA}/*.csv")
print("Estaciones encontradas en Ica:", len(archivos))

lista_clima = []

for archivo in archivos:
    df = pd.read_csv(archivo)

    # Limpieza: los textos "S/D" se convierten en NaN (vacío) para poder promediar
    df["TEMPERATURA (°C)"] = pd.to_numeric(
        df["TEMPERATURA (°C)"], errors="coerce"
    )
    df["PRECIPITACIÓN (mm/h)"] = pd.to_numeric(
        df["PRECIPITACIÓN (mm/h)"], errors="coerce"
    )

    # Extraemos año y mes de la columna FECHA
    df["FECHA"] = pd.to_datetime(df["FECHA"], format="%d/%m/%Y")
    df["anio"] = df["FECHA"].dt.year
    df["mes"] = df["FECHA"].dt.month

    # Agrupamos por mes: promedio de temperatura y suma total de lluvia
    resumen = (
        df.groupby(["anio", "mes"])
        .agg({"TEMPERATURA (°C)": "mean", "PRECIPITACIÓN (mm/h)": "sum"})
        .reset_index()
    )
    resumen.columns = ["anio", "mes", "temperatura", "lluvia_mm"]

    lista_clima.append(resumen)

# Unimos todas las estaciones de Ica en un solo promedio mensual departamental
clima = pd.concat(lista_clima)
clima = clima.groupby(["anio", "mes"]).mean().reset_index()


# 2. EXTRACT & TRANSFORM: ÍNDICE EL NIÑO (ICEN)
icen = pd.read_csv(
    "ICEN.txt", sep=r"\s+", comment="%", names=["anio", "mes", "icen"]
)
icen = icen[icen["anio"] == 2026]


# 3. EXTRACT & TRANSFORM: TURISMO (ARRIBOS)
hospedajes = pd.read_csv("datos-completos-turismo-ocupabilidad.csv", sep=";")
ica = hospedajes[hospedajes["DES_DEPA"] == "Ica"]

# Comparamos cada mes de 2026 contra el mismo mes de 2025 (controla la estacionalidad)
t2025 = ica[ica["anio"] == 2025][["mes", "N_ARRIMES", "N_ARRIMESEXT"]]
t2025.columns = ["mes", "total_2025", "extranjeros_2025"]

t2026 = ica[ica["anio"] == 2026][["mes", "N_ARRIMES", "N_ARRIMESEXT"]]
t2026.columns = ["mes", "total_2026", "extranjeros_2026"]

turismo = pd.merge(t2025, t2026, on="mes")

# Cálculo de variación porcentual (%)
turismo["cambio_total_%"] = (
    (turismo["total_2026"] - turismo["total_2025"]) / turismo["total_2025"] * 100
)
turismo["cambio_extranjeros_%"] = (
    (turismo["extranjeros_2026"] - turismo["extranjeros_2025"])
    / turismo["extranjeros_2025"]
    * 100
)


# 4. INTEGRACIÓN DE TABLAS (JOIN / MERGE)
datos = pd.merge(clima, icen, on=["anio", "mes"])
datos = pd.merge(datos, turismo, on="mes")

print("\n--- RESUMEN MENSUAL ICA 2026 ---")
print("Meses analizados:", len(datos))
print(
    datos[[
        "mes",
        "temperatura",
        "lluvia_mm",
        "icen",
        "cambio_total_%",
        "cambio_extranjeros_%",
    ]].round(1)
)


# 5. ANÁLISIS DE CORRELACIÓN DE PEARSON
print("\n--- CORRELACIONES (de -1 a +1) ---")
print(
    "ICEN vs cambio de turistas totales:",
    round(datos["icen"].corr(datos["cambio_total_%"]), 2),
)
print(
    "ICEN vs cambio de turistas extranjeros:",
    round(datos["icen"].corr(datos["cambio_extranjeros_%"]), 2),
)
print("ICEN vs lluvia:", round(datos["icen"].corr(datos["lluvia_mm"]), 2))
print(
    "Lluvia vs cambio de turistas totales:",
    round(datos["lluvia_mm"].corr(datos["cambio_total_%"]), 2),
)
print(
    "Lluvia vs cambio de turistas extranjeros:",
    round(datos["lluvia_mm"].corr(datos["cambio_extranjeros_%"]), 2),
)


# 6. VISUALIZACIÓN (MATPLOTLIB)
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
# plt.show()

# 7. LOAD: EXPORTAR PARA EL DASHBOARD
datos["region"] = REGION
datos.to_csv(f"resultado_{CARPETA}_2026.csv", index=False)
print(f"\n¡Éxito! Se crearon: resultado_{CARPETA}_2026.csv y grafico_{CARPETA}_2026.png")