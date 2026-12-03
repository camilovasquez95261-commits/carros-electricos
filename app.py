import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------------------------------------------------------
# 1. CONFIGURACIÓN DE PÁGINA Y PALETA DARK-MODE TECH
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Mercado de Vehículos Eléctricos · Washington DOL (EE. UU.)",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

BG_MAIN = "#0F172A"
BG_CARD = "#1E293B"
PRIMARY_CYAN = "#00E5FF"
SECONDARY_GREEN = "#10B981"
TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
AMBER_ACCENT = "#F59E0B"
PURPLE_ACCENT = "#A78BFA"

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {BG_MAIN};
        color: {TEXT_LIGHT};
    }}
    [data-testid="stSidebar"] {{
        background-color: {BG_CARD};
        border-right: 1px solid rgba(0, 229, 255, 0.18);
    }}
    .hero-banner {{
        background: linear-gradient(135deg, {BG_CARD} 0%, #162238 58%, rgba(0, 229, 255, 0.15) 100%);
        border: 1px solid rgba(0, 229, 255, 0.35);
        border-radius: 16px;
        padding: 24px 30px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }}
    .hero-title {{
        font-size: 2.0rem;
        font-weight: 800;
        background: linear-gradient(90deg, {TEXT_LIGHT} 0%, {PRIMARY_CYAN} 60%, {SECONDARY_GREEN} 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 8px 0;
        line-height: 1.15;
    }}
    .hero-subtitle {{
        color: {TEXT_MUTED};
        font-size: 0.98rem;
        margin: 0;
        line-height: 1.45;
    }}
    .badge-pill {{
        display: inline-block;
        background-color: rgba(0, 229, 255, 0.14);
        color: {PRIMARY_CYAN};
        border: 1px solid rgba(0, 229, 255, 0.45);
        border-radius: 999px;
        padding: 4px 14px;
        font-size: 0.80rem;
        font-weight: 600;
        margin-bottom: 10px;
    }}
    .kpi-card {{
        background-color: {BG_CARD};
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-top: 3px solid {PRIMARY_CYAN};
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 14px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25);
    }}
    .kpi-card.green {{
        border-top-color: {SECONDARY_GREEN};
    }}
    .kpi-label {{
        color: {TEXT_MUTED};
        font-size: 0.80rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 6px;
    }}
    .kpi-value {{
        color: {TEXT_LIGHT};
        font-size: 1.80rem;
        font-weight: 800;
        line-height: 1.1;
    }}
    .kpi-delta {{
        color: {SECONDARY_GREEN};
        font-size: 0.83rem;
        margin-top: 6px;
        font-weight: 600;
    }}
    .history-card {{
        background-color: {BG_CARD};
        border: 1px solid rgba(0, 229, 255, 0.22);
        border-left: 4px solid {PRIMARY_CYAN};
        border-radius: 12px;
        padding: 18px 20px;
        height: 100%;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.22);
    }}
    .history-card.green {{
        border-left-color: {SECONDARY_GREEN};
    }}
    .history-era {{
        color: {PRIMARY_CYAN};
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 4px;
    }}
    .history-card.green .history-era {{
        color: {SECONDARY_GREEN};
    }}
    .history-title {{
        color: {TEXT_LIGHT};
        font-size: 1.12rem;
        font-weight: 700;
        margin-bottom: 8px;
    }}
    .history-text {{
        color: {TEXT_MUTED};
        font-size: 0.92rem;
        line-height: 1.5;
        margin: 0;
    }}
    .insight-box {{
        background-color: rgba(30, 41, 59, 0.88);
        border-left: 4px solid {SECONDARY_GREEN};
        border-radius: 0 10px 10px 0;
        padding: 14px 18px;
        margin-top: 8px;
        margin-bottom: 22px;
        color: {TEXT_LIGHT};
        font-size: 0.94rem;
    }}
    .insight-box strong {{
        color: {PRIMARY_CYAN};
    }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background-color: {BG_CARD};
        padding: 8px;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.15);
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: transparent;
        border-radius: 8px;
        color: {TEXT_MUTED};
        font-weight: 600;
        padding: 9px 14px;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: rgba(0, 229, 255, 0.14) !important;
        color: {PRIMARY_CYAN} !important;
        border: 1px solid rgba(0, 229, 255, 0.4);
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# 2. CARGA Y NORMALIZACIÓN DE DATOS EN CACHÉ
# -----------------------------------------------------------------------------
def clasificar_periodo(anio: int) -> str:
    if anio <= 2015:
        return "1. Etapa Pionera (≤2015)"
    elif anio <= 2019:
        return "2. Expansión Inicial (2016–2019)"
    else:
        return "3. Auge Masivo (2020–Presente)"


