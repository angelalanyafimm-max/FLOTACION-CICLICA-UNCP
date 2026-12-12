import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Prueba Batch F.S. | Circuito Flotacion Cu (6 Ciclos)",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Prueba Batch F.S. — Flotacion de Sulfuros de Cobre (6 Ciclos)")
st.markdown(
    "**Secuencia Experimental:** Alimento ($1000\\text{ g}$) $\\rightarrow$ "
    "Molienda ($5', 10', 15'$) + Cal $\\rightarrow$ "
    "Acondicionamiento ($\\text{Z-11} + \\text{MIBC} + \\text{Cal}$) "
    "$\\rightarrow$ **Rougher (1 Ciclo)** $\\rightarrow$ "
    "**Cleaner I $\\rightarrow$ Cleaner II $\\rightarrow$ Cleaner III "
    "$\\rightarrow$ Cleaner IV $\\rightarrow$ Cleaner V $\\rightarrow$ Cleaner VI**"
)

# ==============================================================================
# PANEL LATERAL
# ==============================================================================
st.sidebar.header("1. Variables de Molienda y Acondicionamiento")
masa_alimento_g = st.sidebar.number_input(
    "Alimento Mineral Fresco (g)", value=1000.0, step=10.0
)
tiempo_molienda_min = st.sidebar.select_slider(
    "Tiempo de Molienda Variable (min):",
    options=[5, 10, 15],
    value=10,
    format_func=lambda t: (
        f"{t} min ({'Grueso' if t == 5 else 'Optimo -200m' if t == 10 else 'Fino'})"
    ),
)
cal_molienda_g = st.sidebar.number_input(
    "Cal en Molienda CaO (g)", value=4.0, step=0.5
)

st.sidebar.subheader("Acondicionamiento Previo a Flotacion")
z11_gt = st.sidebar.number_input("Colector Z-11 (g/t)", value=18.0, step=1.0)
mibc_gt = st.sidebar.number_input("Espumante MIBC (g/t)", value=12.0, step=1.0)
cal_acond_g = st.sidebar.number_input(
    "Cal en Acondicionamiento (g)", value=2.0, step=0.5
)
ph_pulpa = st.sidebar.slider(
    "pH de Acondicionamiento / Flotacion", 8.0, 12.0, 10.5, 0.1
)

st.sidebar.header("2. Visualizacion de Etapas Cleaner (1 a 6)")
ciclo_limpieza_vista = st.sidebar.slider(
    "Etapa de Limpieza (Cleaner) Activa:",
    min_value=1,
    max_value=6,
    value=6,
    format="Cleaner %d",
)

tab_flow, tab_bal, tab_gran, tab_min = st.tabs([
    "1. Flowsheet Prueba Batch F.S. (Maquinaria Industrial)",
    "2. Balances Metalurgicos (Rougher + 6 Ciclos Cleaner)",
    "3. Analisis Granulometrico (5, 10 y 15 min)",
    "4. Caracterizacion Mineralogica (Infografia)",
])

# ==============================================================================
# CALCULOS METALURGICOS
# ==============================================================================
p80_map = {5: 148.0, 10: 96.0, 15: 68.0}
pasante200_map = {5: 48.5, 10: 66.8, 15: 81.4}
factor_lib_map = {5: 0.91, 10: 1.00, 15: 0.97}

p80_actual = p80_map[tiempo_molienda_min]
m200_actual = pasante200_map[tiempo_molienda_min]
f_lib = factor_lib_map[tiempo_molienda_min]

ley_cu_cab = 0.69
ley_fe_cab = 5.30
ley_au_cab = 0.15
ley_ag_cab = 2.16

fino_cu_alim = masa_alimento_g * ley_cu_cab / 100.0
rec_ro = min(92.4 * f_lib, 96.5)
fino_cu_ro = fino_cu_alim * (rec_ro / 100.0)
masa_conc_ro = (
    112.0 if tiempo_molienda_min == 10 else (118.0 if tiempo_molienda_min == 5 else 124.0)
)
ley_cu_ro = (fino_cu_ro / masa_conc_ro) * 100.0

masa_rlv_ro = masa_alimento_g - masa_conc_ro
fino_cu_rlv_ro = fino_cu_alim - fino_cu_ro
ley_cu_rlv_ro = (fino_cu_rlv_ro / masa_rlv_ro) * 100.0

