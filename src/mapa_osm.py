import osmnx as ox
import networkx as nx
import pandas as pd
from math import cos, radians


# Configuración recomendada de OSMnx
ox.settings.use_cache = True
ox.settings.log_console = False


# Compatibilidad entre versiones de OSMnx para la función de distancia geodésica
try:
    from osmnx.distance import great_circle
except ImportError:
    try:
        from osmnx.distance import great_circle_vec as great_circle
    except ImportError:
        from geopy.distance import geodesic

        def great_circle(lat1, lon1, lat2, lon2):
            return geodesic((lat1, lon1), (lat2, lon2)).meters


def quedarse_componente_principal(grafo):
    """
    Conserva solo el componente fuertemente conectado más grande del grafo.
    Esto garantiza que existe ruta entre cualquier par de nodos restantes
    y evita que algunos puntos queden en una 'isla' desconectada.
    """

    if nx.is_strongly_connected(grafo):
        return grafo

    componentes = list(nx.strongly_connected_components(grafo))
    componente_grande = max(componentes, key=len)

    grafo_conexo = grafo.subgraph(componente_grande).copy()

    nodos_eliminados = len(grafo.nodes) - len(grafo_conexo.nodes)
    if nodos_eliminados > 0:
        print(
            f"⚠️ Se eliminaron {nodos_eliminados} nodos para garantizar "
            f"conectividad del grafo."
        )

    return grafo_conexo


def descargar_grafo_desde_puntos(puntos, margen=0.05):
    """
    Descarga la red vial desde OpenStreetMap usando como referencia
    los puntos cargados en el CSV.

    El margen amplía el área de búsqueda alrededor de los puntos.
    Por defecto 0.05 grados ≈ 5.5 km de margen, suficiente para garantizar
    que las calles de conexión estén incluidas.
    """

    norte = puntos["latitud"].max() + margen
    sur = puntos["latitud"].min() - margen
    este = puntos["longitud"].max() + margen
    oeste = puntos["longitud"].min() - margen

    print("\nDescargando red vial desde OpenStreetMap...")
    print("Esto puede tardar unos segundos.")

    bbox = (oeste, sur, este, norte)

    try:
        grafo = ox.graph_from_bbox(
            bbox,
            network_type="drive"
        )
    except Exception as e:
        raise RuntimeError(
            f"No se pudo descargar el grafo desde OpenStreetMap. "
            f"Verifica tu conexión a internet. Error original: {e}"
        )

    # Garantizar que el grafo es totalmente conexo
    grafo = quedarse_componente_principal(grafo)

    print("Red vial descargada correctamente.")
    print(f"Nodos del grafo: {len(grafo.nodes)}")
    print(f"Calles/aristas del grafo: {len(grafo.edges)}")

    return grafo


def obtener_nodos_cercanos(grafo, puntos, distancia_maxima_metros=200):
    """
    Convierte cada coordenada del CSV al nodo más cercano de la red vial.
    Avisa si algún punto está muy lejos de cualquier calle.
    """

    nodos = []

    for _, punto in puntos.iterrows():
        nodo = ox.distance.nearest_nodes(
            grafo,
            X=punto["longitud"],
            Y=punto["latitud"]
        )

        # Distancia del punto real al nodo asignado
        lat_nodo = grafo.nodes[nodo]["y"]
        lon_nodo = grafo.nodes[nodo]["x"]

        distancia = great_circle(
            punto["latitud"], punto["longitud"],
            lat_nodo, lon_nodo
        )

        if distancia > distancia_maxima_metros:
            nombre = punto.get("nombre", f"id={punto.get('id', '?')}")
            print(
                f"⚠️ Punto '{nombre}' está a {distancia:.0f} m del nodo asignado. "
                f"Puede generar tramos rectos visibles en el mapa."
            )

        nodos.append(nodo)

    return nodos


def calcular_distancia_red_vial(grafo, nodo_origen, nodo_destino):
    """
    Calcula la distancia más corta por calles entre dos nodos.
    Retorna la distancia en kilómetros.
    """

    try:
        distancia_metros = nx.shortest_path_length(
            grafo,
            source=nodo_origen,
            target=nodo_destino,
            weight="length"
        )

        return distancia_metros / 1000

    except nx.NetworkXNoPath:
        return float("inf")


def obtener_camino_mas_corto(grafo, nodo_origen, nodo_destino):
    """
    Obtiene el camino más corto entre dos nodos de la red vial.
    Retorna una lista de nodos.
    """

    try:
        camino = nx.shortest_path(
            grafo,
            source=nodo_origen,
            target=nodo_destino,
            weight="length"
        )
        return camino

    except nx.NetworkXNoPath:
        return []


def _verificar_conectividad(grafo):
    """
    Verifica si el grafo quedó desconectado y avisa al usuario.
    """

    componentes = list(nx.weakly_connected_components(grafo))

    if len(componentes) > 1:
        print(
            f"⚠️ El grafo quedó desconectado en {len(componentes)} componentes "
            f"tras aplicar restricciones. Algunas rutas podrían no ser alcanzables."
        )