@st.cache_data(show_spinner="Procesando registros del Estado de Washington (EE. UU.)...")
def cargar_datos():
    df = pd.read_csv("Electric_Vehicle_Population_Data.csv", low_memory=False)
    df.columns = [c.strip() for c in df.columns]

    df["Model Year"] = pd.to_numeric(df["Model Year"], errors="coerce")
    df = df.dropna(subset=["Model Year"]).copy()
    df["Model Year"] = df["Model Year"].astype(int)

    df["Make"] = df["Make"].fillna("DESCONOCIDA").astype(str).str.strip().str.upper()
    df["Model"] = df["Model"].fillna("Sin Modelo").astype(str).str.strip()
    df["County"] = df["County"].fillna("Sin Registro").astype(str).str.strip() if "County" in df.columns else "Washington"
    df["City"] = df["City"].fillna("Sin Registro").astype(str).str.strip() if "City" in df.columns else "N/A"
    df["State"] = df["State"].fillna("WA").astype(str).str.strip().str.upper() if "State" in df.columns else "WA"

    df["Electric Range"] = pd.to_numeric(df["Electric Range"], errors="coerce").fillna(0)
    df["Electric Range Km"] = (df["Electric Range"] * 1.60934).round(1)

    def map_ev_type(val):
        s = str(val)
        if "BEV" in s or "Battery Electric" in s:
            return "BEV (100% Eléctrico)"
        elif "PHEV" in s or "Plug-in Hybrid" in s:
            return "PHEV (Híbrido Enchufable)"
        return s

    df["Tipo_EV"] = df["Electric Vehicle Type"].apply(map_ev_type)
    df["Periodo"] = df["Model Year"].apply(clasificar_periodo)

    df_marcas = None
    if os.path.exists("resumen_marcas_ev.csv"):
        df_marcas = pd.read_csv("resumen_marcas_ev.csv")
    elif os.path.exists("resumen_marcas_ev.xlsx"):
        df_marcas = pd.read_excel("resumen_marcas_ev.xlsx")

    df_tesla_muestra = None
    if os.path.exists("muestra_tesla_200plus.xlsx"):
        df_tesla_muestra = pd.read_excel("muestra_tesla_200plus.xlsx")

    return df, df_marcas, df_tesla_muestra


df_raw, df_resumen_marcas, df_tesla_200 = cargar_datos()

# -----------------------------------------------------------------------------
# 3. ENCABEZADO VISUAL CON ORIGEN GEOGRÁFICO EXPLÍCITO
# -----------------------------------------------------------------------------
svg_banner = f"""
<svg width="165" height="96" viewBox="0 0 165 96" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="4" y="4" width="157" height="88" rx="14" fill="#0F172A" stroke="{PRIMARY_CYAN}" stroke-width="1.5"/>
  <path d="M24 58 L36 40 C40 35 46 33 54 33 L98 33 C107 33 114 36 120 42 L136 52 C140 54 142 58 142 62 L142 66 L20 66 L20 62 C20 60 21 59 24 58 Z"
        fill="rgba(0,229,255,0.14)" stroke="{PRIMARY_CYAN}" stroke-width="2"/>
  <circle cx="44" cy="67" r="9" fill="#1E293B" stroke="{SECONDARY_GREEN}" stroke-width="2.5"/>
  <circle cx="118" cy="67" r="9" fill="#1E293B" stroke="{SECONDARY_GREEN}" stroke-width="2.5"/>
  <path d="M85 15 L72 37 H83 L77 55 L94 32 H82 L85 15 Z" fill="{SECONDARY_GREEN}" stroke="{TEXT_LIGHT}" stroke-width="1"/>
</svg>
"""

