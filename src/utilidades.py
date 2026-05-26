import os
import math
import pandas as pd


def _asegurar_carpeta_salida(archivo_salida):
    """
    Crea la carpeta de salida si no existe.
    """

    carpeta = os.path.dirname(archivo_salida)

    if carpeta and not os.path.exists(carpeta):
        os.makedirs(carpeta, exist_ok=True)


def _seguro(valor, decimales=2):
    """
    Convierte un valor a un número redondeado seguro, protegiendo contra
    None, NaN e infinito.
    """

    if valor is None:
        return 0.0

    if isinstance(valor, float) and (math.isnan(valor) or math.isinf(valor)):
        return 0.0

    return round(float(valor), decimales)


def guardar_resultados_csv(
    ruta_inicial,
    ruta_optimizada,
    nombres_ruta_inicial,
    nombres_ruta_optimizada,
    distancia_inicial,
    distancia_optimizada,
    mejora_km,
    mejora_porcentaje,
    archivo_salida="outputs/resultados.csv"
):
    """
    Guarda los resultados principales de la optimización de UNA ruta
    en un archivo CSV.
    """

    _asegurar_carpeta_salida(archivo_salida)

    datos = {
        "ruta_inicial": [" -> ".join(nombres_ruta_inicial)],
        "ruta_optimizada": [" -> ".join(nombres_ruta_optimizada)],
        "distancia_inicial_km": [_seguro(distancia_inicial)],
        "distancia_optimizada_km": [_seguro(distancia_optimizada)],
        "mejora_km": [_seguro(mejora_km)],
        "mejora_porcentaje": [_seguro(mejora_porcentaje)]
    }

    df_resultados = pd.DataFrame(datos)
    df_resultados.to_csv(archivo_salida, index=False, encoding="utf-8-sig")

    return archivo_salida


def guardar_resultados_multi_rutas_csv(
    lista_resultados,
    archivo_salida="outputs/resultados_rutas.csv"
):
    """
    Guarda el resumen de TODAS las rutas optimizadas (cuando se usó
    dividir_puntos_por_rutas con varias rutas) en un único CSV.

    Cada elemento de lista_resultados debe ser un dict con al menos las claves:
      - "ruta": número o identificador de la ruta
      - "puntos_df": DataFrame de los puntos de esa ruta
      - "ruta_inicial_indices": lista de índices de la ruta inicial
      - "ruta_optimizada_indices": lista de índices de la ruta optimizada
      - "nombres_ruta_inicial": lista de nombres en orden inicial
      - "nombres_ruta_optimizada": lista de nombres en orden optimizado
      - "distancia_inicial": distancia total inicial (km)
      - "distancia_optimizada": distancia total optimizada (km)
      - "mejora_km": diferencia de distancia (km)
      - "mejora_porcentaje": mejora porcentual
    """

    _asegurar_carpeta_salida(archivo_salida)

    filas = []

    for resultado in lista_resultados:
        puntos_df = resultado.get("puntos_df")
        cantidad_puntos = len(puntos_df) if puntos_df is not None else 0

        filas.append({
            "ruta": resultado.get("ruta"),
            "cantidad_puntos": cantidad_puntos,
            "ruta_inicial": " -> ".join(resultado.get("nombres_ruta_inicial", [])),
            "ruta_optimizada": " -> ".join(resultado.get("nombres_ruta_optimizada", [])),
            "distancia_inicial_km": _seguro(resultado.get("distancia_inicial")),
            "distancia_optimizada_km": _seguro(resultado.get("distancia_optimizada")),
            "mejora_km": _seguro(resultado.get("mejora_km")),
            "mejora_porcentaje": _seguro(resultado.get("mejora_porcentaje"))
        })

    df = pd.DataFrame(filas)
    df.to_csv(archivo_salida, index=False, encoding="utf-8-sig")

    return archivo_salida


def guardar_detalle_rutas_csv(
    lista_resultados,
    archivo_salida="outputs/detalle_rutas.csv"
):
    """
    Guarda un CSV detallado con una fila por cada punto visitado en cada ruta.
    Incluye el orden de visita, coordenadas y tipo de punto.

    Útil para análisis posterior o para mostrar la secuencia en un visor.
    """

    _asegurar_carpeta_salida(archivo_salida)

    filas = []

    for resultado in lista_resultados:
        numero_ruta = resultado.get("ruta")
        puntos_df = resultado.get("puntos_df")
        ruta_optimizada = resultado.get("ruta_optimizada_indices", [])

        if puntos_df is None:
            continue

        for orden, indice_punto in enumerate(ruta_optimizada):
            punto = puntos_df.loc[indice_punto]

            filas.append({
                "ruta": numero_ruta,
                "orden": orden,
                "nombre": punto.get("nombre"),
                "tipo": punto.get("tipo"),
                "latitud": punto.get("latitud"),
                "longitud": punto.get("longitud")
            })

    df = pd.DataFrame(filas)
    df.to_csv(archivo_salida, index=False, encoding="utf-8-sig")

    return archivo_salida


def guardar_historial_tabu_csv(
    historial,
    numero_ruta=None,
    archivo_salida="outputs/historial_tabu.csv"
):
    """
    Guarda el historial del algoritmo de Búsqueda Tabú en un CSV.
    Muy útil para graficar la convergencia (iteración vs distancia).

    El historial debe ser una lista de dicts con las claves:
      - iteracion
      - distancia_actual
      - mejor_distancia
      - movimiento
      - lista_tabu
    """

    _asegurar_carpeta_salida(archivo_salida)

    filas = []

    for paso in historial:
        filas.append({
            "ruta": numero_ruta,
            "iteracion": paso.get("iteracion"),
            "distancia_actual_km": _seguro(paso.get("distancia_actual")),
            "mejor_distancia_km": _seguro(paso.get("mejor_distancia")),
            "movimiento": str(paso.get("movimiento")),
            "tamano_lista_tabu": len(paso.get("lista_tabu", []))
        })

    df = pd.DataFrame(filas)
    df.to_csv(archivo_salida, index=False, encoding="utf-8-sig")

    return archivo_salida