# Proyecto-Procesamiento-Numerico

**Ley de Moore: transistores por procesador a través de los años**

Proyecto final de Procesamiento Numérico · Universidad Tecnológica de Bolívar

> Guía de estudio para los integrantes: [`GUIA_DE_ESTUDIO.md`](GUIA_DE_ESTUDIO.md)

## Descripción

Este proyecto estudia cómo ha crecido el número de transistores por microprocesador desde 1971 y comprueba, con métodos numéricos, si ese crecimiento sigue la Ley de Moore (la cantidad de transistores de un chip se duplica aproximadamente cada 2 años).

Además, se compara la tendencia de los procesadores de propósito general (enfoque de Ingeniería de Sistemas) con la de los microcontroladores y procesadores embebidos (enfoque de Ingeniería Mecatrónica), usando SRAM en el chip como métrica verificable.

## Preguntas que responde el proyecto

- ¿Cuál es el tiempo real de duplicación de los transistores según los datos?
- ¿Qué error tiene el modelo al estimar un año que no se usó en el ajuste?
- ¿Cuál es el área bajo la curva en un periodo y qué error tienen el trapecio y Simpson?
- ¿Crecen igual los procesadores de propósito general y los embebidos?

## Métodos numéricos

| Tema | Uso en el proyecto | Valor de referencia |
|---|---|---|
| Ajuste por mínimos cuadrados | Se linealiza con ln N y se ajusta una recta; el tiempo de duplicación es T = ln(2)/b | `np.polyfit` y los 2 años de Moore |
| Interpolación (Lagrange o Newton) | Se retira un año real, se estima y se calcula el error | Dato real del año retirado |
| Integración numérica (trapecio y Simpson 1/3) | Área bajo la curva (unidad: transistores-año) | Integral exacta del modelo, `np.trapezoid` y `scipy.integrate.simpson` |

En todos los casos se reportan el error absoluto, el relativo y el porcentual.

## Datos

### Procesadores de propósito general (Ingeniería de Sistemas)

- **Archivo:** `data/transistors-per-microprocessor.csv`
- **Fuente:** Our World in Data (OWID), "Moore's law: The number of transistors per microprocessor".
- **Fuente original:** Rupp, K. (2022). *Microprocessor Trend Data*.
- **Enlace:** https://ourworldindata.org/grapher/transistors-per-microprocessor
- **Fecha de descarga:** 20 de noviembre de 2026.
- **Contenido:** 39 observaciones entre 1971 y 2021, con años irregulares (no todos los años están presentes). Columnas: `entity`, `code`, `year`, `transistors`.
- **Origen:** no hay medición propia; los datos son recopilados por terceros y procesados por OWID.

**Cita sugerida:**
Rupp (2022) – processed by Our World in Data. "Moore's law: The number of transistors per microprocessor" [dataset]. Rupp, "Microprocessor Trend Data" [original data]. Recuperado el 20 de noviembre de 2026 de https://ourworldindata.org/grapher/transistors-per-microprocessor

**Tratamiento de valores repetidos:** hay años consecutivos con el mismo valor de transistores. El ajuste principal usa todos los puntos, y se hace una prueba de sensibilidad conservando solo el año más antiguo de cada valor distinto. La decisión y sus resultados se documentan en el informe.

### Procesadores embebidos (Ingeniería Mecatrónica)

- **Archivo:** `data/procesadores_embebidos.csv`
- **Columnas:** `chip`, `anio`, `metrica`, `valor`, `unidad`, `frecuencia_mhz`, `fuente_url`, `fecha_consulta`.
- **Métrica:** memoria SRAM en el chip (bytes), con frecuencia máxima (MHz) como respaldo. No se usan transistores porque no se encontraron fuentes citables para todos los microcontroladores.
- **Regla:** cada dato tiene URL de fuente verificable (datasheet del fabricante o referencia citada) y fecha de consulta (28/11/2026). No se incluyen cifras sin fuente.
- **Limitación:** SRAM es capacidad de almacenamiento, no densidad de transistores; la comparación con la serie de OWID es tendencial, no directa.

## Estructura del repositorio

```
Proyecto-Procesamiento-Numerico/
├── data/
│   ├── transistors-per-microprocessor.csv
│   └── procesadores_embebidos.csv
├── src/
│   ├── moore.py             # análisis numérico, gráficas y llamada al informe
│   ├── generar_informe.py   # construcción del PDF con reportlab
│   └── preparar_entrega.py  # empaquetado para SAVIO
├── figuras/                 # 6 gráficas en PNG
├── informe/
│   ├── Informe_Ley_de_Moore.docx  # informe final adaptado (formato IEEE)
│   ├── Informe_Ley_de_Moore.pdf   # exportado desde el DOCX con Word
│   └── resultados.json            # cifras usadas por el informe
├── entrega/
│   └── Proyecto_Ley_de_Moore.zip  # paquete listo para SAVIO
├── PENDIENTES.md
├── README.md
├── requirements.txt
└── .gitignore
```

## Requisitos

- Python 3.9 o superior
- Librerías: `numpy`, `pandas`, `matplotlib`, `scipy`, `reportlab`