st.markdown(
    f"""
    <div class="hero-banner">
        <div>
            <div class="badge-pill">🇺🇸 FUENTE OFICIAL: ESTADO DE WASHINGTON, EE. UU. (DEPARTMENT OF LICENSING)</div>
            <h1 class="hero-title">Radiografía del Parque Automotor Eléctrico en EE. UU.</h1>
            <p class="hero-subtitle">
                Análisis de <strong>{len(df_raw):,}</strong> vehículos eléctricos e híbridos enchufables matriculados oficialmente en el
                <strong>Estado de Washington (WA)</strong>: evolución histórica, demanda anual, cuota de fabricantes, baterías y dominio de Tesla.
            </p>
        </div>
        <div>{svg_banner}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# 4. BARRA LATERAL CON FILTROS ENCADENADOS Y VERIFICADOS
# -----------------------------------------------------------------------------
st.sidebar.markdown(
    f"""
    <div style="text-align:center; padding: 8px 0 12px 0;">
        <h3 style="color:{TEXT_LIGHT}; margin:4px 0;">Filtros del Mercado (WA)</h3>
        <p style="color:{TEXT_MUTED}; font-size:0.82rem; margin:0;">Segmentación dinámica de registros</p>
    </div>
    """,
    unsafe_allow_html=True,
)

min_year = max(2010, int(df_raw["Model Year"].min()))
max_year = int(df_raw["Model Year"].max())

rango_anios = st.sidebar.slider(
    "Año del Modelo",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year),
    key="filtro_anios",
)

tipos_disponibles = sorted(df_raw["Tipo_EV"].unique().tolist())
tipos_sel = st.sidebar.multiselect(
    "Tecnología de Propulsión",
    options=tipos_disponibles,
    default=tipos_disponibles,
    key="filtro_tipo_ev",
)

if not tipos_sel:
    st.sidebar.warning("Selecciona al menos un tipo de tecnología (BEV o PHEV).")
    st.stop()

# Paso 1 de filtrado: Año y Tecnología
df_step1 = df_raw[
    (df_raw["Model Year"].between(rango_anios[0], rango_anios[1]))
    & (df_raw["Tipo_EV"].isin(tipos_sel))
]

# Paso 2: Condados disponibles según Paso 1
condados_validos = df_step1[df_step1["County"] != "Sin Registro"]["County"].value_counts()
top_condados = condados_validos.head(30).index.tolist()
condados_sel = st.sidebar.multiselect(
    "Condados de Washington (Vacío = Todos)",
    options=top_condados,
    default=[],
    key="filtro_condados",
)

df_step2 = df_step1[df_step1["County"].isin(condados_sel)] if condados_sel else df_step1

# Paso 3: Fabricantes disponibles según Paso 2
top_marcas_lista = df_step2["Make"].value_counts().head(30).index.tolist()
marcas_sel = st.sidebar.multiselect(
    "Fabricantes (Vacío = Todos)",
    options=top_marcas_lista,
    default=[],
    key="filtro_marcas",
)

df_step3 = df_step2[df_step2["Make"].isin(marcas_sel)] if marcas_sel else df_step2

# Paso 4: Filtro de autonomía homologada
solo_con_rango = st.sidebar.checkbox(
    "Solo modelos con autonomía homologada (> 0 mi)",
    value=False,
    key="filtro_rango_positivo",
)

df_filtrado = df_step3[df_step3["Electric Range"] > 0].copy() if solo_con_rango else df_step3.copy()

st.sidebar.markdown("---")
st.sidebar.info(
    f"**País / Región:** EE. UU. (Washington)\n\n"
    f"**Vehículos filtrados:** {len(df_filtrado):,}\n\n"
    f"**Marcas activas:** {df_filtrado['Make'].nunique():,}\n\n"
    f"**Condados activos:** {df_filtrado['County'].nunique():,}"
)

if df_filtrado.empty:
    st.warning("No hay registros que coincidan con esa combinación exacta de filtros. Amplía el rango o limpia alguna selección.")
    st.stop()


def estilar_plotly(fig, titulo="", hovermode="x unified"):
    fig.update_layout(
        title=dict(text=titulo, font=dict(size=17, color=TEXT_LIGHT)),
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_MAIN,
        font=dict(color=TEXT_LIGHT, family="sans-serif"),
        xaxis=dict(gridcolor="rgba(148,163,184,0.12)", zerolinecolor="rgba(148,163,184,0.2)"),
        yaxis=dict(gridcolor="rgba(148,163,184,0.12)", zerolinecolor="rgba(148,163,184,0.2)"),
        legend=dict(bgcolor="rgba(15,23,42,0.65)", bordercolor="rgba(148,163,184,0.2)", borderwidth=1),
        margin=dict(l=40, r=30, t=58, b=40),
        hovermode=hovermode,
    )
    return fig


def render_kpi(col, titulo, valor, subtitulo, verde=False):
    clase = "kpi-card green" if verde else "kpi-card"
    col.markdown(
        f"""
        <div class="{clase}">
            <div class="kpi-label">{titulo}</div>
            <div class="kpi-value">{valor}</div>
            <div class="kpi-delta">{subtitulo}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------------------------------------------------------
# 5. KPIS EJECUTIVOS GLOBALES (SINCRONIZADOS CON FILTROS)
# -----------------------------------------------------------------------------
total_vehiculos = len(df_filtrado)
total_bev = (df_filtrado["Tipo_EV"] == "BEV (100% Eléctrico)").sum()
pct_bev = (total_bev / total_vehiculos * 100) if total_vehiculos else 0

df_rango_valido = df_filtrado[df_filtrado["Electric Range"] > 0]
rango_prom_mi = df_rango_valido["Electric Range"].mean() if not df_rango_valido.empty else 0
rango_prom_km = rango_prom_mi * 1.60934

total_tesla = (df_filtrado["Make"] == "TESLA").sum()
pct_tesla = (total_tesla / total_vehiculos * 100) if total_vehiculos else 0

k1, k2, k3, k4 = st.columns(4)
render_kpi(k1, "Parque Matriculado (WA)", f"{total_vehiculos:,}", f"Modelos {rango_anios[0]}–{rango_anios[1]} · EE. UU.")
render_kpi(k2, "100% Eléctricos (BEV)", f"{pct_bev:.1f}%", f"{total_bev:,} unidades puras a batería", verde=True)
render_kpi(k3, "Autonomía Promedio", f"{rango_prom_mi:.0f} mi", f"{rango_prom_km:.0f} km por carga completa", verde=True)
render_kpi(k4, "Cuota de Mercado Tesla", f"{pct_tesla:.1f}%", f"{total_tesla:,} vehículos en selección")

# -----------------------------------------------------------------------------
# 6. PESTAÑAS INTERACTIVAS (INCLUYE HISTORIA DE LOS CARROS ELÉCTRICOS)
# -----------------------------------------------------------------------------
tab_hist, tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📜 1. Historia de los EV",
        "📈 2. Demanda y Periodos (WA)",
        "🏭 3. Cuota de Marcas",
        "🔋 4. Autonomía de Baterías",
        "🚀 5. Liderazgo de Tesla",
    ]
)

