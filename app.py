import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================================
# Configuração da página
# ==========================================================
st.set_page_config(
    page_title="Dashboard Logístico - AMT01",
    page_icon="🚚",
    layout="wide",
)

# ==========================================================
# Estilo visual
# ==========================================================
st.markdown(
    """
    <style>
        .main-title {
            font-size: 2.25rem;
            font-weight: 800;
            color: #660099;
            margin-bottom: 0.25rem;
        }
        .subtitle {
            font-size: 1rem;
            color: #444444;
            margin-bottom: 1.5rem;
        }
        .section-title {
            font-size: 1.35rem;
            font-weight: 700;
            color: #333333;
            margin-top: 1rem;
        }
        .insight-box {
            background-color: #F4F0FA;
            border-left: 6px solid #660099;
            padding: 1rem;
            border-radius: 0.5rem;
            margin-bottom: 1rem;
        }
        .small-text {
            font-size: 0.92rem;
            color: #555555;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================================
# Carregamento e tratamento dos dados
# ==========================================================
@st.cache_data
def carregar_dados() -> pd.DataFrame:
    df = pd.read_csv("data/entregas.csv")

    # Regra central do problema:
    # Uma entrega está atrasada quando dias_reais > prazo_dias.
    df["dias_atraso"] = (df["dias_reais"] - df["prazo_dias"]).clip(lower=0)
    df["status_entrega"] = df["dias_atraso"].apply(
        lambda atraso: "Atrasada" if atraso > 0 else "No prazo"
    )

    def classificar_prioridade(atraso: int) -> str:
        if atraso >= 5:
            return "Crítica"
        if atraso >= 3:
            return "Alta"
        if atraso >= 1:
            return "Média"
        return "Normal"

    df["prioridade"] = df["dias_atraso"].apply(classificar_prioridade)
    df["ordem_entrega"] = range(1, len(df) + 1)
    return df


df = carregar_dados()

# ==========================================================
# Cabeçalho
# ==========================================================
st.markdown('<div class="main-title">Dashboard Logístico - Monitoramento de Atrasos</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">AMT01 - Visualização de dados: dashboard funcional para análise de entregas, atrasos, transportadoras e regiões críticas.</div>',
    unsafe_allow_html=True,
)

# ==========================================================
# Filtros laterais
# ==========================================================
st.sidebar.header("Filtros de análise")

transportadoras = st.sidebar.multiselect(
    "Transportadora",
    sorted(df["transportadora"].unique()),
    default=sorted(df["transportadora"].unique()),
)

regioes = st.sidebar.multiselect(
    "Região",
    sorted(df["regiao"].unique()),
    default=sorted(df["regiao"].unique()),
)

status_selecionado = st.sidebar.multiselect(
    "Status da entrega",
    sorted(df["status_entrega"].unique()),
    default=sorted(df["status_entrega"].unique()),
)

ordem_prioridade = ["Crítica", "Alta", "Média", "Normal"]
prioridades_disponiveis = [p for p in ordem_prioridade if p in df["prioridade"].unique()]
prioridades = st.sidebar.multiselect(
    "Prioridade",
    prioridades_disponiveis,
    default=prioridades_disponiveis,
)

# Aplicação dos filtros
df_filtrado = df[
    df["transportadora"].isin(transportadoras)
    & df["regiao"].isin(regioes)
    & df["status_entrega"].isin(status_selecionado)
    & df["prioridade"].isin(prioridades)
].copy()

# ==========================================================
# Métricas principais
# ==========================================================
total_entregas = len(df_filtrado)
entregas_atrasadas = int((df_filtrado["status_entrega"] == "Atrasada").sum()) if total_entregas else 0
percentual_atraso = (entregas_atrasadas / total_entregas * 100) if total_entregas else 0
total_dias_atraso = int(df_filtrado["dias_atraso"].sum()) if total_entregas else 0
maior_atraso = int(df_filtrado["dias_atraso"].max()) if total_entregas else 0
media_atraso = (
    df_filtrado.loc[df_filtrado["dias_atraso"] > 0, "dias_atraso"].mean()
    if entregas_atrasadas
    else 0
)

st.markdown('<div class="section-title">Indicadores principais</div>', unsafe_allow_html=True)
col1, col2, col3, col4, col5, col6 = st.columns(6)
col1.metric("Total de entregas", total_entregas)
col2.metric("Entregas atrasadas", entregas_atrasadas)
col3.metric("% de atraso", f"{percentual_atraso:.1f}%")
col4.metric("Dias de atraso", total_dias_atraso)
col5.metric("Maior atraso", f"{maior_atraso} dias")
col6.metric("Média de atraso", f"{media_atraso:.1f} dias")

# ==========================================================
# Alertas automáticos
# ==========================================================
st.markdown('<div class="section-title">Alertas operacionais</div>', unsafe_allow_html=True)

if total_entregas == 0:
    st.warning("Nenhuma entrega encontrada para os filtros selecionados.")
else:
    entregas_criticas = df_filtrado[df_filtrado["prioridade"] == "Crítica"]
    if not entregas_criticas.empty:
        ids_criticos = ", ".join(entregas_criticas["id_entrega"].astype(str).tolist())
        st.error(
            f"Atenção: há {len(entregas_criticas)} entrega(s) crítica(s), com atraso igual ou superior a 5 dias. IDs: {ids_criticos}."
        )
    else:
        st.success("Não há entregas críticas nos filtros selecionados.")

# ==========================================================
# Gráficos comparativos
# ==========================================================
st.markdown('<div class="section-title">Análises visuais</div>', unsafe_allow_html=True)

col_grafico_1, col_grafico_2 = st.columns(2)

with col_grafico_1:
    atraso_transportadora = (
        df_filtrado.groupby("transportadora", as_index=False)["dias_atraso"]
        .sum()
        .sort_values("dias_atraso", ascending=False)
    )
    fig_transportadora = px.bar(
        atraso_transportadora,
        x="transportadora",
        y="dias_atraso",
        text="dias_atraso",
        title="Total de dias de atraso por transportadora",
        labels={"transportadora": "Transportadora", "dias_atraso": "Dias de atraso"},
    )
    fig_transportadora.update_traces(textposition="outside")
    fig_transportadora.update_layout(yaxis_title="Dias de atraso", xaxis_title="Transportadora")
    st.plotly_chart(fig_transportadora, use_container_width=True)

with col_grafico_2:
    atraso_regiao = (
        df_filtrado.groupby("regiao", as_index=False)["dias_atraso"]
        .sum()
        .sort_values("dias_atraso", ascending=False)
    )
    fig_regiao = px.bar(
        atraso_regiao,
        x="regiao",
        y="dias_atraso",
        text="dias_atraso",
        title="Total de dias de atraso por região",
        labels={"regiao": "Região", "dias_atraso": "Dias de atraso"},
    )
    fig_regiao.update_traces(textposition="outside")
    fig_regiao.update_layout(yaxis_title="Dias de atraso", xaxis_title="Região")
    st.plotly_chart(fig_regiao, use_container_width=True)

col_grafico_3, col_grafico_4 = st.columns(2)

with col_grafico_3:
    status_contagem = df_filtrado["status_entrega"].value_counts().reset_index()
    status_contagem.columns = ["status_entrega", "quantidade"]
    fig_status = px.pie(
        status_contagem,
        names="status_entrega",
        values="quantidade",
        title="Distribuição das entregas por status",
        hole=0.45,
    )
    st.plotly_chart(fig_status, use_container_width=True)

with col_grafico_4:
    fig_tendencia = px.line(
        df_filtrado.sort_values("id_entrega"),
        x="id_entrega",
        y="dias_atraso",
        markers=True,
        title="Tendência simplificada de atraso por ID da entrega",
        labels={"id_entrega": "ID da entrega", "dias_atraso": "Dias de atraso"},
    )
    fig_tendencia.update_layout(yaxis_title="Dias de atraso", xaxis_title="ID da entrega")
    st.plotly_chart(fig_tendencia, use_container_width=True)
    st.caption(
        "Observação: a base didática não possui data. Por isso, o gráfico usa o ID da entrega como sequência operacional simplificada."
    )

# ==========================================================
# Ranking e tabela detalhada
# ==========================================================
st.markdown('<div class="section-title">Ranking de entregas mais problemáticas</div>', unsafe_allow_html=True)

ranking = df_filtrado.sort_values(
    by=["dias_atraso", "dias_reais"], ascending=[False, False]
)[
    [
        "id_entrega",
        "transportadora",
        "regiao",
        "prazo_dias",
        "dias_reais",
        "dias_atraso",
        "status_entrega",
        "prioridade",
    ]
]

# Estilização condicional da tabela
def destacar_prioridade(valor):
    if valor == "Crítica":
        return "background-color: #ffcccc; color: #8b0000; font-weight: bold"
    if valor == "Alta":
        return "background-color: #ffe7ba; color: #7a4a00; font-weight: bold"
    if valor == "Média":
        return "background-color: #fff4b8; color: #5c5100; font-weight: bold"
    return "background-color: #d8f3dc; color: #1b5e20; font-weight: bold"

st.dataframe(
    ranking.style.applymap(destacar_prioridade, subset=["prioridade"]),
    use_container_width=True,
    hide_index=True,
)

# ==========================================================
# Insights automáticos
# ==========================================================
st.markdown('<div class="section-title">Resumo analítico</div>', unsafe_allow_html=True)

if total_entregas > 0 and total_dias_atraso > 0:
    transportadora_critica = atraso_transportadora.iloc[0]
    regiao_critica = atraso_regiao.iloc[0]
    entrega_mais_critica = ranking.iloc[0]

    st.markdown(
        f"""
        <div class="insight-box">
            <p><b>Transportadora com maior atraso acumulado:</b> {transportadora_critica['transportadora']} ({int(transportadora_critica['dias_atraso'])} dias).</p>
            <p><b>Região mais crítica:</b> {regiao_critica['regiao']} ({int(regiao_critica['dias_atraso'])} dias).</p>
            <p><b>Entrega mais urgente:</b> ID {int(entrega_mais_critica['id_entrega'])}, com {int(entrega_mais_critica['dias_atraso'])} dias de atraso.</p>
            <p class="small-text">Essas informações ajudam os gestores a priorizar as entregas com maior impacto operacional e a investigar transportadoras ou regiões com maior concentração de problemas.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
elif total_entregas > 0:
    st.markdown(
        """
        <div class="insight-box">
            <p><b>Resultado:</b> não há atrasos nos filtros selecionados.</p>
            <p class="small-text">A operação filtrada está dentro do prazo previsto.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ==========================================================
# Explicação da lógica usada
# ==========================================================
with st.expander("Ver explicação da lógica utilizada"):
    st.write(
        """
        **I. Como os atrasos foram identificados?**

        Os atrasos foram identificados comparando o prazo previsto da entrega com a quantidade real de dias utilizada.
        Uma entrega foi classificada como atrasada quando `dias_reais > prazo_dias`.

        **II. Como os cálculos foram realizados?**

        O cálculo principal foi `dias_atraso = dias_reais - prazo_dias`. Quando a diferença foi negativa ou zero,
        o atraso foi considerado igual a zero. Também foram calculados indicadores como total de entregas,
        quantidade de entregas atrasadas, percentual de atraso, total de dias de atraso, maior atraso e média de atraso.

        **III. Quais critérios foram usados para organizar e priorizar as informações?**

        A priorização foi feita pelo número de dias de atraso. Entregas com atraso igual ou superior a 5 dias foram
        classificadas como críticas; entre 3 e 4 dias como alta prioridade; entre 1 e 2 dias como média prioridade;
        e sem atraso como normais. O ranking coloca no topo as entregas com maior impacto operacional.
        """
    )
