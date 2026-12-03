import math
import base64
from pathlib import Path
from io import BytesIO
from itertools import permutations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# 🔥 PRIMEIRA COISA
# MOBILE: a barra lateral começa recolhida para não cobrir a tela do celular.
st.set_page_config(
    page_title="Cubagem de Veículos - JWM MOBILE",
    layout="wide",
    initial_sidebar_state="collapsed",
)

MAX_CENARIOS_SIMULACAO = 5
MAX_TENTATIVAS_SIMULACAO = 15  # MOBILE: evita simular todos os veículos reprovados
ALTURA_3D = 480  # MOBILE: era 700; mais baixo cabe melhor na tela do celular
COLUNAS_RESULTADO = [
    "Veículo", "Status", "Motivo", "Cenário",
    "Aproveitamento (%)", "Aproveitamento Peso (%)", "Score",
]

# ============================
# IMAGEM DE FUNDO LOCAL
# ============================

caminho_fundo = Path(__file__).resolve().parent / "Group 8 (13).png"


@st.cache_data(show_spinner=False)
def carregar_fundo_base64(caminho, modificado_em):
    """Converte a imagem para base64 só na 1ª vez (depois vem do cache).
    'modificado_em' serve só para o cache renovar se você trocar o arquivo."""
    return base64.b64encode(Path(caminho).read_bytes()).decode("utf-8")


imagem_fundo_css = ""
if caminho_fundo.exists():
    imagem_fundo_base64 = carregar_fundo_base64(
        str(caminho_fundo), caminho_fundo.stat().st_mtime
    )
    imagem_fundo_css = f'background-image: url("data:image/png;base64,{imagem_fundo_base64}");'
else:
    st.warning("Imagem de fundo não encontrada.")

css = """
<style>

/* ============================
   FUNDO COM IMAGEM LOCAL
============================ */

.stApp {
    __IMAGEM_FUNDO_CSS__
    background-size: cover;
    background-position: center top;
    background-repeat: no-repeat;
    background-attachment: scroll;
    background-color: #F3F5F8;
}

/* Garante transparência nas camadas superiores para mostrar o fundo */
[data-testid="stAppViewContainer"],
[data-testid="stHeader"] {
    background: transparent !important;
}

/* Overlay */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.22);
    z-index: 0;
    pointer-events: none;
}

/* ============================
   CONTAINER PRINCIPAL (CARD)
============================ */
.block-container {
    position: relative;
    z-index: 1;

    max-width: 95%;
    height: auto;

    /* Espaço para destacar a arte */
    margin: 260px auto 20px auto !important;

    padding: 25px;

    /* Vidro claro e transparente */
    background: rgba(255, 255, 255, 0.76);

    backdrop-filter: blur(16px) saturate(150%);
    -webkit-backdrop-filter: blur(16px) saturate(150%);

    border-radius: 18px;
    border: 1px solid rgba(255, 255, 255, 0.75);

    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);

    overflow: visible;
}

.main .block-container {
    padding-top: 10px !important;
    padding-bottom: 10px !important;
}

/* ============================
   TEXTOS
============================ */
label {
    color: #263244 !important;
    text-shadow: none !important;
    font-weight: 600;
}

h1, h2, h3 {
    color: #172033 !important;
    text-shadow: none !important;
    margin-top: 25px;
    margin-bottom: 15px;
}

/* ============================
   INPUTS
============================ */
.stTextInput input,
.stNumberInput input {
    background: rgba(255,255,255,0.98);
    color: #111;
    border-radius: 10px;
    padding: 10px;
    border: 1px solid rgba(0,0,0,0.15);
}

/* ============================
   ESPAÇAMENTO ENTRE ELEMENTOS
============================ */
.stTextInput,
.stNumberInput,
.stSelectbox {
    margin-bottom: 18px;
}

/* ============================
   BOTÕES
============================ */
.stButton button {
    border-radius: 10px;
    padding: 10px 18px;
    font-weight: 600;
    transition: 0.2s;
}

/* MOBILE: o efeito de hover só vale onde existe mouse (evita botão "grudado" após o toque) */
@media (hover: hover) {
    .stButton button:hover {
        transform: scale(1.03);
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
    }
}

/* ============================
   TÍTULO GRADIENTE
============================ */
.titulo-gradient {
    font-size: 42px;
    font-weight: 800;
    background: linear-gradient(90deg, #ff0000, #cc0000, #990000);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* ============================
   CABEÇALHO MOBILE
============================ */

div[data-testid="stImage"] {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
    margin: 0 auto 12px auto !important;
}

div[data-testid="stImage"] img {
    width: auto !important;
    max-width: 100% !important;
    height: auto !important;
    max-height: none !important;
    object-fit: contain !important;
}

.titulo-mobile {
    color: white;
    font-size: 28px;
    font-weight: 800;
    text-align: center;
    line-height: 1.2;
    margin-top: 8px;
    margin-bottom: 5px;
    text-shadow: 0 2px 6px rgba(0,0,0,0.6);
}

.subtitulo-mobile {
    color: white;
    font-size: 13px;
    text-align: center;
    margin-bottom: 22px;
}

@media (max-width: 640px) {
    .titulo-mobile {
        font-size: 23px;
    }

    div[data-testid="stImage"] {
        padding: 5px 0;
    }
}

/* ============================
   CABEÇALHO MOBILE
============================ */

.titulo-mobile {
    color: #172033;
    font-size: 28px;
    font-weight: 800;
    text-align: center;
    line-height: 1.2;
    margin-top: 8px;
    margin-bottom: 5px;
}

.subtitulo-mobile {
    color: #3a4659;
    font-size: 13px;
    text-align: center;
    margin-bottom: 22px;
}
@media (max-width: 640px) {
    .titulo-mobile {
        font-size: 23px;
    }
}

/* ============================
   RESPONSIVIDADE
============================ */
@media (max-width: 768px) {
    .block-container {
        padding: 20px !important;
    }
}

/* ============================
   MOBILE (celulares)
============================ */
@media (max-width: 640px) {

    /* card quase em tela cheia, com margens pequenas */
    .block-container {
        margin: 160px auto 10px auto !important;
        max-width: 100% !important;
        padding: 14px 12px !important;
        border-radius: 14px;
    }

    /* colunas lado a lado, 2 por linha (em vez de empilhar 1 por linha) */
    div[data-testid="stHorizontalBlock"] {
        flex-direction: row !important;
        flex-wrap: wrap !important;
        gap: 0.6rem !important;
    }
    div[data-testid="stColumn"],
    div[data-testid="column"] {
        min-width: calc(50% - 0.6rem) !important;
        flex: 1 1 calc(50% - 0.6rem) !important;
        width: auto !important;
    }

    /* cabeçalho (título + logo) não quebra em linhas */
    div[data-testid="stHorizontalBlock"]:has([data-testid="stImage"]) {
        flex-wrap: nowrap !important;
    }
    div[data-testid="stHorizontalBlock"]:has([data-testid="stImage"]) > div {
        min-width: 0 !important;
    }

    /* 16px evita o zoom automático do iPhone ao tocar no campo */
    .stTextInput input,
    .stNumberInput input {
        font-size: 16px !important;
    }

    /* botões grandes e fáceis de tocar */
    .stButton button,
    .stDownloadButton button {
        width: 100%;
        min-height: 48px;
    }

    h1 { font-size: 1.5rem !important; }
    h2, h3 { margin-top: 14px; margin-bottom: 10px; }
    .titulo-gradient { font-size: 30px; }
}

@media (prefers-reduced-motion: reduce) {
    .stButton button { transition: none; }
    .stButton button:hover { transform: none !important; }
}

/* ============================
   SIDEBAR - GLASSMORPHISM TRANSPARENTE
============================ */

section[data-testid="stSidebar"] {
    background: rgba(220, 230, 245, 0.25) !important;

    backdrop-filter: blur(28px) saturate(180%) !important;
    -webkit-backdrop-filter: blur(28px) saturate(180%) !important;

    border-right: 1px solid rgba(255, 255, 255, 0.35);

    box-shadow:
        inset -1px 0 0 rgba(255, 255, 255, 0.20),
        0 0 20px rgba(255, 255, 255, 0.08);
}

/* Fundo interno transparente */
section[data-testid="stSidebar"] > div {
    background: transparent !important;
}

/* Textos */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] p {
    color: #172033 !important;
    text-shadow: none !important;
}

/* Botões */
section[data-testid="stSidebar"] button {
    border: 1px solid rgba(255, 255, 255, 0.35);
    background: rgba(255, 255, 255, 0.12);
    transition: all 0.3s ease;
}

section[data-testid="stSidebar"] button:hover {
    background: rgba(255, 255, 255, 0.28);
    border-color: rgba(255, 255, 255, 0.65);
}

/* Celular */
@media (max-width: 640px) {
    section[data-testid="stSidebar"] {
        background: rgba(220, 230, 245, 0.42) !important;
    }
}

</style>
"""
st.markdown(
    css.replace("__IMAGEM_FUNDO_CSS__", imagem_fundo_css),
    unsafe_allow_html=True
)


