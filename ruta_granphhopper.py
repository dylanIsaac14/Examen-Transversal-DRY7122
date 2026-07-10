import requests


API_KEY = "98299d00-6cd5-4d79-a0f4-721022ccb5cc"


def obtener_coordenadas(ciudad, codigo_pais):
    """
    Busca específicamente una ciudad dentro del país indicado.
    """

    url = "https://nominatim.openstreetmap.org/search"

    pais = "Chile" if codigo_pais == "cl" else "Argentina"

    parametros = {
        "city": ciudad,
        "country": pais,
        "countrycodes": codigo_pais,
        "format": "jsonv2",
        "limit": 5,
        "addressdetails": 1
    }

    encabezados = {
        "User-Agent": "DRY7122-Rutas-Python"
    }

    respuesta = requests.get(
        url,
        params=parametros,
        headers=encabezados,
        timeout=20
    )

    respuesta.raise_for_status()
    resultados = respuesta.json()

    if len(resultados) == 0:
        return None

    # Buscar primero resultados que sean ciudad, pueblo o localidad.
    for resultado in resultados:
        tipo = resultado.get("type", "")
        categoria = resultado.get("category", "")

        if tipo in ["city", "town", "village", "municipality"] or categoria == "place":
            latitud = float(resultado["lat"])
            longitud = float(resultado["lon"])
            nombre = resultado["display_name"]

            return latitud, longitud, nombre

    # Si no encuentra uno de tipo ciudad, utiliza el primer resultado.
    resultado = resultados[0]

    return (
        float(resultado["lat"]),
        float(resultado["lon"]),
        resultado["display_name"]
    )

def seleccionar_transporte():
    while True:
        print("\nSeleccione el medio de transporte:")
        print("1. Automóvil")
        print("2. Bicicleta")
        print("3. Caminando")
        print("S. Salir")

        opcion = input("Ingrese una opción: ").strip().lower()

        if opcion == "1":
            return "car", "Automóvil"

        elif opcion == "2":
            return "bike", "Bicicleta"

        elif opcion == "3":
            return "foot", "Caminando"

        elif opcion == "s":
            return "salir", "Salir"

        else:
            print("Opción incorrecta. Intente nuevamente.")


def calcular_ruta(origen, destino, perfil):
    """
    Envía las coordenadas a GraphHopper para calcular la ruta.
    """

    url = "https://graphhopper.com/api/1/route"

    parametros = [
        ("point", str(origen[0]) + "," + str(origen[1])),
        ("point", str(destino[0]) + "," + str(destino[1])),
        ("profile", perfil),
        ("locale", "es"),
        ("instructions", "true"),
        ("calc_points", "true"),
        ("points_encoded", "true"),
        ("key", API_KEY)
    ]

    respuesta = requests.get(
        url,
        params=parametros,
        timeout=40
    )

    if respuesta.status_code != 200:
        print("\nGraphHopper respondió con un error:")
        print(respuesta.text)
        return None

    return respuesta.json()


def convertir_duracion(milisegundos):
    """
    Convierte la duración desde milisegundos
    a días, horas y minutos.
    """

    minutos_totales = int(milisegundos / 60000)

    dias = minutos_totales // 1440
    resto = minutos_totales % 1440

    horas = resto // 60
    minutos = resto % 60

    if dias > 0:
        return (
            str(dias) + " día(s), " +
            str(horas) + " hora(s) y " +
            str(minutos) + " minuto(s)"
        )

    return (
        str(horas) + " hora(s) y " +
        str(minutos) + " minuto(s)"
    )


def mostrar_narrativa(instrucciones):
    print("\nNARRATIVA DEL VIAJE")
    print("-" * 65)

    if len(instrucciones) == 0:
        print("No se recibieron instrucciones para esta ruta.")
        return

    numero = 1

    for instruccion in instrucciones:
        texto = instruccion.get("text", "Continuar")
        distancia_metros = instruccion.get("distance", 0)

        if distancia_metros >= 1000:
            distancia = str(
                round(distancia_metros / 1000, 2)
            ) + " km"
        else:
            distancia = str(
                round(distancia_metros)
            ) + " metros"

        print(
            str(numero) + ". " +
            texto + " - " +
            distancia
        )

        numero += 1


def main():
    print("=" * 65)
    print("CALCULADORA DE RUTAS ENTRE CHILE Y ARGENTINA")
    print("=" * 65)

    while True:
        ciudad_origen = input(
            "\nCiudad de Origen en Chile o S para salir: "
        ).strip()

        if ciudad_origen.lower() == "s":
            print("Programa finalizado.")
            break

        ciudad_destino = input(
            "Ciudad de Destino en Argentina o S para salir: "
        ).strip()

        if ciudad_destino.lower() == "s":
            print("Programa finalizado.")
            break

        perfil, nombre_transporte = seleccionar_transporte()

        if perfil == "salir":
            print("Programa finalizado.")
            break

        try:
            print("\nBuscando ciudad de origen...")
            origen = obtener_coordenadas(
                ciudad_origen,
                "cl"
            )

            print("Buscando ciudad de destino...")
            destino = obtener_coordenadas(
                ciudad_destino,
                "ar"
            )

            if origen is None:
                print(
                    "No se encontró la ciudad chilena:",
                    ciudad_origen
                )
                continue

            if destino is None:
                print(
                    "No se encontró la ciudad argentina:",
                    ciudad_destino
                )
                continue

            print("\nOrigen encontrado:")
            print(origen[2])

            print("\nDestino encontrado:")
            print(destino[2])

            print("\nCalculando la ruta con GraphHopper...")

            datos = calcular_ruta(
                origen,
                destino,
                perfil
            )

            if datos is None:
                continue

            rutas = datos.get("paths", [])

            if len(rutas) == 0:
                print("No se encontró una ruta disponible.")
                continue

            ruta = rutas[0]

            distancia_metros = ruta["distance"]
            duracion_milisegundos = ruta["time"]

            distancia_km = distancia_metros / 1000
            distancia_millas = distancia_km * 0.621371

            print("\n" + "=" * 65)
            print("RESULTADO DEL VIAJE")
            print("=" * 65)
            print("Ciudad de origen:", ciudad_origen, "- Chile")
            print("Ciudad de destino:", ciudad_destino, "- Argentina")
            print("Medio de transporte:", nombre_transporte)

            print(
                "Distancia en kilómetros:",
                round(distancia_km, 2),
                "km"
            )

            print(
                "Distancia en millas:",
                round(distancia_millas, 2),
                "millas"
            )

            print(
                "Duración aproximada:",
                convertir_duracion(
                    duracion_milisegundos
                )
            )

            instrucciones = ruta.get(
                "instructions",
                []
            )

            mostrar_narrativa(instrucciones)

        except requests.exceptions.Timeout:
            print(
                "\nError: la consulta tardó demasiado."
            )

        except requests.exceptions.ConnectionError:
            print(
                "\nError: no existe conexión a Internet."
            )

        except requests.exceptions.HTTPError as error:
            print(
                "\nError HTTP:",
                error
            )

        except requests.exceptions.RequestException as error:
            print(
                "\nError al consultar la API:",
                error
            )

        except Exception as error:
            print(
                "\nOcurrió un error inesperado:",
                error
            )

        continuar = input(
            "\n¿Desea calcular otra ruta? S/N: "
        ).strip().lower()

        if continuar != "s":
            print("Programa finalizado.")
            break


if __name__ == "__main__":
    main()
