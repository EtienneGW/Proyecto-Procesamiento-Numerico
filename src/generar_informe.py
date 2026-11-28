"""Generacion del informe PDF del proyecto de la Ley de Moore.

Usa los numeros calculados por moore.py (informe/resultados.json) para que el
PDF y el programa nunca contradigan sus cifras. Se ejecuta desde moore.py:

    python src/moore.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE = Path(__file__).resolve().parent.parent
FIGURAS = BASE / "figuras"
INFORME = BASE / "informe"


def estilos() -> dict:
    base = getSampleStyleSheet()
    return {
        "titulo": ParagraphStyle(
            "Titulo", parent=base["Title"], fontSize=20, leading=25, spaceAfter=10
        ),
        "h1": ParagraphStyle(
            "H1", parent=base["Heading1"], fontSize=14, leading=17,
            spaceBefore=12, spaceAfter=6, textColor=colors.HexColor("#1f3864"),
        ),
        "h2": ParagraphStyle(
            "H2", parent=base["Heading2"], fontSize=11, leading=14,
            spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#2e5c8a"),
        ),
        "cuerpo": ParagraphStyle(
            "Cuerpo", parent=base["BodyText"], fontSize=9.5, leading=13.5,
            alignment=TA_JUSTIFY, spaceAfter=6,
        ),
        "centro": ParagraphStyle(
            "Centro", parent=base["BodyText"], fontSize=9, leading=12,
            alignment=TA_CENTER, spaceAfter=8,
        ),
        "codigo": ParagraphStyle(
            "Codigo", parent=base["BodyText"], fontName="Courier", fontSize=6.2,
            leading=7.6, backColor=colors.HexColor("#f4f4f4"),
        ),
        "url": ParagraphStyle(
            "Url", parent=base["BodyText"], fontSize=6, leading=7.5,
            splitLongWords=1,
        ),
    }


def tabla(datos: list[list[str]], anchos: list[float] | None = None) -> Table:
    t = Table(datos, colWidths=anchos, hAlign="CENTER")
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3864")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9aa5b1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#eef2f7")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return t


def extraer_funciones(nombres: list[str]) -> str:
    """Extrae del codigo fuente solo las funciones que se muestran en el PDF."""
    ruta = BASE / "src" / "moore.py"
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    salida: list[str] = []
    actual = False
    for linea in lineas:
        if linea.startswith("def "):
            nombre = linea[4:].split("(")[0]
            actual = nombre in nombres
        if actual:
            salida.append(linea)
    return "\n".join(salida)


def generar(r: dict) -> Path:
    """Escribe informe/Informe_autogenerado.pdf y devuelve su ruta."""
    e = r["embebidos"]
    i = r["interpolacion"]
    g = r["integracion"]
    s = r["segmentacion"]
    est = estilos()
    historia: list = []

    def P(texto: str) -> None:
        historia.append(Paragraph(texto, est["cuerpo"]))

    def H1(texto: str) -> None:
        historia.append(Paragraph(texto, est["h1"]))

    def H2(texto: str) -> None:
        historia.append(Paragraph(texto, est["h2"]))

    def fig(nombre: str, pie: str) -> None:
        historia.append(Image(str(FIGURAS / nombre), width=15.8 * cm, height=9.7 * cm))
        historia.append(Paragraph(pie, est["centro"]))

    # --- Portada ---
    historia.append(Spacer(1, 2.2 * cm))
    historia.append(Paragraph("Ley de Moore: analisis numerico del crecimiento "
                              "de transistores por procesador", est["titulo"]))
    historia.append(Paragraph("Proyecto final de Procesamiento Numerico", est["h2"]))
    historia.append(Paragraph("Universidad Tecnologica de Bolivar", est["cuerpo"]))
    historia.append(Paragraph("Fecha: 28 de noviembre de 2026", est["cuerpo"]))
    historia.append(Spacer(1, 0.7 * cm))
    historia.append(tabla([
        ["Integrante", "Carrera", "Tarea"],
        ["Nerlis Otero", "Ing. de Sistemas", "Descarga, limpieza y datos de OWID"],
        ["Mark Pastrana", "Ing. de Sistemas", "Minimos cuadrados, duplicacion y epocas"],
        ["Jose Vega", "Ing. de Sistemas", "Graficas, marco teorico y objetivos"],
        ["Pedro Pallares", "Ing. de Sistemas", "Validacion, sensibilidad e integracion"],
        ["Luis Padilla", "Ing. Mecatronica", "Dataset de embebidos y su ajuste"],
        ["Josue Arrieta", "Ing. Mecatronica", "Interpolacion y analisis de errores"],
    ], [3.2 * cm, 4.2 * cm, 9.2 * cm]))
    historia.append(Spacer(1, 0.5 * cm))
    P("Equipo conformado por 4 estudiantes de Ingenieria de Sistemas y 2 de "
      "Ingenieria Mecatronica. Analisis de resultados, conclusiones y revision "
      "final: los seis integrantes.")
    historia.append(PageBreak())

    # --- 1 ---
    H1("1. Descripcion del problema")
    P("Gordon Moore observo en 1965 que la cantidad de transistores por circuito "
      "integrado crecia de forma aproximadamente exponencial, duplicandose cada "
      "dos anios. El proyecto estudia si los datos publicados de transistores por "
      "microprocesador entre 1971 y 2021 se ajustan a ese modelo y cuantifica el "
      "error del ajuste mediante metodos numericos.")
    P("Preguntas que responde el trabajo: (1) cual es el tiempo real de duplicacion "
      "segun los datos, (2) que error se comete al estimar un anio que no se uso en "
      "el ajuste, (3) cual es el area bajo la curva y que error tienen el trapecio "
      "y Simpson, y (4) crecen igual los procesadores de proposito general y los "
      "procesadores embebidos.")

    # --- 2 ---
    H1("2. Marco teorico")
    H2("2.1 Modelo exponencial y tiempo de duplicacion")
    P("Si N(t) = N0 * exp(k*(t - t0)), el tiempo de duplicacion cumple "
      "2 = exp(k*T), por lo que T = ln(2)/k. La prediccion teorica de Moore "
      "corresponde a T = 2 anios.")
    H2("2.2 Linealizacion y minimos cuadrados")
    P("Aplicando logaritmo natural: y = ln N(t) = a + b*t, con b = ln(2)/T. "
      "Los parametros se obtienen minimizando la suma de los cuadrados de los "
      "residuos. Las ecuaciones normales son n*a + b*suma(x) = suma(y) y "
      "a*suma(x) + b*suma(x^2) = suma(x*y). Se implementan directamente y se "
      "validan contra numpy.polyfit.")
    H2("2.3 Interpolacion y errores")
    P("Se retira un anio real del conjunto, se reajusta el modelo con los demas "
      "y se estima el valor ausente. Como metodo alternativo se usa interpolacion "
      "de Lagrange con cuatro anios vecinos, sobre ln N. Se reportan el error "
      "absoluto |real - estimado|, el relativo |real - estimado|/|real| y el "
      "porcentual, este ultimo multiplicado por 100.")
    H2("2.4 Integracion numerica")
    P("El area bajo la curva en [a, b] con n subintervalos de ancho h se aproxima "
      "con trapecio h/2*(y0 + 2*suma(yi) + yn) y con Simpson 1/3 "
      "h/3*(y0 + 4*suma(impares) + 2*suma(pares) + yn), con n par. Como el modelo "
      "es exponencial, su integral exacta (exp(a + b*t)/b) sirve como valor de "
      "referencia. Integrar transistores respecto al tiempo produce "
      "transistores-anio: una medida de exposicion acumulada de capacidad de "
      "computo, no una cantidad total de transistores fabricados.")

    # --- 3 ---
    H1("3. Justificacion")
    P("La Ley de Moore explica en gran medida la reduccion de costos y el aumento "
      "de capacidad del hardware que sostienen el software actual. Para la "
      "ingenieria de sistemas es importante verificar en datos reales cuanto se "
      "cumple la tendencia y por que se desacelera; para la ingenieria "
      "mecatronica es util contrastarla con el desarrollo de microcontroladores "
      "embebidos, donde la memoria SRAM es una metrica disponible y citable.")
    P("El proyecto integra tres temas del curso con un fenomeno propio de la "
      "carrera y con datos de acceso publico, por lo que los resultados son "
      "reproducibles y verificables.")

    # --- 4 ---
    H1("4. Objetivos")
    P("<b>General:</b> modelar numericamente el crecimiento de transistores por "
      "procesador y evaluar su concordancia con la Ley de Moore.")
    P("<b>Especificos:</b> (1) ajustar una curva exponencial por minimos "
      "cuadrados linealizando con logaritmo; (2) estimar el tiempo de duplicacion "
      "y su error frente a 2 anios; (3) interpolar un anio retirado y medir el "
      "error; (4) calcular el area con trapecio y Simpson y compararla con el "
      "valor exacto; (5) comparar la tendencia de sistemas y de mecanotronica.")

    # --- 5 ---
    H1("5. Analisis del problema")
    H2("5.1 Solucion propuesta y variables")
    P("Se linealiza el modelo con ln N, se ajusta una recta por ecuaciones "
      "normales, se obtiene T = ln(2)/b y se valida contra polyfit. Despues se "
      "evaluan sensibilidad por valores repetidos, segmentacion temporal, "
      "interpolacion de un anio retirado e integracion numerica.")
    historia.append(tabla([
        ["Elemento", "Descripcion"],
        ["Variable independiente", "Anio de introduccion del procesador (t)"],
        ["Variable dependiente", "Numero de transistores por chip (N) y ln N"],
        ["Instrumento", "Sin medicion propia: datos recopilados por OWID"],
        ["Cantidad", f"{r['n_observaciones']} observaciones entre "
                      f"{int(r['rango_anios'][0])} y {int(r['rango_anios'][1])}"],
        ["Serie embebida", f"{e['n_chips']} chips con SRAM en bytes y datasheet"],
    ], [4.5 * cm, 12.1 * cm]))
    H2("5.2 Origen de los datos y tratamiento")
    P("Los datos de sistemas provienen de Our World in Data (OWID), "
      "'Moore's law: The number of transistors per microprocessor', a partir de "
      "Rupp (2022), Microprocessor Trend Data. Descarga: 20 de noviembre de 2026. "
      f"El archivo tiene {r['n_observaciones']} filas, "
      f"{r['anios_faltantes']} anios ausentes dentro del rango y "
      f"{r['duplicados']} filas que repiten un valor de transistores ya observado. "
      "El ajuste principal usa todos los puntos; la prueba de sensibilidad "
      "conserva solo el anio mas antiguo de cada valor distinto. La decision "
      "queda documentada aqui y en el README.")
    P("La serie embebida se construye con SRAM en el chip (bytes), con la "
      "frecuencia maxima en MHz como respaldo. No se usan transistores porque no "
      "se encontraron cifras verificables para todos los microcontroladores. "
      "Cada fila incluye URL de fuente y fecha de consulta (28/11/2026).")

    # --- 6 ---
    H1("6. Resultados numericos")
    H2("6.1 Ajuste por minimos cuadrados")
    historia.append(tabla([
        ["Magnitud", "Valor"],
        ["a (intercepto)", f"{r['a']:.6f}"],
        ["b (pendiente)", f"{r['b']:.6f}"],
        ["a con np.polyfit", f"{r['a_polyfit']:.6f}"],
        ["b con np.polyfit", f"{r['b_polyfit']:.6f}"],
        ["|diferencia| en a / b", f"{r['diferencia_a']:.2e} / {r['diferencia_b']:.2e}"],
        ["T = ln(2)/b", f"{r['T']:.3f} anios"],
        ["Error frente a 2 anios", f"{r['error_T']:.2f} %"],
        ["T con valores unicos", f"{r['T_unicos']:.3f} anios "
                                  f"({r['n_unicos']} puntos)"],
    ], [7.0 * cm, 9.6 * cm]))
    P(f"La segmentacion en {s['corte']} (/{s['n_temprano']} puntos antes y "
      f"{s['n_tardio']} despues) da T = {s['T_temprano']:.3f} anios antes y "
      f"T = {s['T_tardio']:.3f} anios despues, lo que muestra una desaceleracion "
      "en la epoca reciente.")
    H2("6.2 Interpolacion del anio retirado")
    historia.append(tabla([
        ["Metodo", "Real", "Estimado", "Error abs.", "Error rel.", "Error %"],
        ["Modelo reajustado", f"{i['modelo']['real']:.4e}",
         f"{i['modelo']['estimado']:.4e}", f"{i['modelo']['absoluto']:.3e}",
         f"{i['modelo']['relativo']:.4f}", f"{i['modelo']['porcentual']:.2f} %"],
        ["Lagrange local", f"{i['lagrange']['real']:.4e}",
         f"{i['lagrange']['estimado']:.4e}", f"{i['lagrange']['absoluto']:.3e}",
         f"{i['lagrange']['relativo']:.4f}", f"{i['lagrange']['porcentual']:.2f} %"],
    ], [3.2 * cm, 2.6 * cm, 2.6 * cm, 2.5 * cm, 2.2 * cm, 2.5 * cm]))
    P("El anio retirado fue 1999; los nodos locales "
      f"usados fueron {', '.join(str(int(x)) for x in i['nodos'])}.")
    H2("6.3 Integracion numerica")
    historia.append(tabla([
        ["Metodo", "Area (transistores-anio)", "Error % vs exacta"],
        ["Integral exacta del modelo", f"{g['exacta']:.6e}", "0.000000"],
        ["Trapecio propio (n=50)", f"{g['trapecio']:.6e}",
         f"{g['error_trapecio']:.6f}"],
        ["Simpson 1/3 propio (n=50)", f"{g['simpson']:.6e}",
         f"{g['error_simpson']:.9f}"],
        ["np.trapezoid", f"{g['numpy']:.6e}", "-"],
        ["scipy.integrate.simpson", f"{g['scipy']:.6e}", "-"],
        ["Trapecio sobre datos originales", f"{g['trapecio_datos']:.6e}",
         f"{g['error_trapecio_datos']:.4f}"],
    ], [5.8 * cm, 6.0 * cm, 4.8 * cm]))
    P("El trapecio y Simpson se aplican sobre una malla uniforme de 50 "
      "subintervalos del modelo ajustado, porque los anios del CSV original no "
      "estan igualmente espaciados. El ultimo renglon muestra el trapecio sobre "
      "los anios irregulares observados, que mide la curva real muestreada y no "
      "el modelo continuo.")
    H2("6.4 Serie embebida")
    historia.append(tabla([
        ["Magnitud", "Sistemas (transistores)", "Mecatronica (SRAM)"],
        ["Chips / observaciones", f"{r['n_observaciones']}", f"{e['n_chips']}"],
        ["b", f"{r['b']:.6f}", f"{e['b']:.6f}"],
        ["T (anios)", f"{r['T']:.3f}", f"{e['T']:.3f}"],
        ["Diferencia de T", "-", f"{e['diferencia_T']:.3f} anios "
                                  f"({e['error_vs_sistemas']:.2f} %)"],
    ], [5.2 * cm, 5.4 * cm, 6.0 * cm]))

    # --- 7 ---
    H1("7. Graficas")
    fig("01_datos_curva.png", "Figura 1. Datos observados y curva exponencial ajustada.")
    fig("02_escala_log.png", "Figura 2. Los mismos datos en escala logaritmica; "
                              "la tendencia lineal confirma el modelo exponencial.")
    fig("03_comparacion_moore.png", "Figura 3. Crecimiento normalizado frente a la "
                                     "prediccion teorica de Moore.")
    fig("04_error_interpolacion.png", "Figura 4. Error porcentual de la estimacion "
                                       "del anio retirado.")
    fig("05_area_integrada.png", "Figura 5. Area bajo el modelo ajustado.")
    fig("06_comparativa_embedded.png", "Figura 6. Comparacion de las dos series, "
                                        "normalizadas a su primer dato.")

    # --- 8 ---
    H1("8. Analisis de resultados")
    P(f"El ajuste global da b = {r['b']:.6f} y un tiempo de duplicacion de "
      f"{r['T']:.3f} anios, con un error del {r['error_T']:.2f} % frente a los "
      "2 anios de la prediccion clasica. La coincidencia con np.polyfit es "
      "practicamente exacta; las diferencias estan en el orden de la precision "
      "numerica, lo que valida la implementacion propia.")
    P(f"Al conservar solo un punto por valor distinto, T pasa a "
      f"{r['T_unicos']:.3f} anios; la sensibilidad es moderada y permite usar el "
      "ajuste con todos los puntos como resultado principal. La segmentacion "
      f"muestra T = {s['T_temprano']:.3f} anios antes de {s['corte']} y "
      f"T = {s['T_tardio']:.3f} anios despues: la tendencia se desacelera en las "
      "ultimas decadas, explicando parte del error global.")
    P("La estimacion de 1999 tiene un error del "
      f"{i['modelo']['porcentual']:.2f} % con el modelo reajustado y del "
      f"{i['lagrange']['porcentual']:.2f} % con Lagrange local. El error del "
      "modelo reajustado es elevado porque el valor real de 1999 queda por debajo "
      "de la tendencia exponencial global; Lagrange sigue los puntos vecinos y "
      "reduce el error en ese tramo. Esto ilustra la diferencia entre ajuste "
      "global e interpolacion local.")
    P(f"El area exacta del modelo es {g['exacta']:.4e} transistores-anio. El "
      f"trapecio comete {g['error_trapecio']:.6f} % y Simpson "
      f"{g['error_simpson']:.9f} %: Simpson es mucho mas preciso porque la "
      "funcion exponencial es suave y el metodo es de orden cuatro. El trapecio "
      "sobre los anios observados difiere porque integra una curva distinta: los "
      "datos muestreados, no el modelo continuo.")
    H2("8.1 Interpretacion de la integral y limitaciones de la metrica embebida")
    P("La unidad transistores-anio resume la capacidad de computo acumulada en el "
      "periodo, de modo que areas mayores indican mayor densidad sostenida en el "
      "tiempo. No debe interpretarse como numero de transistores vendidos ni como "
      "promedio anual sin dividir antes por la duracion del intervalo.")
    P("La serie embebida usa SRAM en bytes: es una medida de capacidad de "
      "almacenamiento interno, no de densidad de transistores. Su tiempo de "
      "duplicacion no es directamente comparable con el de Moore y debe leerse "
      "como una tendencia de capacidad de los microcontroladores, no como una "
      "verificacion de la Ley de Moore en ese dominio. Ademas, chips con la misma "
      "cantidad de SRAM pueden tener arquitecturas y procesos muy distintos.")

    # --- 9 ---
    H1("9. Conclusiones")
    P("1. La implementacion propia de minimos cuadrados reproduce np.polyfit, y "
      "el tiempo de duplicacion obtenido cuantifica cuanto se aparta la serie "
      "real de los 2 anios teoricos.")
    P("2. Los valores repetidos y la desaceleracion reciente influyen en el "
      "resultado global; por eso se documentan la sensibilidad y la segmentacion.")
    P("3. La interpolacion permite estimar un anio ausente; la comparacion entre "
      "metodos muestra que la interpolacion local puede ser mejor que el ajuste "
      "global cuando el dato retirado se aparta de la tendencia.")
    P("4. Simpson 1/3 es sensiblemente mas exacto que el trapecio para el modelo "
      "exponencial, y la integral exacta proporciona la referencia necesaria para "
      "medir ese error.")
    P("5. La comparacion con procesadores embebidos es cualitativa: la SRAM "
      "crece con otra logica y no sustituye el conteo de transistores.")

    # --- 10 ---
    H1("10. Referencias")
    P("Rupp, K. (2022), Microprocessor Trend Data; procesado por Our World in "
      "Data: 'Moore's law: The number of transistors per microprocessor'. "
      "Recuperado el 20/11/2026 de "
      "https://ourworldindata.org/grapher/transistors-per-microprocessor")
    emb_df = pd.read_csv(BASE / "data" / "procesadores_embebidos.csv")
    filas = [["Chip", "Anio", "Fuente consultada (28/11/2026)"]]
    for _, fila in emb_df.iterrows():
        url = str(fila["fuente_url"])
        filas.append([str(fila["chip"]), str(int(fila["anio"])),
                      Paragraph(url, est["url"])])
    historia.append(tabla(filas, [3.4 * cm, 1.8 * cm, 11.4 * cm]))

    # --- 11 ---
    H1("11. Codigo documentado (extracto)")
    P("El programa completo esta en src/moore.py. A continuacion se muestran las "
      "funciones numericas principales, comentadas en el propio codigo fuente.")
    historia.append(Preformatted(
        extraer_funciones([
            "minimos_cuadrados", "tiempo_duplicacion", "error_porcentual",
            "trapecio", "simpson", "trapecio_irregular", "lagrange",
        ]), est["codigo"]))

    # Salida de respaldo: no sobrescribe el informe final exportado desde el DOCX.
    ruta_pdf = INFORME / "Informe_autogenerado.pdf"
    documento = SimpleDocTemplate(
        str(ruta_pdf), pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="Proyecto final de Procesamiento Numerico - Ley de Moore",
        author="Equipo Procesamiento Numerico",
    )
    documento.build(historia)
    return ruta_pdf
