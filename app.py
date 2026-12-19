
# ============================================================
# PROYECTO FINAL: DATAVIZ CHILE
# ANALISIS Y VISUALIZACION DE DATOS AMBIENTALES
# APLICACION WEB DESARROLLADA CON STREAMLIT
# ============================================================

# 1. IMPORTACION DE BIBLIOTECAS

from pathlib import Path

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from matplotlib.ticker import FuncFormatter


# ============================================================
# 2. CONFIGURACION GENERAL DE STREAMLIT
# ============================================================

st.set_page_config(
    page_title="DataViz Chile",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 3. RUTAS DEL PROYECTO
# ============================================================

CARPETA_PROYECTO = Path(__file__).resolve().parent

ARCHIVO_CSV = (
    CARPETA_PROYECTO
    / "DATOS"
    / "fuentes_difusas_2024.csv"
)


# ============================================================
# 4. FUNCION PARA CARGAR Y PREPARAR LOS DATOS
# ============================================================

@st.cache_data(show_spinner="Cargando la base de datos...")

def cargar_datos(ruta_archivo):

    ruta = Path(ruta_archivo)

    if not ruta.exists():

        raise FileNotFoundError(
            f"No se encontro el archivo: {ruta}"
        )

    # Leer la base de datos completa
    df = pd.read_csv(
        ruta,
        encoding="utf-8-sig",
        low_memory=False
    )

    # Verificar las columnas necesarias
    columnas_requeridas = [
        "cantidad_toneladas",
        "contaminantes",
        "tipo_fuente",
        "region",
        "provincia",
        "comuna"
    ]

    for columna in columnas_requeridas:

        if columna not in df.columns:

            raise ValueError(
                f"No se encuentra la columna: {columna}"
            )

    # Convertir cantidades a formato numerico
    valores = (
        df["cantidad_toneladas"]
        .astype("string")
        .str.strip()
        .str.replace(",", ".", regex=False)
    )

    df["cantidad_toneladas_num"] = pd.to_numeric(
        valores,
        errors="coerce"
    )

    # Preparar las variables categoricas
    columnas_categoricas = [
        "contaminantes",
        "tipo_fuente",
        "region",
        "provincia",
        "comuna",
        "id_comuna",
        "Rural o Urbano"
    ]

    for columna in columnas_categoricas:

        if columna in df.columns:

            serie = (
                df[columna]
                .astype("string")
                .str.strip()
            )

            serie = serie.mask(serie.eq(""), pd.NA)

            df[columna] = (
                serie.fillna("No informado")
                .astype(str)
            )

    return df


# ============================================================
# 5. FUNCIONES DE FORMATO
# ============================================================

def formato_numero(valor, decimales=0):

    texto = f"{valor:,.{decimales}f}"

    return (
        texto
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def formato_abreviado(valor):

    valor = float(valor)

    if abs(valor) >= 1_000_000:

        return f"{valor / 1_000_000:.2f} M"

    if abs(valor) >= 1_000:

        return f"{valor / 1_000:.1f} mil"

    return f"{valor:.2f}"


def formato_eje(valor, posicion):

    return formato_abreviado(valor)


# ============================================================
# 6. FUNCION GENERAL PARA CREAR GRAFICOS
# ============================================================

def crear_grafico_barras(
    dataframe,
    columna,
    titulo,
    limite=None
):

    if dataframe.empty:

        return None

    datos = dataframe.copy()

    # Identificar comunas junto a su region
    if columna == "comuna_etiqueta":

        datos["comuna_etiqueta"] = (
            datos["comuna"].astype(str)
            + " ("
            + datos["region"].astype(str)
            + ")"
        )

    # Agrupar los datos por categoria
    resumen = (
        datos.groupby(
            columna,
            dropna=False
        )["cantidad_toneladas_num"]
        .sum()
        .sort_values(ascending=False)
    )

    if limite is not None:

        resumen = resumen.head(limite)

    # Orden ascendente para el grafico horizontal
    resumen = resumen.sort_values(ascending=True)

    if resumen.empty:

        return None

    etiquetas = resumen.index.astype(str).tolist()

    valores = resumen.values

    # Dimension dinamica del grafico
    alto = max(4.5, len(resumen) * 0.48)

    figura, eje = plt.subplots(
        figsize=(11, alto)
    )

    # Crear barras horizontales
    barras = eje.barh(
        etiquetas,
        valores,
        color="#2878A5",
        height=0.65
    )

    # Titulo y etiquetas
    eje.set_title(
        titulo,
        fontsize=15,
        fontweight="bold",
        pad=18
    )

    eje.set_xlabel(
        "Cantidad de emisiones (toneladas)",
        fontsize=10
    )

    eje.set_ylabel("")

    # Formato de los valores del eje
    eje.xaxis.set_major_formatter(
        FuncFormatter(formato_eje)
    )

    # Lineas de referencia
    eje.grid(
        axis="x",
        linestyle="--",
        alpha=0.30
    )

    eje.set_axisbelow(True)

    # Incorporar valores a las barras
    maximo = max(float(valores.max()), 1)

    for barra, valor in zip(barras, valores):

        eje.text(
            valor + maximo * 0.015,
            barra.get_y() + barra.get_height() / 2,
            formato_abreviado(valor) + " t",
            va="center",
            fontsize=8
        )

    eje.set_xlim(
        0,
        maximo * 1.25
    )

    figura.tight_layout()

    return figura


def mostrar_grafico(dataframe, columna, titulo, limite=None):

    figura = crear_grafico_barras(
        dataframe,
        columna,
        titulo,
        limite
    )

    if figura is None:

        st.info("No existen datos suficientes para mostrar el grafico.")

        return

    st.pyplot(
        figura,
        use_container_width=True
    )

    plt.close(figura)


# ============================================================
# 7. FUNCION PARA MOSTRAR INDICADORES
# ============================================================

def mostrar_indicadores(dataframe):

    emisiones = dataframe[
        "cantidad_toneladas_num"
    ].dropna()

    total_registros = len(dataframe)

    total_validos = len(emisiones)

    total_toneladas = emisiones.sum()

    regiones = dataframe["region"].nunique()

    contaminantes = dataframe["contaminantes"].nunique()

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Registros analizados",
            formato_numero(total_registros)
        )

    with col2:

        st.metric(
            "Suma de toneladas",
            formato_numero(total_toneladas, 2)
        )

    with col3:

        st.metric(
            "Regiones",
            formato_numero(regiones)
        )

    with col4:

        st.metric(
            "Contaminantes",
            formato_numero(contaminantes)
        )

    st.caption(
        "Registros con cantidades numericas validas: "
        + formato_numero(total_validos)
    )

    st.info(
        "Las cantidades representan la suma aritmetica "
        "de los registros publicados. No constituyen "
        "por si solas una medida de toxicidad ni de "
        "impacto ambiental. Algunas categorias de "
        "contaminantes pueden tener relaciones entre si."
    )


# ============================================================
# 8. CARGA DE LA BASE DE DATOS
# ============================================================

try:

    with st.spinner("Preparando informacion ambiental..."):

        df = cargar_datos(str(ARCHIVO_CSV))

except FileNotFoundError as error:

    st.error("No se encontro el archivo de datos.")

    st.code(str(ARCHIVO_CSV))

    st.warning(str(error))

    st.stop()

except Exception as error:

    st.error(
        f"No fue posible cargar la base de datos: {error}"
    )

    st.stop()


# ============================================================
# 9. NAVEGACION Y BARRA LATERAL
# ============================================================

SECCIONES = [
    "Inicio",
    "Panel de analisis",
    "Exploracion interactiva",
    "Visualizaciones",
    "Datos y descargas",
    "Metodologia",
    "Fuente de datos"
]

PAGINAS_CON_FILTROS = [
    "Panel de analisis",
    "Exploracion interactiva",
    "Visualizaciones",
    "Datos y descargas"
]


with st.sidebar:

    st.markdown("## 🌎 DataViz Chile")

    st.caption(
        "Plataforma de analisis de datos ambientales"
    )

    st.divider()

    st.markdown("### Navegacion")

    seccion = st.selectbox(
        "Selecciona una seccion",
        SECCIONES,
        key="navegacion_principal"
    )

    # Filtros compartidos entre las secciones
    if seccion in PAGINAS_CON_FILTROS:

        st.divider()

        st.markdown("### 🔎 Filtros de exploracion")

        st.caption(
            "Los filtros modifican los resultados "
            "presentados en el panel y los graficos."
        )

        regiones_disponibles = sorted(
            df["region"].unique().tolist()
        )

        contaminantes_disponibles = sorted(
            df["contaminantes"].unique().tolist()
        )

        fuentes_disponibles = sorted(
            df["tipo_fuente"].unique().tolist()
        )

        regiones_seleccionadas = st.multiselect(
            "Region",
            regiones_disponibles,
            default=regiones_disponibles,
            key="filtro_region"
        )

        contaminantes_seleccionados = st.multiselect(
            "Contaminante",
            contaminantes_disponibles,
            default=contaminantes_disponibles,
            key="filtro_contaminante"
        )

        fuentes_seleccionadas = st.multiselect(
            "Tipo de fuente",
            fuentes_disponibles,
            default=fuentes_disponibles,
            key="filtro_fuente"
        )

        st.caption(
            "Puedes seleccionar varias opciones "
            "o quitar las que no deseas analizar."
        )

    st.divider()

    st.markdown("### Conjunto de datos")

    st.write(
        "Emisiones al aire de fuentes difusas"
    )

    st.caption("Periodo de estudio: 2024")

    st.caption(
        "Registros disponibles: "
        + formato_numero(len(df))
    )

    st.divider()

    st.caption("Proyecto academico - Taller de Programacion II")


# ============================================================
# 10. APLICACION DE FILTROS
# ============================================================

if seccion in PAGINAS_CON_FILTROS:

    df_filtrado = df[
        df["region"].isin(regiones_seleccionadas)
        & df["contaminantes"].isin(
            contaminantes_seleccionados
        )
        & df["tipo_fuente"].isin(
            fuentes_seleccionadas
        )
    ].copy()

else:

    df_filtrado = df.copy()


# ============================================================
# 11. SECCION INICIO
# ============================================================

if seccion == "Inicio":

    st.title("🌎 DataViz Chile")

    st.caption(
        "ANALISIS Y VISUALIZACION DE DATOS PUBLICOS"
    )

    with st.container(border=True):

        st.subheader(
            "Una mirada a las emisiones atmosfericas en Chile"
        )

        st.write(
            "Nuestra plataforma permite explorar informacion "
            "ambiental mediante el procesamiento, analisis "
            "estadistico y visualizacion de datos publicos."
        )

        st.write(
            "Trabajamos con informacion publicada por la "
            "Subsecretaria del Medio Ambiente, correspondiente "
            "a las emisiones al aire de fuentes difusas de 2024."
        )

    st.divider()

    st.subheader("Nuestra plataforma")

    col1, col2, col3 = st.columns(3)

    with col1:

        with st.container(border=True):

            st.markdown("### 🌱 Fuente oficial")

            st.write(
                "Informacion obtenida desde el portal "
                "de datos abiertos del Gobierno de Chile."
            )

    with col2:

        with st.container(border=True):

            st.markdown("### 📊 Analisis estadistico")

            st.write(
                "Procesamiento de informacion mediante "
                "Python y la biblioteca Pandas."
            )

    with col3:

        with st.container(border=True):

            st.markdown("### 📈 Visualizacion")

            st.write(
                "Graficos estadisticos creados mediante "
                "Matplotlib."
            )

    st.divider()

    st.subheader("Indicadores del conjunto de datos")

    mostrar_indicadores(df)

    st.divider()

    st.subheader("¿Que podemos explorar?")

    st.write(
        """
        - Comparaciones entre regiones.
        - Categorias de contaminantes.
        - Tipos de fuentes de emisiones.
        - Comunas con mayores cantidades registradas.
        - Indicadores y tablas obtenidos desde la base de datos.
        """
    )


# ============================================================
# 12. SECCION PANEL DE ANALISIS
# ============================================================

elif seccion == "Panel de analisis":

    st.title("📊 Panel de analisis ambiental")

    st.write(
        "Indicadores generales de las emisiones "
        "atmosfericas segun los filtros seleccionados."
    )

    st.divider()

    if df_filtrado.empty:

        st.warning(
            "No existen registros para las opciones seleccionadas."
        )

    else:

        st.subheader("Indicadores generales")

        mostrar_indicadores(df_filtrado)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            mostrar_grafico(
                df_filtrado,
                "contaminantes",
                "Emisiones por contaminante",
                limite=10
            )

        with col2:

            mostrar_grafico(
                df_filtrado,
                "region",
                "Emisiones por region"
            )

        st.divider()

        st.subheader("Vista previa de los datos")

        columnas_vista = [
            "region",
            "provincia",
            "comuna",
            "tipo_fuente",
            "contaminantes",
            "cantidad_toneladas",
            "cantidad_toneladas_num"
        ]

        st.dataframe(
            df_filtrado[columnas_vista].head(10),
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# 13. SECCION EXPLORACION INTERACTIVA
# ============================================================

elif seccion == "Exploracion interactiva":

    st.title("🔎 Exploracion interactiva")

    st.write(
        "Selecciona regiones, contaminantes y tipos de fuente "
        "desde los filtros laterales para comparar los resultados."
    )

    st.divider()

    if df_filtrado.empty:

        st.warning(
            "No se encontraron registros con los filtros seleccionados."
        )

    else:

        st.subheader("Resumen de la seleccion")

        mostrar_indicadores(df_filtrado)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            mostrar_grafico(
                df_filtrado,
                "contaminantes",
                "Emisiones por contaminante",
                limite=10
            )

        with col2:

            mostrar_grafico(
                df_filtrado,
                "tipo_fuente",
                "Emisiones por tipo de fuente"
            )

        st.divider()

        st.subheader("Distribucion territorial")

        mostrar_grafico(
            df_filtrado,
            "region",
            "Emisiones por region"
        )

        st.divider()

        st.subheader("Registros de la seleccion")

        columnas = [
            "region",
            "provincia",
            "comuna",
            "tipo_fuente",
            "contaminantes",
            "cantidad_toneladas_num"
        ]

        st.dataframe(
            df_filtrado[columnas].head(30),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Se muestran hasta 30 registros de la seleccion filtrada."
        )


# ============================================================
# 14. SECCION VISUALIZACIONES
# ============================================================

elif seccion == "Visualizaciones":

    st.title("📈 Visualizaciones ambientales")

    st.write(
        "Representacion grafica de las cantidades de "
        "emisiones segun las categorias seleccionadas."
    )

    st.divider()

    if df_filtrado.empty:

        st.warning(
            "No existen datos para construir los graficos."
        )

    else:

        col1, col2 = st.columns(2)

        with col1:

            mostrar_grafico(
                df_filtrado,
                "contaminantes",
                "Emisiones por contaminante",
                limite=10
            )

        with col2:

            mostrar_grafico(
                df_filtrado,
                "region",
                "Emisiones por region"
            )

        st.divider()

        col3, col4 = st.columns(2)

        with col3:

            mostrar_grafico(
                df_filtrado,
                "tipo_fuente",
                "Emisiones por tipo de fuente"
            )

        with col4:

            mostrar_grafico(
                df_filtrado,
                "comuna_etiqueta",
                "Diez comunas con mayores emisiones",
                limite=10
            )

    st.divider()

    st.caption(
        "Fuente: elaboracion propia a partir de los datos "
        "publicos de emisiones de fuentes difusas 2024."
    )


# ============================================================
# 15. SECCION DATOS Y DESCARGAS
# ============================================================

elif seccion == "Datos y descargas":

    st.title("📋 Datos y descargas")

    st.write(
        "Consulta los registros de la base de datos "
        "y descarga los resultados de tu seleccion."
    )

    st.divider()

    if df_filtrado.empty:

        st.warning(
            "No existen registros para descargar."
        )

    else:

        st.subheader("Informacion de los registros")

        st.metric(
            "Registros disponibles con los filtros actuales",
            formato_numero(len(df_filtrado))
        )

        columnas = [
            "region",
            "provincia",
            "comuna",
            "tipo_fuente",
            "contaminantes",
            "cantidad_toneladas",
            "cantidad_toneladas_num"
        ]

        st.subheader("Vista previa")

        st.dataframe(
            df_filtrado[columnas].head(100),
            use_container_width=True,
            hide_index=True,
            height=420
        )

        st.caption(
            "La tabla presenta los primeros 100 registros "
            "de la seleccion. El archivo de descarga incluye "
            "todos los registros filtrados."
        )

        # Generar archivo descargable
        archivo_descarga = (
            df_filtrado[columnas]
            .to_csv(index=False)
            .encode("utf-8-sig")
        )

        st.download_button(
            label="⬇️ Descargar registros filtrados en CSV",
            data=archivo_descarga,
            file_name="dataviz_chile_resultados.csv",
            mime="text/csv",
            use_container_width=True
        )


# ============================================================
# 16. SECCION METODOLOGIA
# ============================================================

elif seccion == "Metodologia":

    st.title("📚 Metodologia del proyecto")

    st.write(
        "En esta seccion presentamos las herramientas "
        "y procedimientos utilizados para desarrollar "
        "DataViz Chile."
    )

    st.divider()

    pasos = [

        (
            "01. Obtencion de datos",
            "Utilizamos una API REST publica del Gobierno "
            "de Chile y Requests para obtener informacion."
        ),

        (
            "02. Procesamiento",
            "Utilizamos Pandas para organizar, preparar "
            "y transformar los registros."
        ),

        (
            "03. Analisis estadistico",
            "Calculamos indicadores y realizamos "
            "comparaciones por contaminante, region, "
            "tipo de fuente y comuna."
        ),

        (
            "04. Visualizacion",
            "Utilizamos Matplotlib para crear graficos "
            "estadisticos y representar los resultados."
        ),

        (
            "05. Aplicacion web",
            "Integramos los resultados en una plataforma "
            "interactiva mediante Streamlit."
        )
    ]

    for titulo, descripcion in pasos:

        with st.container(border=True):

            st.markdown(f"### {titulo}")

            st.write(descripcion)

    st.divider()

    st.subheader("Bibliotecas utilizadas")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            """
            **Requests**

            Conexion con servicios API REST.

            **JSON**

            Interpretacion de respuestas de la API.

            **Pandas**

            Procesamiento y analisis estadistico.
            """
        )

    with col2:

        st.markdown(
            """
            **Matplotlib**

            Creacion de graficos y visualizaciones.

            **Streamlit**

            Desarrollo de la interfaz web interactiva.

            **Python**

            Lenguaje principal del proyecto.
            """
        )


# ============================================================
# 17. SECCION FUENTE DE DATOS
# ============================================================

elif seccion == "Fuente de datos":

    st.title("🌿 Fuente de informacion")

    st.write(
        "Caracteristicas del conjunto de datos utilizado "
        "en nuestro proyecto."
    )

    st.divider()

    with st.container(border=True):

        st.subheader(
            "Emisiones al aire de fuentes difusas 2024"
        )

        st.markdown("**Institucion responsable**")

        st.write(
            "Subsecretaria del Medio Ambiente"
        )

        st.markdown("**Periodo de estudio**")

        st.write("Año 2024")

        st.markdown("**Origen**")

        st.write(
            "Portal de datos abiertos del Gobierno de Chile."
        )

        st.markdown("**Metodo de obtencion**")

        st.write(
            "Consultas a una API REST publica mediante "
            "solicitudes HTTP GET."
        )

    st.divider()

    st.subheader("Variables del conjunto de datos")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            """
            **Variables ambientales**

            - Tipo de fuente.
            - Contaminantes.
            - Cantidad de toneladas.
            - Identificadores de contaminantes.
            """
        )

    with col2:

        st.markdown(
            """
            **Variables territoriales**

            - Region.
            - Provincia.
            - Comuna.
            - Identificador comunal.
            - Clasificacion rural o urbana.
            """
        )

    st.divider()

    st.subheader("Identificacion del recurso")

    st.write(
        "Identificador del recurso DataStore:"
    )

    st.code(
        "226b85df-8419-47a5-a834-40e51476ce6c"
    )

    st.markdown(
        "[Consultar portal oficial datos.gob.cl]"
        "(https://datos.gob.cl/)"
    )


# ============================================================
# 18. PIE DE PAGINA
# ============================================================

st.divider()

st.caption(
    "DataViz Chile | Proyecto academico de analisis "
    "y visualizacion de datos publicos de Chile | 2024"
)
