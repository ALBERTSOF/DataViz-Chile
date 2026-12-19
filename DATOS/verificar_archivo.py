
# ============================================================
# PROYECTO: DATAVIZ CHILE
# ACTIVIDAD 5: VERIFICACION DEL ARCHIVO CSV
# ============================================================

import pandas as pd
from pathlib import Path


# Identificar la carpeta donde se encuentra este programa
CARPETA_DATOS = Path(__file__).resolve().parent

# Ubicacion del archivo CSV descargado
ARCHIVO_CSV = CARPETA_DATOS / "fuentes_difusas_2024.csv"


# Funcion principal de verificacion
def verificar_archivo():

    print("=" * 70)
    print("DATAVIZ CHILE - VERIFICACION DEL ARCHIVO CSV")
    print("=" * 70)

    # Comprobar que el archivo exista
    if not ARCHIVO_CSV.exists():

        print("ERROR: No se encontro el archivo CSV.")
        print(f"Ubicacion buscada: {ARCHIVO_CSV}")
        return

    try:

        # Leer el archivo utilizando Pandas
        df = pd.read_csv(
            ARCHIVO_CSV,
            encoding="utf-8-sig",
            low_memory=False
        )

        # Mostrar informacion general
        print("\nINFORMACION GENERAL:")

        print(f"Archivo: {ARCHIVO_CSV.name}")
        print(f"Cantidad de registros: {len(df):,}")
        print(f"Cantidad de columnas: {len(df.columns)}")

        # Mostrar los nombres de las columnas
        print("\nCOLUMNAS DISPONIBLES:")
        print(df.columns.tolist())

        # Comprobar registros duplicados
        print("\nVALIDACION DE IDENTIFICADORES:")

        if "_id" in df.columns:

            duplicados = df["_id"].duplicated().sum()

            print(f"Identificadores duplicados: {duplicados}")

        # Comprobar las cantidades de emisiones
        print("\nVALIDACION DE CANTIDADES:")

        if "cantidad_toneladas" in df.columns:

            originales = (
                df["cantidad_toneladas"]
                .astype("string")
                .str.strip()
            )

            normalizados = originales.str.replace(
                ",", ".", regex=False
            )

            toneladas = pd.to_numeric(
                normalizados,
                errors="coerce"
            )

            validos = toneladas.notna().sum()

            no_convertibles = (
                originales.notna()
                & originales.ne("")
                & toneladas.isna()
            ).sum()

            print(f"Valores numericos validos: {validos:,}")
            print(f"Valores no convertibles: {no_convertibles:,}")

            if validos > 0:

                print(
                    f"Emision minima: {toneladas.min():,.4f}"
                )

                print(
                    f"Emision maxima: {toneladas.max():,.4f}"
                )

                print(
                    f"Promedio de emisiones: {toneladas.mean():,.4f}"
                )

        # Comprobar valores faltantes
        print("\nVALORES FALTANTES POR COLUMNA:")

        faltantes = df.isna().sum()

        for columna, cantidad in faltantes.items():

            if cantidad > 0:

                print(f"{columna}: {cantidad:,}")

        # Revisar diversidad de categorias
        print("\nCATEGORIAS IDENTIFICADAS:")

        campos = [
            "region",
            "contaminantes",
            "tipo_fuente",
            "comuna"
        ]

        for campo in campos:

            if campo in df.columns:

                diferentes = df[campo].nunique()

                print(f"{campo}: {diferentes:,} valores diferentes")

        # Mostrar una pequeña muestra
        print("\nPRIMEROS CINCO REGISTROS:")

        print(df.head().to_string(index=False))

        print("\n" + "=" * 70)
        print("FIN DE LA VERIFICACION")
        print("=" * 70)

    except Exception as error:

        print(f"ERROR AL LEER O PROCESAR EL ARCHIVO: {error}")


# Punto de entrada del programa
if __name__ == "__main__":
    verificar_archivo()
