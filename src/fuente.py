"""Descarga de indicadores del Banco Mundial con caché en disco."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CRUDO = RAIZ / "data" / "crudo"
API = "https://api.worldbank.org/v2/country/{paises}/indicator/{ind}"

INDICADORES = {
    "NY.GDP.PCAP.CD": "PIB per cápita (US$ corrientes)",
    "NY.GDP.MKTP.KD.ZG": "Crecimiento del PIB (%)",
    "SL.UEM.TOTL.ZS": "Desempleo (% fuerza laboral)",
    "IT.NET.USER.ZS": "Personas usando internet (%)",
    "NE.TRD.GNFS.ZS": "Comercio (% del PIB)",
    "NV.SRV.TOTL.ZS": "Servicios (valor agregado, % del PIB)",
    "SP.POP.TOTL": "Población",
    "SE.TER.ENRR": "Matrícula en educación superior (%)",
    "GC.DOD.TOTL.GD.ZS": "Deuda del gobierno central (% del PIB)",
}

PAISES = ["PAN", "CRI", "COL", "DOM", "GTM"]


def ruta_cache(indicador: str, paises: list[str]) -> Path:
    clave = "-".join(sorted(paises))
    return CRUDO / f"{indicador}_{clave}.json"


def descargar(indicador: str, paises: list[str] | None = None,
              desde: int = 1990, hasta: int = 2025,
              forzar: bool = False, espera: float = 0.4) -> Path:
    """Baja el indicador y lo guarda en data/crudo. Reutiliza la caché si existe."""
    paises = paises or PAISES
    destino = ruta_cache(indicador, paises)
    if destino.exists() and not forzar:
        return destino

    url = API.format(paises=";".join(paises), ind=indicador)
    url += f"?format=json&per_page=1000&date={desde}:{hasta}"
    with urllib.request.urlopen(url, timeout=30) as r:
        crudo = r.read().decode("utf-8")

    cuerpo = json.loads(crudo)
    if not isinstance(cuerpo, list) or len(cuerpo) < 2 or cuerpo[1] is None:
        raise ValueError(f"respuesta inesperada del Banco Mundial para {indicador}")

    destino.write_text(crudo, encoding="utf-8")
    time.sleep(espera)  # cortesía con la API pública
    return destino


def descargar_todo(forzar: bool = False) -> dict[str, Path]:
    return {ind: descargar(ind, forzar=forzar) for ind in INDICADORES}


def leer_cache(ruta: Path) -> list[dict]:
    if not ruta.exists():
        raise FileNotFoundError(f"falta {ruta}; corre `make datos`")
    return json.loads(ruta.read_text(encoding="utf-8"))[1]