etapas_cleaner_config = [
    {"num": 1, "nombre": "Cleaner I", "tiempo": "6.0 min", "masa_base": 64.0, "ley_cu_base": 9.65, "ley_fe": 29.4, "au": 0.68, "ag": 21.5},
    {"num": 2, "nombre": "Cleaner II", "tiempo": "5.0 min", "masa_base": 43.5, "ley_cu_base": 14.05, "ley_fe": 27.1, "au": 0.92, "ag": 29.8},
    {"num": 3, "nombre": "Cleaner III", "tiempo": "4.0 min", "masa_base": 31.8, "ley_cu_base": 18.95, "ley_fe": 24.5, "au": 1.15, "ag": 37.4},
    {"num": 4, "nombre": "Cleaner IV", "tiempo": "3.5 min", "masa_base": 25.6, "ley_cu_base": 23.25, "ley_fe": 21.8, "au": 1.32, "ag": 43.2},
    {"num": 5, "nombre": "Cleaner V", "tiempo": "3.0 min", "masa_base": 22.1, "ley_cu_base": 26.60, "ley_fe": 19.6, "au": 1.46, "ag": 47.9},
    {"num": 6, "nombre": "Cleaner VI", "tiempo": "2.5 min", "masa_base": 19.8, "ley_cu_base": 29.35, "ley_fe": 17.9, "au": 1.58, "ag": 51.6},
]

resultados_etapas = [
    {
        "Etapa": "Alimento Fresco",
        "Tiempo": "-",
        "Peso (g)": round(masa_alimento_g, 2),
        "Ley Cu (%)": round(ley_cu_cab, 2),
        "Ley Fe (%)": round(ley_fe_cab, 2),
        "Au (g/t)": round(ley_au_cab, 2),
        "Ag (g/t)": round(ley_ag_cab, 2),
        "Fino Cu (g)": round(fino_cu_alim, 3),
        "Recup. Global Cu (%)": 100.00,
        "Recup. Etapa Cu (%)": 100.00,
        "Ratio Enriquecimiento": 1.00,
    },
    {
        "Etapa": "Rougher (1 Ciclo)",
        "Tiempo": "10.0 min",
        "Peso (g)": round(masa_conc_ro, 2),
        "Ley Cu (%)": round(ley_cu_ro, 2),
        "Ley Fe (%)": 31.80,
        "Au (g/t)": 0.48,
        "Ag (g/t)": 14.20,
        "Fino Cu (g)": round(fino_cu_ro, 3),
        "Recup. Global Cu (%)": round(rec_ro, 2),
        "Recup. Etapa Cu (%)": round(rec_ro, 2),
        "Ratio Enriquecimiento": round(ley_cu_ro / ley_cu_cab, 2),
    },
]

fino_previo = fino_cu_ro
masa_previa = masa_conc_ro
cleaners_dict = {}

for cfg in etapas_cleaner_config:
    n = cfg["num"]
    factor_t = (
        0.96 if tiempo_molienda_min == 5 else (1.00 if tiempo_molienda_min == 10 else 0.985)
    )
    ley_cu_c = round(cfg["ley_cu_base"] * factor_t, 2)
    masa_c = round(cfg["masa_base"] * f_lib, 2)
    fino_cu_c = masa_c * ley_cu_c / 100.0
    if fino_cu_c > fino_previo * 0.985:
        fino_cu_c = fino_previo * 0.978
        ley_cu_c = round((fino_cu_c / masa_c) * 100.0, 2)

    rec_global_c = (fino_cu_c / fino_cu_alim) * 100.0
    rec_etapa_c = (fino_cu_c / fino_previo) * 100.0
    masa_rlv_c = max(masa_previa - masa_c, 0.5)
    fino_rlv_c = max(fino_previo - fino_cu_c, 0.001)
    ley_rlv_c = (fino_rlv_c / masa_rlv_c) * 100.0

    cleaners_dict[n] = {
        "nombre": cfg["nombre"],
        "tiempo": cfg["tiempo"],
        "masa_conc": masa_c,
        "ley_cu": ley_cu_c,
        "ley_fe": cfg["ley_fe"],
        "au": cfg["au"],
        "ag": cfg["ag"],
        "fino_cu": fino_cu_c,
        "rec_global": rec_global_c,
        "rec_etapa": rec_etapa_c,
        "masa_rlv": masa_rlv_c,
        "ley_rlv": ley_rlv_c,
    }

    resultados_etapas.append({
        "Etapa": cfg["nombre"],
        "Tiempo": cfg["tiempo"],
        "Peso (g)": masa_c,
        "Ley Cu (%)": ley_cu_c,
        "Ley Fe (%)": cfg["ley_fe"],
        "Au (g/t)": cfg["au"],
        "Ag (g/t)": cfg["ag"],
        "Fino Cu (g)": round(fino_cu_c, 3),
        "Recup. Global Cu (%)": round(rec_global_c, 2),
        "Recup. Etapa Cu (%)": round(rec_etapa_c, 2),
        "Ratio Enriquecimiento": round(ley_cu_c / ley_cu_cab, 2),
    })

    fino_previo = fino_cu_c
    masa_previa = masa_c