def aplicar_restricciones_viales(grafo, archivo_restricciones="data/vias_restringidas.csv"):
    """
    Elimina del grafo las vías restringidas para camiones recolectores.
    Las restricciones se leen desde un archivo CSV con columna 'nombre_via'.

    Tras filtrar, se queda con el componente principal para mantener conectividad.
    """

    try:
        restricciones = pd.read_csv(archivo_restricciones)
    except FileNotFoundError:
        print("No se encontró archivo de restricciones viales. Se usará el grafo original.")
        return grafo

    if "nombre_via" not in restricciones.columns:
        print("El archivo de restricciones debe tener una columna llamada 'nombre_via'.")
        return grafo

    vias_restringidas = restricciones["nombre_via"].dropna().tolist()

    aristas_a_eliminar = set()

    for u, v, key, data in grafo.edges(keys=True, data=True):
        nombre = data.get("name") or ""

        if isinstance(nombre, list):
            nombre_texto = " ".join(str(n) for n in nombre)
        else:
            nombre_texto = str(nombre)

        nombre_texto_lower = nombre_texto.lower()

        for via in vias_restringidas:
            if via.lower() in nombre_texto_lower:
                aristas_a_eliminar.add((u, v, key))
                break

    grafo_filtrado = grafo.copy()
    grafo_filtrado.remove_edges_from(aristas_a_eliminar)

    print(f"Vías restringidas eliminadas: {len(aristas_a_eliminar)}")

    # Garantizar conectividad después de filtrar
    grafo_filtrado = quedarse_componente_principal(grafo_filtrado)

    _verificar_conectividad(grafo_filtrado)

    return grafo_filtrado


def aplicar_restricciones_por_coordenadas(
    grafo,
    archivo_restricciones="data/vias_restringidas_coordenadas.csv"
):
    """
    Elimina aristas del grafo cercanas a coordenadas restringidas.
    Sirve para bloquear pasajes o vías que no son transitables para camiones.

    Optimizado con filtro previo por bounding box.
    Tras filtrar, se queda con el componente principal para mantener conectividad.
    """

    try:
        restricciones = pd.read_csv(archivo_restricciones)
    except FileNotFoundError:
        print("No se encontró archivo de restricciones por coordenadas.")
        return grafo

    columnas_requeridas = ["latitud", "longitud", "radio_metros"]

    for columna in columnas_requeridas:
        if columna not in restricciones.columns:
            print(f"Falta la columna requerida: {columna}")
            return grafo

    grafo_filtrado = grafo.copy()
    aristas_a_eliminar = set()

    for _, restriccion in restricciones.iterrows():
        lat_r = restriccion["latitud"]
        lon_r = restriccion["longitud"]
        radio = restriccion["radio_metros"]

        # Bounding box aproximado para descartar aristas lejanas rápidamente
        delta_lat = radio / 111000
        cos_lat = cos(radians(lat_r))
        delta_lon = radio / (111000 * cos_lat) if cos_lat != 0 else delta_lat

        for u, v, key, data in grafo.edges(keys=True, data=True):
            lat_u = grafo.nodes[u]["y"]
            lon_u = grafo.nodes[u]["x"]

            u_dentro_bbox = (
                abs(lat_u - lat_r) <= delta_lat and
                abs(lon_u - lon_r) <= delta_lon
            )

            if u_dentro_bbox:
                distancia_u = great_circle(lat_r, lon_r, lat_u, lon_u)

                if distancia_u <= radio:
                    aristas_a_eliminar.add((u, v, key))
                    continue

            lat_v = grafo.nodes[v]["y"]
            lon_v = grafo.nodes[v]["x"]

            v_dentro_bbox = (
                abs(lat_v - lat_r) <= delta_lat and
                abs(lon_v - lon_r) <= delta_lon
            )

            if v_dentro_bbox:
                distancia_v = great_circle(lat_r, lon_r, lat_v, lon_v)

                if distancia_v <= radio:
                    aristas_a_eliminar.add((u, v, key))

    grafo_filtrado.remove_edges_from(aristas_a_eliminar)

    # Eliminar nodos huérfanos
    nodos_huerfanos = [
        n for n in grafo_filtrado.nodes
        if grafo_filtrado.degree(n) == 0
    ]
    grafo_filtrado.remove_nodes_from(nodos_huerfanos)

    print(f"Aristas eliminadas por coordenadas restringidas: {len(aristas_a_eliminar)}")

    if nodos_huerfanos:
        print(f"Nodos huérfanos eliminados: {len(nodos_huerfanos)}")

    # Garantizar conectividad después de filtrar
    grafo_filtrado = quedarse_componente_principal(grafo_filtrado)

    _verificar_conectividad(grafo_filtrado)

    return grafo_filtrado