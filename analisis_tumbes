import glob
import os
import matplotlib.pyplot as plt
import pandas as pd

REGION = "Tumbes"
CARPETA = "tumbes"

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 1. CLIMA
archivos = glob.glob(f"data_{CARPETA}/*.csv")
print("Archivos de clima encontrados:", len(archivos))
if not archivos:
    raise SystemExit(f"Falta poner los CSV de clima en la carpeta data_{CARPETA}")

lista_clima = []
for archivo in archivos:
    df = pd.read_csv(archivo)
    df["TEMPERATURA (°C)"] = pd.to_numeric(df["TEMPERATURA (°C)"], errors="coerce")
    df["PRECIPITACIÓN (mm/h)"] = pd.to_numeric(df["PRECIPITACIÓN (mm/h)"], errors="coerce")
    df["FECHA"] = pd.to_datetime(df["FECHA"], format="%d/%m/%Y")
    df["anio"] = df["FECHA"].dt.year
    df["mes"] = df["FECHA"].dt.month

    resumen = df.groupby(["anio", "mes"]).agg({
        "TEMPERATURA (°C)": "mean",
        "PRECIPITACIÓN (mm/h)": "sum"
    }).reset_index()
    resumen.columns = ["anio", "mes", "temperatura", "lluvia_mm"]
    lista_clima.append(resumen)

clima = pd.concat(lista_clima).groupby(["anio", "mes"]).mean().reset_index()

# 2. ICEN
icen = pd.read_csv("ICEN.txt", sep=r"\s+", comment="%", names=["anio", "mes", "icen"])
icen = icen[icen["anio"] == 2026]

# 3. TURISMO
hospedajes = pd.read_csv("datos-completos-turismo-ocupabilidad.csv", sep=";")
region = hospedajes[hospedajes["DES_DEPA"] == REGION]

t2025 = region[region["anio"] == 2025][["mes", "N_ARRIMES", "N_ARRIMESEXT"]]
t2025.columns = ["mes", "total_2025", "extranjeros_2025"]
t2026 = region[region["anio"] == 2026][["mes", "N_ARRIMES", "N_ARRIMESEXT"]]
t2026.columns = ["mes", "total_2026", "extranjeros_2026"]

turismo = pd.merge(t2025, t2026, on="mes")
turismo["cambio_total_%"] = (turismo["total_2026"] / turismo["total_2025"] - 1) * 100
turismo["cambio_extranjeros_%"] = (turismo["extranjeros_2026"] / turismo["extranjeros_2025"] - 1) * 100

# 4. UNIR TODO
datos = pd.merge(clima, icen, on=["anio", "mes"])
datos = pd.merge(datos, turismo, on="mes")
datos["region"] = REGION

print("Meses analizados:", len(datos))
print(datos[["mes", "temperatura", "lluvia_mm", "icen", "cambio_total_%", "cambio_extranjeros_%"]].round(1))

# 5. CORRELACIONES
for x, y in [
    ("icen", "cambio_total_%"),
    ("icen", "cambio_extranjeros_%"),
    ("icen", "lluvia_mm"),
    ("lluvia_mm", "cambio_total_%"),
    ("lluvia_mm", "cambio_extranjeros_%"),
]:
    print(f"{x} vs {y}: {datos[x].corr(datos[y]):.2f}")

# 6. GUARDAR CSV Y GRÁFICO
datos.to_csv(f"resultado_{CARPETA}_2026.csv", index=False)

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