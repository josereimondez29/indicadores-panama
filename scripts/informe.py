"""Imprime un informe corto con los hallazgos calculados, sin números inventados."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.analisis import (  # noqa: E402
    CRECIMIENTO, DESEMPLEO, INTERNET, PIB_PC, anos_sobre_media_crecimiento,
    brecha_con_pares, cagr, correlacion_anual, por_decada, resumen_okun, ultimo_anio,
)
from src.fuente import INDICADORES  # noqa: E402
from src.transformar import construir  # noqa: E402


def main() -> None:
    largo, ancho = construir()
    ultimo = int(ancho.index.max())
    print(f"Panamá · datos del Banco Mundial hasta {ultimo}\n")

    print("1. PIB per cápita por década")
    for dec, fila in por_decada(ancho).iterrows():
        print(f"   {dec}s  {fila.promedio:>9,.0f} USD   ({int(fila.anios)} años con dato)")
    print(f"   crecimiento anual compuesto 1990-{ultimo}: {cagr(ancho[PIB_PC]) * 100:.2f}%")

    sobre, total, media = anos_sobre_media_crecimiento(largo)
    print(f"\n2. Crecimiento del PIB: {media:.2f}% de media; {sobre} de {total} años por encima")

    r = correlacion_anual(largo, INTERNET, PIB_PC)
    print(f"\n3. Internet y PIB per cápita: correlación {r:.2f} (años con ambos datos)")

    okun = resumen_okun(largo)
    r_okun = okun["d_crecimiento"].corr(okun["d_desempleo"])
    print(f"   Crecimiento vs desempleo (variaciones anuales): {r_okun:.2f} con {len(okun)} pares de años")

    print("\n4. Brecha con pares (último año con dato de cada indicador, mediana del grupo)")
    for ind in (PIB_PC, DESEMPLEO, INTERNET):
        anio_ind = ultimo_anio(largo, ind)
        print(f"   {INDICADORES[ind]} ({anio_ind})")
        tabla = brecha_con_pares(largo, ind, anio_ind)
        if tabla.empty:
            print("     sin datos para ese año")
            continue
        for pais, fila in tabla.iterrows():
            print(f"     {pais}  {fila.valor:>10,.2f}   {fila.vs_mediana_pct:>+7.1f}% vs mediana")

    print("\nArchivos generados: data/procesado/largo.csv, data/procesado/panama.csv")


if __name__ == "__main__":
    main()