# ============================
# SESSION STATE INIT
# ============================
if "df_result" not in st.session_state or not isinstance(st.session_state.df_result, pd.DataFrame):
    st.session_state.df_result = pd.DataFrame(columns=COLUNAS_RESULTADO)
else:
    st.session_state.df_result = st.session_state.df_result.reindex(columns=COLUNAS_RESULTADO)

for k, v in {
    "cenario": None,
    "descartados": None,
    "assinatura_calculo": None,
    "mostrar_3d": False,
    "cargas": [],
    "combo_3d": None,
}.items():
    st.session_state.setdefault(k, v)

# ============================
# SIDEBAR
# ============================
TEXTO_INSTRUCOES = """
Preencha as dimensões, peso e quantidade do material.
Você pode adicionar várias cargas.
Quando terminar, clique em **Calcular**.

⚠️ Digite os valores em **metros**.
Use vírgula ou ponto para decimais.
"""

st.sidebar.title("📘 Instruções de Uso")
st.sidebar.write(TEXTO_INSTRUCOES)

# ============================
# BASE DE VEÍCULOS
# ============================
lista_veiculos = [
    {"nome": "Fiorino", "largura": 1.000, "comprimento": 1.200, "altura": 1.000, "peso_max": 500, "custo": 1},
    {"nome": "Van Utilitário", "largura": 1.000, "comprimento": 1.600, "altura": 1.000, "peso_max": 500, "custo": 2},
    {"nome": "HR Baú", "largura": 1.700, "comprimento": 3.000, "altura": 1.900, "peso_max": 1300, "custo": 3},
    {"nome": "HR Aberto", "largura": 1.800, "comprimento": 3.000, "altura": 2.000, "peso_max": 1300, "custo": 3},
    {"nome": "VUC Baú", "largura": 1.800, "comprimento": 3.100, "altura": 2.000, "peso_max": 2500, "custo": 4},
    {"nome": "Veículo 3/4 Aberto", "largura": 2.100, "comprimento": 5.000, "altura": 2.300, "peso_max": 3000, "custo": 5},
    {"nome": "Veículo 3/4 Baú", "largura": 2.100, "comprimento": 5.000, "altura": 2.300, "peso_max": 3000, "custo": 5},
    {"nome": "Toco Aberto", "largura": 2.200, "comprimento": 6.000, "altura": 2.700, "peso_max": 6000, "custo": 6},
    {"nome": "Toco Baú", "largura": 2.200, "comprimento": 6.000, "altura": 2.700, "peso_max": 6000, "custo": 6},
    {"nome": "Truck Aberto", "largura": 2.400, "comprimento": 8.000, "altura": 2.800, "peso_max": 12000, "custo": 7},
    {"nome": "Truck Baú", "largura": 2.400, "comprimento": 8.000, "altura": 2.800, "peso_max": 12000, "custo": 7},
    {"nome": "Bitruck Sider", "largura": 2.400, "comprimento": 10.000, "altura": 2.700, "peso_max": 18000, "custo": 8},
    {"nome": "Bi-Truck Aberto", "largura": 2.400, "comprimento": 10.000, "altura": 2.800, "peso_max": 17000, "custo": 8},
    {"nome": "Bi-Truck Baú", "largura": 2.400, "comprimento": 10.000, "altura": 2.800, "peso_max": 17000, "custo": 8},
    {"nome": "Carreta Sider", "largura": 2.400, "comprimento": 12.000, "altura": 2.700, "peso_max": 24000, "custo": 10},
    {"nome": "Carreta Grade Baixa", "largura": 2.400, "comprimento": 12.400, "altura": 2.700, "peso_max": 24000, "custo": 10},
    {"nome": "Carreta Wanderleia", "largura": 2.400, "comprimento": 12.000, "altura": 2.700, "peso_max": 27000, "custo": 10},
    {"nome": "Wanderleia Carga Seca", "largura": 2.400, "comprimento": 14.400, "altura": 2.700, "peso_max": 27000, "custo": 10},
    {"nome": "Carreta Wanderleia Sider", "largura": 2.600, "comprimento": 15.200, "altura": 2.800, "peso_max": 41500, "custo": 11},
    {"nome": "Carreta Wanderleia Aberta", "largura": 2.600, "comprimento": 18.150, "altura": 2.900, "peso_max": 46000, "custo": 11},
    {"nome": "Carreta Rodo Trem", "largura": 2.400, "comprimento": 12.000, "altura": 2.700, "peso_max": 74000, "custo": 12},
]


# ============================
# FUNÇÕES GLOBAIS DE FATOR / EFICIÊNCIA / CATEGORIA
# ============================
def get_fator(nome):
    if " + " in nome:
        return 0.82

    if "Fiorino" in nome or "Van" in nome:
        return 0.98
    elif "HR" in nome or "VUC" in nome:
        return 0.92
    elif "3/4" in nome or "Toco" in nome:
        return 0.87
    else:
        return 0.82


def get_eficiencia(nome):
    if "Carreta" in nome or "Wanderleia" in nome:
        return 0.85
    elif "Bi-Truck" in nome or "Bitruck" in nome:
        return 0.82
    elif "Truck" in nome:
        return 0.78
    elif "3/4" in nome or "Toco" in nome:
        return 0.77
    elif "HR" in nome or "VUC" in nome:
        return 0.75
    else:
        return 0.72


def categoria_veiculo(nome):
    if "Fiorino" in nome:
        return "FIORINO"
    elif "Van" in nome:
        return "VAN"
    elif "HR" in nome:
        return "HR"
    elif "VUC" in nome:
        return "VUC"
    elif "3/4" in nome:
        return "TRES_QUARTOS"
    elif "Toco" in nome:
        return "TOCO"
    elif "Bi-Truck" in nome or "Bitruck" in nome:
        return "BITRUCK"
    elif "Truck" in nome:
        return "TRUCK"
    elif "Carreta" in nome or "Wanderleia" in nome:
        return "CARRETA"
    else:
        return "OUTRO"


