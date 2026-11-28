# Guía de estudio del proyecto: Ley de Moore

Documento para los integrantes del equipo. No es el informe formal: es una explicación
sencilla y detallada de **de qué trata el proyecto, qué datos usamos, qué pruebas
hicimos, qué resultados salieron y por qué**. Útil para estudiar y para responder
preguntas en clase o en la sustentación.

---

## 1. Resumen rápido (para memorizar)

- Estudiamos si la **Ley de Moore** se cumple en datos reales: el número de
  transistores por microprocesador se duplica aproximadamente cada **2 años**.
- Usamos datos públicos de **Our World in Data (OWID)**, basados en Rupp (2022):
  **39 observaciones entre 1971 y 2021**.
- Ajustamos un modelo exponencial linealizando con `ln N` y usando **mínimos
  cuadrados propios**, validados contra `np.polyfit`.
- Resultado principal: **T = 1.984 años**, error del **0.82 %** frente a los 2
  años teóricos.
- Hicimos pruebas adicionales: sensibilidad por valores repetidos, segmentación
  antes/después de 2005, interpolación del año 1999 e integración numérica.
- Comparamos con **14 procesadores embebidos** medidos por su memoria **SRAM**:
  allí el tiempo de duplicación es de **3.599 años**.
- Entregamos: código Python documentado, los CSV y un informe en formato IEEE
  (PDF) por SAVIO.

---

## 2. ¿De qué trata el proyecto?

### Contexto

En 1965 Gordon Moore observó que la cantidad de transistores en los circuitos
integrados crecía muy rápido, de forma casi exponencial. Su predicción famosa es
que esa cantidad **se duplica cada 2 años**. Esa observación explicó durante
décadas el abaratamiento y el aumento de capacidad del hardware.

Nuestro proyecto toma datos reales y pregunta: **¿realmente los datos siguen esa
curva? ¿Cuánto se apartan? ¿Qué pasa si cambiamos de época? ¿Qué pasa si miramos
microcontroladores en vez de procesadores grandes?**

### Por qué nos interesa a nuestra carrera

- **Ingeniería de Sistemas:** la Ley de Moore explica por qué el software moderno
  puede existir: hay más capacidad de cómputo a menor costo. Verificar la
  tendencia en datos reales es un ejercicio de análisis de datos e ingeniería.
- **Ingeniería Mecatrónica:** los sistemas embebidos también crecen, pero se
  miden de otra forma. En microcontroladores es más fácil encontrar datos de
  memoria SRAM que de conteo de transistores, así que usamos esa métrica como
  alternativa y comparamos la tendencia.

### Equipo

Somos 6 integrantes: 4 de Ingeniería de Sistemas (Nerlis Otero, Mark Pastrana,
Jose Vega, Pedro Pallares) y 2 de Ingeniería Mecatrónica (Luis Padilla y Josue
Arrieta). El análisis de resultados, las conclusiones y la revisión final se
hacen entre todos.

---

## 3. El problema y las preguntas

El problema central es **cuantificar** cuánto se ajusta la serie real de
transistores a un modelo exponencial y medir el error con métodos numéricos.

Respondemos cuatro preguntas:

1. **¿Cuál es el tiempo real de duplicación según los datos?**
2. **¿Qué error se comete al estimar un año que no se usó en el ajuste?**
3. **¿Cuál es el área bajo la curva y qué error tienen trapecio y Simpson?**
4. **¿Crecen igual los procesadores de propósito general y los embebidos?**

En todos los casos reportamos errores **absoluto, relativo y porcentual**.

---

## 4. Los datos

### 4.1 Serie de sistemas: transistores por microprocesador

- Archivo: `data/transistors-per-microprocessor.csv`.
- Fuente: Our World in Data, *Moore's law: The number of transistors per
  microprocessor*, basada en Rupp (2022), *Microprocessor Trend Data*.
- Descarga: 20 de noviembre de 2026.
- Columnas originales: `entity`, `code`, `year`, `transistors`.
- En el código renombramos `year → anio` y `transistors → transistores`.

**Características importantes:**

| Característica | Valor |
|---|---|
| Observaciones | 39 filas |
| Rango | 1971 a 2021 |
| Años faltantes dentro del rango | 12 (por ejemplo 1973, 1975-1978) |
| Filas con valor repetido | 12 |
| Valores distintos de transistores | 27 |

Los años **no están igualmente espaciados** y hay años consecutivos con el
mismo número de transistores (porque el mismo chip sigue siendo el más avanzado
durante varios años). Esto influye en el ajuste, en la interpolación y en la
integración, por eso se documenta y se prueba.

### 4.2 Serie de mecatrónica: procesadores embebidos

