import os
import folium
from src.mapa_osm import obtener_nodos_cercanos, obtener_camino_mas_corto


def obtener_coordenadas_ruta_osm(grafo, puntos, ruta):
    """
    Convierte una ruta de puntos en coordenadas siguiendo la red vial real.
    Evita duplicar nodos en la unión entre tramos consecutivos.
    """

    nodos = obtener_nodos_cercanos(grafo, puntos)
    coordenadas = []

    for i in range(len(ruta) - 1):
        origen = ruta[i]
        destino = ruta[i + 1]

        nodo_origen = nodos[origen]
        nodo_destino = nodos[destino]

        try:
            camino = obtener_camino_mas_corto(grafo, nodo_origen, nodo_destino)
        except Exception:
            camino = None

        # Fallback: si no hay camino en la red vial, usar línea recta
        if camino is None or len(camino) == 0:
            lat_o = puntos.loc[origen, "latitud"]
            lon_o = puntos.loc[origen, "longitud"]
            lat_d = puntos.loc[destino, "latitud"]
            lon_d = puntos.loc[destino, "longitud"]

            if i == 0:
                coordenadas.append([lat_o, lon_o])
            coordenadas.append([lat_d, lon_d])
            continue

        for j, nodo in enumerate(camino):
            # Saltar el primer nodo de cada tramo (excepto el primero de toda la ruta)
            # para evitar duplicados en la unión entre tramos
            if i > 0 and j == 0:
                continue

            lat = grafo.nodes[nodo]["y"]
            lon = grafo.nodes[nodo]["x"]
            coordenadas.append([lat, lon])

    return coordenadas


def asegurar_carpeta_salida(archivo_salida):
    """
    Crea la carpeta de salida si no existe.
    """

    carpeta = os.path.dirname(archivo_salida)

    if carpeta and not os.path.exists(carpeta):
        os.makedirs(carpeta, exist_ok=True)


def generar_mapa_rutas(
    puntos,
    ruta_inicial,
    ruta_optimizada,
    archivo_salida="outputs/mapa_rutas.html",
    grafo=None
):
    """
    Genera un mapa interactivo con la ruta inicial y la ruta optimizada.
    Si se envía el grafo de OpenStreetMap, las rutas siguen calles reales.
    """

    asegurar_carpeta_salida(archivo_salida)

    lat_centro = puntos["latitud"].mean()
    lon_centro = puntos["longitud"].mean()

    mapa = folium.Map(
        location=[lat_centro, lon_centro],
        zoom_start=13
    )

    # Capa de marcadores
    capa_marcadores = folium.FeatureGroup(name="Puntos")

    for _, punto in puntos.iterrows():
        color = "red" if punto["tipo"] == "deposito" else "blue"

        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            popup=f"{punto['nombre']} ({punto['tipo']})",
            tooltip=punto["nombre"],
            icon=folium.Icon(color=color)
        ).add_to(capa_marcadores)

    capa_marcadores.add_to(mapa)

    # Coordenadas de rutas
    if grafo is not None:
        coordenadas_ruta_inicial = obtener_coordenadas_ruta_osm(
            grafo,
            puntos,
            ruta_inicial
        )

        coordenadas_ruta_optimizada = obtener_coordenadas_ruta_osm(
            grafo,
            puntos,
            ruta_optimizada
        )
    else:
        coordenadas_ruta_inicial = [
            [puntos.loc[indice, "latitud"], puntos.loc[indice, "longitud"]]
            for indice in ruta_inicial
        ]

        coordenadas_ruta_optimizada = [
            [puntos.loc[indice, "latitud"], puntos.loc[indice, "longitud"]]
            for indice in ruta_optimizada
        ]

    # Capa de ruta inicial
    capa_inicial = folium.FeatureGroup(name="Ruta inicial")

    folium.PolyLine(
        coordenadas_ruta_inicial,
        color="gray",
        weight=4,
        opacity=0.5,
        tooltip="Ruta inicial"
    ).add_to(capa_inicial)

    capa_inicial.add_to(mapa)

    # Capa de ruta optimizada
    capa_optimizada = folium.FeatureGroup(name="Ruta optimizada")

    folium.PolyLine(
        coordenadas_ruta_optimizada,
        color="green",
        weight=5,
        opacity=0.9,
        tooltip="Ruta optimizada"
    ).add_to(capa_optimizada)

    # Marcadores numerados de orden de visita en la ruta optimizada
    for orden, indice_punto in enumerate(ruta_optimizada):
        punto = puntos.loc[indice_punto]

        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            icon=folium.DivIcon(
                icon_size=(30, 30),
                icon_anchor=(15, 15),
                html=(
                    f'<div style="background-color:white;'
                    f'border:2px solid green;border-radius:50%;'
                    f'width:24px;height:24px;text-align:center;'
                    f'font-weight:bold;font-size:12px;line-height:20px;">'
                    f'{orden}</div>'
                )
            )
        ).add_to(capa_optimizada)

    capa_optimizada.add_to(mapa)

    folium.LayerControl().add_to(mapa)

    mapa.save(archivo_salida)

    return archivo_salida, mapa