# ============================
# DATAFRAME DE VEÍCULOS (ESSENCIAL)
# ============================
@st.cache_data(show_spinner=False)
def get_veiculos():
    df = pd.DataFrame(lista_veiculos)
    df["Volume Bruto"] = df["largura"] * df["comprimento"] * df["altura"]
    df["Area Piso"] = df["largura"] * df["comprimento"]
    df.rename(columns={"nome": "Veículo"}, inplace=True)
    df["fator"] = df["Veículo"].apply(get_fator)
    df["eficiencia"] = df["Veículo"].apply(get_eficiencia)
    return df


df_veiculos = get_veiculos()


# ============================
# HELPERS DE VOLUME / CAPACIDADE
# ============================
def volume_veiculo(veic):
    return veic["largura"] * veic["comprimento"] * veic["altura"]


def capacidade_veiculo(veic, empilhavel=True):
    fator = get_fator(veic["Veículo"])
    eficiencia = get_eficiencia(veic["Veículo"])

    if empilhavel:
        base = volume_veiculo(veic)
    else:
        base = veic["largura"] * veic["comprimento"]

    return base * fator * eficiencia



# ============================
# CABEÇALHO RESPONSIVO
# ============================

try:
    st.image("JWM.png", width=115)
except Exception:
    st.warning("Logo JWM não encontrada.")

st.markdown(
    """
    <div class="titulo-mobile">
        Dimensionamento de Veículos
    </div>
    <div class="subtitulo-mobile">
        JWM Soluções Logísticas
    </div>
    """,
    unsafe_allow_html=True
)


with st.expander("📘 Como usar", expanded=False):
    st.write(TEXTO_INSTRUCOES)

# ============================
# INPUTS CARGA
# ============================
st.subheader("📦 Adicionar carga")

col1, col2, col3, col4, col5 = st.columns(
    [1.2, 1.2, 1.2, 1.2, 0.8],
    gap="large"
)

with col1:
    comp_txt = st.text_input(
        "Comprimento (m)",
        key="comp",
        placeholder="ex: 1,20 ou 1.20"
    )

with col2:
    larg_txt = st.text_input(
        "Largura (m)",
        key="larg",
        placeholder="ex: 0,80 ou 0.80"
    )

with col3:
    alt_txt = st.text_input(
        "Altura (m)",
        key="alt",
        placeholder="ex: 1,00"
    )

with col4:
    peso_txt = st.text_input(
        "Peso unitário (kg)",
        key="peso",
        placeholder="ex: 15,5"
    )

with col5:
    qtd = st.number_input(
        "Quantidade:", min_value=1, max_value=5000, value=1, step=1, key="qtd"
    )


def parse_float(valor):
    try:
        if valor is None:
            return None
        valor = str(valor).strip().replace(",", ".")
        if valor == "":
            return None
        n = float(valor)
        if math.isnan(n) or math.isinf(n):
            return None
        return round(n, 4)
    except Exception:
        return None


comp = parse_float(comp_txt)
larg = parse_float(larg_txt)
alt = parse_float(alt_txt)
peso = parse_float(peso_txt)


# ============================
# VALIDAÇÃO DE INPUTS
# ============================
def validar_inputs(comp, larg, alt, peso, qtd=None):
    """
    Valida dimensões, peso e quantidade da carga.
    Retorna lista de erros (vazia se válido).
    """
    erros = []

    def invalido(valor):
        try:
            return valor is None or float(valor) <= 0
        except Exception:
            return True

    # Comprimento
    if invalido(comp):
        erros.append("Comprimento inválido")
    elif comp < 0.05:
        erros.append("Comprimento muito pequeno")

    # Largura
    if invalido(larg):
        erros.append("Largura inválida")
    elif larg < 0.01:
        erros.append("Largura muito pequena")

    # Altura
    if invalido(alt):
        erros.append("Altura inválida")
    elif alt < 0.01:
        erros.append("Altura muito pequena")

    # Peso
    if invalido(peso):
        erros.append("Peso inválido")

    # Quantidade
    if qtd is not None:
        try:
            qtd_num = float(qtd)
            if (
                not math.isfinite(qtd_num)
                or not qtd_num.is_integer()
                or not 1 <= qtd_num <= 5000
            ):
                erros.append("Quantidade inválida: use um inteiro entre 1 e 5.000")
        except (TypeError, ValueError, OverflowError):
            erros.append("Quantidade inválida: use um inteiro entre 1 e 5.000")

    for nome, v in (("Comprimento", comp), ("Largura", larg), ("Altura", alt)):
        if v is not None and v > 30:
            erros.append(f"{nome} acima de 30 m — confira se não digitou em cm")
    if peso is not None and peso > 100000:
        erros.append("Peso unitário acima de 100.000 kg — confira a unidade")

    return erros


erros = validar_inputs(comp, larg, alt, peso, qtd)

# Só mostra o erro dos campos que a pessoa já começou a preencher
campos_texto = {
    "Comprimento": comp_txt, "Largura": larg_txt,
    "Altura": alt_txt, "Peso": peso_txt,
}
erros_visiveis = [
    e for e in erros
    if not any(
        e.startswith(nome) and not txt.strip()
        for nome, txt in campos_texto.items()
    )
]
if erros_visiveis:
    st.error(" | ".join(erros_visiveis))

# aviso de performance
if qtd > 1000:
    st.warning("⚠ Quantidade muito alta pode impactar a performance.")

total_caixas = sum(
    int(c["Quantidade"])
    for c in st.session_state.cargas
) + int(qtd)

if total_caixas > 500:
    st.info("ℹ A simulação considera todas as caixas; cargas grandes podem deixar o cálculo e o gráfico 3D mais lentos.")

pode_adicionar = len(erros) == 0

# ========================================
# TOGGLE DE EMPILHAMENTO
# ========================================
empilhavel = st.toggle(
    "📦 Permitir empilhamento (cálculo 3D)",
    value=False,  # padrão: não empilha
    key="empilhavel"
)

# ========================================
# BOTÃO DE ADICIONAR CARGA
# ========================================
def adicionar_carga():
    """Roda ANTES da tela recarregar, por isso pode limpar os campos."""
    c = parse_float(st.session_state["comp"])
    lg = parse_float(st.session_state["larg"])
    a = parse_float(st.session_state["alt"])
    p = parse_float(st.session_state["peso"])
    q = int(st.session_state["qtd"])

    if validar_inputs(c, lg, a, p, q):
        return  # há erro: não adiciona

    st.session_state.cargas.append({
        "Comprimento (m)": c,
        "Largura (m)": lg,
        "Altura (m)": a,
        "Peso unitário (kg)": p,
        "Quantidade": q,
        "Volume total (m³)": c * lg * a * q,
        "Peso total (kg)": p * q,
    })

    for chave in ("comp", "larg", "alt", "peso"):
        st.session_state[chave] = ""
    st.session_state["qtd"] = 1


st.button(
    "➕ Adicionar carga",
    disabled=not pode_adicionar,
    on_click=adicionar_carga,
)

