"""Convierte las respuestas crudas del Banco Mundial en tablas analizables."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .fuente import INDICADORES, PAISES, RAIZ, leer_cache, ruta_cache

PROCESADO = RAIZ / "data" / "procesado"


def a_largo(paises: list[str] | None = None) -> pd.DataFrame:
    """Tabla larga: pais, indicador, anio, valor."""
    paises = paises or PAISES
    filas = []
    for ind in INDICADORES:
        for reg in leer_cache(ruta_cache(ind, paises)):
            filas.append({
                "pais": reg["countryiso3code"] or reg["country"]["id"],
                "indicador": ind,
                "anio": int(reg["date"]),
                "valor": reg["value"],
            })
    df = pd.DataFrame(filas).dropna(subset=["valor"])
    return df.sort_values(["pais", "indicador", "anio"]).reset_index(drop=True)


def a_ancho(df_largo: pd.DataFrame, pais: str = "PAN") -> pd.DataFrame:
    """Una fila por año y una columna por indicador, para un país."""
    sub = df_largo[df_largo["pais"] == pais]
    ancho = sub.pivot_table(index="anio", columns="indicador", values="valor", aggfunc="last")
    return ancho.sort_index()


def guardar(df: pd.DataFrame, nombre: str, indice: bool = False) -> Path:
    PROCESADO.mkdir(parents=True, exist_ok=True)
    ruta = PROCESADO / f"{nombre}.csv"
    df.to_csv(ruta, index=indice)
    return ruta


def construir(paises: list[str] | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    paises = paises or PAISES
    largo = a_largo(paises)
    guardar(largo, "largo")
    ancho = a_ancho(largo, "PAN")
    guardar(ancho, "panama", indice=True)
    return largo, ancho
