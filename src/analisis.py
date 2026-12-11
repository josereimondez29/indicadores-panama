"""Cálculos del informe: crecimiento, brechas y relaciones entre indicadores."""
from __future__ import annotations

import pandas as pd

CRECIMIENTO = "NY.GDP.MKTP.KD.ZG"
PIB_PC = "NY.GDP.PCAP.CD"
DESEMPLEO = "SL.UEM.TOTL.ZS"
INTERNET = "IT.NET.USER.ZS"


def cagr(serie: pd.Series) -> float:
    """Tasa anual compuesta entre el primer y el último año con dato."""
    s = serie.dropna()
    if len(s) < 2 or s.iloc[0] <= 0 or s.iloc[-1] <= 0:
        return float("nan")
    anos = s.index[-1] - s.index[0]
    if anos <= 0:
        return float("nan")
    return (s.iloc[-1] / s.iloc[0]) ** (1 / anos) - 1


def por_decada(ancho: pd.DataFrame, columna: str = PIB_PC) -> pd.DataFrame:
    """Promedio de un indicador por década, con años con dato."""
    s = ancho[columna].dropna()
    df = pd.DataFrame({"valor": s})
    df["decada"] = (df.index // 10) * 10
    return df.groupby("decada").agg(promedio=("valor", "mean"), anios=("valor", "size"))


def ultimo_anio(largo: pd.DataFrame, indicador: str) -> int:
    """Último año con dato para ese indicador (cada uno publica a distinto ritmo)."""
    s = largo[largo["indicador"] == indicador]["anio"]
    if s.empty:
        raise ValueError(f"sin datos para {indicador}")
    return int(s.max())


def brecha_con_pares(largo: pd.DataFrame, indicador: str, anio: int) -> pd.DataFrame:
    """Valor de cada país en un año, con la diferencia contra la mediana."""
    corte = largo[(largo["indicador"] == indicador) & (largo["anio"] == anio)]
    tabla = corte.groupby("pais")["valor"].last().sort_values(ascending=False).to_frame()
    tabla["vs_mediana"] = tabla["valor"] - tabla["valor"].median()
    tabla["vs_mediana_pct"] = (tabla["valor"] / tabla["valor"].median() - 1) * 100
    return tabla


def correlacion_anual(largo: pd.DataFrame, a: str, b: str, pais: str = "PAN") -> float:
    """Correlación de Pearson entre dos indicadores, año a año."""
    sub = largo[largo["pais"] == pais]
    pa = sub[sub["indicador"] == a].set_index("anio")["valor"]
    pb = sub[sub["indicador"] == b].set_index("anio")["valor"]
    juntos = pd.concat([pa, pb], axis=1, keys=["a", "b"]).dropna()
    if len(juntos) < 3:
        return float("nan")
    return float(juntos["a"].corr(juntos["b"]))


def anos_sobre_media_crecimiento(largo: pd.DataFrame, pais: str = "PAN") -> tuple[int, int, float]:
    """Cuántos años creció por encima de su media histórica (y la media)."""
    s = largo[(largo["pais"] == pais) & (largo["indicador"] == CRECIMIENTO)].set_index("anio")["valor"].dropna()
    media = float(s.mean())
    return int((s > media).sum()), len(s), media


def resumen_okun(largo: pd.DataFrame, pais: str = "PAN") -> pd.DataFrame:
    """Variación del desempleo frente a la del crecimiento, año a año."""
    sub = largo[largo["pais"] == pais]
    crec = sub[sub["indicador"] == CRECIMIENTO].set_index("anio")["valor"]
    des = sub[sub["indicador"] == DESEMPLEO].set_index("anio")["valor"]
    tabla = pd.concat([crec.rename("crecimiento"), des.rename("desempleo")], axis=1).dropna()
    tabla["d_crecimiento"] = tabla["crecimiento"].diff()
    tabla["d_desempleo"] = tabla["desempleo"].diff()
    return tabla.dropna()