df_balance_fs = pd.DataFrame(resultados_etapas)
c_final = cleaners_dict[ciclo_limpieza_vista]


# ==============================================================================
# FUNCIONES GENERADORAS DE SVG (MODULARES PARA EVITAR ERRORES DE SINTAXIS)
# ==============================================================================
def svg_tankcell(color_main, color_top, froth_color):
    return "".join([
        '<svg width="150" height="118" viewBox="0 0 175 140" ',
        'xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="74" y="4" width="27" height="17" rx="3" fill="{color_top}" ',
        'stroke="#0f172a" stroke-width="1.6"/>',
        '<rect x="78" y="21" width="19" height="7" fill="#334155" ',
        'stroke="#0f172a" stroke-width="1.4"/>',
        '<rect x="20" y="28" width="135" height="6" fill="#0f172a"/>',
        '<line x1="24" y1="19" x2="151" y2="19" stroke="#eab308" stroke-width="1.5"/>',
        '<line x1="24" y1="19" x2="24" y2="28" stroke="#eab308" stroke-width="1.5"/>',
        '<line x1="151" y1="19" x2="151" y2="28" stroke="#eab308" stroke-width="1.5"/>',
        '<rect x="26" y="34" width="123" height="15" fill="#334155" ',
        'stroke="#0f172a" stroke-width="1.8"/>',
        '<path d="M32 34 Q 52 27, 72 34 T 112 34 T 144 34 L 144 43 L 32 43 Z" ',
        f'fill="{froth_color}" stroke="#0f172a" stroke-width="1"/>',
        '<path d="M34 49 L141 49 L141 96 L118 118 L57 118 L34 96 Z" ',
        f'fill="{color_main}" stroke="#0f172a" stroke-width="2"/>',
        '<line x1="87.5" y1="28" x2="87.5" y2="96" stroke="#0f172a" stroke-width="3.5"/>',
        '<rect x="69" y="84" width="37" height="16" rx="2" fill="#475569" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<circle cx="62" cy="74" r="2.2" fill="#ffffff" opacity="0.85"/>',
        '<circle cx="113" cy="72" r="2.2" fill="#ffffff" opacity="0.85"/>',
        '<circle cx="68" cy="60" r="2.5" fill="#ffffff" opacity="0.85"/>',
        '<circle cx="107" cy="58" r="2.5" fill="#ffffff" opacity="0.85"/>',
        '<rect x="40" y="96" width="8" height="32" fill="#0f172a"/>',
        '<rect x="127" y="96" width="8" height="32" fill="#0f172a"/>',
        '<line x1="28" y1="128" x2="147" y2="128" stroke="#0f172a" stroke-width="3"/>',
        "</svg>",
    ])