# ============================
# LISTA E EDIÇÃO DE CARGAS
# ============================
if st.session_state.cargas:

    st.subheader("📋 Cargas adicionadas (Editáveis)")

    df_cargas_edit = pd.DataFrame(st.session_state.cargas)

    df_editado = st.data_editor(
        df_cargas_edit,
        width="stretch",
        num_rows="dynamic",
        key="editor_cargas",
        hide_index=True,
        column_order=[
            "Comprimento (m)", "Largura (m)", "Altura (m)",
            "Peso unitário (kg)", "Quantidade",
        ],
        column_config={
            "Volume total (m³)": st.column_config.NumberColumn(disabled=True),
            "Peso total (kg)": st.column_config.NumberColumn(disabled=True),
        },
    )
    st.caption(
        f"Total: {int(df_cargas_edit['Quantidade'].sum())} un. | "
        f"{df_cargas_edit['Volume total (m³)'].sum():.2f} m³ | "
        f"{df_cargas_edit['Peso total (kg)'].sum():,.2f} kg"
    )

    col1, col2 = st.columns(2)

    # 💾 SALVAR ALTERAÇÕES
    with col1:
        if st.button("💾 Salvar alterações"):
            try:
                novas_cargas = []

                colunas_esperadas = [
                    "Comprimento (m)", "Largura (m)", "Altura (m)",
                    "Peso unitário (kg)", "Quantidade"
                ]

                for col in colunas_esperadas:
                    if col not in df_editado.columns:
                        raise ValueError(f"Coluna obrigatória ausente: {col}")

                for _, row in df_editado.iterrows():
                    if row[colunas_esperadas].isna().any():
                        raise ValueError("Há campos vazios na tabela.")

                    try:
                        comp_n = float(row["Comprimento (m)"])
                        larg_n = float(row["Largura (m)"])
                        alt_n = float(row["Altura (m)"])
                        peso_n = float(row["Peso unitário (kg)"])
                        qtd_num = float(row["Quantidade"])
                    except (TypeError, ValueError, OverflowError):
                        raise ValueError("Valores inválidos na tabela.")

                    erros_linha = validar_inputs(comp_n, larg_n, alt_n, peso_n, qtd_num)
                    if erros_linha:
                        raise ValueError(" | ".join(erros_linha))

                    qtd_row = int(qtd_num)
                    vol_unit = comp_n * larg_n * alt_n

                    novas_cargas.append({
                        "Comprimento (m)": comp_n,
                        "Largura (m)": larg_n,
                        "Altura (m)": alt_n,
                        "Peso unitário (kg)": peso_n,
                        "Quantidade": qtd_row,
                        "Volume total (m³)": vol_unit * qtd_row,
                        "Peso total (kg)": peso_n * qtd_row,
                    })

                st.session_state.cargas = novas_cargas
                st.rerun()

            except Exception as e:
                st.error(f"Erro ao salvar alterações: {e}")

    # ❌ EXCLUIR CARGA
    with col2:
        n = len(st.session_state.cargas)
        linha_para_excluir = st.selectbox(
            "Selecione a carga para excluir:",
            options=range(n),
            format_func=lambda i: f"Carga {i+1}",
        )
        if st.button("❌ Excluir carga selecionada"):
            del st.session_state.cargas[linha_para_excluir]
            st.rerun()
else:
    st.info("Nenhuma carga adicionada ainda.")

# ============================
# SELEÇÃO DE VEÍCULOS
# ============================
todos_nomes = df_veiculos["Veículo"].tolist()

selecionados = st.multiselect(
    "🚛 Selecione veículos específicos (ou deixe vazio para testar todos):",
    todos_nomes
)


def assinatura_atual():
    return hash((str(st.session_state.cargas), empilhavel, tuple(selecionados)))


# ============================
# AUXILIARES
# ============================
def reduzir_cargas_para_simulacao(cargas, limite):
    quantidades = [int(c["Quantidade"]) for c in cargas]
    total = sum(quantidades)

    if total <= 0 or limite <= 0:
        return []

    if total <= limite:
        amostras = quantidades[:]
    else:
        proporcoes = [q * limite / total for q in quantidades]
        amostras = [int(p) for p in proporcoes]

        restantes = limite - sum(amostras)
        ordem = sorted(
            range(len(proporcoes)),
            key=lambda i: proporcoes[i] - amostras[i],
            reverse=True,
        )

        for i in ordem[:restantes]:
            amostras[i] += 1

    unidades = []

    for carga, quantidade_amostra in zip(cargas, amostras):
        comp = float(carga["Comprimento (m)"])
        larg = float(carga["Largura (m)"])
        alt = float(carga["Altura (m)"])
        peso = float(carga["Peso unitário (kg)"])
        volume = comp * larg * alt

        if min(comp, larg, alt, peso) <= 0 or quantidade_amostra <= 0:
            continue

        item = {
            "comp": comp,
            "larg": larg,
            "alt": alt,
            "peso": peso,
            "densidade": peso / volume,
            "volume": volume,
        }
        unidades.extend(item.copy() for _ in range(quantidade_amostra))

    return unidades


def calcular_totais_reais(cargas, empilhavel=True):
    volume = 0
    area = 0
    peso = 0

    for c in cargas:
        qtd = int(c["Quantidade"])

        comp = float(c["Comprimento (m)"])
        larg = float(c["Largura (m)"])
        alt = float(c["Altura (m)"])
        peso_unit = float(c["Peso unitário (kg)"])

        volume += comp * larg * alt * qtd
        area += comp * larg * qtd
        peso += peso_unit * qtd

    if empilhavel:
        return volume, peso
    else:
        return area, peso


def calcular_score(volume_total, capacidade, peso_total, peso_max, custo, custo_max=12):
    if capacidade <= 0 or peso_max <= 0:
        return 0
    oc_vol = volume_total / capacidade
    oc_peso = peso_total / peso_max
    limitante = max(oc_vol, oc_peso)  # o que realmente "enche" o veículo

    score = limitante * 70 + (1 - custo / custo_max) * 30
    if limitante > 0.95:  # sem folga
        score -= 10
    return round(max(1, min(100, score)), 2)


# ============================
# EXPORTAR RESULTADOS PARA EXCEL
# ============================
def gerar_excel_bytes(df_result, cargas):
    out = BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        df_result.to_excel(writer, sheet_name="Resultados", index=False)
        if cargas:
            pd.DataFrame(cargas).to_excel(writer, sheet_name="Cargas", index=False)
    return out.getvalue()


EPS = 1e-6


def calcular_centro_massa(posicoes, pesos):
    peso_total = sum(pesos)
    if peso_total <= 0:
        return None
    return sum(
        (x + c / 2) * peso for (x, _, _, c, _, _), peso in zip(posicoes, pesos)
    ) / peso_total


@st.cache_data(show_spinner=False, max_entries=64)
def simular_empilhamento_3d(cargas_unitarias, veiculo, empilhavel=True):
    """Retorna (posicoes, qtd_alocada, volume_usado, peso_alocado, centro_x)."""
    if not cargas_unitarias:
        return [], 0, 0.0, 0.0, None

    melhor = None

    for estrategia in ("densidade", "volume", "base"):
        resultado = _simular_empilhamento_3d_uma_estrategia(
            cargas_unitarias, veiculo, empilhavel, estrategia
        )

        if melhor is None or resultado[1] > melhor[1]:
            melhor = resultado

        if resultado[1] == len(cargas_unitarias):
            return resultado

    return melhor


