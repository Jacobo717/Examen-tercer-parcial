"""Tablero público de mercado cripto con datos de CoinGecko."""

from __future__ import annotations

import os

import pandas as pd
import plotly.express as px
import streamlit as st

import practica12 as api


st.set_page_config(page_title="CryptoScope · CoinGecko", page_icon="₿", layout="wide")
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
    .stApp {background:#f5f7fb;font-family:'DM Sans',sans-serif}
    h1,h2,h3 {font-family:'Space Grotesk',sans-serif;color:#172554}
    .block-container {padding-top:1.6rem;max-width:1500px}
    [data-testid="stMetric"] {background:white;border:1px solid #e7ebf3;padding:16px 18px;border-radius:14px;box-shadow:0 4px 16px #1725540a}
    </style>
    """,
    unsafe_allow_html=True,
)

AZUL = "#1C4C9A"
PALETA = ["#1C4C9A", "#E69F00", "#56B4E9", "#009E73", "#0072B2"]


def obtener_token() -> str:
    """Prioriza el secreto recomendado para Streamlit Cloud."""
    try:
        token = str(st.secrets.get("mi_token", "")).strip()
    except Exception:
        token = ""
    return token or os.getenv("COINGECKO_API_KEY", "").strip()


@st.cache_data(ttl=900, show_spinner=False)
def cargar_dashboard(token: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Consulta y limpia los datos; cachea el resultado durante 15 minutos."""
    if not token:
        token = api.cargar_token()
    mercados, historial = api.cargar_datos(token)
    return api.asignar_segmento(mercados), historial


st.markdown("### ₿  CRYPTOSCOPE  ·  COINGECKO MARKET INTELLIGENCE")
st.title("Mercado cripto, en contexto")
st.caption("Capitalización, rendimiento y evolución de Bitcoin · CoinGecko API · USD")

try:
    with st.spinner("Consultando CoinGecko y preparando los datos…"):
        mercados_base, historial_base = cargar_dashboard(obtener_token())
except SystemExit:
    st.error("Falta una llave válida. Configura `mi_token` en Streamlit Cloud → Settings → Secrets.")
    st.stop()
except Exception as exc:
    st.error(f"No se pudieron cargar los datos de CoinGecko: {exc}")
    st.stop()

if mercados_base.empty or historial_base.empty:
    st.warning("La API no devolvió registros para mostrar. Intenta actualizar más tarde.")
    st.stop()

with st.sidebar:
    st.header("Explorar datos")
    st.caption("Los filtros actualizan los indicadores y las cuatro gráficas.")
    if st.button("Actualizar datos", use_container_width=True):
        cargar_dashboard.clear()
        st.rerun()
    segmentos = [str(x) for x in mercados_base["segmento_ranking"].dropna().unique()]
    seleccion = st.multiselect("Segmentos de ranking", segmentos, default=segmentos)
    busqueda = st.text_input("Buscar activo", placeholder="bitcoin, ETH…")
    dias = st.select_slider("Histórico de Bitcoin", [30, 90, 180, 365], value=365, format_func=lambda n: f"{n} días")
    fecha_min = historial_base["fecha_utc"].min().date()
    fecha_max = historial_base["fecha_utc"].max().date()
    rango_fechas = st.date_input("Rango de fechas", value=(max(fecha_min, fecha_max - pd.Timedelta(days=dias)), fecha_max), min_value=fecha_min, max_value=fecha_max)
    st.divider()
    st.caption("Hasta 250 activos · Historial de hasta 365 días · caché de 15 min")
    st.markdown("[Documentación de CoinGecko](https://docs.coingecko.com/reference/coins-markets)")

mercados = mercados_base[mercados_base["segmento_ranking"].astype(str).isin(seleccion)].copy()
if busqueda:
    mercados = mercados[
        mercados["nombre"].str.contains(busqueda, case=False, na=False)
        | mercados["simbolo"].str.contains(busqueda, case=False, na=False)
    ]
if len(rango_fechas) == 2:
    inicio, fin = pd.to_datetime(rango_fechas[0], utc=True), pd.to_datetime(rango_fechas[1], utc=True)
else:
    inicio, fin = pd.to_datetime(fecha_min, utc=True), pd.to_datetime(fecha_max, utc=True)
historial = historial_base[historial_base["fecha_utc"].dt.date.between(inicio.date(), fin.date())].tail(dias).copy()

if mercados.empty:
    st.warning("No hay activos que coincidan con esos filtros. Amplía la selección en la barra lateral.")
    st.stop()
if historial.empty:
    st.warning("No hay observaciones de Bitcoin en ese rango de fechas. Elige otro periodo.")
    st.stop()

primera, ultima = historial["precio_usd"].iloc[0], historial["precio_usd"].iloc[-1]
variacion = (ultima / primera - 1) * 100
cap_total = mercados["capitalizacion_usd"].sum()
vol_total = mercados["volumen_24h_usd"].sum()

m1, m2, m3 = st.columns(3)
m1.metric("Activos filtrados", f"{len(mercados):,}", "CoinGecko")
m2.metric("Capitalización visible", f"${cap_total / 1e12:.2f} T", "USD")
m3.metric("Bitcoin en el periodo", f"${ultima:,.0f}", f"{variacion:+.1f}%")

st.subheader("Panorama de mercado")
col1, col2 = st.columns(2)
with col1:
    top_n = min(20, len(mercados))
    top = mercados.nsmallest(top_n, "ranking_capitalizacion").sort_values("capitalizacion_usd")
    fig = px.bar(top, x="capitalizacion_usd", y="nombre", orientation="h", color_discrete_sequence=[AZUL],
                 title="Unas pocas monedas concentran la mayor capitalización",
                 labels={"capitalizacion_usd": "Capitalización de mercado (USD)", "nombre": "Activo"})
    fig.update_xaxes(type="log", title="Capitalización de mercado (USD, escala logarítmica)")
    fig.update_layout(height=420, showlegend=False, margin=dict(l=0, r=10, t=55, b=0), plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)
with col2:
    resumen = mercados.groupby("segmento_ranking", observed=True)["cambio_24h_pct"].median().reset_index()
    resumen.columns = ["Segmento de ranking", "Cambio mediano en 24 h (%)"]
    fig = px.bar(resumen, x="Segmento de ranking", y="Cambio mediano en 24 h (%)", color="Segmento de ranking",
                 color_discrete_sequence=PALETA, title="El rendimiento mediano cambia entre grupos de ranking",
                 labels={"Segmento de ranking": "Segmento de capitalización"})
    fig.add_hline(y=0, line_color="#B9C3D1", line_width=1)
    fig.update_layout(height=420, showlegend=False, margin=dict(l=0, r=10, t=55, b=0), plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    fig = px.scatter(mercados, x="capitalizacion_usd", y="volumen_24h_usd", color="cambio_24h_pct",
                     hover_name="nombre", hover_data={"simbolo": True}, color_continuous_scale=[[0, "#0072B2"], [.5, "#B9C3D1"], [1, "#E69F00"]],
                     title="Los activos grandes suelen registrar más volumen",
                     labels={"capitalizacion_usd": "Capitalización (USD)", "volumen_24h_usd": "Volumen 24 h (USD)", "cambio_24h_pct": "Cambio 24 h (%)"})
    fig.update_xaxes(type="log"); fig.update_yaxes(type="log")
    fig.update_layout(height=420, margin=dict(l=0, r=10, t=55, b=0), plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)
with col4:
    historial["Media móvil 7d"] = historial["precio_usd"].rolling(7, min_periods=1).mean()
    historial["Media móvil 30d"] = historial["precio_usd"].rolling(30, min_periods=1).mean()
    fig = px.line(historial, x="fecha_utc", y=["precio_usd", "Media móvil 7d", "Media móvil 30d"],
                  color_discrete_sequence=PALETA, title="Bitcoin alterna movimientos diarios y tendencias suavizadas",
                  labels={"fecha_utc": "Fecha (UTC)", "value": "Precio (USD)", "variable": "Serie", "precio_usd": "Precio diario"})
    fig.update_layout(height=420, hovermode="x unified", margin=dict(l=0, r=10, t=55, b=0), plot_bgcolor="white", paper_bgcolor="white", legend_title="")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Activos del conjunto seleccionado")
tabla = mercados.sort_values("ranking_capitalizacion").rename(columns={
    "nombre": "Activo", "simbolo": "Símbolo", "precio_usd": "Precio USD", "capitalizacion_usd": "Capitalización USD",
    "volumen_24h_usd": "Volumen 24 h USD", "cambio_24h_pct": "Cambio 24 h %", "ranking_capitalizacion": "Ranking", "segmento_ranking": "Segmento",
})
st.dataframe(tabla[["Ranking", "Activo", "Símbolo", "Precio USD", "Capitalización USD", "Volumen 24 h USD", "Cambio 24 h %", "Segmento"]],
             use_container_width=True, hide_index=True, height=330)
st.download_button("Descargar activos filtrados (CSV)", tabla.to_csv(index=False).encode("utf-8-sig"), "mercados_coingecko.csv", "text/csv")
st.caption("Proyecto académico · Los datos de mercado cambian continuamente · No constituye asesoría financiera")