def generar_mapa_general_rutas(
    lista_resultados,
    archivo_salida="outputs/mapa_general_rutas.html"
):
    """
    Genera un mapa general con todas las rutas optimizadas.
    Cada ruta se dibuja con un color diferente.
    Evita marcadores duplicados cuando varias rutas comparten puntos.
    """

    asegurar_carpeta_salida(archivo_salida)

    colores = [
        "green",
        "blue",
        "red",
        "purple",
        "orange",
        "darkred",
        "cadetblue",
        "darkgreen"
    ]

    # Obtener todas las coordenadas para calcular el centro del mapa
    todas_latitudes = []
    todas_longitudes = []

    for resultado in lista_resultados:
        puntos_ruta = resultado["puntos_df"]

        todas_latitudes.extend(puntos_ruta["latitud"].tolist())
        todas_longitudes.extend(puntos_ruta["longitud"].tolist())

    lat_centro = sum(todas_latitudes) / len(todas_latitudes)
    lon_centro = sum(todas_longitudes) / len(todas_longitudes)

    mapa = folium.Map(
        location=[lat_centro, lon_centro],
        zoom_start=13
    )

    # Conjunto de coordenadas ya marcadas para evitar duplicados
    marcadores_dibujados = set()

    # Dibujar cada ruta
    for indice, resultado in enumerate(lista_resultados):
        puntos_ruta = resultado["puntos_df"]
        ruta_optimizada = resultado["ruta_optimizada_indices"]
        numero_ruta = resultado["ruta"]
        color = colores[indice % len(colores)]
        grafo = resultado.get("grafo")

        # Capa para esta ruta
        capa_ruta = folium.FeatureGroup(name=f"Ruta {numero_ruta}")

        # Marcadores (evitando duplicados)
        for _, punto in puntos_ruta.iterrows():
            clave = (round(punto["latitud"], 6), round(punto["longitud"], 6))

            if clave in marcadores_dibujados:
                continue

            marcadores_dibujados.add(clave)

            if punto["tipo"] == "deposito":
                icono_color = "red"
            else:
                icono_color = "blue"

            folium.Marker(
                location=[punto["latitud"], punto["longitud"]],
                popup=f"Ruta {numero_ruta}: {punto['nombre']} ({punto['tipo']})",
                tooltip=f"Ruta {numero_ruta} - {punto['nombre']}",
                icon=folium.Icon(color=icono_color)
            ).add_to(capa_ruta)

        # Coordenadas de la ruta optimizada
        if grafo is not None:
            coordenadas = obtener_coordenadas_ruta_osm(
                grafo,
                puntos_ruta,
                ruta_optimizada
            )
        else:
            coordenadas = []
            for punto_indice in ruta_optimizada:
                lat = puntos_ruta.loc[punto_indice, "latitud"]
                lon = puntos_ruta.loc[punto_indice, "longitud"]
                coordenadas.append([lat, lon])

        folium.PolyLine(
            coordenadas,
            color=color,
            weight=5,
            opacity=0.8,
            tooltip=f"Ruta {numero_ruta}"
        ).add_to(capa_ruta)

        capa_ruta.add_to(mapa)

    folium.LayerControl().add_to(mapa)

    mapa.save(archivo_salida)

    return archivo_salida, mapa


# AGREGAR EN visualizacion.py

