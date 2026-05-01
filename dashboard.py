"""
Dashboard — Pipeline Financeiro B3
Projeto de Engenharia de Dados
Execute com: streamlit run dashboard.py
"""

import sqlite3
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from pathlib import Path

# ─────────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────────
st.set_page_config(
    page_title="Pipeline Financeiro B3",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────
# ESTILO CUSTOMIZADO
# ─────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600&display=swap');

    html, body, [class*="css"] { font-family: 'Sora', sans-serif; }

    /* Header principal */
    .main-header {
        background: linear-gradient(135deg, #0a1628 0%, #0f2d52 60%, #163d6e 100%);
        border-radius: 16px;
        padding: 2rem 2.5rem;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
    }
    .main-header::before {
        content: '';
        position: absolute;
        top: -50px; right: -50px;
        width: 200px; height: 200px;
        border-radius: 50%;
        background: rgba(239,154,39,0.1);
    }
    .main-header h1 {
        color: white;
        font-size: 1.8rem;
        font-weight: 600;
        margin: 0 0 0.4rem 0;
    }
    .main-header p {
        color: rgba(255,255,255,0.6);
        font-size: 0.9rem;
        margin: 0;
    }

    /* KPI cards */
    .kpi-card {
        background: white;
        border: 1px solid #e8ecf0;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .kpi-label { font-size: 0.75rem; color: #6b7280; font-weight: 500; margin-bottom: 4px; }
    .kpi-value { font-size: 1.6rem; font-weight: 600; color: #111827; line-height: 1; }
    .kpi-sub   { font-size: 0.75rem; color: #9ca3af; margin-top: 4px; }
    .kpi-pos   { color: #059669; }
    .kpi-neg   { color: #dc2626; }

    /* Section label */
    .section-label {
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #9ca3af;
        margin-bottom: 0.75rem;
        margin-top: 0.25rem;
    }

    /* Ocultar elementos padrão do Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .block-container { padding-top: 2rem; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────
# CARREGAR DADOS
# ─────────────────────────────────────────────────
DB_PATH = Path(__file__).parent / "mercado_financeiro.db"

@st.cache_data
def carregar_precos():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM precos", conn)
    conn.close()
    df["data"] = pd.to_datetime(df["data"])
    return df

@st.cache_data
def carregar_resumo():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM resumo_acoes", conn)
    conn.close()
    return df

@st.cache_data
def carregar_log():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM log_execucao ORDER BY executado_em DESC LIMIT 1", conn)
    conn.close()
    return df

# Verificar banco
if not DB_PATH.exists():
    st.error("Banco `mercado_financeiro.db` não encontrado. Rode o pipeline primeiro: `python pipeline_.py`")
    st.stop()

df_precos = carregar_precos()
df_resumo = carregar_resumo()
df_log    = carregar_log()

CORES = {
    "PETR4.SA": "#E86B3A",
    "VALE3.SA": "#3A8CE8",
    "ITUB4.SA": "#27AE60",
    "BBDC4.SA": "#8E44AD",
    "WEGE3.SA": "#F39C12",
}
NOMES = {
    "PETR4.SA": "Petrobras",
    "VALE3.SA": "Vale",
    "ITUB4.SA": "Itaú",
    "BBDC4.SA": "Bradesco",
    "WEGE3.SA": "WEG",
}

# ─────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Filtros")

    acoes_disp = sorted(df_precos["ticker"].unique())
    acoes_sel  = st.multiselect(
        "Ações",
        options=acoes_disp,
        default=acoes_disp,
        format_func=lambda x: f"{x.replace('.SA','')} — {NOMES.get(x, x)}"
    )

    st.markdown("---")
    anos = sorted(df_precos["ano"].unique())
    ano_sel = st.selectbox("Ano", options=["Todos"] + [str(a) for a in anos])

    st.markdown("---")
    st.markdown("### 🗄️ Banco de Dados")
    if not df_log.empty:
        st.caption(f"Última execução")
        st.code(df_log["executado_em"].values[0], language=None)
        st.metric("Total de registros", f"{int(df_log['total_registros'].values[0]):,}")

    st.markdown("---")
    st.caption("Pipeline Financeiro B3 · Projeto de Engenharia de Dados")

# Filtrar dados
df_f = df_precos[df_precos["ticker"].isin(acoes_sel)].copy()
if ano_sel != "Todos":
    df_f = df_f[df_f["ano"] == int(ano_sel)]
df_r = df_resumo[df_resumo["ticker"].isin(acoes_sel)].copy()

# ─────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>📈 Pipeline Financeiro — Ações B3</h1>
    <p>Projeto de Engenharia de Dados · Python · pandas · SQLite · Streamlit</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────
# KPIs
# ─────────────────────────────────────────────────
st.markdown('<div class="section-label">Visão geral</div>', unsafe_allow_html=True)

melhor = df_r.loc[df_r["sharpe_proxy"].idxmax()] if not df_r.empty else None
maior_ret = df_r.loc[df_r["retorno_medio_pct"].idxmax()] if not df_r.empty else None
menor_vol = df_r.loc[df_r["volatilidade_media"].idxmin()] if not df_r.empty else None

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Total de pregões</div>
        <div class="kpi-value">{len(df_f):,}</div>
        <div class="kpi-sub">{df_f['ticker'].nunique()} ações monitoradas</div>
    </div>""", unsafe_allow_html=True)

with k2:
    if melhor is not None:
        ticker_curto = melhor['ticker'].replace('.SA','')
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Melhor Sharpe Proxy</div>
            <div class="kpi-value kpi-pos">{ticker_curto}</div>
            <div class="kpi-sub">{melhor['sharpe_proxy']:.4f} — melhor risco/retorno</div>
        </div>""", unsafe_allow_html=True)

with k3:
    if maior_ret is not None:
        ticker_curto = maior_ret['ticker'].replace('.SA','')
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Maior retorno médio</div>
            <div class="kpi-value kpi-pos">{ticker_curto}</div>
            <div class="kpi-sub">+{maior_ret['retorno_medio_pct']:.4f}% ao dia</div>
        </div>""", unsafe_allow_html=True)

with k4:
    if menor_vol is not None:
        ticker_curto = menor_vol['ticker'].replace('.SA','')
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Menor volatilidade</div>
            <div class="kpi-value">{ticker_curto}</div>
            <div class="kpi-sub">{menor_vol['volatilidade_media']:.4f}% desvio padrão</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────
# GRÁFICO 1 — Preço de fechamento histórico
# ─────────────────────────────────────────────────
st.markdown('<div class="section-label">Evolução histórica dos preços</div>', unsafe_allow_html=True)

fig1 = go.Figure()
for ticker in acoes_sel:
    df_t = df_f[df_f["ticker"] == ticker].sort_values("data")
    fig1.add_trace(go.Scatter(
        x=df_t["data"], y=df_t["fechamento"],
        name=ticker.replace(".SA", ""),
        line=dict(color=CORES.get(ticker, "#999"), width=2),
        hovertemplate=f"<b>{ticker.replace('.SA','')}</b><br>Data: %{{x|%d/%m/%Y}}<br>Fechamento: R$ %{{y:.2f}}<extra></extra>"
    ))

fig1.update_layout(
    height=380, margin=dict(l=0, r=0, t=10, b=0),
    plot_bgcolor="white", paper_bgcolor="white",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    xaxis=dict(showgrid=False, showline=True, linecolor="#e5e7eb"),
    yaxis=dict(showgrid=True, gridcolor="#f3f4f6", title="Preço (R$)", showline=False),
    hovermode="x unified"
)
st.plotly_chart(fig1, use_container_width=True)

# ─────────────────────────────────────────────────
# GRÁFICO 2 — Retorno diário + GRÁFICO 3 — Risco x Retorno
# ─────────────────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.markdown('<div class="section-label">Retorno diário (%)</div>', unsafe_allow_html=True)
    ticker_ret = st.selectbox("Ação", acoes_sel, key="ret_sel",
                              format_func=lambda x: x.replace(".SA",""))
    df_ret = df_f[df_f["ticker"] == ticker_ret].sort_values("data")

    fig2 = go.Figure()
    cores_bar = df_ret["retorno_diario_pct"].apply(
        lambda v: "#059669" if v >= 0 else "#dc2626"
    )
    fig2.add_trace(go.Bar(
        x=df_ret["data"], y=df_ret["retorno_diario_pct"],
        marker_color=cores_bar,
        hovertemplate="Data: %{x|%d/%m/%Y}<br>Retorno: %{y:.2f}%<extra></extra>"
    ))
    fig2.update_layout(
        height=300, margin=dict(l=0, r=0, t=5, b=0),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#f3f4f6", title="Retorno (%)")
    )
    st.plotly_chart(fig2, use_container_width=True)

with col_b:
    st.markdown('<div class="section-label">Risco x Retorno (Sharpe Proxy)</div>', unsafe_allow_html=True)

    fig3 = px.scatter(
        df_r,
        x="volatilidade_media",
        y="retorno_medio_pct",
        size="volume_total",
        color="ticker",
        color_discrete_map=CORES,
        text=df_r["ticker"].str.replace(".SA",""),
        hover_data={"sharpe_proxy": ":.4f", "ticker": False},
        labels={
            "volatilidade_media": "Volatilidade média (%)",
            "retorno_medio_pct": "Retorno médio diário (%)"
        }
    )
    fig3.update_traces(textposition="top center", textfont_size=11)
    fig3.update_layout(
        height=300, margin=dict(l=0, r=0, t=5, b=0),
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        xaxis=dict(showgrid=True, gridcolor="#f3f4f6"),
        yaxis=dict(showgrid=True, gridcolor="#f3f4f6")
    )
    st.plotly_chart(fig3, use_container_width=True)

# ─────────────────────────────────────────────────
# GRÁFICO 4 — Média móvel (MM20 e MM50)
# ─────────────────────────────────────────────────
st.markdown('<div class="section-label">Médias móveis — MM20 e MM50</div>', unsafe_allow_html=True)

ticker_mm = st.selectbox("Ação", acoes_sel, key="mm_sel",
                         format_func=lambda x: x.replace(".SA",""))
df_mm = df_f[df_f["ticker"] == ticker_mm].sort_values("data")

fig4 = go.Figure()
fig4.add_trace(go.Scatter(
    x=df_mm["data"], y=df_mm["fechamento"],
    name="Fechamento", line=dict(color=CORES.get(ticker_mm, "#999"), width=1.5),
    opacity=0.7
))
fig4.add_trace(go.Scatter(
    x=df_mm["data"], y=df_mm["mm20"],
    name="MM20", line=dict(color="#3B82F6", width=2, dash="dot")
))
fig4.add_trace(go.Scatter(
    x=df_mm["data"], y=df_mm["mm50"],
    name="MM50", line=dict(color="#F59E0B", width=2, dash="dash")
))
fig4.update_layout(
    height=320, margin=dict(l=0, r=0, t=10, b=0),
    plot_bgcolor="white", paper_bgcolor="white",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=True, gridcolor="#f3f4f6", title="Preço (R$)"),
    hovermode="x unified"
)
st.plotly_chart(fig4, use_container_width=True)

# ─────────────────────────────────────────────────
# TABELA — Resumo por ação
# ─────────────────────────────────────────────────
st.markdown('<div class="section-label">Tabela resumo por ação</div>', unsafe_allow_html=True)

df_show = df_r.copy()
df_show["ticker"] = df_show["ticker"].str.replace(".SA","")
df_show = df_show.rename(columns={
    "ticker":             "Ticker",
    "preco_medio":        "Preço Médio (R$)",
    "preco_min":          "Mínimo (R$)",
    "preco_max":          "Máximo (R$)",
    "retorno_medio_pct":  "Retorno Médio (%)",
    "volatilidade_media": "Volatilidade",
    "sharpe_proxy":       "Sharpe Proxy",
    "total_pregoes":      "Pregões",
}).drop(columns=["volume_total","volume_medio_dia","data_inicio","data_fim"], errors="ignore")

st.dataframe(
    df_show.set_index("Ticker"),
    use_container_width=True,
    height=220
)

# ─────────────────────────────────────────────────
# RODAPÉ
# ─────────────────────────────────────────────────
st.markdown("---")
st.caption("📊 Pipeline Financeiro B3 · Projeto de Engenharia de Dados · Dados simulados via GBM")