- Archivo: `data/procesadores_embebidos.csv`.
- 14 chips entre 1976 (Intel 8048) y 2021 (RP2040).
- Columnas: `chip`, `anio`, `metrica`, `valor`, `unidad`, `frecuencia_mhz`,
  `fuente_url`, `fecha_consulta`.
- Métrica elegida: **SRAM en bytes** dentro del chip. La frecuencia en MHz está
  como respaldo.
- Cada fila tiene URL verificable y fecha de consulta: 28/11/2026.

**¿Por qué SRAM y no transistores?** No encontramos cifras de transistores
citables y comparables para todos los microcontroladores. La SRAM sí aparece en
los datasheets y es una medida concreta de capacidad interna. La desventaja es
que **SRAM no es lo mismo que densidad de transistores**, así que la comparación
con la serie de OWID es cualitativa, no una verificación directa de Moore.

---

## 5. Marco teórico explicado fácil

### 5.1 Modelo exponencial

Si un chip parte de `N0` transistores y se duplica cada `T` años, su número de
transistores en el año `t` sigue:

```
N(t) = N0 * exp(k * (t - t0))
```

Si en `T` años se duplica:

```
2 = exp(k * T)  →  k = ln(2) / T
```

Por eso, si ajustamos una curva y obtenemos la pendiente `k`, el tiempo de
duplicación es:

```
T = ln(2) / k
```

Cuando `T = 2` años estamos ante la predicción clásica de Moore.

### 5.2 Linealización y mínimos cuadrados

Una exponencial es incómoda de ajustar directamente. Aplicando logaritmo
natural:

```
y = ln N(t) = a + b * t
```

Ahora es una **recta**. El parámetro `b` es la pendiente y equivale a `k`, así
que:

```
T = ln(2) / b
```

**Mínimos cuadrados** significa elegir `a` y `b` de forma que la suma de los
cuadrados de las diferencias entre los datos reales y la recta sea la menor
posible:

```
minimo de Σ (y_i - (a + b*t_i))^2
```

Las ecuaciones normales que usa nuestro código son:

```
n*a + b*Σx = Σy
a*Σx + b*Σx^2 = Σxy
```

De ahí despejamos `b` y `a`. Luego comparamos con `np.polyfit`, que hace lo
mismo con librería. Si coinciden, nuestra implementación está bien.

### 5.3 Interpolación

Interpolar es **estimar un valor que no usamos para ajustar**. Retiramos el año
1999 del conjunto, ajustamos con los demás y estimamos cuántos transistores
debió tener 1999.

Usamos dos formas:

1. **Modelo reajustado:** la exponencial ajustada sin ese año.
2. **Lagrange local:** un polinomio que pasa por cuatro años vecinos (1997,
   1998, 2000 y 2001), aplicado sobre `ln N`.

La idea de Lagrange es construir un polinomio que pase exactamente por los
puntos conocidos y_evaluarlo en el punto que falta. Usamos pocos nodos porque si
usamos los 39 puntos el polinomio puede oscilar mucho.

### 5.4 Integración numérica

El área bajo la curva entre 1971 y 2021 se calcula con:

- **Trapecio:** divide el intervalo en `n` franjas y reemplaza cada pedazo por
  un trapecio.
- **Simpson 1/3:** reemplaza cada par de franjas por una parábola; es más
  preciso si la función es suave.

Como nuestro modelo es exponencial, tiene **integral exacta**:

```
∫ exp(a + b*t) dt = exp(a + b*t) / b
```

Esa integral exacta es la referencia para medir el error de trapecio y Simpson.

**Unidad del resultado:** `transistores × año`. No es un total de chips
fabricados; es una medida de capacidad de cómputo acumulada en el periodo. Para
obtener un promedio anual habría que dividir entre los años del intervalo.

### 5.5 Errores

Para cualquier estimación:

| Tipo | Fórmula |
|---|---|
| Absoluto | `|real - estimado|` |
| Relativo | `|real - estimado| / |real|` |
| Porcentual | `|real - estimado| / |real| * 100` |

---

## 6. El análisis paso a paso

Todo esto lo hace `src/moore.py` en orden.

### Paso 1: cargar y preparar

Lee el CSV, renombra columnas, ordena por año y calcula `ln_transistores`.

### Paso 2: ajuste principal

Con los 39 puntos:

| Magnitud | Valor |
|---|---|
| `a` (intercepto) | -681.240169 |
| `b` (pendiente) | 0.349452 |
| `a` con `np.polyfit` | -681.240169 |
| `b` con `np.polyfit` | 0.349452 |
| Diferencia en `a` / `b` | 3.35e-11 / 1.69e-14 |
| `T = ln(2)/b` | **1.984 años** |
| Error frente a 2 años | **0.82 %** |

