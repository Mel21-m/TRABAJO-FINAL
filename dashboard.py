import glob
import os
import pandas as pd
import os
import streamlit as st

st.set_page_config(page_title="El Niño y turismo", layout="wide")
st.title("El Fenómeno del Niño y el turismo en el Perú - 2026")

# buscar los CSV junto a este archivo (funciona local y en Streamlit Cloud)
carpeta = os.path.dirname(os.path.abspath(__file__))
archivos = glob.glob(os.path.join(carpeta, "resultado_*_2026.csv"))
if not archivos:
    st.error("No encontré archivos resultado_*_2026.csv en esta carpeta.")
    st.stop()

# la región se saca del nombre del archivo: resultado_la_libertad_2026.csv -> La Libertad
lista = []
for f in archivos:
    df = pd.read_csv(f)
    nombre = os.path.basename(f).replace("resultado_", "").replace("_2026.csv", "")
    df["region"] = nombre.replace("_", " ").title()
    lista.append(df)
datos = pd.concat(lista, ignore_index=True)

lista = []
for f in archivos:
    df = pd.read_csv(f)
    nombre = os.path.basename(f).replace("resultado_", "").replace("_2026.csv", "")
    df["region"] = nombre.replace("_", " ").title()
    lista.append(df)
datos = pd.concat(lista, ignore_index=True)

# Selector de región
region = st.sidebar.selectbox("Región", sorted(datos["region"].unique()))
d = datos[datos["region"] == region].sort_values("mes")

# Indicadores (acumulado de los meses analizados)
total_2026 = d["total_2026"].sum()
cambio = (total_2026 / d["total_2025"].sum() - 1) * 100

c1, c2, c3 = st.columns(3)
c1.metric("Arribos 2026", f"{total_2026:,.0f}", f"{cambio:.1f}% vs 2025")
c2.metric("ICEN último mes", f"{d['icen'].iloc[-1]:.2f}")
c3.metric("Lluvia acumulada", f"{d['lluvia_mm'].sum():.0f} mm")

# Gráficos
d = d.set_index("mes")

izq, der = st.columns(2)
izq.subheader("Índice ICEN")
izq.line_chart(d["icen"])
der.subheader("Lluvia mensual (mm)")
der.bar_chart(d["lluvia_mm"])

st.subheader("Arribos por mes: 2025 vs 2026")
st.line_chart(d[["total_2025", "total_2026"]])

st.subheader("Cambio de turistas respecto a 2025 (%)")
st.bar_chart(d[["cambio_total_%", "cambio_extranjeros_%"]], stack=False)

# Comparación entre regiones
st.subheader("Comparación entre regiones (cambio total %)")
st.line_chart(datos.pivot_table(index="mes", columns="region", values="cambio_total_%"))