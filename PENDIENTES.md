# Pendientes del proyecto: Ley de Moore

Marquen cada tarea con `[x]` cuando esté lista.

## Ya está listo

- [x] Tema definido (Ley de Moore) con enfoque para Sistemas y Mecatrónica
- [x] CSV de OWID descargado (`data/transistors-per-microprocessor.csv`)
- [x] Cita de la fuente redactada (Rupp 2022, procesado por OWID, descarga 20/11/2026)
- [x] README del repositorio
- [x] Estructura de carpetas (`data/`, `src/`, `figuras/`, `informe/`) y `.gitignore`
- [x] Remote de GitHub corregido a `https://github.com/EtienneGW/Proyecto-Procesamiento-Numerico.git`
- [x] Revisión del CSV de OWID: 39 filas, 12 años ausentes, 12 valores repetidos
- [x] Decisión sobre duplicados documentada: ajuste con todos los puntos + sensibilidad con un punto por valor distinto
- [x] Código en Python (`src/moore.py`) con mínimos cuadrados propios, validación, T, sensibilidad, segmentación, interpolación e integración
- [x] Generación automática de gráficas y del PDF de respaldo (`src/generar_informe.py`)
- [x] Informe adaptado al formato pedido en `informe/Informe_Ley_de_Moore.docx` y exportado a PDF con Word
- [x] Correos de los 6 autores agregados en una sola línea debajo de los nombres
- [x] `requirements.txt` con las versiones exactas de las librerías
- [x] Confirmado: el enunciado pide PDF (no LaTeX), código Python y datos, todo por SAVIO
- [x] Script `src/preparar_entrega.py` y ZIP `entrega/Proyecto_Ley_de_Moore.zip` (17 archivos, verificado)
- [x] `GUIA_DE_ESTUDIO.md` con contexto, métodos, pruebas, resultados y preguntas tipo examen

## 1. Repositorio

- [x] Crear la carpeta del proyecto y copiar el README
- [x] Ejecutar `git init`, `git add .`, `git commit`, `git branch -M main`
- [x] Conectar con `git remote add origin https://github.com/EtienneGW/Proyecto-Procesamiento-Numerico.git`
- [x] Subir con `git push -u origin main` (se integró el commit inicial del remoto mediante un commit de merge)
- [ ] Agregar a los demás integrantes como colaboradores (Settings, Collaborators) — paso manual en GitHub
- [x] Crear el `.gitignore`
- [x] Reemplazar los nombres de los integrantes en el README y en el informe

## 2. Datos

### Sistemas (OWID)

- [x] Revisar el CSV: columnas, años faltantes y valores repetidos
- [x] Decidir cómo tratar los valores repetidos y documentarlo
- [x] Calcular ln N

### Mecatrónica (procesadores embebidos)

- [x] Verificar la métrica: SRAM en el chip (bytes), con frecuencia (MHz) como respaldo
- [x] Verificar todas las URLs de datasheet (14 chips, fuentes consultadas el 28/11/2026)
- [x] Cubrir al menos tres épocas: años 70-80, años 90-2000 y 2010 en adelante
- [x] Verificar que cada fila tenga enlace a la fuente y fecha de consulta

## 3. Código en Python

- [x] Cargar el CSV y ajustar los nombres de columnas (`year`, `transistors`)
- [x] Mínimos cuadrados propios (ecuaciones normales)
- [x] Validar contra `np.polyfit`
- [x] Tiempo de duplicación T = ln(2)/b y error porcentual frente a 2 años
- [x] Prueba de sensibilidad (un punto por valor distinto)
- [x] Segmentación antes y después de ~2005
- [x] Interpolación (Lagrange local) de un año retirado (1999)
- [x] Errores absoluto, relativo y porcentual de la interpolación
- [x] Trapecio y Simpson 1/3 propios
- [x] Comparar con la integral exacta, `np.trapezoid` y `scipy.integrate.simpson`
- [x] Repetir el ajuste con la serie embebida y comparar tiempos de duplicación
- [x] Comentar y documentar todo el código

## 4. Gráficas

- [x] Datos contra curva ajustada, en escala normal
- [x] Datos contra curva ajustada, en escala logarítmica
- [x] Comparación con la predicción teórica de Moore (T = 2 años)
- [x] Gráfica del error de la interpolación
- [x] Gráfica del área integrada
- [x] Gráfica comparativa Sistemas contra Mecatrónica

## 5. PDF final

- [x] Adaptación del informe al formato solicitado (DOCX → PDF)
- [x] Correos de los autores en el orden del documento
- [x] Descripción del problema
- [x] Marco teórico
- [x] Justificación
- [x] Objetivos
- [x] Análisis del problema: solución propuesta, variables, origen de los datos, instrumento y cantidad
- [x] Gráficas
- [x] Código documentado
- [x] Análisis de resultados con error porcentual
- [x] Interpretación de la integral (unidad: transistores-año)
- [x] Justificación de la métrica de la parte embebida y sus limitaciones
- [x] Conclusiones
- [ ] Revisión final entre todos (los nombres y las cifras deben cotejarse en equipo)

## 6. Entrega por SAVIO

- [ ] Confirmar la fecha límite con el profesor
- [ ] Confirmar con el profesor que se permite el equipo de 6 integrantes (el enunciado menciona hasta 3)
- [x] Reunir PDF exportado, DOCX, código y datos (ambos CSV) en `entrega/Proyecto_Ley_de_Moore.zip`
- [ ] Subir todo por SAVIO (no se acepta por correo, Teams ni WhatsApp)

## Reparto

| Integrante | Carrera | Tarea |
|---|---|---|
| Nerlis Otero | Sistemas | Descarga, limpieza y descripción de los datos de OWID |
| Mark Pastrana | Sistemas | Mínimos cuadrados, tiempo de duplicación y segmentación |
| Jose Vega | Sistemas | Gráficas, marco teórico, justificación y objetivos |
| Pedro Pallares | Sistemas | Validación, sensibilidad e integración numérica |
| Luis Padilla | Mecatrónica | Dataset embebido y su ajuste |
| Josue Arrieta | Mecatrónica | Interpolación del año retirado y análisis de errores |

Análisis de resultados, conclusiones y revisión final: los seis integrantes.
