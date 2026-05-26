import numpy as np
import pandas as pd
from sklearn.cluster import KMeans


def dividir_puntos_por_rutas(puntos, cantidad_rutas):
    """
    Divide los puntos de recolección en varias rutas usando agrupamiento geográfico.
    Mantiene el depósito en todas las rutas.

    Si solo se pide una ruta, devuelve todos los puntos en una sola ruta.

    Mejoras aplicadas:
      - Validación explícita de la existencia y unicidad del depósito.
      - Corrección por latitud para que KMeans agrupe por distancia geográfica realista.
      - Preservación del id original del punto (renombrado como 'id_original')
        para no perder la trazabilidad con la fuente de datos.
    """

    # Validación del depósito
    depositos = puntos[puntos["tipo"] == "deposito"]

    if len(depositos) == 0:
        raise ValueError("Debe existir un punto de tipo 'deposito'.")

    if len(depositos) > 1:
        print(f"⚠️ Se encontraron {len(depositos)} depósitos. Se usará el primero.")

    deposito = depositos.head(1)

    # Validación de los puntos de recolección
    puntos_sin_deposito = puntos[puntos["tipo"] != "deposito"].copy().reset_index(drop=True)

    if puntos_sin_deposito.empty:
        raise ValueError("Debe existir al menos un punto de recolección.")

    # Caso especial: una sola ruta
    if cantidad_rutas <= 1:
        df_ruta = pd.concat([deposito, puntos_sin_deposito], ignore_index=True)
        df_ruta = _asignar_ids(df_ruta)
        return [df_ruta]

    # Ajuste del número real de clusters
    cantidad_rutas_real = min(cantidad_rutas, len(puntos_sin_deposito))

    # Corrección por latitud:
    # Un grado de longitud no equivale a un grado de latitud (depende del coseno de la latitud).
    # Escalamos la longitud para que KMeans use distancias geográficas realistas.
    lat_media = puntos_sin_deposito["latitud"].mean()
    factor = np.cos(np.radians(lat_media))

    coordenadas = puntos_sin_deposito[["latitud", "longitud"]].copy()
    coordenadas["longitud"] = coordenadas["longitud"] * factor
    coordenadas = coordenadas.values

    # Agrupamiento con KMeans
    modelo = KMeans(
        n_clusters=cantidad_rutas_real,
        random_state=42,
        n_init=10
    )

    puntos_sin_deposito["grupo"] = modelo.fit_predict(coordenadas)

    # Construcción de las rutas
    rutas = []

    for grupo in range(cantidad_rutas_real):
        puntos_grupo = puntos_sin_deposito[puntos_sin_deposito["grupo"] == grupo].copy()

        if puntos_grupo.empty:
            continue

        puntos_grupo = puntos_grupo.drop(columns=["grupo"])

        df_ruta = pd.concat([deposito, puntos_grupo], ignore_index=True)
        df_ruta = _asignar_ids(df_ruta)

        rutas.append(df_ruta)

    return rutas


def _asignar_ids(df_ruta):
    """
    Asigna un id local 0..n para la ruta, preservando el id original
    bajo el nombre 'id_original' si existía.
    """

    if "id" in df_ruta.columns:
        df_ruta = df_ruta.rename(columns={"id": "id_original"})

    df_ruta = df_ruta.reset_index(drop=True)
    df_ruta["id"] = df_ruta.index

    return df_ruta