def _simular_empilhamento_3d_uma_estrategia(
    cargas_unitarias, veiculo, empilhavel=True, estrategia="densidade"
):
    comp_v = veiculo["comprimento"]
    larg_v = veiculo["largura"]
    alt_v = veiculo["altura"]
    peso_max = veiculo["peso_max"]
    dim_v = sorted([comp_v, larg_v, alt_v])

    if estrategia == "volume":
        chave_ordem = lambda x: (
            -x["volume"], -(x["comp"] * x["larg"]), -x["densidade"]
        )
    elif estrategia == "base":
        chave_ordem = lambda x: (
            -(x["comp"] * x["larg"]), -x["volume"], -x["densidade"]
        )
    else:
        chave_ordem = lambda x: (
            -x["densidade"], -(x["comp"] * x["larg"]), -x["volume"]
        )

    itens = sorted(cargas_unitarias, key=chave_ordem)
    posicoes = []
    pesos_posicionados = []
    peso_acum = 0.0
    livres = [(0.0, 0.0, 0.0, comp_v, larg_v, alt_v)]

    for item in itens:
        dim_i = sorted([item["comp"], item["larg"], item["alt"]])
        if any(c > v + EPS for c, v in zip(dim_i, dim_v)):
            continue
        if item["peso"] <= 0 or peso_acum + item["peso"] > peso_max:
            continue

        if empilhavel:
            orientacoes = sorted(
                {
                    tuple(round(d, 4) for d in p)
                    for p in permutations(
                        (item["comp"], item["larg"], item["alt"])
                    )
                },
                key=lambda o: o[2],
            )
        else:
            orientacoes = list({
                (
                    round(item["comp"], 4),
                    round(item["larg"], 4),
                    round(item["alt"], 4),
                ),
                (
                    round(item["larg"], 4),
                    round(item["comp"], 4),
                    round(item["alt"], 4),
                ),
            })

        livres.sort(key=lambda s: (s[2], s[0], s[1]))
        colocado = False

        for idx, (sx, sy, sz, sc, sl, sa) in enumerate(livres):
            for co, lo, ao in orientacoes:
                if co <= sc + EPS and lo <= sl + EPS and ao <= sa + EPS:
                    posicoes.append((sx, sy, sz, co, lo, ao))
                    pesos_posicionados.append(float(item["peso"]))
                    peso_acum += item["peso"]
                    livres.pop(idx)
                    livres += [
                        (sx + co, sy, sz, sc - co, sl, sa),
                        (sx, sy + lo, sz, co, sl - lo, sa),
                    ]

                    if empilhavel:
                        livres.append(
                            (sx, sy, sz + ao, co, lo, sa - ao)
                        )

                    livres = [
                        s for s in livres
                        if s[3] > EPS and s[4] > EPS and s[5] > EPS
                    ]

                    if len(livres) > 1500:
                        livres = sorted(
                            livres,
                            key=lambda s: s[3] * s[4] * s[5],
                            reverse=True,
                        )[:1500]

                    colocado = True
                    break

            if colocado:
                break

    volume_usado = sum(c * l * a for _, _, _, c, l, a in posicoes)
    centro_x = calcular_centro_massa(posicoes, pesos_posicionados)

    return posicoes, len(posicoes), volume_usado, peso_acum, centro_x


def calcular_volume_carga(carga, empilhavel=True):
    qtd = int(carga["Quantidade"])
    comp = float(carga["Comprimento (m)"])
    larg = float(carga["Largura (m)"])
    alt = float(carga["Altura (m)"])

    if empilhavel:
        return comp * larg * alt * qtd
    else:
        return comp * larg * qtd


def calcular_peso_carga(carga):
    return float(carga["Peso unitário (kg)"]) * int(carga["Quantidade"])


def carga_cabe_no_veiculo(carga, veic, empilhavel=True):
    comp = float(carga["Comprimento (m)"])
    larg = float(carga["Largura (m)"])
    alt = float(carga["Altura (m)"])

    comp_v = float(veic["comprimento"])
    larg_v = float(veic["largura"])
    alt_v = float(veic["altura"])

    if empilhavel:
        # Permite girar a carga nos três eixos.
        dimensoes_ok = any(
            c <= comp_v and l <= larg_v and a <= alt_v
            for c, l, a in permutations((comp, larg, alt))
        )
    else:
        # Sem empilhamento, a altura da carga continua sendo a altura.
        dimensoes_ok = (
            (comp <= comp_v and larg <= larg_v and alt <= alt_v)
            or
            (larg <= comp_v and comp <= larg_v and alt <= alt_v)
        )

    peso_ok = calcular_peso_carga(carga) <= float(veic["peso_max"])
    return dimensoes_ok and peso_ok


ORDEM_CATEGORIAS = ["FIORINO", "VAN", "HR", "VUC", "TRES_QUARTOS",
                    "TOCO", "TRUCK", "BITRUCK", "CARRETA"]


def categorias_compativeis(c1, c2):
    if c1 == c2:
        return True
    if c1 not in ORDEM_CATEGORIAS or c2 not in ORDEM_CATEGORIAS:
        return False
    return abs(ORDEM_CATEGORIAS.index(c1) - ORDEM_CATEGORIAS.index(c2)) <= 1


def gerar_combinacoes(df_testar, valor_total, peso_total, empilhavel, cargas):
    if sum(int(c["Quantidade"]) for c in cargas) <= 1:
        return pd.DataFrame()

    unidades_combo = []

    for idx, carga in enumerate(cargas, start=1):
        for _ in range(int(carga["Quantidade"])):
            unidade = dict(carga)
            unidade["Quantidade"] = 1

            comp = float(unidade["Comprimento (m)"])
            larg = float(unidade["Largura (m)"])
            alt = float(unidade["Altura (m)"])
            peso = float(unidade["Peso unitário (kg)"])

            unidade["Volume total (m³)"] = comp * larg * alt
            unidade["Peso total (kg)"] = peso
            unidades_combo.append((idx, unidade))

    cargas_ordenadas = sorted(
        unidades_combo,
        key=lambda item: -calcular_volume_carga(item[1], empilhavel)
    )
    veiculos = [v for _, v in df_testar.iterrows()]
    combos = []

    for i, v1 in enumerate(veiculos):
        for v2 in veiculos[i:]:

            if not categorias_compativeis(
                categoria_veiculo(v1["Veículo"]), categoria_veiculo(v2["Veículo"])
            ):
                continue

            cap1 = capacidade_veiculo(v1, empilhavel)
            cap2 = capacidade_veiculo(v2, empilhavel)
            pmax1, pmax2 = v1["peso_max"], v2["peso_max"]

            aprov_vol = valor_total / (cap1 + cap2) * 100
            aprov_peso = peso_total / (pmax1 + pmax2) * 100
            if aprov_vol > 100 or aprov_peso > 100 or max(aprov_vol, aprov_peso) < 15:
                continue
            aloc1, aloc2 = {}, {}
            cargas_v1, cargas_v2 = [], []
            peso1 = peso2 = vol1 = vol2 = 0.0
            ok = True

            for idx, carga in cargas_ordenadas:
                # Cada item de cargas_ordenadas representa uma unidade.
                vol_c = calcular_volume_carga(carga, empilhavel)
                peso_c = calcular_peso_carga(carga)

                pode1 = (
                    carga_cabe_no_veiculo(carga, v1, empilhavel)
                    and peso1 + peso_c <= pmax1
                    and vol1 + vol_c <= cap1
                )
                pode2 = (
                    carga_cabe_no_veiculo(carga, v2, empilhavel)
                    and peso2 + peso_c <= pmax2
                    and vol2 + vol_c <= cap2
                )

                if pode1 and (vol1 / cap1) <= (vol2 / cap2):
                    aloc1[idx] = aloc1.get(idx, 0) + 1
                    cargas_v1.append(dict(carga))
                    peso1 += peso_c
                    vol1 += vol_c
                elif pode2:
                    aloc2[idx] = aloc2.get(idx, 0) + 1
                    cargas_v2.append(dict(carga))
                    peso2 += peso_c
                    vol2 += vol_c
                elif pode1:
                    aloc1[idx] = aloc1.get(idx, 0) + 1
                    cargas_v1.append(dict(carga))
                    peso1 += peso_c
                    vol1 += vol_c
                else:
                    ok = False
                    break

            if not ok or not aloc1 or not aloc2:  # os dois veículos precisam ser usados
                continue

            score = calcular_score(
                valor_total, cap1 + cap2, peso_total, pmax1 + pmax2,
                v1["custo"] + v2["custo"], custo_max=24
            )

            descricao_aloc1 = ", ".join(
                f"Carga {idx} ({qtd_un} un.)"
                for idx, qtd_un in sorted(aloc1.items())
            )
            descricao_aloc2 = ", ".join(
                f"Carga {idx} ({qtd_un} un.)"
                for idx, qtd_un in sorted(aloc2.items())
            )

            unidade_capacidade = "m³" if empilhavel else "m² de piso"

            combos.append({
                "Veículo": f'{v1["Veículo"]} + {v2["Veículo"]}',
                "Status": "Viável",
                "Motivo": (
                    f"Combo 100% viável. "
                    f"{v1['Veículo']}: {descricao_aloc1} "
                    f"({vol1:.2f} {unidade_capacidade} / {peso1:.0f} kg). "
                    f"{v2['Veículo']}: {descricao_aloc2} "
                    f"({vol2:.2f} {unidade_capacidade} / {peso2:.0f} kg)."
                ),
                "Cenário": "COMBO",
                "Aproveitamento (%)": round(aprov_vol, 2),
                "Aproveitamento Peso (%)": round(aprov_peso, 2),
                "Score": score,
                "_cargas_v1": cargas_v1,
                "_cargas_v2": cargas_v2,
            })

    return pd.DataFrame(combos)


