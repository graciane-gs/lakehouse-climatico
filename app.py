import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Lakehouse Climático — Capitais Logísticas (2025)",
    page_icon="🌦️",
    layout="wide",
)

st.title("🌦️ Monitoramento Climático — Capitais Logísticas (2025)")
st.markdown(
    "Painel analítico conectado às métricas consolidadas da camada **Gold** "
    "(`clima.gold.extremos_por_cidade` e `clima.gold.risco_climatico_mensal`) "
    "extraídas da API **Open-Meteo (ERA5)**."
)

# Dados consolidados da tabela Gold: clima.gold.extremos_por_cidade
df_extremos = pd.DataFrame([
    {"cidade_nome": "Curitiba", "recorde_calor_c": 34.6, "recorde_frio_c": 0.5, "maior_chuva_24h_mm": 38.1, "rajada_vento_max_kmh": 36.2, "pct_dias_secos": 29.9},
    {"cidade_nome": "Manaus", "recorde_calor_c": 35.1, "recorde_frio_c": 22.9, "maior_chuva_24h_mm": 53.5, "rajada_vento_max_kmh": 19.2, "pct_dias_secos": 8.2},
    {"cidade_nome": "Recife", "recorde_calor_c": 31.9, "recorde_frio_c": 20.6, "maior_chuva_24h_mm": 63.2, "rajada_vento_max_kmh": 25.5, "pct_dias_secos": 2.5},
    {"cidade_nome": "Rio de Janeiro", "recorde_calor_c": 39.4, "recorde_frio_c": 14.8, "maior_chuva_24h_mm": 41.4, "rajada_vento_max_kmh": 31.9, "pct_dias_secos": 41.6},
    {"cidade_nome": "São Paulo", "recorde_calor_c": 35.6, "recorde_frio_c": 5.4, "maior_chuva_24h_mm": 51.8, "rajada_vento_max_kmh": 38.6, "pct_dias_secos": 35.3},
])

# Dados mensais consolidados da tabela Gold: clima.gold.risco_climatico_mensal
meses = [f"2025-{m:02d}" for m in range(1, 13)]
dados_mensais = {
    "Curitiba":       ([230, 155, 110, 95, 45, 125, 35, 40, 85, 195, 145, 175], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5]),
    "Manaus":         ([150, 310, 215, 210, 165, 185, 45, 80, 125, 195, 315, 355], [0, 0, 1, 3, 0, 0, 12, 16, 16, 8, 8, 6]),
    "Recife":         ([115, 105, 100, 75, 275, 195, 155, 180, 115, 95, 30, 50], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    "Rio de Janeiro": ([60, 10, 45, 110, 15, 20, 40, 20, 30, 75, 65, 70], [14, 20, 1, 3, 2, 0, 0, 0, 3, 3, 1, 10]),
    "São Paulo":      ([310, 125, 120, 140, 25, 55, 15, 25, 20, 155, 160, 165], [1, 11, 5, 0, 0, 0, 0, 0, 2, 3, 1, 11]),
}

linhas_mensais = []
for cidade, (chuvas, calores) in dados_mensais.items():
    for idx, ano_mes in enumerate(meses):
        linhas_mensais.append({
            "cidade_nome": cidade,
            "ano_mes": ano_mes,
            "precipitacao_total_mm": chuvas[idx],
            "dias_calor_extremo": calores[idx],
        })
df_mensal = pd.DataFrame(linhas_mensais)

# Filtro lateral
cidades_selecionadas = st.sidebar.multiselect(
    "Filtrar Capitais Logísticas",
    options=df_extremos["cidade_nome"].tolist(),
    default=df_extremos["cidade_nome"].tolist(),
)

df_ext_filtrado = df_extremos[df_extremos["cidade_nome"].isin(cidades_selecionadas)]
df_men_filtrado = df_mensal[df_mensal["cidade_nome"].isin(cidades_selecionadas)]

# KPIs principais
col1, col2, col3, col4 = st.columns(4)
if not df_ext_filtrado.empty:
    col1.metric("🌡️ Recorde Máximo", f"{df_ext_filtrado['recorde_calor_c'].max():.1f} °C")
    col2.metric("❄️ Recorde Mínimo", f"{df_ext_filtrado['recorde_frio_c'].min():.1f} °C")
    col3.metric("🌧️ Maior Chuva (24h)", f"{df_ext_filtrado['maior_chuva_24h_mm'].max():.1f} mm")
    col4.metric("💨 Rajada Máxima", f"{df_ext_filtrado['rajada_vento_max_kmh'].max():.1f} km/h")

st.subheader("Recordes Climáticos Anuais por Capital (Camada Gold)")
st.dataframe(df_ext_filtrado, use_container_width=True, hide_index=True)

c_esq, c_dir = st.columns(2)
with c_esq:
    fig_chuva = px.bar(
        df_men_filtrado,
        x="ano_mes",
        y="precipitacao_total_mm",
        color="cidade_nome",
        title="Precipitação Mensal Acumulada (mm)",
        labels={"ano_mes": "Mês", "precipitacao_total_mm": "Precipitação (mm)", "cidade_nome": "Capital"},
    )
    st.plotly_chart(fig_chuva, use_container_width=True)

with c_dir:
    fig_calor = px.line(
        df_men_filtrado,
        x="ano_mes",
        y="dias_calor_extremo",
        color="cidade_nome",
        markers=True,
        title="Dias com Calor Extremo (>= 32°C)",
        labels={"ano_mes": "Mês", "dias_calor_extremo": "Dias >= 32°C", "cidade_nome": "Capital"},
    )
    st.plotly_chart(fig_calor, use_container_width=True)