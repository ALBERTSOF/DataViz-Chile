# Solemne II - Taller Programación II
# Integrantes: Estrellita Castillo y Raúl Nodarse
# Tema: animales publicados en adopción en Chile
# API: https://huachitos.cl/docs
# Para ejecutar: py -m streamlit run app.py

import requests
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

URL = "https://huachitos.cl/api/animales"
COLOR = "#1F6F8B"
ORDEN_EDAD = ["Menos de 1 año", "1 a 3 años", "4 a 7 años", "8 años o más",
              "Sin información"]


# ---------- 1. Consulta a la API ----------
@st.cache_data(ttl=3600)  # guarda los datos por una hora
def obtener_datos():
    animales = []
    pagina = 1
    ultima = 1
    # La API entrega 100 animales por página, por eso usamos un ciclo
    while pagina <= ultima:
        respuesta = requests.get(URL, params={"page": pagina}, timeout=20)
        respuesta.raise_for_status()
        datos = respuesta.json()
        animales = animales + datos["data"]
        ultima = datos["meta"]["last_page"]
        pagina = pagina + 1
    return pd.DataFrame(animales)


# ---------- 2. Procesamiento de los datos ----------
def edad_en_anios(texto):
    # La edad viene como texto, por ejemplo: "8 Meses" o "2 Años"
    partes = str(texto).lower().split()
    if len(partes) < 2 or not partes[0].isdigit():
        return None  # no trae un número, por ejemplo: "Cachorro"
    if "mes" in partes[1]:
        return int(partes[0]) / 12
    return int(partes[0])


def grupo_edad(texto):
    # Clasifica la edad en grupos para poder graficarla
    if str(texto).lower() == "cachorro":
        return "Menos de 1 año"
    if str(texto).lower() == "adulto":
        return "4 a 7 años"
    edad = edad_en_anios(texto)
    if edad is None:
        return "Sin información"
    if edad < 1:
        return "Menos de 1 año"
    if edad < 4:
        return "1 a 3 años"
    if edad < 8:
        return "4 a 7 años"
    return "8 años o más"


def preparar_datos(df):
    columnas = ["nombre", "tipo", "edad", "genero", "estado", "esterilizado",
                "vacunas", "region", "comuna", "url"]
    df = df.reindex(columns=columnas).astype({"genero": "object"})
    # Si a un aviso le falta un dato, lo dejamos como "Sin información"
    df = df.fillna({"tipo": "Sin información", "genero": "Sin información",
                    "region": "Sin información", "comuna": "Sin información"})
    df["edad_anios"] = pd.to_numeric(df["edad"].apply(edad_en_anios))
    df["grupo_edad"] = df["edad"].apply(grupo_edad)
    df["genero"] = df["genero"].str.capitalize()
    df["esterilizado"] = df["esterilizado"].map({1: "Sí", 0: "No"})
    df["vacunas"] = df["vacunas"].map({1: "Sí", 0: "No"})
    return df


def estadisticas_edad(df):
    # Estadísticas básicas de la edad, en años
    edad = df["edad_anios"]
    return pd.DataFrame({
        "Medida": ["Promedio", "Mediana", "Máximo", "Mínimo", "Varianza",
                   "Desviación estándar"],
        "Años": [edad.mean(), edad.median(), edad.max(), edad.min(),
                 edad.var(), edad.std()],
    }).round(2)


def porcentaje_si(columna):
    return (columna == "Sí").mean() * 100