def executar_calculo(cargas, df_veiculos, selecionados, empilhavel):
    """
    Função central do sistema.
    Responsável por:
    - Calcular viabilidade
    - Ranqueamento
    - Combos
    - Simulação 3D
    """

    if not cargas:
        return pd.DataFrame(columns=COLUNAS_RESULTADO), {"cenario": None}

    # --------------------------------
    # Seleção dos veículos a testar
    # --------------------------------
    df_testar = (
        df_veiculos[df_veiculos["Veículo"].isin(selecionados)]
        if selecionados else df_veiculos.copy()
    )

    # --------------------------------
    # Totais da carga
    # --------------------------------
    valor_total, peso_total = calcular_totais_reais(cargas, empilhavel)

    # --------------------------------
    # Viabilidade básica e validação de encaixe
    # --------------------------------
    registros, candidatos = [], []

    for _, veic in df_testar.iterrows():
        nome = veic["Veículo"]
        peso_max = veic["peso_max"]
        capacidade_max = capacidade_veiculo(veic, empilhavel)
        motivos = []

        dimensoes_ok = all(
            carga_cabe_no_veiculo(carga, veic, empilhavel)
            for carga in cargas
        )
        if not dimensoes_ok:
            motivos.append("Dimensão excede")
        if peso_total > peso_max:
            motivos.append("Excede peso")
        if valor_total > capacidade_max:
            motivos.append("Excede capacidade")

        if motivos:
            registros.append({
                "Veículo": nome,
                "Status": "Inviável",
                "Motivo": " + ".join(motivos),
            })
            continue

        aprov_vol = valor_total / capacidade_max * 100
        aprov_peso = peso_total / peso_max * 100
        registro = {
            "Veículo": nome,
            "Status": "Viável",
            "Motivo": f"Volume/área: {aprov_vol:.1f}% | Peso: {aprov_peso:.1f}%",
            "Cenário": "RANKING",
            "Aproveitamento (%)": round(aprov_vol, 2),
            "Aproveitamento Peso (%)": round(aprov_peso, 2),
            "Score": calcular_score(
                valor_total, capacidade_max, peso_total, peso_max, veic["custo"]
            ),
        }
        candidatos.append((registro, veic))

    candidatos.sort(key=lambda item: item[0]["Score"], reverse=True)
    ranking = []
    simulacoes_aprovadas = 0
    simulacoes_tentadas = 0
    total_unidades = sum(int(c["Quantidade"]) for c in cargas)
    unidades = reduzir_cargas_para_simulacao(cargas, total_unidades)

    for candidato, veic in candidatos:
        if (
            simulacoes_aprovadas >= MAX_CENARIOS_SIMULACAO
            or simulacoes_tentadas >= MAX_TENTATIVAS_SIMULACAO
        ):
            candidato = dict(candidato)
            candidato["Status"] = "Não verificado"
            candidato["Motivo"] = (
                f"Não verificado por limite de desempenho; "
                f"capacidade estimada: {candidato['Motivo']}"
            )
            ranking.append(candidato)
            continue

        simulacoes_tentadas += 1
        _, caixas_alocadas, _, _, _ = simular_empilhamento_3d(
            unidades, veic, empilhavel
        )
        if caixas_alocadas < len(unidades):
            registros.append({
                "Veículo": candidato["Veículo"],
                "Status": "Inviável",
                "Motivo": (
                    f"Não coube na simulação "
                    f"({caixas_alocadas} de {len(unidades)} caixas)."
                ),
            })
            continue

        simulacoes_aprovadas += 1
        ranking.append(candidato)

    df_descartados = pd.DataFrame(registros)

    if ranking:
        df_rank = (
            pd.DataFrame(ranking)
            .sort_values("Score", ascending=False, kind="stable")
            .reset_index(drop=True)
        )
        return df_rank.reindex(columns=COLUNAS_RESULTADO), {
            "cenario": "RANKING", "descartados": df_descartados
        }

    df_combo = gerar_combinacoes(df_testar, valor_total, peso_total, empilhavel, cargas)
    if not df_combo.empty:
        df_combo = (
            df_combo.sort_values("Score", ascending=False, kind="stable")
            .reset_index(drop=True)
        )
        combos_resultado = []
        combos_aprovados = 0
        combo_3d_meta = None

        for _, combo in df_combo.iterrows():
            resultado_combo = combo.drop(
                labels=["_cargas_v1", "_cargas_v2"]
            ).to_dict()

            if combos_aprovados >= MAX_CENARIOS_SIMULACAO:
                resultado_combo["Status"] = "Não verificado"
                resultado_combo["Motivo"] = (
                    f"Não verificado por limite de desempenho. "
                    f"Alocação estimada: {combo['Motivo']}"
                )
                combos_resultado.append(resultado_combo)
                continue

            veiculo_1_nome, veiculo_2_nome = combo["Veículo"].split(" + ", 1)
            veiculo_1 = df_testar[df_testar["Veículo"] == veiculo_1_nome].iloc[0]
            veiculo_2 = df_testar[df_testar["Veículo"] == veiculo_2_nome].iloc[0]

            cargas_1 = combo["_cargas_v1"]
            cargas_2 = combo["_cargas_v2"]

            unidades_1 = reduzir_cargas_para_simulacao(
                cargas_1, sum(int(c["Quantidade"]) for c in cargas_1)
            )
            unidades_2 = reduzir_cargas_para_simulacao(
                cargas_2, sum(int(c["Quantidade"]) for c in cargas_2)
            )

            _, alocadas_1, _, _, _ = simular_empilhamento_3d(
                unidades_1, veiculo_1, empilhavel
            )
            _, alocadas_2, _, _, _ = simular_empilhamento_3d(
                unidades_2, veiculo_2, empilhavel
            )

            if alocadas_1 < len(unidades_1) or alocadas_2 < len(unidades_2):
                continue

            if combo_3d_meta is None:
                combo_3d_meta = {
                    "veiculos": [veiculo_1_nome, veiculo_2_nome],
                    "cargas": [cargas_1, cargas_2],
                }

            combos_aprovados += 1
            combos_resultado.append(resultado_combo)

        if combos_resultado:
            df_verificados = pd.DataFrame(combos_resultado)
                        df_verificados = (
                df_verificados.sort_values("Score", ascending=False, kind="stable")
                .reset_index(drop=True)
            )
            return df_verificados.reindex(columns=COLUNAS_RESULTADO), {
                "cenario": "COMBO",
                "descartados": df_descartados,
                "combo_3d": combo_3d_meta,
            }

    return pd.DataFrame([{
        "Veículo": "Nenhum",
        "Status": "Inviável",
        "Motivo": "Nenhum veículo ou combo conseguiu acomodar 100% da carga.",
        "Cenário": "INVIÁVEL",
        "Aproveitamento (%)": 0,
        "Aproveitamento Peso (%)": 0,
        "Score": 0,
    }]).reindex(columns=COLUNAS_RESULTADO), {"cenario": None, "descartados": df_descartados}


