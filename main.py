import os
import pandas as pd
import numpy as np

from src.mapa_osm import (
    descargar_grafo_desde_puntos,
    aplicar_restricciones_viales,
    aplicar_restricciones_por_coordenadas
)

from src.matriz_distancias import (
    generar_matriz_distancias,
    generar_matriz_distancias_osm,
    validar_matriz_distancias,
    reparar_matriz_osm_con_haversine
)

from src.busqueda_tabu import (
    generar_ruta_inicial,
    calcular_distancia_ruta,
    obtener_nombres_ruta,
    busqueda_tabu
)

from src.division_rutas import dividir_puntos_por_rutas

from src.utilidades import (
    guardar_resultados_csv,
    guardar_resultados_multi_rutas_csv,
    guardar_detalle_rutas_csv,
    guardar_historial_tabu_csv
)

from src.visualizacion import (
    generar_mapa_rutas,
    generar_mapa_general_rutas
)

from src.configuracion import (
    NOMBRE_PROYECTO,
    DISTRITO,
    PROVINCIA,
    REGION,
    ITERACIONES_TABU,
    TAMANO_LISTA_TABU,
    VEHICULOS_ANTIGUOS,
    VEHICULOS_NUEVOS,
    VEHICULOS_FUERA_SERVICIO,
    TURNO,
    TIEMPO_MAXIMO_RUTA_HORAS,
    LUNES_DOBLE_RECORRIDO,
    CAPACIDAD_VEHICULOS_NUEVOS,
    CAPACIDAD_VEHICULOS_ANTIGUOS,
    POBLACION_INDEPENDENCIA,
    GENERACION_PER_CAPITA_KG_DIA,
    GENERACION_TOTAL_TON_DIA
)


from src.reporte_pdf import generar_reporte_pdf


# Parámetros del script de consola
ARCHIVO_PUNTOS = "data/puntos_recoleccion.csv"
CANTIDAD_RUTAS = 2
USAR_OSM = True
VELOCIDAD_PROMEDIO_KMH = 15
TIEMPO_SERVICIO_POR_PUNTO_MIN = 5


def validar_puntos(puntos):
    columnas_requeridas = ["id", "nombre", "latitud", "longitud", "tipo"]

    for columna in columnas_requeridas:
        if columna not in puntos.columns:
            raise ValueError(f"Falta la columna obligatoria: {columna}")

    if puntos.empty:
        raise ValueError("El archivo CSV no contiene puntos.")

    if not (puntos["tipo"] == "deposito").any():
        raise ValueError("Debe existir al menos un punto con tipo 'deposito'.")

    if "demanda_estimada_m3" in puntos.columns:
        puntos["demanda_estimada_m3"] = pd.to_numeric(
            puntos["demanda_estimada_m3"], errors="coerce"
        ).fillna(0)
    else:
        puntos["demanda_estimada_m3"] = 0

    return puntos


def calcular_capacidad_total_flota(
    vehiculos_antiguos, vehiculos_nuevos, vehiculos_fuera_servicio,
    capacidad_antiguos, capacidad_nuevos
):
    capacidad_total = (
        vehiculos_antiguos * capacidad_antiguos +
        vehiculos_nuevos * capacidad_nuevos
    )
    total_vehiculos = vehiculos_antiguos + vehiculos_nuevos

    if total_vehiculos > 0 and vehiculos_fuera_servicio > 0:
        capacidad_promedio = capacidad_total / total_vehiculos
        capacidad_total -= vehiculos_fuera_servicio * capacidad_promedio

    return max(0, capacidad_total)


def asignar_vehiculos_por_demanda(rutas_divididas, vehiculos_nuevos):
    demandas = [
        (i, puntos_ruta["demanda_estimada_m3"].sum())
        for i, puntos_ruta in enumerate(rutas_divididas)
    ]
    demandas.sort(key=lambda x: x[1], reverse=True)

    asignacion = {}
    for posicion, (indice_ruta, _) in enumerate(demandas):
        asignacion[indice_ruta] = "Nuevo" if posicion < vehiculos_nuevos else "Antiguo"

    return asignacion