```bash
pip install -r requirements.txt
```

## Cómo ejecutar

El código principal está en `src/moore.py` y genera el análisis automáticamente:

```bash
python src/moore.py
```

Salidas:

- Gráficas en `figuras/`
- Resultados numéricos en `informe/resultados.json`
- `informe/Informe_autogenerado.pdf`: informe de respaldo generado por `reportlab` (ignorado por Git). **No sobrescribe el informe final.**

El informe final es `informe/Informe_Ley_de_Moore.docx`, adaptado al formato pedido y exportado a `informe/Informe_Ley_de_Moore.pdf` desde Word. Para regenerar esa exportación:

```powershell
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $word.Documents.Open("informe\Informe_Ley_de_Moore.docx")
$doc.ExportAsFixedFormat("informe\Informe_Ley_de_Moore.pdf", 17)
$doc.Close($false)
$word.Quit()
```

## Resultados principales

Los valores exactos se imprimen al ejecutar el programa y se guardan en `informe/resultados.json`; el informe DOCX/PDF los reproduce con sus errores porcentuales.

| Magnitud | Sistemas (transistores) | Mecatrónica (SRAM) |
|---|---|---|
| Pendiente b de ln N | 0.349452 | 0.192589 |
| Tiempo de duplicación T | 1.984 años | 3.599 años (14 chips) |
| Error de T vs. 2 años | 0.82 % | 81.45 % frente a la serie de sistemas |
| T antes / después de 2005 | 2.013 / 2.233 años | — |
| Error de interpolación (modelo / Lagrange) | 54.48 % / 16.00 % | — |
| Error de trapecio / Simpson | 1.016 % / 0.0082 % | — |

Estas cifras se recalculan automáticamente al ejecutar `python src/moore.py`.

## Integrantes y tareas

| Integrante | Carrera | Tarea |
|---|---|---|
| Nerlis Otero | Ing. de Sistemas | Descarga, limpieza y descripción de los datos de OWID |
| Mark Pastrana | Ing. de Sistemas | Mínimos cuadrados, tiempo de duplicación y segmentación por épocas |
| Jose Vega | Ing. de Sistemas | Gráficas, marco teórico, justificación y objetivos |
| Pedro Pallares | Ing. de Sistemas | Validación, sensibilidad e integración numérica |
| Luis Padilla | Ing. Mecatrónica | Dataset de procesadores embebidos y su ajuste |
| Josue Arrieta | Ing. Mecatrónica | Interpolación del año retirado y análisis de errores |

El análisis de resultados, las conclusiones y la revisión final se hacen entre los seis integrantes. Equipo conformado por 4 estudiantes de Sistemas y 2 de Mecatrónica.

## Contenido de la entrega

El enunciado pide exactamente tres cosas: **programa en Python documentado, datos utilizados y un PDF con el análisis completo** (no pide LaTeX). Todo se entrega por **SAVIO**, antes de la fecha límite; no se acepta por correo, Teams ni WhatsApp.

Paquete preparado en `entrega/Proyecto_Ley_de_Moore.zip`:

| Archivo/carpeta | Qué contiene | ¿Por qué se incluye |
|---|---|---|
| `src/moore.py` | Análisis numérico, gráficas y llamada al informe | Programa documentado (requisito 1) |
| `src/generar_informe.py` | Construcción del PDF de respaldo desde los resultados | Programa documentado (requisito 1) |
| `src/preparar_entrega.py` | Generación reproducible del ZIP | Complemento del programa |
| `requirements.txt` | Versiones exactas de las librerías | Permite reproducir el entorno |
| `data/transistors-per-microprocessor.csv` | Serie de OWID/Rupp | Datos utilizados (requisito 2) |
| `data/procesadores_embebidos.csv` | 14 chips con datasheet y fecha de consulta | Datos utilizados (requisito 2) |
| `figuras/*.png` | 6 gráficas generadas por el código | Respaldan el PDF |
| `informe/Informe_Ley_de_Moore.docx` | Informe editable adaptado al formato pedido | Fuente del informe final |
| `informe/Informe_Ley_de_Moore.pdf` | Informe de 6 páginas exportado desde el DOCX | PDF con el análisis completo (requisito 3) |
| `informe/resultados.json` | Cifras usadas por el informe | Permite verificar el informe |
| `README.md` | Instrucciones, fuentes e integrantes | Documentación del trabajo |
| `GUIA_DE_ESTUDIO.md` | Explicación sencilla y detallada del proyecto | Material de estudio del equipo |

`PENDIENTES.md` es control interno del equipo y no se incluye en el ZIP. Para regenerar el paquete:

```bash
python src/moore.py
python src/preparar_entrega.py
```

Si editas el DOCX, vuelve a exportarlo a PDF con el comando de PowerShell mostrado arriba y luego ejecuta `python src/preparar_entrega.py`.

## Flujo de trabajo con Git

```bash
git pull origin main          # traer cambios antes de empezar
git add .
git commit -m "Descripción del cambio"
git push origin main
```

Para evitar conflictos, cada integrante trabaja en su propio archivo o en una rama separada.
