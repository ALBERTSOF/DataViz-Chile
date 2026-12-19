
# ============================================================
# PROYECTO: DATAVIZ CHILE
# ACTIVIDAD 6.1: ANALISIS ESTADISTICO DE DATOS AMBIENTALES
# ============================================================

# Importacion de bibliotecas
import pandas as pd
from pathlib import Path


# Identificar la carpeta del proyecto
CARPETA_DATOS = Path(__file__).resolve().parent

# Archivo original con los datos descargados
ARCHIVO_CSV = CARPETA_DATOS / "fuentes_difusas_2024.csv"

# Carpeta para almacenar los resultados
CARPETA_RESULTADOS = CARPETA_DATOS / "resultados_analisis"


# Funcion para preparar los datos
def preparar_datos(df):

    # Verificar las columnas necesarias
    columnas_requeridas = [
        "cantidad_toneladas",
        "contaminantes",
        "tipo_fuente",
        "region",
        "provincia",
        "comuna",
        "id_comuna"
    ]

    for columna in columnas_requeridas:

        if columna not in df.columns:
            raise ValueError(
                f"No se encuentra la columna: {columna}"
            )

    # Normalizar la variable de toneladas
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

    # Limpiar las variables categoricas
    columnas_categoricas = [
        "contaminantes",
        "tipo_fuente",
        "region",
        "provincia",
        "comuna",
        "id_comuna"
    ]

    for columna in columnas_categoricas:

        df[columna] = (
            df[columna]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
            .fillna("No informado")
        )

    return df


# Funcion para construir los resumenes estadisticos
def generar_resumen(df, columnas, total_general):

    resumen = (
        df.groupby(
            columnas,
            as_index=False,
            dropna=False
        )
        .agg(
            registros=("cantidad_toneladas_num", "size"),
            total_toneladas=("cantidad_toneladas_num", "sum"),
            promedio_toneladas=("cantidad_toneladas_num", "mean")
        )
    )

    # Calcular participacion porcentual
    if total_general != 0:

        resumen["porcentaje_del_total"] = (
            resumen["total_toneladas"]
            / total_general
        ) * 100

    else:

        resumen["porcentaje_del_total"] = 0

    # Ordenar de mayor a menor
    resumen = resumen.sort_values(
        by="total_toneladas",
        ascending=False
    )

    return resumen


# Funcion principal del analisis
def analizar_datos():

    print("=" * 75)
    print("DATAVIZ CHILE - ANALISIS ESTADISTICO")
    print("=" * 75)

    # Crear carpeta de resultados
    CARPETA_RESULTADOS.mkdir(exist_ok=True)

    try:

        # Leer el archivo CSV completo
        print("\nCARGANDO BASE DE DATOS...")

        df = pd.read_csv(
            ARCHIVO_CSV,
            encoding="utf-8-sig",
            low_memory=False
        )

        print(f"Registros cargados: {len(df):,}")

        # Preparar la informacion
        df = preparar_datos(df)

        # Excluir registros sin cantidades numericas validas
        df_valido = df.dropna(
            subset=["cantidad_toneladas_num"]
        ).copy()

        # Calcular indicadores generales
        total_general = df_valido[
            "cantidad_toneladas_num"
        ].sum()

        print("\n1. INDICADORES GENERALES")
        print("-" * 75)

        print(f"Total de registros: {len(df):,}")

        print(f"Registros analizados: {len(df_valido):,}")

        print(
            f"Emisiones totales: {total_general:,.4f} toneladas"
        )

        print(
            "Emision minima:",
            f"{df_valido['cantidad_toneladas_num'].min():,.4f}"
        )

        print(
            "Emision maxima:",
            f"{df_valido['cantidad_toneladas_num'].max():,.4f}"
        )

        print(
            "Promedio por registro:",
            f"{df_valido['cantidad_toneladas_num'].mean():,.4f}"
        )

        # Analisis por contaminante
        print("\n2. EMISIONES POR CONTAMINANTE")
        print("-" * 75)

        resumen_contaminantes = generar_resumen(
            df_valido,
            ["contaminantes"],
            total_general
        )

        print(
            resumen_contaminantes.head(10).to_string(index=False)
        )

        # Analisis por region
        print("\n3. EMISIONES POR REGION")
        print("-" * 75)

        resumen_regiones = generar_resumen(
            df_valido,
            ["region"],
            total_general
        )

        print(
            resumen_regiones.to_string(index=False)
        )

        # Analisis por tipo de fuente
        print("\n4. EMISIONES POR TIPO DE FUENTE")
        print("-" * 75)

        resumen_fuentes = generar_resumen(
            df_valido,
            ["tipo_fuente"],
            total_general
        )

        print(
            resumen_fuentes.to_string(index=False)
        )

        # Analisis por comuna
        print("\n5. DIEZ COMUNAS CON MAYORES EMISIONES")
        print("-" * 75)

        resumen_comunas = generar_resumen(
            df_valido,
            ["id_comuna", "region", "provincia", "comuna"],
            total_general
        )

        top_comunas = resumen_comunas.head(10)

        print(
            top_comunas.to_string(index=False)
        )

        # Guardar resultados en archivos CSV
        resumenes = {
            "resumen_contaminantes.csv": resumen_contaminantes,
            "resumen_regiones.csv": resumen_regiones,
            "resumen_fuentes.csv": resumen_fuentes,
            "resumen_comunas.csv": resumen_comunas,
            "top_10_comunas.csv": top_comunas
        }

        for nombre_archivo, resultado in resumenes.items():

            resultado.to_csv(
                CARPETA_RESULTADOS / nombre_archivo,
                index=False,
                encoding="utf-8-sig"
            )

        print("\n6. RESULTADOS GUARDADOS")
        print("-" * 75)

        for nombre_archivo in resumenes:

            print(nombre_archivo)

        print(
            f"\nCarpeta de resultados: {CARPETA_RESULTADOS}"
        )

        print("\n" + "=" * 75)
        print("ANALISIS ESTADISTICO COMPLETADO")
        print("=" * 75)

    except FileNotFoundError:

        print("ERROR: No se encontro el archivo CSV.")

    except (ValueError, KeyError, TypeError) as error:

        print(f"ERROR AL PROCESAR LOS DATOS: {error}")

    except Exception as error:

        print(f"ERROR INESPERADO: {error}")


# Punto de entrada del programa
if __name__ == "__main__":
    analizar_datos()