def imprimir_separador(titulo=""):
    if titulo:
        print("\n" + "=" * 70)
        print(f"  {titulo}")
        print("=" * 70)
    else:
        print("\n" + "-" * 70)


def main():
    imprimir_separador("SISTEMA DE OPTIMIZACIÓN DE RUTAS DE RESIDUOS SÓLIDOS")
    print(f"Proyecto : {NOMBRE_PROYECTO}")
    print(f"Distrito : {DISTRITO} - {PROVINCIA} - {REGION}")
    print(f"Turno    : {TURNO}")

    # 1. Carga y validación
    imprimir_separador("1. CARGA Y VALIDACIÓN DE PUNTOS")

    if not os.path.exists(ARCHIVO_PUNTOS):
        print(f" No se encontró el archivo: {ARCHIVO_PUNTOS}")
        return

    puntos = pd.read_csv(ARCHIVO_PUNTOS)

    try:
        puntos = validar_puntos(puntos)
    except ValueError as error:
        print(f" {error}")
        return

    print(f"Total de puntos cargados : {len(puntos)}")
    print(f"Puntos de recolección    : {len(puntos[puntos['tipo'] != 'deposito'])}")
    print(f"Depósitos                : {len(puntos[puntos['tipo'] == 'deposito'])}")

    # 2. Flota
    imprimir_separador("2. CONFIGURACIÓN DE FLOTA")

    vehiculos_disponibles = max(
        0, VEHICULOS_ANTIGUOS + VEHICULOS_NUEVOS - VEHICULOS_FUERA_SERVICIO
    )

    capacidad_total_flota = calcular_capacidad_total_flota(
        VEHICULOS_ANTIGUOS, VEHICULOS_NUEVOS, VEHICULOS_FUERA_SERVICIO,
        CAPACIDAD_VEHICULOS_ANTIGUOS, CAPACIDAD_VEHICULOS_NUEVOS
    )

    print(f"Vehículos antiguos        : {VEHICULOS_ANTIGUOS}")
    print(f"Vehículos nuevos          : {VEHICULOS_NUEVOS}")
    print(f"Vehículos fuera servicio  : {VEHICULOS_FUERA_SERVICIO}")
    print(f"Vehículos disponibles     : {vehiculos_disponibles}")
    print(f"Capacidad total flota     : {capacidad_total_flota:.1f} m³")
    print(f"Generación estimada       : {GENERACION_TOTAL_TON_DIA:.2f} t/día")
    print(f"Población referencial     : {POBLACION_INDEPENDENCIA:,} hab")

    if vehiculos_disponibles <= 0:
        print("\n No hay vehículos disponibles. Abortando.")
        return

    cantidad_rutas = min(CANTIDAD_RUTAS, vehiculos_disponibles)

    if cantidad_rutas != CANTIDAD_RUTAS:
        print(
            f"\n Se solicitaron {CANTIDAD_RUTAS} rutas pero solo hay "
            f"{vehiculos_disponibles} vehículos. Se usarán {cantidad_rutas}."
        )

    # 3. División de rutas
    imprimir_separador("3. DIVISIÓN DE PUNTOS POR RUTAS")

    try:
        rutas_divididas = dividir_puntos_por_rutas(puntos, cantidad_rutas)
    except ValueError as error:
        print(f" {error}")
        return

    print(f"Rutas generadas: {len(rutas_divididas)}")
    for i, ruta_df in enumerate(rutas_divididas, start=1):
        puntos_recoleccion = len(ruta_df[ruta_df["tipo"] != "deposito"])
        demanda = ruta_df["demanda_estimada_m3"].sum()
        print(f"  - Ruta {i}: {puntos_recoleccion} puntos | demanda {demanda:.2f} m³")

    asignacion_vehiculos = asignar_vehiculos_por_demanda(
        rutas_divididas, VEHICULOS_NUEVOS
    )

    # 4. Descarga del grafo (una sola vez)
    grafo_global = None

    if USAR_OSM:
        imprimir_separador("4. DESCARGA DEL GRAFO OSM Y RESTRICCIONES")
        try:
            grafo_global = descargar_grafo_desde_puntos(puntos)
            grafo_global = aplicar_restricciones_viales(grafo_global)
            grafo_global = aplicar_restricciones_por_coordenadas(grafo_global)
            print(
                f" Grafo listo: {len(grafo_global.nodes)} nodos, "
                f"{len(grafo_global.edges)} aristas."
            )
        except Exception as error:
            print(f" No se pudo usar OSM. Detalle: {error}")
            grafo_global = None
    else:
        imprimir_separador("4. MODO HAVERSINE")
        print("OSM desactivado por configuración.")

    # 5. Optimización por ruta
    imprimir_separador("5. OPTIMIZACIÓN DE RUTAS CON BÚSQUEDA TABÚ")

    resultados_rutas = []
    distancia_inicial_total = 0
    distancia_optimizada_total = 0

    for indice_ruta, puntos_ruta in enumerate(rutas_divididas):
        numero_ruta = indice_ruta + 1
        imprimir_separador(f"Procesando Ruta {numero_ruta}")

        demanda_ruta_m3 = puntos_ruta["demanda_estimada_m3"].sum()
        tipo_vehiculo_asignado = asignacion_vehiculos.get(indice_ruta, "Antiguo")
        capacidad_vehiculo_ruta = (
            CAPACIDAD_VEHICULOS_NUEVOS if tipo_vehiculo_asignado == "Nuevo"
            else CAPACIDAD_VEHICULOS_ANTIGUOS
        )

        ocupacion_porcentaje = (
            (demanda_ruta_m3 / capacidad_vehiculo_ruta) * 100
            if capacidad_vehiculo_ruta > 0 else 0
        )

        print(f"Vehículo: {tipo_vehiculo_asignado} ({capacidad_vehiculo_ruta} m³)")
        print(f"Demanda : {demanda_ruta_m3:.2f} m³ | Ocupación: {ocupacion_porcentaje:.2f}%")

        # Matriz de distancias
        matriz_distancias = None
        grafo_ruta = None

        if grafo_global is not None:
            try:
                print("Calculando matriz OSM...")
                matriz_distancias = generar_matriz_distancias_osm(
                    puntos_ruta, grafo_global
                )
                grafo_ruta = grafo_global

                # Reparar inf sin perder el grafo (clave para el mapa)
                if not validar_matriz_distancias(matriz_distancias):
                    print(" Matriz con inf. Reparando con Haversine, grafo conservado.")
                    matriz_distancias = reparar_matriz_osm_con_haversine(
                        matriz_distancias, puntos_ruta
                    )

            except Exception as error:
                print(f" Error con OSM: {error}. Usando Haversine.")
                matriz_distancias = generar_matriz_distancias(puntos_ruta)
                grafo_ruta = None
        else:
            print("Calculando matriz Haversine...")
            matriz_distancias = generar_matriz_distancias(puntos_ruta)

        # Diagnóstico
        print(f" Grafo: {'OSM' if grafo_ruta else 'None'} | "
              f"Inf en matriz: {bool(np.isinf(matriz_distancias).any())} | "
              f"Dist máx: {matriz_distancias.max():.2f} km")

        # Ruta inicial
        ruta_inicial = generar_ruta_inicial(len(puntos_ruta))
        distancia_inicial = calcular_distancia_ruta(ruta_inicial, matriz_distancias)
        nombres_ruta_inicial = obtener_nombres_ruta(ruta_inicial, puntos_ruta)

        print(f"Ruta inicial: {' -> '.join(nombres_ruta_inicial)}")
        print(f"Distancia inicial: {distancia_inicial:.2f} km")

        # Tabú
        print("\nEjecutando Búsqueda Tabú...")
        mejor_ruta, mejor_distancia, historial = busqueda_tabu(
            matriz_distancias=matriz_distancias,
            cantidad_puntos=len(puntos_ruta),
            iteraciones=ITERACIONES_TABU,
            tamano_lista_tabu=TAMANO_LISTA_TABU
        )

        nombres_mejor_ruta = obtener_nombres_ruta(mejor_ruta, puntos_ruta)
        mejora_km = distancia_inicial - mejor_distancia
        mejora_porcentaje = (
            (mejora_km / distancia_inicial) * 100 if distancia_inicial > 0 else 0
        )

        print(f"Ruta optimizada: {' -> '.join(nombres_mejor_ruta)}")
        print(f"Distancia optimizada: {mejor_distancia:.2f} km")
        print(f"Mejora: {mejora_km:.2f} km ({mejora_porcentaje:.2f}%)")
        print(f"Iteraciones: {len(historial)}")

        # Tiempos
        distancia_para_tiempos = mejor_distancia
        distancia_reportada = mejor_distancia

        if LUNES_DOBLE_RECORRIDO:
            distancia_para_tiempos *= 2
            distancia_reportada *= 2

        puntos_recoleccion_ruta = len(puntos_ruta[puntos_ruta["tipo"] != "deposito"])

        tiempo_traslado_horas = (
            distancia_para_tiempos / VELOCIDAD_PROMEDIO_KMH
            if VELOCIDAD_PROMEDIO_KMH > 0 else 0
        )

        tiempo_servicio_horas = (
            puntos_recoleccion_ruta * TIEMPO_SERVICIO_POR_PUNTO_MIN
        ) / 60

        if LUNES_DOBLE_RECORRIDO:
            tiempo_servicio_horas *= 2

        tiempo_total_horas = tiempo_traslado_horas + tiempo_servicio_horas
        cumple_tiempo = tiempo_total_horas <= TIEMPO_MAXIMO_RUTA_HORAS

        print(f"T. traslado: {tiempo_traslado_horas:.2f} h | "
              f"T. servicio: {tiempo_servicio_horas:.2f} h | "
              f"Total: {tiempo_total_horas:.2f} h | "
              f"Cumple ({TIEMPO_MAXIMO_RUTA_HORAS}h): "
              f"{'' if cumple_tiempo else ''}")

        # Guardado
        archivo_resultados = f"outputs/resultados_ruta_{numero_ruta}.csv"

        guardar_resultados_csv(
            ruta_inicial=ruta_inicial,
            ruta_optimizada=mejor_ruta,
            nombres_ruta_inicial=nombres_ruta_inicial,
            nombres_ruta_optimizada=nombres_mejor_ruta,
            distancia_inicial=distancia_inicial,
            distancia_optimizada=mejor_distancia,
            mejora_km=mejora_km,
            mejora_porcentaje=mejora_porcentaje,
            archivo_salida=archivo_resultados
        )

        archivo_mapa, _ = generar_mapa_rutas(
            puntos=puntos_ruta,
            ruta_inicial=ruta_inicial,
            ruta_optimizada=mejor_ruta,
            archivo_salida=f"outputs/mapa_ruta_{numero_ruta}.html",
            grafo=grafo_ruta
        )

        guardar_historial_tabu_csv(
            historial=historial,
            numero_ruta=numero_ruta,
            archivo_salida=f"outputs/historial_tabu_ruta_{numero_ruta}.csv"
        )

        distancia_inicial_total += distancia_inicial
        distancia_optimizada_total += mejor_distancia

        resultados_rutas.append({
            "ruta": numero_ruta,
            "puntos": len(puntos_ruta) - 1,
            "distancia_inicial_km": round(distancia_inicial, 2),
            "distancia_optimizada_km": round(mejor_distancia, 2),
            "distancia_reportada_km": round(distancia_reportada, 2),
            "mejora_km": round(mejora_km, 2),
            "mejora_porcentaje": round(mejora_porcentaje, 2),
            "demanda_m3": round(demanda_ruta_m3, 2),
            "tipo_vehiculo": tipo_vehiculo_asignado,
            "capacidad_vehiculo_m3": capacidad_vehiculo_ruta,
            "ocupacion_porcentaje": round(ocupacion_porcentaje, 2),
            "ruta_inicial": " -> ".join(nombres_ruta_inicial),
            "ruta_optimizada": " -> ".join(nombres_mejor_ruta),
            "archivo_resultados": archivo_resultados,
            "archivo_mapa": archivo_mapa,
            "historial": historial,
            "puntos_df": puntos_ruta,
            "ruta_inicial_indices": ruta_inicial,
            "ruta_optimizada_indices": mejor_ruta,
            "nombres_ruta_inicial": nombres_ruta_inicial,
            "nombres_ruta_optimizada": nombres_mejor_ruta,
            "distancia_inicial": distancia_inicial,
            "distancia_optimizada": mejor_distancia,
            "grafo": grafo_ruta,
            "tiempo_traslado_horas": round(tiempo_traslado_horas, 2),
            "tiempo_servicio_horas": round(tiempo_servicio_horas, 2),
            "tiempo_total_horas": round(tiempo_total_horas, 2),
            "cumple_tiempo": cumple_tiempo
        })

    # 6. Consolidados
    imprimir_separador("6. GUARDADO DE ARCHIVOS CONSOLIDADOS")

    archivo_resumen_multi = guardar_resultados_multi_rutas_csv(
        resultados_rutas, archivo_salida="outputs/resultados_multi_rutas.csv"
    )
    archivo_detalle = guardar_detalle_rutas_csv(
        resultados_rutas, archivo_salida="outputs/detalle_rutas.csv"
    )
    archivo_mapa_general, _ = generar_mapa_general_rutas(
        resultados_rutas, archivo_salida="outputs/mapa_general_rutas.html"
    )

    print(f"Resumen multi-rutas : {archivo_resumen_multi}")
    print(f"Detalle de rutas    : {archivo_detalle}")
    print(f"Mapa general HTML   : {archivo_mapa_general}")

    # 7. Resultado final
    imprimir_separador("7. RESULTADO FINAL")

    mejora_total_km = distancia_inicial_total - distancia_optimizada_total
    mejora_total_porcentaje = (
        (mejora_total_km / distancia_inicial_total) * 100
        if distancia_inicial_total > 0 else 0
    )

    print(f"Distancia inicial total    : {distancia_inicial_total:.2f} km")
    print(f"Distancia optimizada total : {distancia_optimizada_total:.2f} km")
    print(f"Mejora total               : {mejora_total_km:.2f} km")
    print(f"Mejora porcentual          : {mejora_total_porcentaje:.2f} %")

    if LUNES_DOBLE_RECORRIDO:
        print("\n️Modo lunes doble recorrido ACTIVO.")

    rutas_no_cumplen = [r for r in resultados_rutas if not r["cumple_tiempo"]]
    if rutas_no_cumplen:
        print(f"\n {len(rutas_no_cumplen)} ruta(s) NO cumplen el tiempo máximo:")
        for r in rutas_no_cumplen:
            print(f"   - Ruta {r['ruta']}: {r['tiempo_total_horas']} h")
    else:
        print(f"\ Todas las rutas cumplen {TIEMPO_MAXIMO_RUTA_HORAS} h.")

    rutas_sobrecargadas = [r for r in resultados_rutas if r["ocupacion_porcentaje"] > 100]
    if rutas_sobrecargadas:
        print(f"\n {len(rutas_sobrecargadas)} ruta(s) sobrecargadas:")
        for r in rutas_sobrecargadas:
            print(f"   - Ruta {r['ruta']}: {r['ocupacion_porcentaje']:.2f} %")

    imprimir_separador()
    print("Proceso finalizado correctamente.\n")

    archivo_pdf = generar_reporte_pdf(
        resultados_rutas=resultados_rutas,
        distancia_inicial_total=distancia_inicial_total,
        distancia_optimizada_total=distancia_optimizada_total,
        archivo_salida="outputs/reporte_optimizacion_rutas.pdf"
    )

    print(f"Reporte PDF generado: {archivo_pdf}")
    
if __name__ == "__main__":
    main()