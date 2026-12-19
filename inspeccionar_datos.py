
# ============================================================
# PROYECTO: DATAVIZ CHILE
# ACTIVIDAD 3.1: INSPECCION DE DATOS AMBIENTALES
# ============================================================

# Importacion de bibliotecas
import requests
import json
import pandas as pd


# Direccion de la API REST del Gobierno de Chile
API_URL = "https://datos.gob.cl/api/3/action/datastore_search"


# Identificadores de los dos recursos que compararemos
CANDIDATOS = {
    "TRANSPORTE EN RUTA 2024":
        "901174b2-5caf-411c-96f0-866fedf7f838",

    "FUENTES DIFUSAS 2024":
        "226b85df-8419-47a5-a834-40e51476ce6c"
}


# Funcion para obtener los datos desde la API
def obtener_datos(resource_id):

    respuesta = requests.get(
        API_URL,
        params={
            "resource_id": resource_id,
            "limit": 100
        },
        timeout=60
    )

    # Comprobar si la consulta HTTP fue exitosa
    respuesta.raise_for_status()

    # Convertir la respuesta JSON
    datos_json = respuesta.json()

    if not datos_json.get("success"):
        raise ValueError("La consulta no fue exitosa.")

    resultado = datos_json["result"]

    # Obtener los registros
    registros = resultado.get("records", [])

    # Convertir los registros en un DataFrame
    dataframe = pd.DataFrame(registros)

    return resultado, dataframe


# Funcion principal de inspeccion
def inspeccionar():

    print("=" * 70)
    print("DATAVIZ CHILE - INSPECCION DE REGISTROS")
    print("=" * 70)

    # Recorrer los dos conjuntos de datos
    for nombre, resource_id in CANDIDATOS.items():

        print(f"\n\nCONJUNTO: {nombre}")
        print("-" * 70)

        try:

            resultado, df = obtener_datos(resource_id)

            # Mostrar cantidad de registros
            print(f"TOTAL DE REGISTROS: {resultado.get('total')}")
            print(f"MUESTRA RECIBIDA: {len(df)}")

            # Mostrar nombres de las columnas
            print("\nCAMPOS DISPONIBLES:")
            print(df.columns.tolist())

            # Mostrar los primeros cinco registros
            print("\nPRIMEROS CINCO REGISTROS:")
            print(df.head().to_string(index=False))

            # Mostrar tipos de datos
            print("\nTIPOS DE DATOS:")
            print(df.dtypes.to_string())

            # Identificar valores faltantes
            print("\nVALORES FALTANTES EN LA MUESTRA:")
            print(df.isna().sum().to_string())

            # Comprobar y convertir la variable de toneladas
            if "cantidad_toneladas" in df.columns:

                # Obtener los valores originales como texto
                valores_originales = (
                    df["cantidad_toneladas"]
                    .astype("string")
                    .str.strip()
                )

                # Reemplazar la coma decimal por un punto
                valores_normalizados = valores_originales.str.replace(
                    ",", ".", regex=False
                )

                # Convertir los valores a formato numerico
                df["cantidad_toneladas_num"] = pd.to_numeric(
                    valores_normalizados,
                    errors="coerce"
                )

                # Mostrar los valores originales y convertidos
                print("\nCOMPARACION DE CANTIDADES:")

                print(
                    df[[
                        "cantidad_toneladas",
                        "cantidad_toneladas_num"
                    ]].head(10).to_string(index=False)
                )

                # Contabilizar los valores convertidos correctamente
                convertidos = df["cantidad_toneladas_num"].notna().sum()

                # Identificar valores que no pudieron convertirse
                no_convertibles = (
                    valores_originales.notna()
                    & valores_originales.ne("")
                    & df["cantidad_toneladas_num"].isna()
                ).sum()

                print("\nRESULTADO DE LA CONVERSION:")
                print(f"Valores numericos identificados: {convertidos}")
                print(f"Valores no convertibles: {no_convertibles}")

        # Manejo de errores de conexion y solicitudes HTTP
        except requests.exceptions.RequestException as error:

            print(f"ERROR DE CONEXION: {error}")

        # Manejo de errores al procesar la informacion
        except (
            ValueError,
            KeyError,
            TypeError,
            json.JSONDecodeError
        ) as error:

            print(f"ERROR AL PROCESAR LOS DATOS: {error}")

    print("\n" + "=" * 70)
    print("FIN DE LA INSPECCION")
    print("=" * 70)


# Punto de entrada del programa
if __name__ == "__main__":
    inspeccionar()
