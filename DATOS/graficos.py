
# ============================================================
# PROYECTO: DATAVIZ CHILE
# ACTIVIDAD 7.1: VISUALIZACION DE DATOS CON MATPLOTLIB
# ============================================================

# Importacion de bibliotecas
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from pathlib import Path


# Identificar la carpeta del proyecto
CARPETA_DATOS = Path(__file__).resolve().parent

# Ubicacion de los resultados estadisticos
CARPETA_RESULTADOS = CARPETA_DATOS / "resultados_analisis"

# Carpeta donde guardaremos los graficos
CARPETA_GRAFICOS = CARPETA_DATOS / "visualizaciones"


# Funcion para formatear cantidades de toneladas
def formatear_toneladas(valor):

    if abs(valor) >= 1_000_000:

        return f"{valor / 1_000_000:.2f} M t"

    elif abs(valor) >= 1_000:

        return f"{valor / 1_000:.1f} mil t"

    else:

        return f"{valor:.2f} t"


# Funcion para formatear el eje horizontal
def formatear_eje(valor, posicion):

    if abs(valor) >= 1_000_000:

        return f"{valor / 1_000_000:.1f} M"

    elif abs(valor) >= 1_000:

        return f"{valor / 1_000:.0f} mil"

    return f"{valor:.0f}"


# Funcion general para crear graficos de barras
def crear_grafico_barras(
    df,
    columna_categoria,
    titulo,
    nombre_archivo,
    top_n=None,
    usar_region=False
):

    # Crear una copia para no modificar los datos originales
    datos = df.copy()

    # Asegurar que las cantidades sean numericas
    datos["total_toneladas"] = pd.to_numeric(
        datos["total_toneladas"],
        errors="coerce"
    )

    # Eliminar cantidades que no puedan utilizarse
    datos = datos.dropna(
        subset=["total_toneladas", columna_categoria]
    )

    # Seleccionar las categorias principales cuando corresponda
    if top_n is not None:

        datos = datos.nlargest(
            top_n,
            "total_toneladas"
        )

    # Crear etiquetas para los graficos
    if usar_region:

        datos["etiqueta"] = (
            datos[columna_categoria].astype(str)
            + " ("
            + datos["region"].astype(str)
            + ")"
        )

    else:

        datos["etiqueta"] = datos[columna_categoria].astype(str)

    # Ordenar para mostrar la categoria mayor arriba
    datos = datos.sort_values(
        "total_toneladas",
        ascending=True
    )

    # Definir el tamano segun la cantidad de categorias
    alto = max(5, len(datos) * 0.42)

    fig, ax = plt.subplots(
        figsize=(12, alto)
    )

    # Crear el grafico de barras horizontales
    barras = ax.barh(
        datos["etiqueta"],
        datos["total_toneladas"],
        color="#2878A5",
        height=0.65
    )

    # Configurar titulo y etiquetas
    ax.set_title(
        titulo,
        fontsize=16,
        fontweight="bold",
        pad=20
    )

    ax.set_xlabel(
        "Cantidad de emisiones (toneladas)",
        fontsize=11
    )

    ax.set_ylabel("")

    # Formatear las cantidades del eje horizontal
    ax.xaxis.set_major_formatter(
        FuncFormatter(formatear_eje)
    )

    # Agregar lineas de referencia
    ax.grid(
        axis="x",
        linestyle="--",
        alpha=0.3
    )

    ax.set_axisbelow(True)

    # Incorporar etiquetas numericas en cada barra
    maximo = datos["total_toneladas"].max()

    for barra, (_, fila) in zip(barras, datos.iterrows()):

        valor = barra.get_width()

        texto = formatear_toneladas(valor)

        # Agregar porcentaje cuando este disponible
        if "porcentaje_del_total" in datos.columns:

            porcentaje = fila["porcentaje_del_total"]

            texto += f" ({porcentaje:.2f}%)"

        ax.text(
            valor + maximo * 0.015,
            barra.get_y() + barra.get_height() / 2,
            texto,
            va="center",
            fontsize=8
        )

    # Reservar espacio para las etiquetas
    ax.set_xlim(0, maximo * 1.35)

    # Ajustar los espacios del grafico
    fig.tight_layout()

    # Guardar la imagen en alta resolucion
    fig.savefig(
        CARPETA_GRAFICOS / nombre_archivo,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Grafico generado: {nombre_archivo}")


# Funcion principal de visualizacion
def generar_graficos():

    print("=" * 70)
    print("DATAVIZ CHILE - GENERACION DE GRAFICOS")
    print("=" * 70)

    # Crear carpeta de visualizaciones
    CARPETA_GRAFICOS.mkdir(exist_ok=True)

    try:

        # Verificar la existencia de los resultados
        archivos = [
            "resumen_contaminantes.csv",
            "resumen_regiones.csv",
            "resumen_fuentes.csv",
            "top_10_comunas.csv"
        ]

        for archivo in archivos:

            ruta = CARPETA_RESULTADOS / archivo

            if not ruta.exists():

                raise FileNotFoundError(
                    f"No se encontro el archivo: {archivo}"
                )

        # Cargar los resultados estadisticos
        contaminantes = pd.read_csv(
            CARPETA_RESULTADOS / "resumen_contaminantes.csv",
            encoding="utf-8-sig"
        )

        regiones = pd.read_csv(
            CARPETA_RESULTADOS / "resumen_regiones.csv",
            encoding="utf-8-sig"
        )

        fuentes = pd.read_csv(
            CARPETA_RESULTADOS / "resumen_fuentes.csv",
            encoding="utf-8-sig"
        )

        comunas = pd.read_csv(
            CARPETA_RESULTADOS / "top_10_comunas.csv",
            encoding="utf-8-sig"
        )

        print("\nGENERANDO VISUALIZACIONES...\n")

        # Grafico 1: emisiones por contaminante
        crear_grafico_barras(
            contaminantes,
            "contaminantes",
            "Emisiones registradas por contaminante",
            "01_emisiones_contaminantes.png",
            top_n=10
        )

        # Grafico 2: emisiones por region
        crear_grafico_barras(
            regiones,
            "region",
            "Emisiones registradas por region",
            "02_emisiones_regiones.png"
        )

        # Grafico 3: emisiones por tipo de fuente
        crear_grafico_barras(
            fuentes,
            "tipo_fuente",
            "Emisiones registradas por tipo de fuente",
            "03_emisiones_fuentes.png"
        )

        # Grafico 4: principales comunas
        crear_grafico_barras(
            comunas,
            "comuna",
            "Diez comunas con mayores emisiones registradas",
            "04_emisiones_comunas.png",
            usar_region=True
        )

        print("\n" + "=" * 70)
        print("VISUALIZACIONES GENERADAS CORRECTAMENTE")
        print(f"Ubicacion: {CARPETA_GRAFICOS}")
        print("=" * 70)

    except FileNotFoundError as error:

        print(f"ERROR: {error}")

    except (ValueError, KeyError, TypeError) as error:

        print(f"ERROR AL PROCESAR LOS DATOS: {error}")

    except Exception as error:

        print(f"ERROR INESPERADO: {error}")


# Punto de entrada del programa
if __name__ == "__main__":
    generar_graficos()
