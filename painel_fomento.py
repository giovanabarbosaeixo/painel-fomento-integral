"""
Painel - Fomento à Educação em Tempo Integral (1º bimestre de 2026)
====================================================================
Fonte: aba DESPESAS_2026 da planilha pública do SIOPE (Google Sheets).

Como rodar:
    streamlit run painel_fomento.py
"""

import io

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

# ─── Config da página ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Fomento Tempo Integral - 1º Bimestre 2026",
    page_icon="🎓",
    layout="wide",
)

# ─── Paleta da marca ──────────────────────────────────────────────────────────
NAVY    = "#192d4d"   # azul-marinho — cor primária
WINE    = "#962e4d"   # vinho — cor de destaque/acento
GREEN   = "#2a412d"   # verde escuro
BLUE    = "#6091d8"   # azul médio
SLATE   = "#bac8dd"   # azul-acinzentado claro
INK     = "#1c2b3a"   # texto principal
BG_APP  = "#f4f6fa"   # fundo da página
BG_CARD = "#ffffff"   # fundo dos cartões

# ─── Paleta categórica (ordem fixa, não ciclar) ──────────────────────────────
CORES_CATEGORICAS = [NAVY, WINE, GREEN]

# Cores do gráfico de Dotação > Empenho > Liquidação > Pagamento
CORES_EVOLUCAO = [NAVY, WINE, GREEN, BLUE]

TEMPLATE_PLOTLY = "plotly_white"

