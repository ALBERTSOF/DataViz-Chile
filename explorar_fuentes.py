
# ============================================================
# PROYECTO: DATAVIZ CHILE
# ACTIVIDAD: EXPLORACION DE FUENTES DE DATOS PUBLICOS
# ============================================================

import requests
import json

# Direccion oficial de la API del portal de datos abiertos
API_BASE = "https://datos.gob.cl/api/3/action"

# Tematicas que vamos a investigar
BUSQUEDAS = {
    "EDUCACION": "matricula educacion parvularia",
    "MEDIOAMBIENTE": "emisiones aire transporte",
    "COMERCIO EXTERIOR": "registro exportaciones 2026"
}


# Funcion para consultar la API y obtener datos JSON
def consultar_api(accion, parametros):

    url = f"{API_BASE}/{accion}"

    respuesta = requests.get(
        url,
        params=parametros,
        timeout=30
    )

    respuesta.raise_for_status()

    datos = respuesta.json()

    if not datos.get("success"):
        raise ValueError("La API no pudo completar la consulta.")

    return datos["result"]


# Funcion principal de exploracion
def explorar_fuentes():

    print("=" * 65)
    print("DATAVIZ CHILE - EXPLORACION DE DATOS PUBLICOS")
    print("=" * 65)

    for categoria, termino in BUSQUEDAS.items():

        print(f"\nTEMATICA: {categoria}")
        print("-" * 65)

        try:

            resultado = consultar_api(
                "package_search",
                {
                    "q": termino,
                    "rows": 5
                }
            )

            conjuntos = resultado.get("results", [])

            if not conjuntos:
                print("No se encontraron conjuntos de datos.")
                continue

            for conjunto in conjuntos:

                nombre = conjunto.get("title", "Sin titulo")
                organismo = conjunto.get("organization") or {}
                publicador = organismo.get("title", "No informado")
                actualizacion = conjunto.get(
                    "metadata_modified", "No informada"
                )

                print(f"\nCONJUNTO: {nombre}")
                print(f"ORGANISMO: {publicador}")
                print(f"ACTUALIZACION: {actualizacion}")

                recursos = conjunto.get("resources", [])

                if not recursos:
                    print("No hay recursos asociados.")
                    continue

                for recurso in recursos[:3]:

                    recurso_id = recurso.get("id")
                    formato = recurso.get("format", "No informado")
                    activo = recurso.get("datastore_active", False)

                    print(f"  RECURSO: {recurso.get('name', 'Sin nombre')}")
                    print(f"  FORMATO: {formato}")
                    print(f"  DATASTORE ACTIVO: {activo}")
                    print(f"  RESOURCE ID: {recurso_id}")

                    # Si el recurso tiene DataStore activo,
                    # verificamos que podamos consultar registros.
                    if activo and recurso_id:

                        prueba = consultar_api(
                            "datastore_search",
                            {
                                "resource_id": recurso_id,
                                "limit": 3
                            }
                        )

                        registros = prueba.get("records", [])
                        campos = [
                            campo.get("id")
                            for campo in prueba.get("fields", [])
                        ]

                        print("  CONSULTA DE REGISTROS: EXITOSA")
                        print(f"  TOTAL DE REGISTROS: {prueba.get('total')}")
                        print(f"  MUESTRA RECIBIDA: {len(registros)}")
                        print(f"  CAMPOS: {campos}")

                    elif not activo:
                        print("  CONSULTA DATASTORE: NO HABILITADA")

        except requests.exceptions.RequestException as error:
            print(f"ERROR DE CONEXION: {error}")

        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            print(f"ERROR AL PROCESAR LA RESPUESTA: {error}")

    print("\n" + "=" * 65)
    print("FIN DE LA EXPLORACION")
    print("=" * 65)


# Punto de entrada del programa
if __name__ == "__main__":
    explorar_fuentes()
