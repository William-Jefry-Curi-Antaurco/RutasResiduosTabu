def calcular_distancia_ruta(ruta, matriz_distancias):
    """
    Calcula la distancia total de una ruta.
    La ruta es una lista de índices de puntos.
    Ejemplo: [0, 1, 2, 3, 4, 5, 0]
    """

    distancia_total = 0

    for i in range(len(ruta) - 1):
        origen = ruta[i]
        destino = ruta[i + 1]
        distancia_total += matriz_distancias[origen][destino]

    return distancia_total


def generar_ruta_inicial(cantidad_puntos):
    """
    Genera una ruta inicial simple.
    Siempre inicia y termina en el depósito, que será el punto 0.
    """

    deposito = 0

    ruta = list(range(cantidad_puntos))
    ruta.append(deposito)

    return ruta


def obtener_nombres_ruta(ruta, puntos):
    """
    Convierte una ruta de índices en nombres de lugares.
    """

    nombres = []

    for indice in ruta:
        nombres.append(puntos.loc[indice, "nombre"])

    return nombres


def generar_vecinos(ruta):
    """
    Genera rutas vecinas intercambiando dos puntos de recolección.
    No se intercambia el depósito, que está en la posición inicial y final.
    """

    vecinos = []

    # Se empieza en 1 para no mover el depósito inicial
    # Se termina en len(ruta)-2 para no mover el depósito final
    for i in range(1, len(ruta) - 2):
        for j in range(i + 1, len(ruta) - 1):
            nueva_ruta = ruta.copy()

            # Intercambio de dos puntos
            nueva_ruta[i], nueva_ruta[j] = nueva_ruta[j], nueva_ruta[i]

            # Movimiento realizado (simétrico: (a,b) == (b,a))
            movimiento = tuple(sorted((ruta[i], ruta[j])))

            vecinos.append((nueva_ruta, movimiento))

    return vecinos


def obtener_mejor_vecino(vecinos, matriz_distancias, lista_tabu, mejor_distancia_global):
    """
    Obtiene el mejor vecino admisible según la menor distancia total.
    Un vecino es admisible si:
      - su movimiento no es tabú, O
      - cumple el criterio de aspiración (mejora la mejor solución global).
    """

    mejor_ruta = None
    mejor_movimiento = None
    mejor_distancia = float("inf")

    for ruta_vecina, movimiento in vecinos:
        distancia = calcular_distancia_ruta(ruta_vecina, matriz_distancias)

        es_tabu = movimiento in lista_tabu
        aspiracion = distancia < mejor_distancia_global

        if (not es_tabu) or aspiracion:
            if distancia < mejor_distancia:
                mejor_ruta = ruta_vecina
                mejor_movimiento = movimiento
                mejor_distancia = distancia

    return mejor_ruta, mejor_movimiento, mejor_distancia


def busqueda_tabu(matriz_distancias, cantidad_puntos, iteraciones=100,
                  tamano_lista_tabu=5, max_sin_mejora=20):
    """
    Ejecuta el algoritmo de Búsqueda Tabú para optimizar una ruta.

    Parámetros:
      - matriz_distancias: matriz con las distancias entre puntos.
      - cantidad_puntos: número total de puntos (incluyendo el depósito).
      - iteraciones: número máximo de iteraciones.
      - tamano_lista_tabu: tamaño máximo de la lista tabú (FIFO).
      - max_sin_mejora: número máximo de iteraciones sin mejora antes de detener.
    """

    ruta_actual = generar_ruta_inicial(cantidad_puntos)
    distancia_actual = calcular_distancia_ruta(ruta_actual, matriz_distancias)

    mejor_ruta = ruta_actual.copy()
    mejor_distancia = distancia_actual

    lista_tabu = []
    historial = []
    iteraciones_sin_mejora = 0

    for iteracion in range(1, iteraciones + 1):
        vecinos = generar_vecinos(ruta_actual)

        mejor_vecino, mejor_movimiento, mejor_distancia_vecino = obtener_mejor_vecino(
            vecinos, matriz_distancias, lista_tabu, mejor_distancia
        )

        # Si no hay vecinos admisibles, se termina
        if mejor_vecino is None:
            break

        # Se actualiza la solución actual (aunque sea peor: característica de Tabú)
        ruta_actual = mejor_vecino
        distancia_actual = mejor_distancia_vecino

        # Se agrega el movimiento a la lista tabú (FIFO)
        lista_tabu.append(mejor_movimiento)
        if len(lista_tabu) > tamano_lista_tabu:
            lista_tabu.pop(0)

        # Actualización de la mejor solución global
        if distancia_actual < mejor_distancia:
            mejor_ruta = ruta_actual.copy()
            mejor_distancia = distancia_actual
            iteraciones_sin_mejora = 0
        else:
            iteraciones_sin_mejora += 1

        historial.append({
            "iteracion": iteracion,
            "distancia_actual": distancia_actual,
            "mejor_distancia": mejor_distancia,
            "movimiento": mejor_movimiento,
            "lista_tabu": lista_tabu.copy()
        })

        # Criterio de parada por estancamiento
        if iteraciones_sin_mejora >= max_sin_mejora:
            break

    return mejor_ruta, mejor_distancia, historial