# ─── Estilo visual (CSS) ──────────────────────────────────────────────────────
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    .stApp {{
        background-color: {BG_APP};
    }}

    /* ─ Cabeçalho ─ */
    h1 {{
        color: {NAVY} !important;
        font-weight: 800 !important;
        padding-bottom: 0 !important;
        letter-spacing: -0.02em;
    }}
    div[data-testid="stAppViewBlockContainer"] h2 {{
        color: {NAVY} !important;
        font-weight: 700 !important;
        border-left: 6px solid {WINE};
        padding-left: 0.6rem;
        margin-top: 1.6rem !important;
    }}
    div[data-testid="stAppViewBlockContainer"] h3 {{
        color: {INK} !important;
        font-weight: 600 !important;
    }}

    /* ─ Divisores ─ */
    div[data-testid="stAppViewBlockContainer"] hr {{
        border: none;
        height: 3px;
        background: linear-gradient(90deg, {WINE}, {SLATE} 60%, transparent);
        border-radius: 4px;
        margin: 1.6rem 0;
    }}

    /* ─ Cartões de métricas ─ */
    div[data-testid="stMetric"] {{
        background: {BG_CARD};
        border: 1px solid #e4e8f0;
        border-top: 4px solid {WINE};
        border-radius: 12px;
        padding: 1rem 1.1rem 0.8rem 1.1rem;
        box-shadow: 0 2px 10px rgba(25, 45, 77, 0.06);
    }}
    div[data-testid="stMetric"] label {{
        color: #5b6b81 !important;
        font-weight: 600 !important;
    }}
    div[data-testid="stMetricValue"] {{
        color: {NAVY} !important;
        font-weight: 800 !important;
    }}
    div[data-testid="stMetricValue"] p {{
        font-size: 1.5rem !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        overflow-wrap: break-word;
        line-height: 1.25 !important;
    }}

    /* ─ Sidebar ─ */
    section[data-testid="stSidebar"] {{
        background-color: {NAVY};
    }}
    section[data-testid="stSidebar"] * {{
        color: #eef2f8 !important;
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {{
        color: #ffffff !important;
    }}
    section[data-testid="stSidebar"] [data-baseweb="tag"] {{
        background-color: {WINE} !important;
    }}
    section[data-testid="stSidebar"] [data-baseweb="select"] > div,
    section[data-testid="stSidebar"] [data-baseweb="base-input"] {{
        background-color: rgba(255, 255, 255, 0.08) !important;
        border-color: rgba(255, 255, 255, 0.25) !important;
    }}

    /* ─ Botão de download ─ */
    .stDownloadButton button {{
        background-color: {WINE} !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        box-shadow: 0 2px 8px rgba(150, 46, 77, 0.35);
    }}
    .stDownloadButton button:hover {{
        background-color: {NAVY} !important;
        color: #ffffff !important;
    }}

    /* ─ Cartões de gráfico ─ */
    div[data-testid="stPlotlyChart"] {{
        background: {BG_CARD};
        border-radius: 12px;
        padding: 0.6rem;
        box-shadow: 0 2px 10px rgba(25, 45, 77, 0.06);
    }}

    /* ─ Abas ─ */
    div[data-testid="stTabs"] div[role="tablist"] {{
        gap: 1.6rem;
        border-bottom: 1px solid #e4e8f0;
    }}
    div[data-testid="stTabs"] button[role="tab"] {{
        background: transparent;
        color: #8a97ab;
        font-weight: 600;
        font-size: 0.95rem;
        letter-spacing: 0.03em;
        text-transform: uppercase;
        padding: 0.6rem 0.1rem;
    }}
    div[data-testid="stTabs"] button[role="tab"]:hover {{
        color: {NAVY};
    }}
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
        color: {NAVY};
        font-weight: 700;
    }}
    div[data-testid="stTabs"] div[data-baseweb="tab-highlight"] {{
        background-color: {WINE} !important;
        height: 3px;
    }}
    div[data-testid="stTabs"] div[data-baseweb="tab-border"] {{
        display: none;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Constantes da base ──────────────────────────────────────────────────────
SPREADSHEET_ID = "1zB9PhXRcORlCP3GOw-1rytEqikeru2bNI_GMd32owWE"
ABA = "DESPESAS_2026"
NOM_PAST_ALVO = "Fomento Tempo Integral ( 4% )"
COD_ITENS_PRINCIPAIS = [30000000, 40000000]  # 30M = Despesas Correntes | 40M = Despesas de Capital


# ─── Carregamento dos dados ──────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner="Carregando dados do SIOPE...")
def carregar_dados() -> pd.DataFrame:
    url = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export?format=xlsx"
    resposta = requests.get(url, timeout=60)
    resposta.raise_for_status()

    df = pd.read_excel(io.BytesIO(resposta.content), sheet_name=ABA)
    df.columns = [str(c).strip() for c in df.columns]

    # Padroniza espaços do NOM_PAST antes de filtrar (evita erro por espaço duplo)
    df["NOM_PAST"] = df["NOM_PAST"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    df = df[df["NOM_PAST"] == NOM_PAST_ALVO].copy()

    df["COD_MUNI"] = df["COD_MUNI"].astype(str).str.strip().str.split(".").str[0]
    df["MUNI_UF"] = df["NOM_MUNI"].astype(str).str.strip() + " - " + df["SIG_UF"].astype(str).str.strip()

    for col in ["VAL_DOTA_ATUA", "VAL_DESP_EMPE", "VAL_DESP_LIQU", "VAL_DESP_PAGA"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df


# ─── Formatação BR ───────────────────────────────────────────────────────────
def fmt_moeda(v: float) -> str:
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(v: float) -> str:
    return f"{v:.2f}%".replace(".", ",")


def pct(numerador: float, denominador: float) -> float:
    return (numerador / denominador * 100) if denominador else 0.0


# ─── Carrega e prepara ────────────────────────────────────────────────────────
df = carregar_dados()

st.markdown(
    f"""
    <div style="
        background: {NAVY};
        border-radius: 14px;
        padding: 1.8rem 2.2rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 4px 16px rgba(25, 45, 77, 0.25);
    ">
        <div>
            <div style="
                color: #ffffff;
                font-weight: 800;
                font-size: 2.1rem;
                letter-spacing: -0.02em;
                line-height: 1.2;
            ">Fomento à Educação em Tempo Integral</div>
            <div style="
                color: #c7d3e6;
                font-size: 1.05rem;
                font-weight: 500;
                margin-top: 0.3rem;
            ">Dados do 1º bimestre de 2026</div>
        </div>
        <div style="font-size: 3rem; line-height: 1;">🎓</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Filtros (sidebar) ────────────────────────────────────────────────────────
st.sidebar.header("Filtros")

estados_disp = sorted(df["SIG_UF"].dropna().unique())
estados_sel = st.sidebar.multiselect("Estado (UF)", estados_disp, default=estados_disp)

df_por_uf = df[df["SIG_UF"].isin(estados_sel)]

municipios_map = (
    df_por_uf[["COD_MUNI", "MUNI_UF"]]
    .drop_duplicates()
    .sort_values("MUNI_UF")
    .set_index("COD_MUNI")["MUNI_UF"]
    .to_dict()
)
municipios_sel = st.sidebar.multiselect(
    "Município",
    options=list(municipios_map.keys()),
    default=list(municipios_map.keys()),
    format_func=lambda cod: municipios_map.get(cod, cod),
)

classif_disp = sorted(df["NOM_CLAS"].dropna().unique())
classif_sel = st.sidebar.multiselect("Classificação (FUNDEB)", classif_disp, default=classif_disp)

ident_disp = sorted(df["IDN_EDUC_INFANTIL"].dropna().unique())
ident_sel = st.sidebar.multiselect("Identificação", ident_disp, default=ident_disp)

fontes_disp = sorted(df["COD_FONTE"].dropna().unique())
fontes_sel = st.sidebar.multiselect(
    "Fonte de recursos (código)",
    fontes_disp,
    default=fontes_disp,
)

# ─── Aplica filtros ───────────────────────────────────────────────────────────
df_filt = df[
    df["SIG_UF"].isin(estados_sel)
    & df["COD_MUNI"].isin(municipios_sel)
    & df["NOM_CLAS"].isin(classif_sel)
    & df["IDN_EDUC_INFANTIL"].isin(ident_sel)
    & df["COD_FONTE"].isin(fontes_sel)
]

# Somente itens de nível principal (evita dupla contagem de itens sintéticos/analíticos)
df_top = df_filt[df_filt["COD_EXIB_ITEM"].isin(COD_ITENS_PRINCIPAIS)]

if df_top.empty:
    st.warning("Nenhum dado encontrado para os filtros selecionados.")
    st.stop()

# ─── Indicadores agregados ────────────────────────────────────────────────────
dotacao = df_top["VAL_DOTA_ATUA"].sum()
empenhada = df_top["VAL_DESP_EMPE"].sum()
liquidada = df_top["VAL_DESP_LIQU"].sum()
paga = df_top["VAL_DESP_PAGA"].sum()
saldo_nao_empenhado = dotacao - empenhada

pct_empenhado = pct(empenhada, dotacao)
pct_liquidado = pct(liquidada, dotacao)
pct_pago = pct(paga, dotacao)

# ─── Cards ────────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric("Dotação Atualizada", fmt_moeda(dotacao))
c2.metric("Despesas Empenhadas", fmt_moeda(empenhada))
c3.metric("Despesas Liquidadas", fmt_moeda(liquidada))
c4.metric("Despesas Pagas", fmt_moeda(paga))

c5, c6, c7, c8 = st.columns(4)
c5.metric("Saldo Não Empenhado", fmt_moeda(saldo_nao_empenhado))
c6.metric("% Empenhado", fmt_pct(pct_empenhado))
c7.metric("% Liquidado", fmt_pct(pct_liquidado))
c8.metric("% Pago", fmt_pct(pct_pago))

st.divider()

# ─── Abas principais ─────────────────────────────────────────────────────────
tab_evolucao, tab_ranking, tab_comparacoes, tab_tabela = st.tabs(
    [
        "Dotação, Empenho, Liquidação e Pagamento",
        "Ranking por Estado e Município",
        "Comparações",
        "Tabela Detalhada por Município",
    ]
)

# ─── Comparação dotação > empenho > liquidação > pagamento ──────────────────
with tab_evolucao:
    fig_evolucao = go.Figure(
        go.Bar(
            x=["Dotação Atualizada", "Despesas Empenhadas", "Despesas Liquidadas", "Despesas Pagas"],
            y=[dotacao, empenhada, liquidada, paga],
            marker={"color": CORES_EVOLUCAO},
            text=[dotacao, empenhada, liquidada, paga],
            texttemplate="%{text:,.2f}",
            textposition="outside",
        )
    )
    fig_evolucao.update_layout(
        template=TEMPLATE_PLOTLY,
        height=420,
        xaxis_title="",
        yaxis_title="Valor (R$)",
    )
    st.plotly_chart(fig_evolucao, use_container_width=True)

# ─── Ranking de estados e municípios ─────────────────────────────────────────
with tab_ranking:
    indicador_map = {
        "Dotação Atualizada": "VAL_DOTA_ATUA",
        "Despesas Empenhadas": "VAL_DESP_EMPE",
        "Despesas Liquidadas": "VAL_DESP_LIQU",
        "Despesas Pagas": "VAL_DESP_PAGA",
    }
    indicador_nome = st.selectbox("Indicador para o ranking", list(indicador_map.keys()), index=1)
    indicador_col = indicador_map[indicador_nome]

    col_uf, col_muni = st.columns(2)

    with col_uf:
        rank_uf = (
            df_top.groupby("SIG_UF", as_index=False)[indicador_col]
            .sum()
            .sort_values(indicador_col, ascending=True)
        )
        fig_uf = px.bar(
            rank_uf,
            x=indicador_col,
            y="SIG_UF",
            orientation="h",
            title=f"{indicador_nome} por Estado",
            labels={indicador_col: indicador_nome, "SIG_UF": "UF"},
            color_discrete_sequence=[NAVY],
        )
        fig_uf.update_layout(template=TEMPLATE_PLOTLY, height=max(320, 20 * len(rank_uf)))
        st.plotly_chart(fig_uf, use_container_width=True)

    with col_muni:
        top_n = st.slider("Quantidade de municípios no ranking", 5, 30, 15)
        rank_muni = (
            df_top.groupby("MUNI_UF", as_index=False)[indicador_col]
            .sum()
            .sort_values(indicador_col, ascending=False)
            .head(top_n)
            .sort_values(indicador_col, ascending=True)
        )
        fig_muni = px.bar(
            rank_muni,
            x=indicador_col,
            y="MUNI_UF",
            orientation="h",
            title=f"Top {top_n} Municípios - {indicador_nome}",
            labels={indicador_col: indicador_nome, "MUNI_UF": "Município"},
            color_discrete_sequence=[NAVY],
        )
        fig_muni.update_layout(template=TEMPLATE_PLOTLY, height=max(320, 24 * len(rank_muni)))
        st.plotly_chart(fig_muni, use_container_width=True)

# ─── FUNDEB 70 x FUNDEB 30 | Creche/Pré-escola/Outros | Correntes x Capital ──
with tab_comparacoes:
    col_a, col_b, col_c = st.columns(3)

    with col_a:
        fundeb = df_top.groupby("NOM_CLAS", as_index=False)[["VAL_DESP_EMPE", "VAL_DESP_PAGA"]].sum()
        fundeb_long = fundeb.melt(id_vars="NOM_CLAS", var_name="indicador", value_name="valor")
        fundeb_long["indicador"] = fundeb_long["indicador"].map(
            {"VAL_DESP_EMPE": "Empenhada", "VAL_DESP_PAGA": "Paga"}
        )
        fig_fundeb = px.bar(
            fundeb_long,
            x="indicador",
            y="valor",
            color="NOM_CLAS",
            barmode="group",
            title="FUNDEB 70 x FUNDEB 30",
            labels={"valor": "Valor (R$)", "indicador": "", "NOM_CLAS": "Classificação"},
            color_discrete_sequence=CORES_CATEGORICAS,
        )
        fig_fundeb.update_layout(
            template=TEMPLATE_PLOTLY,
            height=420,
            legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5, title=None),
            margin=dict(b=80),
        )
        st.plotly_chart(fig_fundeb, use_container_width=True)

    with col_b:
        ident = df_top.groupby("IDN_EDUC_INFANTIL", as_index=False)["VAL_DESP_EMPE"].sum()
        fig_ident = px.pie(
            ident,
            names="IDN_EDUC_INFANTIL",
            values="VAL_DESP_EMPE",
            hole=0.5,
            title="Creche x Pré-escola x Outros (Empenhada)",
            color_discrete_sequence=CORES_CATEGORICAS,
        )
        fig_ident.update_layout(
            template=TEMPLATE_PLOTLY,
            height=420,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5, title=None),
            margin=dict(b=80),
        )
        st.plotly_chart(fig_ident, use_container_width=True)

    with col_c:
        item_map = {30000000: "Despesas Correntes", 40000000: "Despesas de Capital"}
        capital = df_top.copy()
        capital["Tipo"] = capital["COD_EXIB_ITEM"].map(item_map)
        capital_g = capital.groupby("Tipo", as_index=False)[["VAL_DESP_EMPE", "VAL_DESP_PAGA"]].sum()
        capital_long = capital_g.melt(id_vars="Tipo", var_name="indicador", value_name="valor")
        capital_long["indicador"] = capital_long["indicador"].map(
            {"VAL_DESP_EMPE": "Empenhada", "VAL_DESP_PAGA": "Paga"}
        )
        fig_capital = px.bar(
            capital_long,
            x="indicador",
            y="valor",
            color="Tipo",
            barmode="group",
            title="Despesas Correntes x Capital",
            labels={"valor": "Valor (R$)", "indicador": ""},
            color_discrete_sequence=CORES_CATEGORICAS,
        )
        fig_capital.update_layout(
            template=TEMPLATE_PLOTLY,
            height=420,
            legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5, title=None),
            margin=dict(b=80),
        )
        st.plotly_chart(fig_capital, use_container_width=True)

# ─── Tabela detalhada por município ───────────────────────────────────────────
with tab_tabela:
    tabela = (
        df_top.groupby(["COD_MUNI", "NOM_MUNI", "SIG_UF"], as_index=False)
        .agg(
            Dotacao_Atualizada=("VAL_DOTA_ATUA", "sum"),
            Despesas_Empenhadas=("VAL_DESP_EMPE", "sum"),
            Despesas_Liquidadas=("VAL_DESP_LIQU", "sum"),
            Despesas_Pagas=("VAL_DESP_PAGA", "sum"),
        )
        .rename(columns={"NOM_MUNI": "Município", "SIG_UF": "UF", "COD_MUNI": "Cód. IBGE"})
    )
    tabela["Saldo_Nao_Empenhado"] = tabela["Dotacao_Atualizada"] - tabela["Despesas_Empenhadas"]
    tabela["Pct_Empenhado"] = tabela.apply(
        lambda r: pct(r["Despesas_Empenhadas"], r["Dotacao_Atualizada"]), axis=1
    )
    tabela["Pct_Liquidado"] = tabela.apply(
        lambda r: pct(r["Despesas_Liquidadas"], r["Dotacao_Atualizada"]), axis=1
    )
    tabela["Pct_Pago"] = tabela.apply(
        lambda r: pct(r["Despesas_Pagas"], r["Dotacao_Atualizada"]), axis=1
    )
    tabela = tabela.sort_values("Despesas_Empenhadas", ascending=False)

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Dotacao_Atualizada": st.column_config.NumberColumn("Dotação Atualizada", format="R$ %.2f"),
            "Despesas_Empenhadas": st.column_config.NumberColumn("Despesas Empenhadas", format="R$ %.2f"),
            "Despesas_Liquidadas": st.column_config.NumberColumn("Despesas Liquidadas", format="R$ %.2f"),
            "Despesas_Pagas": st.column_config.NumberColumn("Despesas Pagas", format="R$ %.2f"),
            "Saldo_Nao_Empenhado": st.column_config.NumberColumn("Saldo Não Empenhado", format="R$ %.2f"),
            "Pct_Empenhado": st.column_config.NumberColumn("% Empenhado", format="%.2f%%"),
            "Pct_Liquidado": st.column_config.NumberColumn("% Liquidado", format="%.2f%%"),
            "Pct_Pago": st.column_config.NumberColumn("% Pago", format="%.2f%%"),
        },
    )

st.divider()

# ─── Download ──────────────────────────────────────────────────────────────
st.download_button(
    "Baixar dados filtrados (CSV)",
    data=tabela.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
    file_name="fomento_tempo_integral_1bim_2026.csv",
    mime="text/csv",
)

st.caption(
    "Fonte: SIOPE - aba DESPESAS_2026. Cards e totais calculados apenas com itens de nível "
    "principal (COD_EXIB_ITEM 30000000 e 40000000) para evitar dupla contagem."
)