# =============================================================================
# PESTAÑA 1: HISTORIA CORTA Y CONCISA DE LOS VEHÍCULOS ELÉCTRICOS
# =============================================================================
with tab_hist:
    st.subheader("Breve Historia del Vehículo Eléctrico: Del Siglo XIX a la Masificación")

    c_h1, c_h2 = st.columns(2)
    with c_h1:
        st.markdown(
            """
            <div class="history-card">
                <div class="history-era">1832 – 1900 · Los Primeros Pioneros</div>
                <div class="history-title">Nacieron antes que los autos a gasolina</div>
                <p class="history-text">
                    En 1832, <strong>Robert Anderson</strong> desarrolló el primer carruaje eléctrico rudimentario en Escocia,
                    y en 1884 <strong>Thomas Parker</strong> fabricó los primeros modelos prácticos en Reino Unido.
                    Para 1900, cerca de un tercio de los vehículos en ciudades de EE. UU. eran eléctricos por ser silenciosos y fáciles de encender.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="history-card green">
                <div class="history-era">1970 – 1996 · Crisis Petrolera y el GM EV1</div>
                <div class="history-title">El primer intento moderno de producción</div>
                <p class="history-text">
                    Tras la crisis del petróleo de los años 70, renació el interés por alternativas sin combustible fósil.
                    En 1996, General Motors lanzó el <strong>GM EV1</strong>, el primer eléctrico moderno producido en serie,
                    demostrando viabilidad urbana aunque limitado aún por baterías de plomo-ácido y níquel.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c_h2:
        st.markdown(
            """
            <div class="history-card green">
                <div class="history-era">2008 – 2015 · La Revolución del Ion-Litio</div>
                <div class="history-title">Tesla Roadster y Nissan Leaf rompen el molde</div>
                <p class="history-text">
                    En 2008, el <strong>Tesla Roadster</strong> introdujo baterías de ion-litio capaces de superar las 200 millas por carga.
                    En 2010 llegó el <strong>Nissan Leaf</strong> como el primer compacto eléctrico masivo del mundo,
                    iniciando la etapa pionera que reflejan los primeros registros de nuestra base de datos.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="history-card">
                <div class="history-era">2016 – Presente · Escalamiento Global</div>
                <div class="history-title">Producción masiva y competencia multimarca</div>
                <p class="history-text">
                    Con el lanzamiento del <strong>Tesla Model 3 (2017)</strong> y el <strong>Model Y (2020)</strong>,
                    junto a la electrificación acelerada de Hyundai, Kia, Ford, Chevrolet y BYD, los vehículos eléctricos
                    dejaron de ser un nicho tecnológico para convertirse en el estándar de crecimiento automotriz.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Línea de tiempo visual compacta en Plotly
    hitos_df = pd.DataFrame(
        [
            {"Año": 1832, "Nivel": 1, "Hito": "1832: Primer prototipo (R. Anderson)", "Etapa": "Siglo XIX"},
            {"Año": 1900, "Nivel": 1.6, "Hito": "1900: 33% del parque urbano en EE. UU.", "Etapa": "Siglo XIX"},
            {"Año": 1996, "Nivel": 1.2, "Hito": "1996: GM EV1 (primer moderno)", "Etapa": "Transición"},
            {"Año": 2008, "Nivel": 1.9, "Hito": "2008: Tesla Roadster (Ion-Litio >200 mi)", "Etapa": "Era Moderna"},
            {"Año": 2010, "Nivel": 1.4, "Hito": "2010: Nissan Leaf masivo", "Etapa": "Era Moderna"},
            {"Año": 2017, "Nivel": 2.2, "Hito": "2017: Tesla Model 3 (Masificación)", "Etapa": "Auge Actual"},
            {"Año": 2020, "Nivel": 2.6, "Hito": "2020+: Boom multimarca global", "Etapa": "Auge Actual"},
        ]
    )
    fig_timeline = px.scatter(
        hitos_df,
        x="Año",
        y="Nivel",
        text="Hito",
        color="Etapa",
        size=[18, 22, 22, 28, 25, 32, 36],
        color_discrete_sequence=[TEXT_MUTED, AMBER_ACCENT, SECONDARY_GREEN, PRIMARY_CYAN],
    )
    fig_timeline.update_traces(textposition="top center", textfont=dict(size=12, color=TEXT_LIGHT))
    fig_timeline.update_yaxes(visible=False, range=[0.6, 3.2])
    fig_timeline.update_xaxes(range=[1815, 2035], title="Línea de Tiempo Histórica")
    st.plotly_chart(estilar_plotly(fig_timeline, "Hitos Clave en la Evolución del Automóvil Eléctrico", hovermode="closest"), use_container_width=True)

# =============================================================================
# PESTAÑA 2: DEMANDA ANUAL, PERIODOS Y DISTRIBUCIÓN EN WASHINGTON
# =============================================================================
with tab1:
    st.subheader("Evolución de Matrículas y Distribución Geográfica en Washington (EE. UU.)")

    evol_anual = (
        df_filtrado.groupby(["Model Year", "Tipo_EV"])
        .size()
        .reset_index(name="Cantidad")
        .sort_values("Model Year")
    )

    fig_crecimiento = px.area(
        evol_anual,
        x="Model Year",
        y="Cantidad",
        color="Tipo_EV",
        markers=True,
        color_discrete_map={
            "BEV (100% Eléctrico)": PRIMARY_CYAN,
            "PHEV (Híbrido Enchufable)": SECONDARY_GREEN,
        },
        labels={"Model Year": "Año del Modelo", "Cantidad": "Vehículos Matriculados", "Tipo_EV": "Tecnología"},
    )

    if rango_anios[0] <= 2015:
        fig_crecimiento.add_vrect(
            x0=max(rango_anios[0], 2010),
            x1=min(rango_anios[1], 2015.5),
            fillcolor="rgba(148, 163, 184, 0.08)",
            layer="below",
            line_width=0,
            annotation_text="Etapa Pionera",
            annotation_position="top left",
        )
    if rango_anios[1] >= 2016 and rango_anios[0] <= 2019:
        fig_crecimiento.add_vrect(
            x0=max(rango_anios[0], 2015.5),
            x1=min(rango_anios[1], 2019.5),
            fillcolor="rgba(0, 229, 255, 0.07)",
            layer="below",
            line_width=0,
            annotation_text="Expansión Inicial",
            annotation_position="top left",
        )
    if rango_anios[1] >= 2020:
        fig_crecimiento.add_vrect(
            x0=max(rango_anios[0], 2019.5),
            x1=rango_anios[1],
            fillcolor="rgba(16, 185, 129, 0.10)",
            layer="below",
            line_width=0,
            annotation_text="Auge Masivo (2020+)",
            annotation_position="top left",
        )

    st.plotly_chart(estilar_plotly(fig_crecimiento, "Curva de Adopción Anual por Tecnología en Washington (WA)"), use_container_width=True)

    col_g1, col_g2 = st.columns([1.25, 1])
    with col_g1:
        top_counties_df = (
            df_filtrado[df_filtrado["County"] != "Sin Registro"]["County"]
            .value_counts()
            .head(10)
            .reset_index()
        )
        top_counties_df.columns = ["Condado", "Vehículos"]
        fig_condados = px.bar(
            top_counties_df.sort_values("Vehículos"),
            x="Vehículos",
            y="Condado",
            orientation="h",
            text_auto=".2s",
            color="Vehículos",
            color_continuous_scale=[[0, "#1E3A8A"], [0.5, SECONDARY_GREEN], [1, PRIMARY_CYAN]],
        )
        fig_condados.update_coloraxes(showscale=False)
        st.plotly_chart(estilar_plotly(fig_condados, "Top Condados de Washington con Mayor Parque EV", hovermode="y"), use_container_width=True)

    with col_g2:
        resumen_periodos = (
            df_filtrado.groupby(["Periodo", "Tipo_EV"])
            .size()
            .reset_index(name="Unidades")
            .sort_values("Periodo")
        )
        fig_bar_periodos = px.bar(
            resumen_periodos,
            x="Periodo",
            y="Unidades",
            color="Tipo_EV",
            barmode="group",
            text_auto=".2s",
            color_discrete_map={
                "BEV (100% Eléctrico)": PRIMARY_CYAN,
                "PHEV (Híbrido Enchufable)": SECONDARY_GREEN,
            },
        )
        st.plotly_chart(estilar_plotly(fig_bar_periodos, "Volumen Acumulado por Periodo Histórico"), use_container_width=True)

    condado_lider = top_counties_df.iloc[0]["Condado"] if not top_counties_df.empty else "Washington"
    cant_condado = top_counties_df.iloc[0]["Vehículos"] if not top_counties_df.empty else 0
    st.markdown(
        f"""
        <div class="insight-box">
            <strong>📌 Clave del mercado estadounidense (WA):</strong> El condado de <strong>{condado_lider}</strong>
            concentra <strong>{cant_condado:,} vehículos</strong> en la selección actual. A partir de 2020, el crecimiento se dispara
            liderado ampliamente por los vehículos 100% eléctricos (BEV) frente a los híbridos enchufables.
        </div>
        """,
        unsafe_allow_html=True,
    )

# =============================================================================
# PESTAÑA 3: TREEMAP JERÁRQUICO Y CARRERA DE FABRICANTES
# =============================================================================
with tab2:
    st.subheader("Estructura Competitiva y Crecimiento por Fabricante")

    top_tree_marcas = df_filtrado["Make"].value_counts().head(10).index.tolist()
    df_tree = (
        df_filtrado[df_filtrado["Make"].isin(top_tree_marcas)]
        .groupby(["Make", "Model"])
        .size()
        .reset_index(name="Unidades")
        .sort_values("Unidades", ascending=False)
        .head(35)
    )

    fig_treemap = px.treemap(
        df_tree,
        path=[px.Constant("Selección Actual (Top Marcas)"), "Make", "Model"],
        values="Unidades",
        color="Unidades",
        color_continuous_scale=[[0, "#1E293B"], [0.45, SECONDARY_GREEN], [1, PRIMARY_CYAN]],
    )
    fig_treemap.update_traces(textinfo="label+value+percent parent", textfont=dict(size=13, color=TEXT_LIGHT))
    st.plotly_chart(estilar_plotly(fig_treemap, "Mapa Jerárquico de Cuota de Mercado: Fabricante → Modelo (Clic para zoom)", hovermode="closest"), use_container_width=True)

    top_6_marcas = df_filtrado["Make"].value_counts().head(6).index.tolist()
    evol_marcas = (
        df_filtrado[df_filtrado["Make"].isin(top_6_marcas)]
        .groupby(["Model Year", "Make"])
        .size()
        .reset_index(name="Registros")
        .sort_values("Model Year")
    )
    paleta_marcas = [PRIMARY_CYAN, SECONDARY_GREEN, "#38BDF8", AMBER_ACCENT, PURPLE_ACCENT, "#F43F5E"]
    fig_evol_marcas = px.line(
        evol_marcas,
        x="Model Year",
        y="Registros",
        color="Make",
        markers=True,
        color_discrete_sequence=paleta_marcas,
        labels={"Model Year": "Año del Modelo", "Registros": "Matriculaciones", "Make": "Fabricante"},
    )
    st.plotly_chart(estilar_plotly(fig_evol_marcas, "Trayectoria Anual de los Fabricantes Líderes en Washington"), use_container_width=True)

    marca_lider = top_tree_marcas[0]
    cant_lider = (df_filtrado["Make"] == marca_lider).sum()
    st.markdown(
        f"""
        <div class="insight-box">
            <strong>📌 Clave competitiva:</strong> <strong>{marca_lider}</strong> encabeza la selección con
            <strong>{cant_lider:,} unidades</strong> ({(cant_lider / total_vehiculos * 100):.1f}%). Haz clic sobre cualquier bloque del
            <em>Treemap</em> superior para inspeccionar la participación individual de sus modelos.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if df_resumen_marcas is not None:
        with st.expander("📋 Ver tabla resumen consolidada (resumen_marcas_ev)"):
            st.dataframe(df_resumen_marcas, use_container_width=True)

# =============================================================================
# PESTAÑA 4: RENDIMIENTO Y DISTRIBUCIÓN ESTADÍSTICA DE BATERÍAS
# =============================================================================
with tab3:
    st.subheader("Evolución Tecnológica y Distribución de Autonomía en Baterías")

    df_bat = df_filtrado[df_filtrado["Electric Range"] > 0].copy()

    if df_bat.empty:
        st.info("Los filtros actuales no incluyen vehículos con autonomía homologada mayor a 0 millas.")
    else:
        col_b1, col_b2 = st.columns([1.2, 1])

        with col_b1:
            evol_bateria = (
                df_bat.groupby(["Model Year", "Tipo_EV"])
                .agg(
                    Rango_Promedio_Mi=("Electric Range", "mean"),
                    Rango_Maximo_Mi=("Electric Range", "max"),
                    Rango_Promedio_Km=("Electric Range Km", "mean"),
                )
                .reset_index()
                .sort_values("Model Year")
            )
            fig_bat_tiempo = px.line(
                evol_bateria,
                x="Model Year",
                y="Rango_Promedio_Mi",
                color="Tipo_EV",
                markers=True,
                hover_data={"Rango_Promedio_Km": ":.1f", "Rango_Maximo_Mi": ":.0f"},
                color_discrete_map={
                    "BEV (100% Eléctrico)": PRIMARY_CYAN,
                    "PHEV (Híbrido Enchufable)": SECONDARY_GREEN,
                },
                labels={"Model Year": "Año", "Rango_Promedio_Mi": "Autonomía Media (Millas)"},
            )
            fig_bat_tiempo.add_hline(
                y=200,
                line_dash="dash",
                line_color=AMBER_ACCENT,
                annotation_text="Estándar Larga Distancia (200 mi / 322 km)",
                annotation_position="bottom right",
            )
            st.plotly_chart(estilar_plotly(fig_bat_tiempo, "Salto en Autonomía Media por Año"), use_container_width=True)

        with col_b2:
            top_8_bat = df_bat["Make"].value_counts().head(8).index.tolist()
            fig_box_bat = px.box(
                df_bat[df_bat["Make"].isin(top_8_bat)],
                x="Make",
                y="Electric Range",
                color="Make",
                color_discrete_sequence=[PRIMARY_CYAN, SECONDARY_GREEN, "#38BDF8", AMBER_ACCENT, PURPLE_ACCENT, "#34D399", "#F43F5E", "#60A5FA"],
                labels={"Make": "Fabricante", "Electric Range": "Autonomía (Millas)"},
            )
            fig_box_bat.update_layout(showlegend=False)
            st.plotly_chart(estilar_plotly(fig_box_bat, "Dispersión y Medianas de Autonomía (Top Marcas)", hovermode="closest"), use_container_width=True)

        idx_max_bat = df_bat["Electric Range"].idxmax()
        max_mi = df_bat.loc[idx_max_bat, "Electric Range"]
        max_km = max_mi * 1.60934
        modelo_top = df_bat.loc[idx_max_bat, ["Make", "Model", "Model Year"]]
        st.markdown(
            f"""
            <div class="insight-box">
                <strong>📌 Clave de ingeniería de baterías:</strong> El diagrama de cajas (<em>Box Plot</em>) muestra la mediana y dispersión
                de rango eléctrico por fabricante. El mayor alcance homologado en la selección actual llega a
                <strong>{max_mi:.0f} millas ({max_km:.0f} km)</strong> con el
                <strong>{modelo_top['Make']} {modelo_top['Model']} ({modelo_top['Model Year']})</strong>.
            </div>
            """,
            unsafe_allow_html=True,
        )

# =============================================================================
# PESTAÑA 5: CASO DE ESTUDIO TESLA (TOTALMENTE SINCRONIZADO CON FILTROS)
# =============================================================================
with tab4:
    st.subheader("Análisis de Dominio de Tesla en el Estado de Washington")

    df_tesla = df_filtrado[df_filtrado["Make"] == "TESLA"].copy()

    if df_tesla.empty:
        st.info(
            "No hay registros de **TESLA** bajo los filtros actuales de la barra lateral "
            "(verifica si filtraste por otro fabricante específico o por híbridos PHEV)."
        )
    else:
        t1, t2, t3 = st.columns(3)
        tesla_rango_pos = df_tesla[df_tesla["Electric Range"] > 0]
        prom_tesla_mi = tesla_rango_pos["Electric Range"].mean() if not tesla_rango_pos.empty else 0
        modelo_estrella = df_tesla["Model"].value_counts().idxmax()
        cuota_tesla_en_step2 = (len(df_tesla) / len(df_step2) * 100) if len(df_step2) else 0

        render_kpi(t1, "Flota Tesla Filtrada", f"{len(df_tesla):,}", f"{cuota_tesla_en_step2:.1f}% del mercado en esta región/año")
        render_kpi(t2, "Modelo Líder en Ventas", modelo_estrella, f"{(df_tesla['Model'] == modelo_estrella).sum():,} unidades matriculadas", verde=True)
        render_kpi(t3, "Autonomía Media Homologada", f"{prom_tesla_mi:.0f} mi", f"{prom_tesla_mi * 1.60934:.0f} km por carga")

        col_t1, col_t2 = st.columns([1.25, 1])
        with col_t1:
            tesla_evol = (
                df_tesla.groupby(["Model Year", "Model"])
                .size()
                .reset_index(name="Unidades")
                .sort_values("Model Year")
            )
            fig_tesla_modelos = px.bar(
                tesla_evol,
                x="Model Year",
                y="Unidades",
                color="Model",
                color_discrete_sequence=[PRIMARY_CYAN, SECONDARY_GREEN, "#38BDF8", AMBER_ACCENT, PURPLE_ACCENT],
                labels={"Model Year": "Año del Modelo", "Unidades": "Matriculaciones", "Model": "Modelo"},
            )
            st.plotly_chart(estilar_plotly(fig_tesla_modelos, "Escalamiento Anual de Tesla por Modelo en Washington"), use_container_width=True)

        with col_t2:
            tesla_dist = df_tesla["Model"].value_counts().reset_index()
            tesla_dist.columns = ["Modelo", "Cantidad"]
            fig_tesla_pie = px.pie(
                tesla_dist,
                names="Modelo",
                values="Cantidad",
                hole=0.56,
                color_discrete_sequence=[PRIMARY_CYAN, SECONDARY_GREEN, "#38BDF8", AMBER_ACCENT, PURPLE_ACCENT],
            )
            fig_tesla_pie.update_traces(textinfo="percent+label", textfont_color=TEXT_LIGHT)
            st.plotly_chart(estilar_plotly(fig_tesla_pie, "Composición de la Flota Tesla", hovermode="closest"), use_container_width=True)

        st.markdown(
            f"""
            <div class="insight-box">
                <strong>📌 Clave estratégica de Tesla:</strong> El <strong>{modelo_estrella}</strong> lidera el volumen
                de Tesla en la selección actual, reflejando el salto comercial de vehículos eléctricos de lujo (Model S/X) hacia modelos de producción masiva.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if df_tesla_200 is not None:
            st.markdown("#### 📊 Muestra Especializada: Tesla de Larga Autonomía (`muestra_tesla_200plus.xlsx`)")
            st.dataframe(df_tesla_200.head(50), use_container_width=True)