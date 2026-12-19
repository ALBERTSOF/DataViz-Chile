
# ============================================================
# PROYECTO: DATAVIZ CHILE
# ACTIVIDAD 3.3: VALIDACION AMPLIADA DE CALIDAD DE DATOS
# ============================================================

import requests
import pandas as pd
import json


# Direccion de la API REST
API_URL = "https://datos.gob.cl/api/3/action/datastore_search"

# Identificador del conjunto de fuentes difusas 2024
RESOURCE_ID = "226b85df-8419-47a5-a834-40e51476ce6c"

# Posiciones donde examinaremos los registros
POSICIONES = [0, 100000, 300000, 600000]

# Cantidad de registros por muestra
TAMANO_MUESTRA = 100


# Funcion para consultar una muestra de datos
def consultar_muestra(offset):

    respuesta = requests.get(
        API_URL,
        params={
            "resource_id": RESOURCE_ID,
            "limit": TAMANO_MUESTRA,
            "offset": offset,
            "sort": "_id asc"
        },
        timeout=60
    )

    respuesta.raise_for_status()

    datos_json = respuesta.json()

    if not datos_json.get("success"):
        raise ValueError("La API no pudo completar la consulta.")

    resultado = datos_json["result"]

    df = pd.DataFrame(resultado.get("records", []))

    return resultado, df


# Funcion para comprobar la calidad de los datos
def validar_calidad():

    muestras = []

    print("=" * 75)
    print("DATAVIZ CHILE - VALIDACION AMPLIADA")
    print("=" * 75)

    for posicion in POSICIONES:

        print(f"\nMUESTRA CON OFFSET: {posicion}")
        print("-" * 75)

        try:

            resultado, df = consultar_muestra(posicion)

            if df.empty:
                print("No se recibieron registros para esta posicion.")
                continue

            muestras.append(df)

            print(f"TOTAL DISPONIBLE: {resultado.get('total')}")
            print(f"REGISTROS RECIBIDOS: {len(df)}")

            # Comprobar cantidades de emisiones
            valores = (
                df["cantidad_toneladas"]
                .astype("string")
                .str.strip()
                .str.replace(",", ".", regex=False)
            )

            cantidades = pd.to_numeric(
                valores,
                errors="coerce"
            )

            # Comprobar coordenadas
            latitud = pd.to_numeric(
                df["Lat"].astype("string").str.strip(),
                errors="coerce"
            )

            longitud = pd.to_numeric(
                df["Lon"].astype("string").str.strip(),
                errors="coerce"
            )

            coordenadas_validas = (
                latitud.notna() & longitud.notna()
            )

            print("\nCALIDAD DE LAS VARIABLES:")

            print(
                "Cantidades numericas:",
                cantidades.notna().sum()
            )

            print(
                "Cantidades no convertibles:",
                valores.notna().sum() - cantidades.notna().sum()
            )

            print(
                "Latitudes disponibles:",
                latitud.notna().sum()
            )

            print(
                "Longitudes disponibles:",
                longitud.notna().sum()
            )

            print(
                "Pares de coordenadas completos:",
                coordenadas_validas.sum()
            )

            # Comprobar campos geograficos y ambientales
            campos = [
                "tipo_fuente",
                "contaminantes",
                "region",
                "provincia",
                "comuna",
                "Rural o Urbano"
            ]

            print("\nVALORES FALTANTES POR CAMPO:")

            for campo in campos:

                serie = df[campo].astype("string").str.strip()

                faltantes = (
                    serie.isna() | serie.eq("")
                ).sum()

                print(f"{campo}: {faltantes}")

        except requests.exceptions.RequestException as error:

            print(f"ERROR DE CONEXION: {error}")

        except (
            ValueError,
            KeyError,
            TypeError,
            json.JSONDecodeError
        ) as error:

            print(f"ERROR AL PROCESAR DATOS: {error}")

    # Analisis conjunto de las muestras
    if muestras:

        df_total = pd.concat(muestras, ignore_index=True)

        print("\n" + "=" * 75)
        print("RESUMEN GENERAL DE LAS MUESTRAS")
        print("=" * 75)

        print("Total de registros examinados:", len(df_total))

        print(
            "Registros duplicados por identificador:",
            df_total["_id"].duplicated().sum()
        )

        print(
            "Regiones diferentes identificadas:",
            df_total["region"].nunique()
        )

        print(
            "Contaminantes diferentes identificados:",
            df_total["contaminantes"].nunique()
        )

        print(
            "Tipos de fuentes diferentes:",
            df_total["tipo_fuente"].nunique()
        )

    print("\n" + "=" * 75)
    print("FIN DE LA VALIDACION")
    print("=" * 75)


# Punto de entrada del programa
if __name__ == "__main__":
    validar_calidad()
