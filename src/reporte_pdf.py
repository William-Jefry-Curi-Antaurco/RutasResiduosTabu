import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether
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


# ============================================================
# UTILIDADES GENERALES
# ============================================================

def asegurar_carpeta_salida(archivo_salida):
    carpeta = os.path.dirname(archivo_salida)

    if carpeta and not os.path.exists(carpeta):
        os.makedirs(carpeta, exist_ok=True)


def valor_seguro(valor, decimales=2):
    try:
        if valor is None:
            return 0
        return round(float(valor), decimales)
    except Exception:
        return 0


def texto_seguro(valor):
    if valor is None:
        return ""
    return str(valor)


def cortar_texto(texto, max_caracteres=120):
    texto = texto_seguro(texto)

    if len(texto) <= max_caracteres:
        return texto

    return texto[:max_caracteres] + "..."


def crear_tabla(datos, anchos=None, font_size=8):
    tabla = Table(datos, colWidths=anchos, repeatRows=1)

    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#357C29")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),

        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("ALIGN", (0, 1), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),

        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D8E6D3")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F4F8F2")
        ]),

        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    return tabla


def crear_tabla_simple(datos, anchos=None):
    tabla = Table(datos, colWidths=anchos)

    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF5E6")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1F2933")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D8E6D3")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))

    return tabla


def agregar_pie_pagina(canvas, doc):
    canvas.saveState()

    ancho, alto = A4

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748B"))

    texto = f"{NOMBRE_PROYECTO} | Página {doc.page}"
    canvas.drawCentredString(ancho / 2, 0.9 * cm, texto)

    canvas.setStrokeColor(colors.HexColor("#D8E6D3"))
    canvas.line(1.4 * cm, 1.2 * cm, ancho - 1.4 * cm, 1.2 * cm)

    canvas.restoreState()


# ============================================================
# REPORTE PDF COMPLETO
# ============================================================

