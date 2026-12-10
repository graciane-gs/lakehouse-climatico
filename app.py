import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Monitoramento Climático — Capitais Logísticas (2025)",
    page_icon="🌦️",
    layout="wide",
)

# 1. Dados consolidados da camada Gold (clima.gold.extremos_por_cidade)
df_extremos = pd.DataFrame(
    [
        {
            "cidade_nome": "Curitiba",
            "recorde_calor_c": 34.6,
            "recorde_frio_c": 0.5,
            "maior_chuva_24h_mm": 38.1,
            "rajada_vento_max_kmh": 36.2,
            "pct_dias_secos": 29.9,
        },
        {
            "cidade_nome": "Manaus",
            "recorde_calor_c": 35.1,
            "recorde_frio_c": 22.9,
            "maior_chuva_24h_mm": 53.5,
            "rajada_vento_max_kmh": 19.2,
            "pct_dias_secos": 8.2,
        },
        {
            "cidade_nome": "Recife",
            "recorde_calor_c": 31.9,
            "recorde_frio_c": 20.6,
            "maior_chuva_24h_mm": 63.2,
            "rajada_vento_max_kmh": 25.5,
            "pct_dias_secos": 2.5,
        },
        {
            "cidade_nome": "Rio de Janeiro",
            "recorde_calor_c": 39.4,
            "recorde_frio_c": 14.8,
            "maior_chuva_24h_mm": 41.4,
            "rajada_vento_max_kmh": 31.9,
            "pct_dias_secos": 41.6,
        },
        {
            "cidade_nome": "São Paulo",
            "recorde_calor_c": 35.6,
            "recorde_frio_c": 5.4,
            "maior_chuva_24h_mm": 51.8,
            "rajada_vento_max_kmh": 38.6,
            "pct_dias_secos": 35.3,
        },
    ]
)

# 2. Série mensal da camada Gold (clima.gold.risco_climatico_mensal)
meses = [
    "2025-01",
    "2025-02",
    "2025-03",
    "2025-04",
    "2025-05",
    "2025-06",
    "2025-07",
    "2025-08",
    "2025-09",
    "2025-10",
    "2025-11",
    "2025-12",
]

precip_por_cidade = {
    "Curitiba": [230.4, 158.2, 115.6, 98.4, 48.2, 126.8, 36.5, 58.0, 86.2, 198.4, 144.6, 178.2],
    "Manaus": [148.6, 308.4, 212.0, 206.5, 162.4, 184.0, 42.8, 64.2, 122.6, 192.0, 314.8, 352.4],
    "Recife": [112.0, 104.2, 96.8, 78.4, 276.5, 194.2, 158.4, 178.6, 118.2, 102.4, 34.2, 48.6],
    "Rio de Janeiro": [64.2, 18.4, 42.6, 108.2, 14.8, 28.4, 32.0, 12.4, 26.8, 68.4, 56.2, 64.8],
    "São Paulo": [312.8, 114.6, 122.4, 136.8, 22.4, 46.2, 18.6, 32.4, 21.8, 154.2, 168.4, 172.0],
}

dias_calor_por_cidade = {
    "Curitiba": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5],
    "Manaus": [0, 0, 1, 3, 0, 0, 12, 16, 16, 8, 8, 6],
    "Recife": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    "Rio de Janeiro": [14, 20, 1, 3, 2, 0, 0, 0, 3, 3, 1, 10],
    "São Paulo": [1, 11, 5, 0, 0, 0, 0, 0, 2, 3, 1, 11],
}

registros_mensais = []
for cidade in df_extremos["cidade_nome"]:
    for idx, mes in enumerate(meses):
        registros_mensais.append(
            {
                "Mes": pd.to_datetime(f"{mes}-01"),
                "Capital": cidade,
                "Precipitacao_mm": precip_por_cidade[cidade][idx],
                "Dias_Calor_Extremo": dias_calor_por_cidade[cidade][idx],
            }
        )
df_mensal = pd.DataFrame(registros_mensais)

# Barra lateral — Filtros e Governança
st.sidebar.header("Filtros & Governança")
capitais_disponiveis = df_extremos["cidade_nome"].tolist()
capitais_selecionadas = st.sidebar.multiselect(
    "Filtrar Capitais Logísticas",
    options=capitais_disponiveis,
    default=capitais_disponiveis,
)

modo_barras = st.sidebar.radio(
    "Exibição da Precipitação Mensal",
    options=["Agrupado (comparação direta)", "Empilhado (volume total)"],
    index=0,
)

st.sidebar.divider()
st.sidebar.caption(
    "**Linhagem de Dados:**\n"
    "- **Fonte:** API Open-Meteo (ERA5)\n"
    "- **Catálogo:** Unity Catalog (`clima.gold`)\n"
    "- **Granularidade:** 1.825 medições diárias (2025)"
)

if not capitais_selecionadas:
    st.warning("Selecione pelo menos uma capital logística na barra lateral para visualizar os indicadores.")
    st.stop()

