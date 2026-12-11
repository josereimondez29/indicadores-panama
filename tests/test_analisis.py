import math

import pandas as pd
import pytest

from src.analisis import (
    CRECIMIENTO, DESEMPLEO, INTERNET, PIB_PC, anos_sobre_media_crecimiento, brecha_con_pares,
    cagr, correlacion_anual, por_decada, resumen_okun,
)
from src.transformar import a_ancho


@pytest.fixture
def largo() -> pd.DataFrame:
    filas = []
    for pais, factor in {"PAN": 1.0, "CRI": 1.6, "GTM": 0.6}.items():
        for anio in range(2010, 2016):
            filas.append({"pais": pais, "indicador": PIB_PC, "anio": anio,
                          "valor": (1000 + 100 * (anio - 2010)) * factor})
            filas.append({"pais": pais, "indicador": CRECIMIENTO, "anio": anio,
                          "valor": 2.0 + (anio % 3)})
            filas.append({"pais": pais, "indicador": INTERNET, "anio": anio,
                          "valor": 30 + 5 * (anio - 2010)})
            filas.append({"pais": pais, "indicador": DESEMPLEO, "anio": anio,
                          "valor": 10.0 - 0.5 * (anio - 2010)})
    return pd.DataFrame(filas)


def test_cagr_dos_anos():
    serie = pd.Series([100.0, 121.0], index=[2010, 2012])
    assert cagr(serie) == pytest.approx(0.10, abs=1e-9)


def test_cagr_con_un_solo_dato():
    assert math.isnan(cagr(pd.Series([100.0], index=[2010])))


def test_cagr_ignora_nulos():
    serie = pd.Series([100.0, None, 121.0], index=[2010, 2011, 2012])
    assert cagr(serie) == pytest.approx(0.10, abs=1e-9)


def test_ancho_una_fila_por_anio(largo):
    ancho = a_ancho(largo, "PAN")
    assert ancho.index.is_monotonic_increasing
    assert ancho.loc[2010, PIB_PC] == pytest.approx(1000.0)


def test_por_decada_agrupa(largo):
    dec = por_decada(a_ancho(largo, "PAN"))
    assert list(dec.index) == [2010]
    assert dec.loc[2010, "anios"] == 6


def test_brecha_ordena_y_centra(largo):
    tabla = brecha_con_pares(largo, PIB_PC, 2015)
    assert tabla.index[0] == "CRI"
    assert tabla["vs_mediana"].sum() == pytest.approx(
        (tabla["valor"] - tabla["valor"].median()).sum())


def test_correlacion_detecta_relacion_lineal(largo):
    assert correlacion_anual(largo, INTERNET, INTERNET) == pytest.approx(1.0)


def test_correlacion_sin_solape(largo):
    vacio = largo.assign(indicador="NA")
    assert math.isnan(correlacion_anual(vacio, INTERNET, PIB_PC))


def test_anos_sobre_media(largo):
    sobre, total, media = anos_sobre_media_crecimiento(largo)
    assert total == 6
    assert 0 < sobre < total
    assert media == pytest.approx(3.0)


def test_okun_devuelve_variaciones(largo):
    okun = resumen_okun(largo)
    assert {"d_crecimiento", "d_desempleo"} <= set(okun.columns)
    assert len(okun) == 5  # 6 años, menos el primero sin variación


def test_brecha_anio_sin_datos(largo):
    assert brecha_con_pares(largo, PIB_PC, 1990).empty