La coincidencia con `np.polyfit` es prácticamente exacta: valida nuestra
implementación.

### Paso 3: sensibilidad por valores repetidos

Como hay 12 filas que repiten un valor, hacemos una prueba: conservamos solo el
año más antiguo de cada valor distinto (quedan 27 puntos) y volvemos a ajustar.

- `T` con valores únicos: **2.006 años**.

Cambia poco frente a 1.984, así que podemos usar el ajuste con todos los puntos
como resultado principal y documentar la prueba.

### Paso 4: segmentación por épocas

Ajustamos por separado antes y después de 2005:

| Periodo | Puntos | Tiempo de duplicación |
|---|---|---|
| Antes de 2005 | 23 | 2.013 años |
| 2005 en adelante | 16 | 2.233 años |

Lectura: en la época reciente la tendencia se **desacelera**. Esto explica parte
del error global frente a los 2 años clásicos.

### Paso 5: interpolación del año 1999

Retiramos 1999 y estimamos su valor:

| Método | Valor real | Estimado | Error abs. | Error rel. | Error % |
|---|---|---|---|---|---|
| Modelo reajustado | 2.1674e7 | 3.3482e7 | 1.181e7 | 0.5448 | **54.48 %** |
| Lagrange local | 2.1674e7 | 2.5141e7 | 3.468e6 | 0.1600 | **16.00 %** |

**¿Por qué el error del modelo es tan alto?** Porque el dato real de 1999 está
por debajo de la tendencia exponencial global. El modelo esperaba un salto mayor.
Lagrange usa los años vecinos (1997, 1998, 2000, 2001) y sigue mejor ese tramo.

Lección: un ajuste global suaviza; una interpolación local sigue los datos
cercanos. Ninguno es “malo”: responden preguntas distintas.

### Paso 6: integración numérica

Integramos el modelo ajustado entre 1971 y 2021 con 50 subintervalos (paso de 1
año):

| Método | Área (transistores-año) | Error % vs. exacta |
|---|---|---|
| Integral exacta | 2.067235e11 | 0 |
| Trapecio propio | 2.088230e11 | **1.015577 %** |
| Simpson 1/3 propio | 2.067404e11 | **0.008165843 %** |
| `np.trapezoid` | 2.088230e11 | coincide con trapecio |
| `scipy.integrate.simpson` | 2.067404e11 | coincide con Simpson |
| Trapecio sobre datos originales | 1.871428e11 | 9.4720 % |

Simpson es mucho más preciso porque la exponencial es suave y Simpson usa
parábolas en lugar de rectas.

El trapecio sobre los datos originales da un área distinta porque no integra el
modelo continuo, sino la curva real muestreada en años irregulares. Es otra
pregunta, no un error del código.

### Paso 7: serie embebida

Ajustamos `ln(SRAM)` contra año para los 14 chips:

| Magnitud | Sistemas | Mecatrónica |
|---|---|---|
| `b` | 0.349452 | 0.192589 |
| `T` | 1.984 años | **3.599 años** |
| Diferencia de `T` | — | 1.616 años (81.45 %) |

Conclusión: la memoria SRAM crece más lentamente que el conteo de transistores,
pero no se puede decir que “Moore falla en embebidos” porque estamos midiendo
otra cosa. Es una comparación de tendencias, no de la misma magnitud.

---

## 7. Las 6 gráficas

| Figura | Archivo | Qué muestra |
|---|---|---|
| 1 | `figuras/01_datos_curva.png` | Datos reales y curva exponencial ajustada en escala normal. |
| 2 | `figuras/02_escala_log.png` | Lo mismo en escala logarítmica: la exponencial se ve como recta. |
| 3 | `figuras/03_comparacion_moore.png` | Datos normalizados contra la predicción teórica de Moore (T = 2). |
| 4 | `figuras/04_error_interpolacion.png` | Error porcentual al estimar 1999 con cada método. |
| 5 | `figuras/05_area_integrada.png` | Área bajo el modelo ajustado. |
| 6 | `figuras/06_comparativa_embedded.png` | Las dos series normalizadas a su primer dato. |

---

## 8. Mapa del repositorio y cómo ejecutar

```
data/     -> los dos CSV
src/      -> moore.py, generar_informe.py, preparar_entrega.py
figuras/  -> las 6 PNG
informe/  -> DOCX, PDF, resultados.json, versión LaTeX
entrega/  -> ZIP final para SAVIO
```

Comandos:

```bash
pip install -r requirements.txt
python src/moore.py           # analysis, gráficas, resultados y PDF de respaldo
python src/preparar_entrega.py  # reconstruye el ZIP
```

