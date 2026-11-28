"""Ley de Moore: ajuste, interpolacion e integracion numerica.

Proyecto final de Procesamiento Numerico - Universidad Tecnologica de Bolivar.

Este modulo:
  1. Carga los datos de OWID (transistores por microprocesador).
  2. Ajusta un modelo exponencial por minimos cuadrados propios (sobre ln N).
  3. Calcula el tiempo de duplicacion y lo compara con los 2 anios de Moore.
  4. Hace pruebas de sensibilidad y segmentacion por epocas.
  5. Retira un anio, lo estima con el modelo y con Lagrange, y mide el error.
  6. Integra con trapecio y Simpson 1/3 propios y compara con el valor exacto.
  7. Repite el ajuste para procesadores embebidos (SRAM en bytes).
  8. Guarda graficas en figuras/ y resultados en informe/resultados.json.
  9. Genera el informe PDF (llamando a generar_informe.py).

Ejecucion:
    python src/moore.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Permite generar figuras sin pantalla.
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.integrate import simpson as simpson_scipy

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
FIGURAS = BASE / "figuras"
INFORME = BASE / "informe"
ANIO_CORTE = 2005
ANIO_INTERPOLAR = 1999


# ---------------------------------------------------------------------------
# Funciones numericas (implementacion propia)
# ---------------------------------------------------------------------------
def minimos_cuadrados(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Devuelve (a, b) de la recta y = a + b*x por ecuaciones normales.

    Las ecuaciones normales son:
        n*a + b*sum(x) = sum(y)
        a*sum(x) + b*sum(x^2) = sum(x*y)
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    sx, sy = np.sum(x), np.sum(y)
    sxx, sxy = np.sum(x**2), np.sum(x * y)
    denominador = n * sxx - sx**2
    if denominador == 0:
        raise ValueError("No se puede ajustar: x es constante.")
    b = (n * sxy - sx * sy) / denominador
    a = (sy - b * sx) / n
    return float(a), float(b)


def tiempo_duplicacion(b: float) -> float:
    """Tiempo de duplicacion (anios) de N(t) = exp(a + b*t)."""
    if b <= 0:
        raise ValueError("La pendiente b debe ser positiva.")
    return math.log(2) / b


def error_porcentual(referencia: float, estimado: float) -> float:
    """Error porcentual absoluto: |referencia - estimado| / |referencia| * 100."""
    if referencia == 0:
        raise ValueError("La referencia no puede ser cero.")
    return abs(referencia - estimado) / abs(referencia) * 100.0


def trapecio(f, a: float, b: float, n: int) -> float:
    """Regla del trapecio compuesta con n subintervalos de ancho uniforme."""
    x = np.linspace(a, b, n + 1)
    h = (b - a) / n
    return float(h / 2 * (f(x[0]) + 2 * np.sum(f(x[1:-1])) + f(x[-1])))


def simpson(f, a: float, b: float, n: int) -> float:
    """Simpson 1/3 compuesto; n debe ser par."""
    if n % 2 != 0:
        raise ValueError("Simpson 1/3 requiere un numero par de subintervalos.")
    x = np.linspace(a, b, n + 1)
    h = (b - a) / n
    return float(
        h / 3
        * (
            f(x[0])
            + 4 * np.sum(f(x[1:-1:2]))
            + 2 * np.sum(f(x[2:-1:2]))
            + f(x[-1])
        )
    )


def trapecio_irregular(x: np.ndarray, y: np.ndarray) -> float:
    """Trapecio sobre puntos con separacion no uniforme (anios del CSV)."""
    return float(np.sum(np.diff(x) * (y[:-1] + y[1:]) / 2))


def lagrange(x_nodos: np.ndarray, y_nodos: np.ndarray, x_eval: float) -> float:
    """Interpolacion de Lagrange sobre unos pocos nodos locales."""
    resultado = 0.0
    for i, xi in enumerate(x_nodos):
        termino = y_nodos[i]
        for j, xj in enumerate(x_nodos):
            if i != j:
                termino *= (x_eval - xj) / (xi - xj)
        resultado += termino
    return float(resultado)


# ---------------------------------------------------------------------------
# Carga y preparacion de datos
# ---------------------------------------------------------------------------
def cargar_owid() -> pd.DataFrame:
    """Carga el CSV de OWID y construye ln N."""
    ruta = DATA / "transistors-per-microprocessor.csv"
    df = pd.read_csv(ruta)
    df = df.rename(columns={"year": "anio", "transistors": "transistores"})
    df = df[["anio", "transistores"]].dropna().sort_values("anio")
    df["anio"] = df["anio"].astype(float)
    df["transistores"] = df["transistores"].astype(float)
    df["ln_transistores"] = np.log(df["transistores"])
    return df.reset_index(drop=True)


def cargar_embeddeds() -> pd.DataFrame:
    """Carga el dataset de procesadores embebidos (SRAM en bytes)."""
    ruta = DATA / "procesadores_embebidos.csv"
    df = pd.read_csv(ruta)
    df = df[(df["metrica"] == "SRAM") & (df["unidad"] == "bytes")].copy()
    df["anio"] = df["anio"].astype(float)
    df["valor"] = df["valor"].astype(float)
    df["ln_valor"] = np.log(df["valor"])
    return df.sort_values("anio").reset_index(drop=True)


def conteo_duplicados(df: pd.DataFrame) -> int:
    """Cantidad de filas adicionales que repiten el valor de transistores."""
    return int(len(df) - df["transistores"].nunique())


def primer_valor_distinto(df: pd.DataFrame) -> pd.DataFrame:
    """Conserva solo el primer anio (el mas antiguo) de cada valor distinto."""
    return df.drop_duplicates(subset="transistores", keep="first").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Analisis
# ---------------------------------------------------------------------------
def analizar(df: pd.DataFrame, emb: pd.DataFrame) -> dict:
    """Ejecuta todos los calculos y devuelve un diccionario serializable."""
    t = df["anio"].to_numpy(float)
    n = df["transistores"].to_numpy(float)
    y = df["ln_transistores"].to_numpy(float)

    a, b = minimos_cuadrados(t, y)
    pendiente_poly, intercepto_poly = np.polyfit(t, y, 1)
    T = tiempo_duplicacion(b)
    delta_a = abs(a - intercepto_poly)
    delta_b = abs(b - pendiente_poly)

    # Sensibilidad: un punto por valor distinto de transistores.
    df_unicos = primer_valor_distinto(df)
    a_u, b_u = minimos_cuadrados(
        df_unicos["anio"].to_numpy(float), df_unicos["ln_transistores"].to_numpy(float)
    )
    T_unicos = tiempo_duplicacion(b_u)

    # Segmentacion antes y despues de 2005.
    temprano = df[df["anio"] < ANIO_CORTE]
    tardio = df[df["anio"] >= ANIO_CORTE]
    a1, b1 = minimos_cuadrados(
        temprano["anio"].to_numpy(float), temprano["ln_transistores"].to_numpy(float)
    )
    a2, b2 = minimos_cuadrados(
        tardio["anio"].to_numpy(float), tardio["ln_transistores"].to_numpy(float)
    )
    T1, T2 = tiempo_duplicacion(b1), tiempo_duplicacion(b2)

    # Interpolacion: se retira 1999 y se estima de dos formas.
    fila_real = df[np.isclose(df["anio"], ANIO_INTERPOLAR)].iloc[0]
    valor_real = float(fila_real["transistores"])
    sin_anio = df[~np.isclose(df["anio"], ANIO_INTERPOLAR)]
    a_int, b_int = minimos_cuadrados(
        sin_anio["anio"].to_numpy(float), sin_anio["ln_transistores"].to_numpy(float)
    )
    estimado_modelo = float(np.exp(a_int + b_int * ANIO_INTERPOLAR))
    distancias = np.abs(sin_anio["anio"].to_numpy(float) - ANIO_INTERPOLAR)
    indices = np.argsort(distancias)[:4]
    nodos_x = sin_anio["anio"].to_numpy(float)[indices]
    nodos_y = sin_anio["ln_transistores"].to_numpy(float)[indices]
    estimado_lagrange = float(np.exp(lagrange(nodos_x, nodos_y, ANIO_INTERPOLAR)))

    def paquete_error(real: float, estimado: float) -> dict:
        return {
            "real": real,
            "estimado": estimado,
            "absoluto": abs(real - estimado),
            "relativo": abs(real - estimado) / abs(real),
            "porcentual": error_porcentual(real, estimado),
        }

    errores_interp = {
        "modelo": paquete_error(valor_real, estimado_modelo),
        "lagrange": paquete_error(valor_real, estimado_lagrange),
        "nodos": [float(v) for v in sorted(nodos_x)],
    }

    # Integracion del modelo ajustado entre 1971 y 2021.
    lim_inf, lim_sup = float(t[0]), float(t[-1])
    modelo = lambda x: np.exp(a + b * x)
    integral_exacta = float((modelo(lim_sup) - modelo(lim_inf)) / b)
    n_sub = 50  # h = 1 anio, permite aplicar Simpson 1/3.
    area_trapecio = trapecio(modelo, lim_inf, lim_sup, n_sub)
    area_simpson = simpson(modelo, lim_inf, lim_sup, n_sub)
    x_malla = np.linspace(lim_inf, lim_sup, n_sub + 1)
    y_malla = modelo(x_malla)
    area_numpy = float(np.trapezoid(y_malla, x_malla))
    area_scipy = float(simpson_scipy(y_malla, x=x_malla))
    area_trapecio_datos = trapecio_irregular(t, n)

    integracion = {
        "lim_inf": lim_inf,
        "lim_sup": lim_sup,
        "n_subintervalos": n_sub,
        "exacta": integral_exacta,
        "trapecio": area_trapecio,
        "simpson": area_simpson,
        "numpy": area_numpy,
        "scipy": area_scipy,
        "trapecio_datos": area_trapecio_datos,
        "error_trapecio": error_porcentual(integral_exacta, area_trapecio),
        "error_simpson": error_porcentual(integral_exacta, area_simpson),
        "error_trapecio_datos": error_porcentual(integral_exacta, area_trapecio_datos),
    }

    # Serie embebida.
    te = emb["anio"].to_numpy(float)
    ye = emb["ln_valor"].to_numpy(float)
    ae, be = minimos_cuadrados(te, ye)
    T_emb = tiempo_duplicacion(be)

    return {
        "n_observaciones": int(len(df)),
        "rango_anios": [lim_inf, lim_sup],
        "anios_faltantes": int(
            lim_sup - lim_inf + 1 - len(np.unique(t))
        ),
        "duplicados": conteo_duplicados(df),
        "a": a,
        "b": b,
        "a_polyfit": float(intercepto_poly),
        "b_polyfit": float(pendiente_poly),
        "diferencia_a": delta_a,
        "diferencia_b": delta_b,
        "T": T,
        "error_T": error_porcentual(2.0, T),
        "T_unicos": T_unicos,
        "n_unicos": int(len(df_unicos)),
        "segmentacion": {
            "corte": ANIO_CORTE,
            "n_temprano": int(len(temprano)),
            "n_tardio": int(len(tardio)),
            "T_temprano": T1,
            "T_tardio": T2,
        },
        "interpolacion": errores_interp,
        "integracion": integracion,
        "embebidos": {
            "n_chips": int(len(emb)),
            "a": ae,
            "b": be,
            "T": T_emb,
            "diferencia_T": abs(T - T_emb),
            "error_vs_sistemas": error_porcentual(T, T_emb),
        },
    }


# ---------------------------------------------------------------------------
# Graficas
# ---------------------------------------------------------------------------
def hacer_graficas(df: pd.DataFrame, emb: pd.DataFrame, r: dict) -> None:
    FIGURAS.mkdir(exist_ok=True)
    t = df["anio"].to_numpy(float)
    n = df["transistores"].to_numpy(float)
    a, b = r["a"], r["b"]
    modelo = lambda x: np.exp(a + b * x)
    t_curva = np.linspace(t[0], t[-1], 400)

    # 1. Escala normal.
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(t, n, s=28, color="#1f77b4", label="Datos OWID", zorder=3)
    ax.plot(t_curva, modelo(t_curva), "r-", lw=2, label="Ajuste exponencial")
    ax.set(xlabel="Anio", ylabel="Transistores por procesador",
           title="Datos reales y curva ajustada (escala lineal)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURAS / "01_datos_curva.png", dpi=150)
    plt.close(fig)

    # 2. Escala logaritmica.
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(t, n, s=28, color="#1f77b4", label="Datos OWID", zorder=3)
    ax.plot(t_curva, modelo(t_curva), "r-", lw=2, label="Ajuste exponencial")
    ax.set_yscale("log")
    ax.set(xlabel="Anio", ylabel="Transistores (escala log)",
           title="Datos reales y curva ajustada (escala logaritmica)")
    ax.legend()
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(FIGURAS / "02_escala_log.png", dpi=150)
    plt.close(fig)

    # 3. Comparacion con Moore (T = 2 anios), normalizado en 1971.
    n0 = float(n[0])
    moore = np.exp(np.log(2) * (t_curva - t[0]) / 2) * n0
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(t, n / n0, s=26, color="#1f77b4", label="Datos normalizados", zorder=3)
    ax.plot(t_curva, modelo(t_curva) / n0, "r-", lw=2,
            label=f"Ajuste (T = {r['T']:.2f} anios)")
    ax.plot(t_curva, moore, "k--", lw=2, label="Moore teorico (T = 2 anios)")
    ax.set_yscale("log")
    ax.set(xlabel="Anio", ylabel="Crecimiento respecto a 1971",
           title="Comparacion con la prediccion teorica de Moore")
    ax.legend()
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(FIGURAS / "03_comparacion_moore.png", dpi=150)
    plt.close(fig)

    # 4. Errores de la interpolacion.
    interp = r["interpolacion"]
    metodos = ["Modelo reajustado", "Lagrange local"]
    porcentajes = [interp["modelo"]["porcentual"], interp["lagrange"]["porcentual"]]
    fig, ax = plt.subplots(figsize=(8, 5))
    barras = ax.bar(metodos, porcentajes, color=["#1f77b4", "#ff7f0e"])
    ax.bar_label(barras, fmt="%.2f%%", padding=3)
    ax.set(ylabel="Error porcentual (%)",
           title=f"Error al estimar el anio {int(ANIO_INTERPOLAR)} retirado del ajuste")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURAS / "04_error_interpolacion.png", dpi=150)
    plt.close(fig)

    # 5. Area integrada bajo el modelo.
    x_area = np.linspace(t[0], t[-1], 400)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(x_area, modelo(x_area), "r-", lw=2, label="Modelo ajustado")
    ax.fill_between(x_area, 0, modelo(x_area), alpha=0.25, color="tab:red",
                    label=f"Area = {r['integracion']['exacta']:.3e} transistores-anio")
    ax.set(xlabel="Anio", ylabel="Transistores por procesador",
           title="Area bajo la curva del modelo exponencial")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURAS / "05_area_integrada.png", dpi=150)
    plt.close(fig)

    # 6. Comparacion sistemas vs. mecanotronica (normalizado).
    te = emb["anio"].to_numpy(float)
    ve = emb["valor"].to_numpy(float)
    fig, ejes = plt.subplots(1, 2, figsize=(11, 5))
    ejes[0].scatter(t, n / n0, s=25, color="#1f77b4")
    ejes[0].plot(t_curva, modelo(t_curva) / n0, "r-", lw=2)
    ejes[0].set_yscale("log")
    ejes[0].set_title(f"Sistemas: transistores (T = {r['T']:.2f} anios)")
    ejes[1].scatter(te, ve / ve[0], s=25, color="#2ca02c")
    ejes[1].plot(te, np.exp(r["embebidos"]["a"] + r["embebidos"]["b"] * te) / ve[0],
                 "r-", lw=2)
    ejes[1].set_yscale("log")
    ejes[1].set_title(f"Mecatronica: SRAM (T = {r['embebidos']['T']:.2f} anios)")
    for ax in ejes:
        ax.set(xlabel="Anio", ylabel="Valor normalizado")
        ax.grid(alpha=0.3, which="both")
    fig.suptitle("Comparacion de tendencias (cada serie normalizada a su primer dato)")
    fig.tight_layout()
    fig.savefig(FIGURAS / "06_comparativa_embedded.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Salida
# ---------------------------------------------------------------------------
def guardar_resultados(r: dict) -> None:
    INFORME.mkdir(exist_ok=True)
    with open(INFORME / "resultados.json", "w", encoding="utf-8") as archivo:
        json.dump(r, archivo, indent=2, ensure_ascii=False)


def main() -> None:
    df = cargar_owid()
    emb = cargar_embeddeds()
    resultados = analizar(df, emb)
    guardar_resultados(resultados)
    hacer_graficas(df, emb, resultados)

    print("=== Ley de Moore: resultados ===")
    print(f"Observaciones OWID: {resultados['n_observaciones']} "
          f"({int(resultados['rango_anios'][0])}-{int(resultados['rango_anios'][1])})")
    print(f"a = {resultados['a']:.6f}   b = {resultados['b']:.6f}")
    print(f"T = {resultados['T']:.3f} anios   error vs 2 anios = "
          f"{resultados['error_T']:.2f}%")
    print(f"T con valores unicos = {resultados['T_unicos']:.3f} anios")
    print(f"T antes de {ANIO_CORTE} = {resultados['segmentacion']['T_temprano']:.3f} "
          f"anios | despues = {resultados['segmentacion']['T_tardio']:.3f} anios")
    print(f"Interpolacion {int(ANIO_INTERPOLAR)}: error modelo = "
          f"{resultados['interpolacion']['modelo']['porcentual']:.2f}%, "
          f"Lagrange = {resultados['interpolacion']['lagrange']['porcentual']:.2f}%")
    print(f"Integral exacta = {resultados['integracion']['exacta']:.4e} "
          f"| trapecio error = {resultados['integracion']['error_trapecio']:.4f}% "
          f"| Simpson error = {resultados['integracion']['error_simpson']:.6f}%")
    print(f"T embebidos (SRAM) = {resultados['embebidos']['T']:.3f} anios "
          f"({resultados['embebidos']['n_chips']} chips)")
    print("Graficas guardadas en figuras/ y resultados en informe/resultados.json")

    # El informe se genera con las mismas cifras que este analisis.
    import generar_informe

    ruta_pdf = generar_informe.generar(resultados)
    print(f"Informe generado: {ruta_pdf}")


if __name__ == "__main__":
    main()
