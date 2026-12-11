import json

import pytest

from src.fuente import INDICADORES, descargar, leer_cache, ruta_cache


def test_ruta_cache_estable():
    a = ruta_cache("IT.NET.USER.ZS", ["PAN", "CRI"])
    b = ruta_cache("IT.NET.USER.ZS", ["CRI", "PAN"])
    assert a == b, "el nombre de la caché no debe depender del orden de los países"


def test_indicadores_tienen_descripcion():
    assert len(INDICADORES) >= 8
    assert all(v.strip() for v in INDICADORES.values())


def test_cache_existente_no_descarga():
    ruta = ruta_cache("NY.GDP.PCAP.CD", ["PAN"])
    ruta.parent.mkdir(parents=True, exist_ok=True)
    payload = [{"page": 1}, [{"countryiso3code": "PAN", "date": "2020", "value": 1.0,
                               "country": {"id": "PA"}}]]
    ruta.write_text(json.dumps(payload), encoding="utf-8")
    assert descargar("NY.GDP.PCAP.CD", ["PAN"]) == ruta
    assert leer_cache(ruta)[0]["value"] == 1.0


def test_leer_cache_inexistente():
    from src.fuente import CRUDO
    with pytest.raises(FileNotFoundError):
        leer_cache(CRUDO / "no-existe.json")
