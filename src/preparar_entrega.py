"""Empaqueta los archivos que se suben a SAVIO.

Se ejecuta despues de ``python src/moore.py`` para que el PDF y las graficas
correspondan a la ultima version de los datos:

    python src/preparar_entrega.py

Salida: entrega/Proyecto_Ley_de_Moore.zip
"""

from __future__ import annotations

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

BASE = Path(__file__).resolve().parent.parent
SALIDA = BASE / "entrega" / "Proyecto_Ley_de_Moore.zip"

ARCHIVOS = [
    "README.md",
    "GUIA_DE_ESTUDIO.md",
    "requirements.txt",
    "src/moore.py",
    "src/generar_informe.py",
    "src/preparar_entrega.py",
    "data/transistors-per-microprocessor.csv",
    "data/procesadores_embebidos.csv",
    "informe/Informe_Ley_de_Moore.docx",
    "informe/Informe_Ley_de_Moore.pdf",
    "informe/resultados.json",
]


def main() -> None:
    SALIDA.parent.mkdir(exist_ok=True)

    archivos = [BASE / ruta for ruta in ARCHIVOS]
    archivos.extend(sorted((BASE / "figuras").glob("*.png")))

    faltantes = [str(r) for r in archivos if not r.is_file()]
    if faltantes:
        raise FileNotFoundError("Faltan archivos para la entrega: " + ", ".join(faltantes))

    with ZipFile(SALIDA, "w", ZIP_DEFLATED) as zipa:
        for ruta in archivos:
            zipa.write(ruta, ruta.relative_to(BASE).as_posix())

    print(f"Paquete creado: {SALIDA}")
    print(f"Archivos incluidos: {len(archivos)}")
    print(f"Tamano: {SALIDA.stat().st_size / 1024:.1f} KB")
    print("Contenido:")
    with ZipFile(SALIDA) as zipa:
        for nombre in zipa.namelist():
            print("  -", nombre)


if __name__ == "__main__":
    main()
