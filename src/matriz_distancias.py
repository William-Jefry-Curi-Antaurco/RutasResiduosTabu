import numpy as np
import networkx as nx

from src.mapa_osm import obtener_nodos_cercanos


def calcular_distancia_haversine(lat1, lon1, lat2, lon2):
    """
    Calcula la distancia aproximada entre dos puntos geográficos
    usando la fórmula de Haversine.
    Retorna la distancia en kilómetros.
    """

    radio_tierra_km = 6371

    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)

    diferencia_lat = lat2_rad - lat1_rad
    diferencia_lon = lon2_rad - lon1_rad

    a = (
        np.sin(diferencia_lat / 2) ** 2
        + np.cos(lat1_rad) * np.cos(lat2_rad)
        * np.sin(diferencia_lon / 2) ** 2
    )

    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))

    return radio_tierra_km * c


def generar_matriz_distancias(puntos):
    """
    Genera una matriz de distancias aproximadas entre todos los puntos
    usando la fórmula de Haversine. La matriz es simétrica.
    Retorna distancias en kilómetros.
    """

    puntos = puntos.reset_index(drop=True)
    cantidad_puntos = len(puntos)
    matriz = np.zeros((cantidad_puntos, cantidad_puntos))

    for i in range(cantidad_puntos):
        for j in range(i + 1, cantidad_puntos):
            lat1 = puntos.loc[i, "latitud"]
            lon1 = puntos.loc[i, "longitud"]
            lat2 = puntos.loc[j, "latitud"]
            lon2 = puntos.loc[j, "longitud"]

            distancia = calcular_distancia_haversine(lat1, lon1, lat2, lon2)
            matriz[i][j] = distancia
            matriz[j][i] = distancia

    return matriz


def generar_matriz_distancias_osm(puntos, grafo):
    """
    Genera una matriz de distancias reales por calles usando OpenStreetMap.

    A diferencia de Haversine, esta matriz NO es simétrica: en redes viales
    reales d(A→B) puede ser distinta de d(B→A) por calles de un solo sentido.

    Optimización: un único Dijkstra "uno-a-todos" por nodo origen,
    en lugar de n² Dijkstras "uno-a-uno".

    Retorna distancias en kilómetros. Los pares sin ruta posible quedan
    como float("inf").
    """

    puntos = puntos.reset_index(drop=True)
    cantidad_puntos = len(puntos)

    matriz = np.full((cantidad_puntos, cantidad_puntos), float("inf"))
    np.fill_diagonal(matriz, 0)

    nodos = obtener_nodos_cercanos(grafo, puntos)

    for i in range(cantidad_puntos):
        nodo_origen = nodos[i]

        try:
            distancias_desde_i = nx.single_source_dijkstra_path_length(
                grafo,
                source=nodo_origen,
                weight="length"
            )
        except nx.NodeNotFound:
            continue

        for j in range(cantidad_puntos):
            if i == j:
                continue

            nodo_destino = nodos[j]

            if nodo_origen == nodo_destino:
                matriz[i][j] = 0
                continue

            if nodo_destino in distancias_desde_i:
                matriz[i][j] = distancias_desde_i[nodo_destino] / 1000

    return matriz


def validar_matriz_distancias(matriz):
    """
    Verifica si la matriz contiene distancias infinitas (pares sin ruta).
    Retorna True si la matriz es completamente válida, False si hay infinitos.
    """

    infinitos = int(np.isinf(matriz).sum())

    if infinitos > 0:
        print(
            f"⚠️ La matriz contiene {infinitos} pares sin ruta posible. "
            f"Verifica las restricciones viales o la conectividad del grafo."
        )
        return False

    return True


def reparar_matriz_osm_con_haversine(matriz_osm, puntos):
    """
    Donde la matriz OSM tenga inf (par sin ruta posible), se reemplaza
    por la distancia Haversine equivalente.

    Esto permite que Tabú pueda operar sobre la matriz reparada y, lo más
    importante, CONSERVA el grafo OSM para que el mapa siga dibujando
    rutas por calles en todos los tramos donde sí existe ruta.

    Si toda la matriz era válida, retorna la matriz original sin cambios.
    """

    if not np.isinf(matriz_osm).any():
        return matriz_osm

    matriz_haversine = generar_matriz_distancias(puntos)
    matriz_reparada = matriz_osm.copy()

    mascara_inf = np.isinf(matriz_reparada)
    cantidad_reparados = int(mascara_inf.sum())

    matriz_reparada[mascara_inf] = matriz_haversine[mascara_inf]

    if cantidad_reparados > 0:
        print(
            f"⚠️ Se repararon {cantidad_reparados} pares de la matriz "
            f"con distancia Haversine. El mapa conserva el grafo OSM."
        )

    return matriz_reparada