`python src/moore.py` ya **no sobrescribe** el PDF final del informe: genera
`informe/Informe_autogenerado.pdf` como respaldo. El informe final se edita en
`informe/Informe_Ley_de_Moore.docx` y se exporta a PDF con Word.

También existe una versión LaTeX del informe en
`informe/Informe_Ley_de_Moore_latex.zip` y su PDF compilado
`informe/Informe Procesamiento Numerico.pdf` (5 páginas). La versión Word
exportada tiene 6 páginas. No las mezclen: son dos presentaciones del mismo
estudio.

---

## 9. Glosario rápido

| Término | Significado sencillo |
|---|---|
| `N(t)` | Número de transistores en el año `t`. |
| `ln N` | Logaritmo natural de los transistores; convierte la exponencial en recta. |
| `a` | Intercepto de la recta ajustada sobre `ln N`. |
| `b` | Pendiente de la recta; ritmo de crecimiento. |
| `T` | Tiempo de duplicación: `ln(2)/b`. |
| `np.polyfit` | Función de NumPy que ajusta polinomios; nuestro valor de referencia. |
| Error absoluto | Diferencia simple entre real y estimado. |
| Error relativo | Diferencia dividida entre el valor real. |
| Error porcentual | Error relativo por 100. |
| Lagrange | Polinomio que pasa por puntos conocidos para estimar uno ausente. |
| Trapecio | Integración aproximando con trapecios. |
| Simpson | Integración aproximando con parábolas; más preciso. |
| Transistores-año | Unidad del área bajo la curva: capacidad acumulada en el tiempo. |
| SRAM | Memoria interna del chip; métrica usada para los embebidos. |

---

## 10. Preguntas tipo examen / sustentación

**1. ¿Por qué linealizan con logaritmo?**
Porque una exponencial es difícil de ajustar directamente. Al aplicar `ln N`
obtenemos una recta `y = a + b*t`, que se ajusta con mínimos cuadrados.

**2. ¿Cómo sale `T = ln(2)/b`?**
Si el modelo es `N = exp(a + b*t)`, al duplicarse tenemos `2 = exp(b*T)`.
Aplicando logaritmo: `ln 2 = b*T`, entonces `T = ln(2)/b`.

**3. ¿Qué valida `np.polyfit`?**
Que nuestra implementación propia de las ecuaciones normales sea correcta. Las
diferencias fueron del orden de 1e-11, es decir, precisión numérica.

**4. ¿Por qué hay valores repetidos en el CSV?**
Porque el mismo procesador sigue siendo el más avanzado durante varios años. Por
eso hicimos una sensibilidad dejando un solo punto por valor distinto.

**5. ¿Qué muestra la segmentación de 2005?**
Que antes de 2005 el tiempo de duplicación era 2.013 años y después 2.233 años:
la tendencia se desacelera.

**6. ¿Por qué el error del modelo al estimar 1999 es mayor que el de Lagrange?**
Porque 1999 está por debajo de la tendencia global; el modelo esperaba un valor
más alto. Lagrange usa años vecinos y sigue mejor el cambio local.

**7. ¿Por qué Simpson es más preciso que el trapecio?**
Porque aproxima la curva con parábolas en lugar de rectas. Para una exponencial
suave, el error es mucho menor (0.0082 % vs 1.016 %).

**8. ¿Qué significa el área de 2.0672e11 transistores-año?**
Es una medida de la capacidad de cómputo acumulada entre 1971 y 2021. No es un
número de transistores producidos ni un promedio anual.

**9. ¿Por qué no comparan directamente transistores con SRAM?**
Porque son magnitudes distintas: densidad de integración vs. capacidad de
memoria local. La comparación sirve para ver tendencias, no para decir que ambas
cumplen la misma ley.

**10. ¿Qué se entrega y en qué formato?**
Código Python documentado, los dos CSV y un informe en PDF. El enunciado pide
PDF, no LaTeX. Todo se sube por SAVIO.

---

## 11. Limitaciones y conclusiones

- Los años no son uniformes y hay valores repetidos: eso afecta el ajuste, la
  interpolación y la integración.
- El modelo global da un tiempo de duplicación muy cercano a 2 años, pero la
  segmentación revela desaceleración en la época reciente.
- La interpolación local puede superar al ajuste global cuando el dato retirado
  se aparta de la tendencia.
- Simpson es claramente mejor que el trapecio para integrar la exponencial.
- La serie embebida muestra otra escala de crecimiento; su interpretación es
  cualitativa y depende de la métrica elegida.

En una frase: **comprobamos cuantitativamente que los datos reales se acercan
bastante a la Ley de Moore, documentamos las desviaciones y mostramos que el
mismo tipo de análisis puede hacerse con otra carrera usando una métrica
diferente.**