def generar_mapa_puntos_iniciales(puntos, archivo_salida="outputs/mapa_puntos_iniciales.html"):
    """
    Genera un mapa interactivo con todos los puntos de recolección y el depósito.
    Se ejecuta ANTES de la optimización para visualizar la distribución geográfica.
    """
    import folium
    from folium.plugins import HeatMap
    import os

    # Crear carpeta si no existe
    carpeta = os.path.dirname(archivo_salida)
    if carpeta and not os.path.exists(carpeta):
        os.makedirs(carpeta, exist_ok=True)

    # Calcular centro del mapa
    lat_centro = puntos["latitud"].mean()
    lon_centro = puntos["longitud"].mean()

    # Crear mapa
    mapa = folium.Map(
        location=[lat_centro, lon_centro],
        zoom_start=14,
        control_scale=True
    )

    # Separar depósito y puntos de recolección
    deposito = puntos[puntos["tipo"] == "deposito"]
    puntos_recoleccion = puntos[puntos["tipo"] != "deposito"]

    # Agregar depósito
    for _, punto in deposito.iterrows():
        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            popup=f"DEPOSITO: {punto['nombre']}",
            tooltip=f"{punto['nombre']} (DEPOSITO)",
            icon=folium.Icon(color="red", icon="home", prefix="fa")
        ).add_to(mapa)

    # Agregar puntos de recolección
    for _, punto in puntos_recoleccion.iterrows():
        color_map = {
            "punto_basura": "darkred",
            "sector": "blue",
            "referencia": "green",
            "recicladora": "purple"
        }
        color = color_map.get(punto["tipo"], "orange")

        demanda = punto.get("demanda_estimada_m3", 0)
        popup_text = f"{punto['nombre']}\nTipo: {punto['tipo']}\nDemanda: {demanda} m³"

        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            popup=popup_text,
            tooltip=punto['nombre'],
            icon=folium.Icon(color=color, icon="trash", prefix="fa")
        ).add_to(mapa)

    # Heatmap de concentración
    heat_data = [[row["latitud"], row["longitud"]] for _, row in puntos_recoleccion.iterrows()]
    HeatMap(heat_data, min_opacity=0.3, radius=15, blur=10).add_to(mapa)

    folium.LayerControl().add_to(mapa)
    mapa.save(archivo_salida)

    return archivo_salida, mapa


def generar_mapa_solo_ruta(puntos, ruta, nombre_ruta, archivo_salida, grafo=None, color="blue", distancia_km=None):
    """
    Genera un mapa interactivo con UNA SOLA ruta (inicial o optimizada).
    Útil para comparar antes/después.
    """
    from src.utilidades import _asegurar_carpeta_salida
    import folium

    _asegurar_carpeta_salida(archivo_salida)

    # Calcular centro
    lat_centro = puntos["latitud"].mean()
    lon_centro = puntos["longitud"].mean()

    mapa = folium.Map(location=[lat_centro, lon_centro], zoom_start=13, control_scale=True)

    # Marcadores de puntos
    for _, punto in puntos.iterrows():
        color_marker = "red" if punto["tipo"] == "deposito" else "blue"
        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            popup=f"{punto['nombre']} ({punto['tipo']})",
            tooltip=punto["nombre"],
            icon=folium.Icon(color=color_marker)
        ).add_to(mapa)

    # Coordenadas de la ruta
    if grafo is not None:
        from src.visualizacion import obtener_coordenadas_ruta_osm
        coordenadas = obtener_coordenadas_ruta_osm(grafo, puntos, ruta)
    else:
        coordenadas = [[puntos.loc[idx, "latitud"], puntos.loc[idx, "longitud"]] for idx in ruta]

    # Dibujar ruta
    folium.PolyLine(
        coordenadas,
        color=color,
        weight=5,
        opacity=0.9,
        tooltip=nombre_ruta
    ).add_to(mapa)

    # Numerar orden de visita
    for orden, idx in enumerate(ruta):
        punto = puntos.loc[idx]
        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            icon=folium.DivIcon(
                icon_size=(30, 30),
                icon_anchor=(15, 15),
                html=f'<div style="background-color:white;border:2px solid {color};border-radius:50%;width:24px;height:24px;text-align:center;font-weight:bold;font-size:12px;line-height:20px;">{orden}</div>'
            )
        ).add_to(mapa)

    # Título con distancia (si se proporciona)
    distancia_texto = f" - Distancia: {distancia_km:.2f} km" if distancia_km is not None else ""
    titulo_html = f'''
    <div style="position: fixed; top: 10px; left: 50px; z-index: 1000; background-color: white; padding: 8px 15px; border-radius: 8px; border: 2px solid {color}; font-weight: bold;">
        {nombre_ruta}{distancia_texto}
    </div>
    '''
    mapa.get_root().html.add_child(folium.Element(titulo_html))

    mapa.save(archivo_salida)
    return archivo_salida, mapa