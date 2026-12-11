"""Tablero Streamlit sobre los indicadores procesados."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.analisis import (  # noqa: E402
    CRECIMIENTO, DESEMPLEO, INTERNET, PIB_PC, brecha_con_pares, por_decada, resumen_okun,
)
from src.fuente import INDICADORES  # noqa: E402
from src.transformar import PROCESADO  # noqa: E402

st.set_page_config(page_title="Indicadores de Panamá", layout="wide")


@st.cache_data(show_spinner=False)
def cargar() -> tuple[pd.DataFrame, pd.DataFrame]:
    largo = pd.read_csv(PROCESADO / "largo.csv")
    ancho = pd.read_csv(PROCESADO / "panama.csv", index_col="anio")
    return largo, ancho


if not (PROCESADO / "largo.csv").exists():
    st.error("Faltan los datos procesados. Corre `make datos` y recarga.")
    st.stop()

largo, ancho = cargar()

st.title("Panamá en cifras")
st.caption("Fuente: Banco Mundial. Datos procesados localmente, sin llamadas a la API al abrir el tablero.")

k1, k2, k3, k4 = st.columns(4)
ultimo = int(ancho.index.max())
k1.metric("PIB per cápita", f"{ancho[PIB_PC].dropna().iloc[-1]:,.0f} USD", f"{ultimo}")
crec = ancho[CRECIMIENTO].dropna()
k2.metric("Crecimiento del PIB", f"{crec.iloc[-1]:.1f}%", f"media {crec.mean():.1f}%")
k3.metric("Desempleo", f"{ancho[DESEMPLEO].dropna().iloc[-1]:.1f}%")
k4.metric("Internet", f"{ancho[INTERNET].dropna().iloc[-1]:.0f}% de la población")

tab1, tab2, tab3, tab4 = st.tabs(["Serie histórica", "Décadas", "Pares regionales", "Desempleo y crecimiento"])

with tab1:
    elegido = st.selectbox("Indicador", list(INDICADORES), format_func=lambda k: INDICADORES[k])
    serie = ancho[elegido].dropna()
    fig = px.line(x=serie.index, y=serie.values, labels={"x": "Año", "y": INDICADORES[elegido]})
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"{len(serie)} años con dato, de {serie.index.min()} a {serie.index.max()}.")

with tab2:
    dec = por_decada(ancho).reset_index()
    fig = px.bar(dec, x="decada", y="promedio", text_auto=".0f",
                 labels={"decada": "Década", "promedio": "PIB per cápita promedio"})
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    ind = st.selectbox("Indicador a comparar", list(INDICADORES), index=0,
                       format_func=lambda k: INDICADORES[k], key="pares")
    anio = st.slider("Año", int(largo["anio"].min()), int(largo["anio"].max()), ultimo)
    tabla = brecha_con_pares(largo, ind, anio).reset_index()
    if tabla.empty:
        st.info("Sin datos para ese año e indicador.")
    else:
        fig = px.bar(tabla, x="pais", y="valor", text_auto=".2f", color="vs_mediana_pct",
                     color_continuous_scale="RdBu", labels={"valor": INDICADORES[ind]})
        fig.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(tabla, use_container_width=True, hide_index=True)

with tab4:
    okun = resumen_okun(largo)
    fig = px.scatter(okun, x="d_crecimiento", y="d_desempleo", hover_name=okun.index,
                     labels={"d_crecimiento": "Variación del crecimiento (pp)",
                             "d_desempleo": "Variación del desempleo (pp)"})
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"Correlación: {okun['d_crecimiento'].corr(okun['d_desempleo']):.2f} sobre {len(okun)} pares de años.")