def svg_tolva():
    return "".join([
        '<svg width="165" height="115" viewBox="0 0 180 125" ',
        'xmlns="http://www.w3.org/2000/svg">',
        '<polygon points="36,24 65,6 115,6 144,24" fill="#57534e" ',
        'stroke="#1c1917" stroke-width="1.5"/>',
        '<polygon points="28,24 152,24 128,74 52,74" fill="#64748b" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<rect x="24" y="21" width="132" height="5" fill="#1e293b"/>',
        '<rect x="58" y="74" width="64" height="14" fill="#334155" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="14" y="92" width="152" height="18" rx="9" fill="#1e293b" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<circle cx="24" cy="101" r="6.5" fill="#eab308"/>',
        '<circle cx="156" cy="101" r="6.5" fill="#eab308"/>',
        '<line x1="32" y1="110" x2="32" y2="122" stroke="#0f172a" stroke-width="3"/>',
        '<line x1="148" y1="110" x2="148" y2="122" stroke="#0f172a" stroke-width="3"/>',
        '<line x1="20" y1="122" x2="160" y2="122" stroke="#0f172a" stroke-width="2.5"/>',
        "</svg>",
    ])


def svg_molino():
    return "".join([
        '<svg width="195" height="118" viewBox="0 0 210 130" ',
        'xmlns="http://www.w3.org/2000/svg">',
        '<polygon points="8,36 28,36 28,66 14,66" fill="#475569" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="26" y="48" width="16" height="24" fill="#94a3b8" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="22" y="72" width="24" height="38" fill="#1e293b" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<polygon points="42,40 56,22 56,98 42,80" fill="#475569" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<rect x="56" y="22" width="96" height="76" fill="#94a3b8" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<rect x="132" y="16" width="12" height="88" rx="2" fill="#eab308" ',
        'stroke="#854d0e" stroke-width="1.8"/>',
        '<rect x="128" y="88" width="20" height="22" fill="#ca8a04" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<polygon points="152,22 166,40 166,80 152,98" fill="#475569" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<rect x="166" y="48" width="16" height="24" fill="#94a3b8" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="182" y="45" width="18" height="30" rx="2" fill="#475569" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="162" y="72" width="24" height="38" fill="#1e293b" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="14" y="110" width="182" height="12" fill="#0f172a"/>',
        "</svg>",
    ])


def svg_acondicionador():
    return "".join([
        '<svg width="155" height="118" viewBox="0 0 165 135" ',
        'xmlns="http://www.w3.org/2000/svg">',
        '<rect x="69" y="4" width="27" height="16" rx="3" fill="#eab308" ',
        'stroke="#0f172a" stroke-width="1.6"/>',
        '<rect x="74" y="20" width="17" height="8" fill="#334155" ',
        'stroke="#0f172a" stroke-width="1.4"/>',
        '<rect x="26" y="28" width="113" height="6" fill="#1e293b"/>',
        '<rect x="34" y="34" width="97" height="84" fill="#94a3b8" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<rect x="40" y="46" width="85" height="68" fill="#10b981" opacity="0.8"/>',
        '<line x1="82.5" y1="28" x2="82.5" y2="100" stroke="#0f172a" stroke-width="3.5"/>',
        '<polygon points="56,96 82.5,91 109,96 105,103 82.5,98 60,103" ',
        'fill="#eab308" stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="30" y="118" width="105" height="9" fill="#0f172a"/>',
        "</svg>",
    ])


def svg_espesador():
    return "".join([
        '<svg width="168" height="108" viewBox="0 0 180 120" ',
        'xmlns="http://www.w3.org/2000/svg">',
        '<rect x="16" y="18" width="148" height="6" fill="#0f172a"/>',
        '<rect x="78" y="6" width="24" height="12" rx="2" fill="#dc2626" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<path d="M22 24 L158 24 L158 64 L90 92 L22 64 Z" fill="#cbd5e1" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<path d="M25 32 L155 32 L155 62 L90 89 L25 62 Z" fill="#64748b" opacity="0.85"/>',
        '<line x1="90" y1="24" x2="90" y2="85" stroke="#0f172a" stroke-width="3"/>',
        '<rect x="30" y="68" width="7" height="40" fill="#1e293b"/>',
        '<rect x="143" y="68" width="7" height="40" fill="#1e293b"/>',
        '<line x1="18" y1="108" x2="162" y2="108" stroke="#0f172a" stroke-width="3"/>',
        "</svg>",
    ])