def limpar_dataframe(df):
    df = df.reindex(columns=COLUNAS_RESULTADO)
    if df.empty:
        return df

    return df.replace(
        [float("inf"), -float("inf")],
        0
    ).fillna(0)


# ============================
# 🚀 BOTÃO CALCULAR
# ============================
if st.button("🚀 Calcular Dimensionamento", disabled=not st.session_state.cargas):

    with st.spinner("Calculando melhor cenário..."):
        df_result, meta = executar_calculo(
            st.session_state.cargas, df_veiculos, selecionados, empilhavel
        )
        st.session_state.df_result = limpar_dataframe(df_result)
        st.session_state.cenario = meta.get("cenario")
        st.session_state.descartados = meta.get("descartados")
        st.session_state.combo_3d = meta.get("combo_3d")
        st.session_state.assinatura_calculo = assinatura_atual()
        st.session_state.mostrar_3d = False

    if st.session_state.cenario == "RANKING":
        st.success("✅ Melhor opção encontrada após validação de capacidade e encaixe.")
    elif st.session_state.cenario == "COMBO":
        st.warning("⚠ Nenhum veículo único atende. Combo viável encontrado.")
    else:
        st.info("Nenhum cenário definido.")

# ============================
# 📊 EXIBIÇÃO DOS RESULTADOS
# ============================
df_res = st.session_state.df_result
calculou = st.session_state.assinatura_calculo is not None
resultado_valido = calculou and st.session_state.assinatura_calculo == assinatura_atual()
resultado_ok = (
    resultado_valido
    and not df_res.empty
    and df_res.iloc[0]["Status"] == "Viável"
)

if calculou:
    st.divider()

    if not resultado_valido:
        st.warning("⚠ Cargas ou parâmetros mudaram desde o último cálculo. Clique em **Calcular** novamente.")

    elif not resultado_ok:
        st.error(df_res.iloc[0]["Motivo"] if not df_res.empty else "Nenhum veículo atendeu aos critérios.")
        st.info("💡 Dica: reduza a carga, remova o filtro de veículos ou divida o pedido.")

    else:
        st.subheader("🏆 Ranking e verificação dos cenários")

        st.info(
            "Estimativa geométrica baseada no cadastro de veículos e em uma heurística "
            "de encaixe. A heurística pode não encontrar todas as disposições possíveis. "
            "O cálculo não valida carga por eixo, estabilidade, amarração ou resistência "
            "das embalagens. Confirme os limites da frota com a operação antes de "
            "liberar um carregamento."
        )

        df_rank = df_res.copy()
        df_rank.insert(0, "Ranking", df_rank.index + 1)
        melhor = df_rank.iloc[0]

        st.markdown("### 🏆 Melhor opção encontrada")
        st.success(f"**{melhor['Veículo']}**")

        st.markdown("#### Motivo da escolha")

        if " + " in str(melhor["Veículo"]):
            st.write(melhor["Motivo"])
        else:
            tipo_ocupacao = "volume" if empilhavel else "área do piso"

            st.write(
                f"O veículo passou nas verificações de dimensões, peso e capacidade. "
                f"O aproveitamento de {tipo_ocupacao} é "
                f"**{float(melhor['Aproveitamento (%)']):.2f}%**."
            )
            st.write(
                f"O aproveitamento do limite de peso é "
                f"**{float(melhor['Aproveitamento Peso (%)']):.2f}%**."
            )

            if float(melhor["Aproveitamento Peso (%)"]) >= 100:
                st.warning(
                    "A carga atingiu 100% do limite de peso cadastrado. "
                    "O sistema não aplica margem para variação de pesagem nem valida carga por eixo. "
                    "Confirme os limites aplicáveis antes de liberar o carregamento."
                )

        st.write(f"Pontuação do ranking: **{float(melhor['Score']):.2f} / 100**")

        def destacar(row):
            if row["Veículo"] == melhor["Veículo"]:
                return ["background-color:#145A32;color:white;font-weight:bold"] * len(row)
            return [""] * len(row)

        st.dataframe(df_rank.style.apply(destacar, axis=1), use_container_width=True)
        st.caption(
            "No ranking, o aproveitamento usa a capacidade estimada após os fatores cadastrados. "
            "No gráfico 3D, a ocupação usa as dimensões brutas do veículo; por isso os percentuais podem divergir."
        )

        desc = st.session_state.descartados
        if isinstance(desc, pd.DataFrame) and not desc.empty:
            with st.expander(f"Veículos descartados ({len(desc)})"):
                st.dataframe(desc[["Veículo", "Motivo"]], use_container_width=True, hide_index=True)


# ============================
# 🔍 SIMULAÇÃO 3D
# ============================
CORES_CAIXAS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]


def criar_mesh_caixas(posicoes, cores):
    if not posicoes:
        return None

    triangulos = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5),
        (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7),
    ]
    xs, ys, zs = [], [], []
    ii, jj, kk, facecolors = [], [], [], []
    for n, (x, y, z, comp, larg, alt) in enumerate(posicoes):
        base = 8 * n
        xs.extend([x, x + comp, x + comp, x, x, x + comp, x + comp, x])
        ys.extend([y, y, y + larg, y + larg, y, y, y + larg, y + larg])
        zs.extend([z, z, z, z, z + alt, z + alt, z + alt, z + alt])
        for a, b, c in triangulos:
            ii.append(base + a)
            jj.append(base + b)
            kk.append(base + c)
            facecolors.append(cores[n % len(cores)])
    return go.Mesh3d(
        x=xs, y=ys, z=zs, i=ii, j=jj, k=kk,
        facecolor=facecolors, opacity=0.5, flatshading=True, showscale=False,
    )


MAX_CAIXAS_DESENHO = 400  # MOBILE: muitas caixas deixam o gráfico pesado


def criar_figura_veiculo_3d(posicoes, veic, titulo):
    fig = go.Figure()

    if len(posicoes) > MAX_CAIXAS_DESENHO:
        titulo = f"{titulo} (mostrando {MAX_CAIXAS_DESENHO} de {len(posicoes)})"
        posicoes = posicoes[:MAX_CAIXAS_DESENHO]

    mesh = criar_mesh_caixas(posicoes, CORES_CAIXAS)
    if mesh is not None:
        fig.add_trace(mesh)

    comprimento = float(veic["comprimento"])
    largura = float(veic["largura"])
    altura = float(veic["altura"])

    fig.add_trace(go.Scatter3d(
        x=[0, comprimento, comprimento, 0, 0, comprimento, comprimento, 0],
        y=[0, 0, largura, largura, 0, 0, largura, largura],
        z=[0, 0, 0, 0, altura, altura, altura, altura],
        mode="markers",
        marker=dict(size=2, color="gray", opacity=0.05),
        showlegend=False,
    ))

    fig.update_layout(
        title=titulo,
        scene=dict(
            aspectmode="manual",
            aspectratio=dict(x=comprimento, y=largura, z=altura),
        ),
        height=ALTURA_3D,
        margin=dict(l=0, r=0, t=40, b=0),  # MOBILE: aproveita a largura da tela
    )
    return fig