# ---------- 3. Gráficos ----------
def grafico_barras(cantidades, titulo):
    cantidades = cantidades.sort_values()
    fig, ax = plt.subplots(figsize=(6, 4))
    barras = ax.barh(cantidades.index, cantidades.values, color=COLOR)
    ax.bar_label(barras, padding=3)
    ax.set_title(titulo)
    ax.set_xlabel("Cantidad de animales")
    ax.margins(x=0.12)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def grafico_edades(df):
    cantidades = df["grupo_edad"].value_counts().reindex(ORDEN_EDAD).dropna()
    fig, ax = plt.subplots(figsize=(6, 4))
    barras = ax.bar(cantidades.index, cantidades.values, color=COLOR)
    ax.bar_label(barras, padding=3)
    ax.set_title("Animales por grupo de edad")
    ax.set_ylabel("Cantidad de animales")
    ax.margins(y=0.12)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def grafico_cuidados(df):
    # Compara esterilización y vacunas en cada grupo de edad
    tabla = df.groupby("grupo_edad")[["esterilizado", "vacunas"]].agg(porcentaje_si)
    tabla = tabla.reindex([g for g in ORDEN_EDAD if g in tabla.index])
    tabla.columns = ["Esterilizados", "Con vacunas"]
    fig, ax = plt.subplots(figsize=(9, 4))
    tabla.plot.bar(ax=ax, color=[COLOR, "#E8A33D"], rot=0)
    for barras in ax.containers:
        ax.bar_label(barras, fmt="%.0f%%", padding=3)
    ax.set_title("Cuidados según grupo de edad")
    ax.set_xlabel("")
    ax.set_ylabel("Porcentaje de animales")
    ax.set_ylim(0, 115)
    ax.legend(loc="upper left")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# ---------- 4. Aplicación web ----------
st.set_page_config(page_title="Adopción animal en Chile", layout="wide")
st.title("🐾 Adopción animal en Chile")
st.write("Animales publicados en la plataforma Huachitos, según su API pública.")

try:
    df = preparar_datos(obtener_datos())
except requests.RequestException:
    st.error("No se pudo consultar la API. Intenta nuevamente en unos minutos.")
    st.stop()

# Filtros
st.sidebar.header("Filtros")
st.sidebar.write("Elige qué animales quieres ver.")
tipo = st.sidebar.selectbox("Tipo de animal", ["Todos"] + sorted(df["tipo"].unique()))
region = st.sidebar.selectbox("Región", ["Todas"] + sorted(df["region"].unique()))
genero = st.sidebar.radio("Género", ["Todos", "Hembra", "Macho"])

if tipo != "Todos":
    df = df[df["tipo"] == tipo]
if region != "Todas":
    df = df[df["region"] == region]
if genero != "Todos":
    df = df[df["genero"] == genero]

if df.empty:
    st.warning("No hay animales con esos filtros. Prueba otra combinación.")
    st.stop()

# Indicadores
col1, col2, col3, col4 = st.columns(4)
col1.metric("Animales", len(df))
col2.metric("Comunas", df["comuna"].nunique())
col3.metric("Esterilizados", f"{porcentaje_si(df['esterilizado']):.0f}%")
col4.metric("Con vacunas", f"{porcentaje_si(df['vacunas']):.0f}%")

# Pestañas
tab1, tab2, tab3 = st.tabs(["Gráficos", "Análisis", "Datos"])

with tab1:
    izquierda, derecha = st.columns(2)
    with izquierda:
        grafico_barras(df["tipo"].value_counts(), "Animales por tipo")
        grafico_barras(df["region"].value_counts(), "Animales por región")
    with derecha:
        grafico_edades(df)
        grafico_barras(df["comuna"].value_counts().head(10),
                       "Comunas con más animales (máximo 10)")

with tab2:
    st.subheader("Estadísticas de la edad")
    st.dataframe(estadisticas_edad(df), hide_index=True, width=350)
    st.caption("Solo considera las publicaciones que indican la edad con un número.")
    st.subheader("Esterilización y vacunas")
    grafico_cuidados(df)

with tab3:
    st.write("Animales que cumplen con los filtros elegidos:")
    st.dataframe(df.drop(columns=["edad_anios"]), hide_index=True,
                 column_config={"url": st.column_config.LinkColumn("publicación")})
    st.download_button("Descargar datos en CSV",
                       df.to_csv(index=False).encode("utf-8-sig"),
                       "animales.csv", "text/csv")

st.caption("Fuente: API de Huachitos (https://huachitos.cl/docs)")
