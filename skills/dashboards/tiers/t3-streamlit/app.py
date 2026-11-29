"""T3 · Streamlit: dashboard con filtri, KPI e grafico interattivo.

    streamlit run app.py --server.headless true --server.port 8773

I dati arrivano da wb.py (World Bank API) con cache su disco: la pagina non
tocca la rete a ogni interazione.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import wb

PAESI = {
    "ITA": "Italia", "FRA": "Francia", "DEU": "Germania", "ESP": "Spagna",
    "POL": "Polonia", "SWE": "Svezia", "GBR": "Regno Unito", "USA": "Stati Uniti",
    "JPN": "Giappone", "CHN": "Cina", "IND": "India", "BRA": "Brasile",
}

st.set_page_config(page_title="T3 · World Bank", page_icon="📊", layout="wide")

st.title("T3 · Streamlit · World Bank")
st.caption("fonte: api.worldbank.org · cache locale `.cache/` · nessuna chiamata a runtime dopo il primo fetch")


@st.cache_data(ttl=3600, show_spinner="scarico i dati…")
def carica(indicatore: str, paesi: tuple[str, ...]) -> pd.DataFrame:
    return wb.fetch(list(paesi), indicatore)


with st.sidebar:
    indicatore = st.selectbox(
        "indicatore", options=list(wb.INDICATORS), index=0,
        format_func=lambda k: wb.INDICATORS[k],
    )
    scelti = st.multiselect(
        "paesi", options=list(PAESI), default=["ITA", "FRA", "DEU", "ESP"],
        format_func=lambda k: PAESI[k],
    )
    if not scelti:
        st.warning("scegli almeno un paese")
        st.stop()

df = carica(indicatore, tuple(sorted(scelti)))
anni = sorted(df["anno"].unique())
intervallo = st.slider("intervallo anni", min_value=anni[0], max_value=anni[-1],
                       value=(anni[0], anni[-1]))
df = df[(df["anno"] >= intervallo[0]) & (df["anno"] <= intervallo[1])]

if df.empty:
    st.info("nessun dato nell'intervallo scelto")
    st.stop()

# --- KPI: ultimo valore disponibile per paese, con Δ su 10 anni -------------
ultimo_anno = int(df["anno"].max())
prima = ultimo_anno - 10
kpi = []
for iso, nome in PAESI.items():
    if iso not in scelti:
        continue
    serie = df[df["iso3"] == iso].set_index("anno")["valore"]
    if serie.empty:
        continue
    val = serie.loc[ultimo_anno] if ultimo_anno in serie.index else serie.iloc[-1]
    old = serie.loc[prima] if prima in serie.index else None
    delta = (val - old) if old is not None else None
    kpi.append((nome, val, delta, f"{prima}→{ultimo_anno}" if old is not None else "n/d"))

cols = st.columns(min(4, len(kpi)) or 1)
for i, (nome, val, delta, aiuto) in enumerate(kpi):
    with cols[i % len(cols)]:
        st.metric(
            label=nome,
            value=f"{val:,.0f}".replace(",", "."),
            delta=None if delta is None else f"{delta:+,.0f}".replace(",", "."),
            help=aiuto,
        )

# --- grafico ---------------------------------------------------------------
fig = go.Figure()
for iso in scelti:
    sub = df[df["iso3"] == iso]
    fig.add_trace(go.Scatter(
        x=sub["anno"], y=sub["valore"], mode="lines+markers",
        name=PAESI[iso], line=dict(width=2), marker=dict(size=4),
    ))
fig.update_layout(
    template="plotly_dark", height=460, margin=dict(l=10, r=10, t=40, b=10),
    title=f"{wb.INDICATORS[indicatore]} · {intervallo[0]}–{intervallo[1]}",
    legend=dict(orientation="h", y=-0.15), hovermode="x unified",
    paper_bgcolor="#2b2b2b", plot_bgcolor="#2b2b2b",
)
st.plotly_chart(fig, use_container_width=True)

# --- tabella e provenienza -------------------------------------------------
pivot = df.pivot_table(index="anno", columns="paese", values="valore").round(0)
st.dataframe(pivot.tail(15).astype("Int64"), use_container_width=True)

st.caption(
    f"{len(df)} righe · {df['paese'].nunique()} paesi · "
    f"origine dati: {df.attrs.get('origin','?')} · "
    f"scaricato: {df.attrs.get('scaricato','?')}"
)