def criar_figura_vista_superior(posicoes, veic):
    """Vista de cima (2D): leve e fácil de ler no celular."""
    comprimento = float(veic["comprimento"])
    largura = float(veic["largura"])

    fig = go.Figure()
    fig.add_shape(
        type="rect", x0=0, y0=0, x1=comprimento, y1=largura,
        line=dict(color="gray", width=2),
    )
    for n, (x, y, _, comp_c, larg_c, _) in enumerate(posicoes[:MAX_CAIXAS_DESENHO]):
        fig.add_shape(
            type="rect", x0=x, y0=y, x1=x + comp_c, y1=y + larg_c,
            line=dict(color="white", width=1),
            fillcolor=CORES_CAIXAS[n % len(CORES_CAIXAS)], opacity=0.5,
        )
    fig.update_xaxes(range=[0, comprimento], title="Comprimento (m)")
    fig.update_yaxes(
        range=[0, largura], title="Largura (m)", scaleanchor="x", scaleratio=1
    )
    fig.update_layout(
        title="Vista de cima", height=260,
        margin=dict(l=0, r=0, t=40, b=0),
    )
    return fig

PLOTLY_CONFIG = {"responsive": True, "displaylogo": False}


def mostrar_centro_carga(centro_x, comprimento):
    if centro_x is None or comprimento <= 0:
        return

    centro_pct = centro_x / comprimento * 100
    st.caption(
        f"Centro longitudinal da carga: x = {centro_x:.2f} m "
        f"({centro_pct:.1f}% do comprimento, a partir da origem do gráfico)."
    )
    st.info(
        "Essa posição é apenas o centro da carga no comprimento do baú. "
        "O modelo não conhece a posição e a capacidade dos eixos e não valida "
        "distribuição por eixo, estabilidade ou liberação operacional."
    )


def render_simulacao_3d():
    if not resultado_ok:
        return

    melhor_veiculo = df_res.iloc[0]["Veículo"]

    # ---------- COMBO ----------
    if " + " in str(melhor_veiculo):
        combo_3d = st.session_state.get("combo_3d")

        if not combo_3d:
            st.warning("Dados do combo indisponíveis. Recalcule o dimensionamento.")
            return

        for indice, (nome_veiculo, cargas_combo) in enumerate(
            zip(combo_3d["veiculos"], combo_3d["cargas"]), start=1
        ):
            veic_combo = df_veiculos[df_veiculos["Veículo"] == nome_veiculo].iloc[0]

            total_combo = int(sum(c["Quantidade"] for c in cargas_combo))
            unidades_combo = reduzir_cargas_para_simulacao(cargas_combo, total_combo)

            # CORREÇÃO: a função devolve 5 valores (antes eram desempacotados só 4
            # e `centro_combo` nunca era definido).
            pos_combo, caixas_combo, volume_combo, peso_combo, centro_combo = (
                simular_empilhamento_3d(unidades_combo, veic_combo, empilhavel)
            )

            if empilhavel:
                ocupacao_combo = min(
                    100, volume_combo / volume_veiculo(veic_combo) * 100
                )
                rotulo_combo = "volume"
            else:
                area_combo = sum(c * l for _, _, _, c, l, _ in pos_combo)
                area_piso = veic_combo["comprimento"] * veic_combo["largura"]
                ocupacao_combo = (
                    min(100, area_combo / area_piso * 100) if area_piso else 0
                )
                rotulo_combo = "área do piso"

            st.markdown(f"#### Veículo {indice}: {nome_veiculo}")
            st.caption(
                f"Caixas: {caixas_combo} de {total_combo} | "
                f"Ocupação ({rotulo_combo}): {ocupacao_combo:.1f}% | "
                f"Peso: {peso_combo:,.2f} kg"
            )

            mostrar_centro_carga(centro_combo, float(veic_combo["comprimento"]))

            fig = criar_figura_veiculo_3d(posicoes, veic, f"Ocupação: {ocupacao:.1f}%")
            st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)
            st.plotly_chart(
                criar_figura_vista_superior(posicoes, veic),
                width="stretch", config=PLOTLY_CONFIG, key="vista_superior",
            )
            st.caption("Vista de cima: caixas empilhadas aparecem sobrepostas.")
            st.plotly_chart(
                criar_figura_vista_superior(pos_combo, veic_combo),
                width="stretch", config=PLOTLY_CONFIG,
                key=f"vista_superior_{indice}",
            )

        return

    # ---------- VEÍCULO ÚNICO ----------
    veic = df_veiculos[df_veiculos["Veículo"] == melhor_veiculo].iloc[0]
    cargas = st.session_state.cargas
    qtd_total_real = int(sum(int(c["Quantidade"]) for c in cargas))
    cargas_unitarias = reduzir_cargas_para_simulacao(cargas, qtd_total_real)
    qtd_simulada = len(cargas_unitarias)

    if qtd_simulada != qtd_total_real:
        st.error(
            f"Inconsistência: foram preparadas {qtd_simulada} caixas "
            f"para uma carga de {qtd_total_real}."
        )
        return

    posicoes, caixas, volume_usado, peso_usado, centro_x = simular_empilhamento_3d(
        cargas_unitarias, veic, empilhavel
    )

    if caixas > qtd_simulada or caixas != len(posicoes):
        st.error(
            f"Inconsistência na simulação: {caixas} caixas alocadas, "
            f"mas somente {qtd_simulada} foram enviadas."
        )
        return

    if empilhavel:
        ocupacao = min(100, volume_usado / volume_veiculo(veic) * 100)
        rotulo_ocup = "Ocupação (volume)"
    else:
        area_usada = sum(c * l for _, _, _, c, l, _ in posicoes)
        area_piso = veic["comprimento"] * veic["largura"]
        ocupacao = min(100, area_usada / area_piso * 100) if area_piso else 0
        rotulo_ocup = "Ocupação (área do piso)"

    st.subheader("📦 Resultado da Simulação 3D")
    st.caption("Modo: " + ("com empilhamento" if empilhavel else "sem empilhamento (somente no piso)"))
    st.write(f"Veículo: **{melhor_veiculo}**")
    st.write(f"Caixas alocadas: **{caixas}** de {qtd_total_real}")
    st.write(f"{rotulo_ocup}: **{ocupacao:.2f}%**")
    st.write(f"Peso carregado: **{peso_usado:,.2f} kg**")
    mostrar_centro_carga(centro_x, float(veic["comprimento"]))

    if caixas < qtd_simulada:
        st.error("⚠ Nem todas as caixas couberam.")
    else:
        st.success("✅ Todas as caixas foram alocadas.")

    fig = criar_figura_veiculo_3d(posicoes, veic, f"Ocupação: {ocupacao:.1f}%")
    st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)


# ============================
# 🔍 3D + EXCEL (só com resultado válido)
# ============================
if resultado_ok:

    st.divider()
    if st.button("🔍 Simular Empilhamento 3D", key="btn_3d"):
        st.session_state.mostrar_3d = True
    if st.session_state.mostrar_3d:
        render_simulacao_3d()

    st.download_button(
        "📥 Baixar Excel",
        data=gerar_excel_bytes(st.session_state.df_result, st.session_state.cargas),
        file_name="dimensionamento_veiculos.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