def svg_filtro():
    return "".join([
        '<svg width="162" height="100" viewBox="0 0 180 115" ',
        'xmlns="http://www.w3.org/2000/svg">',
        '<rect x="16" y="18" width="18" height="72" fill="#1e293b" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<rect x="146" y="18" width="18" height="72" fill="#1e293b" ',
        'stroke="#0f172a" stroke-width="2"/>',
        '<rect x="16" y="22" width="148" height="8" fill="#475569" ',
        'stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="38" y="30" width="6" height="52" fill="#eab308" stroke="#0f172a"/>',
        '<rect x="46" y="30" width="6" height="52" fill="#ca8a04" stroke="#0f172a"/>',
        '<rect x="54" y="30" width="6" height="52" fill="#eab308" stroke="#0f172a"/>',
        '<rect x="62" y="30" width="6" height="52" fill="#ca8a04" stroke="#0f172a"/>',
        '<rect x="70" y="30" width="6" height="52" fill="#eab308" stroke="#0f172a"/>',
        '<rect x="78" y="30" width="6" height="52" fill="#ca8a04" stroke="#0f172a"/>',
        '<rect x="86" y="30" width="6" height="52" fill="#eab308" stroke="#0f172a"/>',
        '<rect x="94" y="30" width="6" height="52" fill="#ca8a04" stroke="#0f172a"/>',
        '<rect x="102" y="26" width="12" height="58" fill="#334155" stroke="#0f172a"/>',
        '<rect x="114" y="48" width="32" height="14" fill="#94a3b8" stroke="#0f172a"/>',
        '<polygon points="44,96 96,96 106,108 34,108" fill="#b45309" ',
        'stroke="#78350f" stroke-width="1.5"/>',
        "</svg>",
    ])


# ==============================================================================
# TAB 1: FLOWSHEET DE MAQUINARIA DE GRAN MINERIA SIN CAJAS (PFD LIMPIO)
# ==============================================================================
with tab_flow:
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Alimento Mineral", f"{masa_alimento_g:.0f} g", f"Cabeza: {ley_cu_cab:.2f}% Cu")
    k2.metric(
        "Molienda + Cal",
        f"{tiempo_molienda_min} min | {cal_molienda_g:.1f} g Cal",
        f"P80: {p80_actual:.0f} um (-200m: {m200_actual:.1f}%)",
    )
    k3.metric(
        "Rougher (1 Ciclo)",
        f"{masa_conc_ro:.1f} g Conc.",
        f"Ley: {ley_cu_ro:.2f}% Cu | Rec: {rec_ro:.1f}%",
    )
    k4.metric(
        f"Concentrado {c_final['nombre']}",
        f"{c_final['masa_conc']:.2f} g",
        f"Ley Final: {c_final['ley_cu']:.2f}% Cu",
    )
    k5.metric(
        "Enriquecimiento Cu",
        f"{c_final['ley_cu'] / ley_cu_cab:.1f}x Cabeza",
        f"Recup. Global: {c_final['rec_global']:.2f}% Cu",
    )

    c1 = cleaners_dict[1]
    c2 = cleaners_dict[2]
    c3 = cleaners_dict[3]
    c4 = cleaners_dict[4]
    c5 = cleaners_dict[5]
    c6 = cleaners_dict[6]

    ro_svg = svg_tankcell("#ea580c", "#f97316", "#fed7aa")
    cl_blue = svg_tankcell("#2563eb", "#3b82f6", "#dbeafe")
    cl_gold = svg_tankcell("#b45309", "#eab308", "#fef08a")

    ns_xhtml = 'xmlns="http://www.w3.org/1999/xhtml"'

    pfd_html = "".join([
        '<!DOCTYPE html><html><head><meta charset="utf-8"><style>',
        "body { font-family: 'Segoe UI', Arial, sans-serif; ",
        "background: transparent; margin: 0; padding: 4px; }",
        ".pfd-canvas { width: 100%; overflow-x: auto; background: transparent; }",
        ".eq-unit { text-align: center; background: transparent; border: none; ",
        "padding: 0; font-size: 11px; line-height: 1.3; }",
        ".eq-name { font-weight: 800; font-size: 11.5px; color: #0f172a; ",
        "text-transform: uppercase; margin-bottom: 2px; }",
        ".eq-params { font-size: 10.8px; color: #1e293b; margin-top: 2px; font-weight: 600; }",
        ".eq-grade { font-weight: 800; font-size: 11.5px; color: #b45309; }",
        ".eq-rec { font-weight: 700; font-size: 10.5px; color: #15803d; }",
        ".stream-lbl { font-size: 10.5px; font-weight: 700;