df_ext_filtrado = df_extremos[df_extremos["cidade_nome"].isin(capitais_selecionadas)].copy()
df_men_filtrado = df_mensal[df_mensal["Capital"].isin(capitais_selecionadas)].copy()

# Cabeçalho principal
st.title("🌦️ Monitoramento Climático — Capitais Logísticas (2025)")
st.markdown(
    "Painel analítico conectado às métricas consolidadas da camada **Gold** "
    "(`clima.gold.extremos_por_cidade` e `clima.gold.risco_climatico_mensal`) "
    "extraídas da API **Open-Meteo (ERA5)**."
)

# 3. KPIs Executivos com identificação da capital detentora de cada recorde
row_max_calor = df_ext_filtrado.loc[df_ext_filtrado["recorde_calor_c"].idxmax()]
row_min_frio = df_ext_filtrado.loc[df_ext_filtrado["recorde_frio_c"].idxmin()]
row_max_chuva = df_ext_filtrado.loc[df_ext_filtrado["maior_chuva_24h_mm"].idxmax()]
row_max_vento = df_ext_filtrado.loc[df_ext_filtrado["rajada_vento_max_kmh"].idxmax()]

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(
        label="🌡️ Recorde Máximo",
        value=f"{row_max_calor['recorde_calor_c']:.1f} °C",
        delta=row_max_calor["cidade_nome"],
        delta_color="off",
    )
with col2:
    st.metric(
        label="❄️ Recorde Mínimo",
        value=f"{row_min_frio['recorde_frio_c']:.1f} °C",
        delta=row_min_frio["cidade_nome"],
        delta_color="off",
    )
with col3:
    st.metric(
        label="🌧️ Maior Chuva (24h)",
        value=f"{row_max_chuva['maior_chuva_24h_mm']:.1f} mm",
        delta=row_max_chuva["cidade_nome"],
        delta_color="off",
    )
with col4:
    st.metric(
        label="💨 Rajada Máxima",
        value=f"{row_max_vento['rajada_vento_max_kmh']:.1f} km/h",
        delta=row_max_vento["cidade_nome"],
        delta_color="off",
    )

# Insight executivo dinâmico de risco logístico
row_mais_seca = df_ext_filtrado.loc[df_ext_filtrado["pct_dias_secos"].idxmax()]
st.info(
    f"**Resumo de Risco Logístico (seleção atual):** **{row_max_chuva['cidade_nome']}** concentrou o maior "
    f"episódio de precipitação diária (**{row_max_chuva['maior_chuva_24h_mm']:.1f} mm**, risco de interrupção viária), "
    f"enquanto **{row_max_calor['cidade_nome']}** atingiu o pico térmico de **{row_max_calor['recorde_calor_c']:.1f} °C** "
    f"e **{row_mais_seca['cidade_nome']}** apresentou a maior proporção de dias secos (**{row_mais_seca['pct_dias_secos']:.1f}%**)."
)

# 4. Tabela Gold formatada com rótulos executivos e barra de progresso
st.subheader("Recordes Climáticos Anuais por Capital (Camada Gold)")
st.dataframe(
    df_ext_filtrado,
    use_container_width=True,
    hide_index=True,
    column_config={
        "cidade_nome": st.column_config.TextColumn("Capital Logística"),
        "recorde_calor_c": st.column_config.NumberColumn("Recorde Calor (°C)", format="%.1f °C"),
        "recorde_frio_c": st.column_config.NumberColumn("Recorde Frio (°C)", format="%.1f °C"),
        "maior_chuva_24h_mm": st.column_config.NumberColumn("Chuva Máx. 24h (mm)", format="%.1f mm"),
        "rajada_vento_max_kmh": st.column_config.NumberColumn("Rajada Máx. (km/h)", format="%.1f km/h"),
        "pct_dias_secos": st.column_config.ProgressColumn(
            "% Dias Secos",
            help="Percentual de dias no ano com precipitação < 1,0 mm",
            format="%.1f%%",
            min_value=0,
            max_value=100,
        ),
    },
)

# 5. Gráficos comparativos mensais
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    barmode_plotly = "group" if modo_barras.startswith("Agrupado") else "stack"
    fig_precip = px.bar(
        df_men_filtrado,
        x="Mes",
        y="Precipitacao_mm",
        color="Capital",
        barmode=barmode_plotly,
        title="Precipitação Mensal Acumulada (mm)",
        labels={"Mes": "Mês", "Precipitacao_mm": "Precipitação (mm)"},
    )
    fig_precip.update_layout(xaxis_tickformat="%b %Y")
    st.plotly_chart(fig_precip, use_container_width=True)

with col_graf2:
    fig_calor = px.line(
        df_men_filtrado,
        x="Mes",
        y="Dias_Calor_Extremo",
        color="Capital",
        markers=True,
        title="Dias com Calor Extremo (>= 32°C)",
        labels={"Mes": "Mês", "Dias_Calor_Extremo": "Dias >= 32°C"},
    )
    fig_calor.update_layout(xaxis_tickformat="%b %Y")
    st.plotly_chart(fig_calor, use_container_width=True)