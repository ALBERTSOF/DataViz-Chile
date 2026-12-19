
# ============================================================
# PROYECTO: DATAVIZ CHILE
# ACTIVIDAD 4: DESCARGA DE DATOS AMBIENTALES
# ============================================================

import requests
import pandas as pd
import time

from pathlib import Path


# Direccion de la API REST del Gobierno de Chile
API_URL = "https://datos.gob.cl/api/3/action/datastore_search"

# Identificador del conjunto de fuentes difusas 2024
RESOURCE_ID = "226b85df-8419-47a5-a834-40e51476ce6c"

# Cantidad de registros por consulta
TAMANO_LOTE = 10000

# Carpeta donde se encuentra este programa
CARPETA_DATOS = Path(__file__).resolve().parent

# Archivo CSV de salida
ARCHIVO_SALIDA = CARPETA_DATOS / "fuentes_difusas_2024.csv"


# Funcion para consultar un lote de registros
def consultar_lote(session, offset):

    parametros = {
        "resource_id": RESOURCE_ID,
        "limit": TAMANO_LOTE,
        "offset": offset,
        "sort": "_id asc",
        "include_total": "true" if offset == 0 else "false"
    }

    respuesta = session.get(
        API_URL,
        params=parametros,
        timeout=180
    )

    respuesta.raise_for_status()

    datos_json = respuesta.json()

    if not datos_json.get("success"):
        raise ValueError("La consulta a la API no fue exitosa.")

    resultado = datos_json["result"]

    registros = resultado.get("records", [])
    total = resultado.get("total")

    return registros, total


# Funcion principal de descarga
def descargar_datos():

    CARPETA_DATOS.mkdir(exist_ok=True)

    total_descargado = 0
    total_esperado = None
    offset = 0
    primera_pagina = True

    print("=" * 70)
    print("DATAVIZ CHILE - DESCARGA DE DATOS")
    print("=" * 70)

    try:

        with requests.Session() as session:

            while True:

                registros, total = consultar_lote(
                    session,
                    offset
                )

                if primera_pagina:
                    total_esperado = total

                if not registros:
                    break

                df = pd.DataFrame(registros)

                # Guardar el primer lote y agregar los siguientes
                df.to_csv(
                    ARCHIVO_SALIDA,
                    mode="w" if primera_pagina else "a",
                    header=primera_pagina,
                    index=False,
                    encoding="utf-8-sig"
                )

                total_descargado += len(registros)

                print(
                    f"Registros descargados: "
                    f"{total_descargado:,} de {total_esperado:,}"
                )

                # Actualizar la posicion de la siguiente consulta
                offset += len(registros)

                primera_pagina = False

                # Comprobar si se completo la descarga
                if (
                    total_esperado is not None
                    and total_descargado >= total_esperado
                ):
                    break

                # Detenerse si se recibio un lote incompleto
                if len(registros) < TAMANO_LOTE:
                    break

                time.sleep(0.2)

        print("\n" + "=" * 70)
        print("RESULTADO DE LA DESCARGA")
        print("=" * 70)

        print(f"Total esperado: {total_esperado}")
        print(f"Total descargado: {total_descargado}")
        print(f"Archivo generado: {ARCHIVO_SALIDA}")

        if (
            total_esperado is not None
            and total_descargado == total_esperado
        ):
            print("ESTADO: DESCARGA COMPLETA")

        else:
            print("ESTADO: DESCARGA INCOMPLETA O POR VERIFICAR")

        print("=" * 70)

    except requests.exceptions.RequestException as error:

        print(f"ERROR DE CONEXION: {error}")
        print("El archivo podria estar incompleto.")

    except (ValueError, KeyError, TypeError) as error:

        print(f"ERROR AL PROCESAR LOS DATOS: {error}")


# Punto de entrada del programa
if __name__ == "__main__":
    descargar_datos()