def generar_reporte_pdf(
    resultados_rutas,
    distancia_inicial_total,
    distancia_optimizada_total,
    archivo_salida="outputs/reporte_optimizacion_rutas.pdf",
    incluir_historial=True,
    incluir_rutas_detalladas=True
):
    """
    Genera un reporte PDF completo del sistema de optimización de rutas.

    Incluye:
    - Portada
    - Resumen ejecutivo
    - Configuración del sistema
    - Resultados generales por ruta
    - Comparación ruta inicial vs ruta optimizada
    - Detalle de puntos visitados
    - Historial de Búsqueda Tabú
    - Archivos generados
    - Conclusiones
    """

    asegurar_carpeta_salida(archivo_salida)

    doc = SimpleDocTemplate(
        archivo_salida,
        pagesize=A4,
        rightMargin=1.4 * cm,
        leftMargin=1.4 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.6 * cm
    )

    estilos = getSampleStyleSheet()

    estilos.add(ParagraphStyle(
        name="TituloProyecto",
        parent=estilos["Title"],
        fontSize=18,
        leading=23,
        textColor=colors.HexColor("#357C29"),
        alignment=TA_CENTER,
        spaceAfter=14
    ))

    estilos.add(ParagraphStyle(
        name="Subtitulo",
        parent=estilos["Heading2"],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#357C29"),
        spaceBefore=14,
        spaceAfter=8
    ))

    estilos.add(ParagraphStyle(
        name="TituloRuta",
        parent=estilos["Heading3"],
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#488F3A"),
        spaceBefore=10,
        spaceAfter=6
    ))

    estilos.add(ParagraphStyle(
        name="TextoNormal",
        parent=estilos["Normal"],
        fontSize=9,
        leading=13,
        alignment=TA_JUSTIFY,
        spaceAfter=6
    ))

    estilos.add(ParagraphStyle(
        name="TextoPequeno",
        parent=estilos["Normal"],
        fontSize=7,
        leading=10,
        alignment=TA_JUSTIFY,
        spaceAfter=4
    ))

    estilos.add(ParagraphStyle(
        name="Centro",
        parent=estilos["Normal"],
        fontSize=9,
        leading=13,
        alignment=TA_CENTER,
        spaceAfter=6
    ))

    contenido = []

    # ============================================================
    # PORTADA
    # ============================================================

    contenido.append(Spacer(1, 1.5 * cm))
    contenido.append(Paragraph(NOMBRE_PROYECTO, estilos["TituloProyecto"]))

    contenido.append(Paragraph(
        "Reporte técnico de optimización de rutas de recolección de residuos sólidos",
        estilos["Centro"]
    ))

    contenido.append(Spacer(1, 0.7 * cm))

    datos_portada = [
        ["Distrito", DISTRITO],
        ["Provincia", PROVINCIA],
        ["Región", REGION],
        ["Algoritmo aplicado", "Búsqueda Tabú"],
        ["Fecha de generación", datetime.now().strftime("%d/%m/%Y %H:%M")]
    ]

    contenido.append(crear_tabla_simple(datos_portada, [6 * cm, 9 * cm]))

    contenido.append(Spacer(1, 1 * cm))

    descripcion = (
        "El presente reporte consolida la información generada por el sistema de "
        "optimización de rutas de recolección de residuos sólidos. Se compara una "
        "ruta inicial con una ruta optimizada mediante el algoritmo de Búsqueda Tabú, "
        "considerando distancias, demanda estimada, capacidad vehicular, ocupación, "
        "mejora obtenida y secuencia de puntos visitados."
    )

    contenido.append(Paragraph(descripcion, estilos["TextoNormal"]))

    contenido.append(PageBreak())

    # ============================================================
    # 1. RESUMEN EJECUTIVO
    # ============================================================

    contenido.append(Paragraph("1. Resumen ejecutivo", estilos["Subtitulo"]))

    mejora_total_km = distancia_inicial_total - distancia_optimizada_total

    if distancia_inicial_total > 0:
        mejora_total_porcentaje = (mejora_total_km / distancia_inicial_total) * 100
    else:
        mejora_total_porcentaje = 0

    resumen = [
        ["Indicador", "Valor"],
        ["Cantidad total de rutas", str(len(resultados_rutas))],
        ["Distancia inicial total", f"{distancia_inicial_total:.2f} km"],
        ["Distancia optimizada total", f"{distancia_optimizada_total:.2f} km"],
        ["Reducción total de distancia", f"{mejora_total_km:.2f} km"],
        ["Mejora porcentual total", f"{mejora_total_porcentaje:.2f} %"],
        ["Turno de operación", TURNO],
        ["Tiempo máximo por ruta", f"{TIEMPO_MAXIMO_RUTA_HORAS} horas"]
    ]

    contenido.append(crear_tabla(resumen, [8 * cm, 7 * cm]))

    contenido.append(Spacer(1, 8))

    interpretacion = (
        f"La optimización permitió reducir la distancia total de "
        f"{distancia_inicial_total:.2f} km a {distancia_optimizada_total:.2f} km, "
        f"obteniendo una mejora aproximada de {mejora_total_porcentaje:.2f} %. "
        "Esta reducción puede representar menor consumo de combustible, menor tiempo "
        "de recorrido y una operación más eficiente para la recolección de residuos."
    )

    contenido.append(Paragraph(interpretacion, estilos["TextoNormal"]))

    # ============================================================
    # 2. CONFIGURACIÓN DEL SISTEMA
    # ============================================================

    contenido.append(Paragraph("2. Configuración general del sistema", estilos["Subtitulo"]))

    configuracion = [
        ["Parámetro", "Valor"],
        ["Nombre del proyecto", NOMBRE_PROYECTO],
        ["Distrito", DISTRITO],
        ["Provincia", PROVINCIA],
        ["Región", REGION],
        ["Algoritmo", "Búsqueda Tabú"],
        ["Iteraciones Tabú", str(ITERACIONES_TABU)],
        ["Tamaño de lista Tabú", str(TAMANO_LISTA_TABU)],
        ["Vehículos antiguos", str(VEHICULOS_ANTIGUOS)],
        ["Vehículos nuevos", str(VEHICULOS_NUEVOS)],
        ["Vehículos fuera de servicio", str(VEHICULOS_FUERA_SERVICIO)],
        ["Capacidad vehículos antiguos", f"{CAPACIDAD_VEHICULOS_ANTIGUOS} m³"],
        ["Capacidad vehículos nuevos", f"{CAPACIDAD_VEHICULOS_NUEVOS} m³"],
        ["Turno", TURNO],
        ["Tiempo máximo por ruta", f"{TIEMPO_MAXIMO_RUTA_HORAS} horas"],
        ["Lunes doble recorrido", "Sí" if LUNES_DOBLE_RECORRIDO else "No"],
        ["Población referencial", f"{POBLACION_INDEPENDENCIA:,} habitantes"],
        ["Generación per cápita", f"{GENERACION_PER_CAPITA_KG_DIA} kg/hab/día"],
        ["Generación total estimada", f"{GENERACION_TOTAL_TON_DIA:.2f} t/día"]
    ]

    contenido.append(crear_tabla(configuracion, [7 * cm, 8 * cm], font_size=7))

    contenido.append(PageBreak())

    # ============================================================
    # 3. RESULTADOS GENERALES POR RUTA
    # ============================================================

    contenido.append(Paragraph("3. Resultados generales por ruta", estilos["Subtitulo"]))

    tabla_rutas = [[
        "Ruta",
        "Vehículo",
        "Capacidad",
        "Demanda",
        "Ocupación",
        "Inicial",
        "Optimizada",
        "Mejora km",
        "Mejora %"
    ]]

    for resultado in resultados_rutas:
        distancia_inicial = valor_seguro(resultado.get("distancia_inicial"))
        distancia_optimizada = valor_seguro(resultado.get("distancia_optimizada"))

        mejora_km = resultado.get("mejora_km")
        if mejora_km is None:
            mejora_km = distancia_inicial - distancia_optimizada

        mejora_porcentaje = resultado.get("mejora_porcentaje")
        if mejora_porcentaje is None:
            if distancia_inicial > 0:
                mejora_porcentaje = (mejora_km / distancia_inicial) * 100
            else:
                mejora_porcentaje = 0

        tabla_rutas.append([
            texto_seguro(resultado.get("ruta")),
            texto_seguro(resultado.get("tipo_vehiculo", "No definido")),
            f"{valor_seguro(resultado.get('capacidad_vehiculo_m3')):.2f} m³",
            f"{valor_seguro(resultado.get('demanda_m3')):.2f} m³",
            f"{valor_seguro(resultado.get('ocupacion_porcentaje')):.2f} %",
            f"{distancia_inicial:.2f}",
            f"{distancia_optimizada:.2f}",
            f"{valor_seguro(mejora_km):.2f}",
            f"{valor_seguro(mejora_porcentaje):.2f} %"
        ])

    contenido.append(crear_tabla(
        tabla_rutas,
        [
            1.1 * cm,
            1.8 * cm,
            1.7 * cm,
            1.6 * cm,
            1.7 * cm,
            1.6 * cm,
            1.8 * cm,
            1.6 * cm,
            1.6 * cm
        ],
        font_size=6.5
    ))

    # ============================================================
    # 4. COMPARACIÓN DE RUTA INICIAL Y OPTIMIZADA
    # ============================================================

    if incluir_rutas_detalladas:
        contenido.append(Paragraph(
            "4. Comparación de ruta inicial y ruta optimizada",
            estilos["Subtitulo"]
        ))

        for resultado in resultados_rutas:
            numero_ruta = resultado.get("ruta", "")
            nombres_inicial = resultado.get("nombres_ruta_inicial", [])
            nombres_optimizada = resultado.get("nombres_ruta_optimizada", [])

            distancia_inicial = valor_seguro(resultado.get("distancia_inicial"))
            distancia_optimizada = valor_seguro(resultado.get("distancia_optimizada"))

            mejora_km = distancia_inicial - distancia_optimizada

            if distancia_inicial > 0:
                mejora_porcentaje = (mejora_km / distancia_inicial) * 100
            else:
                mejora_porcentaje = 0

            contenido.append(Paragraph(f"Ruta {numero_ruta}", estilos["TituloRuta"]))

            tabla_comparacion = [
                ["Indicador", "Ruta inicial", "Ruta optimizada"],
                [
                    "Distancia total",
                    f"{distancia_inicial:.2f} km",
                    f"{distancia_optimizada:.2f} km"
                ],
                [
                    "Mejora obtenida",
                    "-",
                    f"{mejora_km:.2f} km"
                ],
                [
                    "Mejora porcentual",
                    "-",
                    f"{mejora_porcentaje:.2f} %"
                ],
                [
                    "Cantidad de puntos",
                    str(len(nombres_inicial)),
                    str(len(nombres_optimizada))
                ]
            ]

            contenido.append(crear_tabla(
                tabla_comparacion,
                [4 * cm, 5.5 * cm, 5.5 * cm],
                font_size=7
            ))

            contenido.append(Spacer(1, 8))

            # Ruta inicial como lista vertical
            contenido.append(Paragraph("Ruta inicial", estilos["TituloRuta"]))

            tabla_inicial = [["Orden", "Punto visitado"]]

            for orden, nombre in enumerate(nombres_inicial, start=1):
                tabla_inicial.append([
                    str(orden),
                    Paragraph(texto_seguro(nombre), estilos["TextoPequeno"])
                ])

            contenido.append(crear_tabla(
                tabla_inicial,
                [2 * cm, 13 * cm],
                font_size=7
            ))

            contenido.append(Spacer(1, 8))

            # Ruta optimizada como lista vertical
            contenido.append(Paragraph("Ruta optimizada", estilos["TituloRuta"]))

            tabla_optimizada = [["Orden", "Punto visitado"]]

            for orden, nombre in enumerate(nombres_optimizada, start=1):
                tabla_optimizada.append([
                    str(orden),
                    Paragraph(texto_seguro(nombre), estilos["TextoPequeno"])
                ])

            contenido.append(crear_tabla(
                tabla_optimizada,
                [2 * cm, 13 * cm],
                font_size=7
            ))

            contenido.append(Spacer(1, 12))

    contenido.append(PageBreak())

    # ============================================================
    # 5. DETALLE DE PUNTOS VISITADOS POR RUTA
    # ============================================================

    contenido.append(Paragraph("5. Detalle de puntos visitados por ruta", estilos["Subtitulo"]))

    for resultado in resultados_rutas:
        numero_ruta = resultado.get("ruta", "")
        puntos_df = resultado.get("puntos_df")
        ruta_optimizada = resultado.get("ruta_optimizada_indices", [])

        contenido.append(Paragraph(f"Ruta {numero_ruta}", estilos["TituloRuta"]))

        if puntos_df is None or len(ruta_optimizada) == 0:
            contenido.append(Paragraph(
                "No se encontró detalle de puntos para esta ruta.",
                estilos["TextoNormal"]
            ))
            continue

        tabla_puntos = [["Orden", "ID", "Nombre", "Tipo", "Latitud", "Longitud"]]

        for orden, indice_punto in enumerate(ruta_optimizada):
            try:
                punto = puntos_df.loc[indice_punto]

                tabla_puntos.append([
                    str(orden),
                    texto_seguro(punto.get("id", "")),
                    Paragraph(cortar_texto(punto.get("nombre", ""), 60), estilos["TextoPequeno"]),
                    texto_seguro(punto.get("tipo", "")),
                    f"{valor_seguro(punto.get('latitud'), 6):.6f}",
                    f"{valor_seguro(punto.get('longitud'), 6):.6f}"
                ])
            except Exception:
                continue

        contenido.append(crear_tabla(
            tabla_puntos,
            [1.2 * cm, 1.5 * cm, 5.2 * cm, 2.2 * cm, 2.4 * cm, 2.4 * cm],
            font_size=6.5
        ))

        contenido.append(Spacer(1, 10))

    # ============================================================
    # 6. HISTORIAL DE BÚSQUEDA TABÚ
    # ============================================================

    if incluir_historial:
        contenido.append(PageBreak())
        contenido.append(Paragraph("6. Resumen del historial de Búsqueda Tabú", estilos["Subtitulo"]))

        contenido.append(Paragraph(
            "Esta sección muestra una síntesis del proceso iterativo del algoritmo. "
            "Se consideran las primeras y últimas iteraciones registradas para cada ruta, "
            "permitiendo observar la evolución de la distancia durante la búsqueda.",
            estilos["TextoNormal"]
        ))

        for resultado in resultados_rutas:
            numero_ruta = resultado.get("ruta", "")
            historial = resultado.get("historial", [])

            contenido.append(Paragraph(f"Ruta {numero_ruta}", estilos["TituloRuta"]))

            if not historial:
                contenido.append(Paragraph(
                    "No se registró historial Tabú para esta ruta.",
                    estilos["TextoNormal"]
                ))
                continue

            if len(historial) <= 10:
                historial_mostrar = historial
            else:
                historial_mostrar = historial[:5] + historial[-5:]

            tabla_historial = [[
                "Iteración",
                "Distancia actual km",
                "Mejor distancia km",
                "Movimiento",
                "Tamaño lista Tabú"
            ]]

            for paso in historial_mostrar:
                lista_tabu = paso.get("lista_tabu", [])

                tabla_historial.append([
                    texto_seguro(paso.get("iteracion")),
                    f"{valor_seguro(paso.get('distancia_actual')):.2f}",
                    f"{valor_seguro(paso.get('mejor_distancia')):.2f}",
                    cortar_texto(paso.get("movimiento", ""), 35),
                    str(len(lista_tabu)) if isinstance(lista_tabu, list) else "-"
                ])

            contenido.append(crear_tabla(
                tabla_historial,
                [1.8 * cm, 3.2 * cm, 3.2 * cm, 3.4 * cm, 2.5 * cm],
                font_size=6.5
            ))

            contenido.append(Spacer(1, 10))

    # ============================================================
    # 7. ARCHIVOS DE SALIDA
    # ============================================================

    contenido.append(PageBreak())
    contenido.append(Paragraph("7. Archivos de salida generados", estilos["Subtitulo"]))

    archivos = [
        ["Archivo", "Descripción"],
        ["outputs/resultados.csv", "Resultados principales de una ruta."],
        ["outputs/resultados_multi_rutas.csv", "Resumen general de todas las rutas optimizadas."],
        ["outputs/detalle_rutas.csv", "Detalle de puntos visitados por cada ruta."],
        ["outputs/resumen_rutas.csv", "Resumen operativo de rutas."],
        ["outputs/historial_tabu_ruta_X.csv", "Historial de iteraciones del algoritmo Tabú por ruta."],
        ["outputs/mapa_rutas.html", "Mapa interactivo de rutas."],
        ["outputs/mapa_general_rutas.html", "Mapa general con todas las rutas optimizadas."],
        ["outputs/reporte_optimizacion_rutas.pdf", "Reporte técnico en PDF."]
    ]

    contenido.append(crear_tabla(archivos, [6 * cm, 9 * cm], font_size=7))

    # ============================================================
    # 8. CONCLUSIONES
    # ============================================================

    contenido.append(Paragraph("8. Conclusiones", estilos["Subtitulo"]))

    conclusion = (
        "El sistema desarrollado permite optimizar rutas de recolección de residuos "
        "sólidos mediante Búsqueda Tabú, integrando información geográfica, capacidad "
        "vehicular, demanda estimada y restricciones operativas. La comparación entre "
        "la ruta inicial y la ruta optimizada evidencia la utilidad del algoritmo para "
        "reducir distancias recorridas y mejorar la planificación logística."
    )

    contenido.append(Paragraph(conclusion, estilos["TextoNormal"]))

    contenido.append(Spacer(1, 8))

    recomendacion = (
        "Como mejora futura, se recomienda complementar el reporte con capturas de los "
        "mapas HTML, indicadores de tiempo estimado por ruta, consumo aproximado de "
        "combustible, emisiones de CO₂ evitadas y comparación de escenarios con distinta "
        "cantidad de vehículos o turnos de operación."
    )

    contenido.append(Paragraph(recomendacion, estilos["TextoNormal"]))

    doc.build(
        contenido,
        onFirstPage=agregar_pie_pagina,
        onLaterPages=agregar_pie_pagina
    )

    return archivo_salida