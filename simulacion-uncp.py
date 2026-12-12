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
# FUNCIONES GENERADORAS DE SVG
# ==============================================================================
def svg_tankcell(color_main, color_top, froth_color):
    return f"""
<svg width="150" height="118" viewBox="0 0 175 140" xmlns="http://www.w3.org/2000/svg">
  <rect x="74" y="4" width="27" height="17" rx="3" fill="{color_top}" stroke="#0f172a" stroke-width="1.6"/>
  <rect x="78" y="21" width="19" height="7" fill="#334155" stroke="#0f172a" stroke-width="1.4"/>
  <rect x="20" y="28" width="135" height="6" fill="#0f172a"/>
  <line x1="24" y1="19" x2="151" y2="19" stroke="#eab308" stroke-width="1.5"/>
  <line x1="24" y1="19" x2="24" y2="28" stroke="#eab308" stroke-width="1.5"/>
  <line x1="151" y1="19" x2="151" y2="28" stroke="#eab308" stroke-width="1.5"/>
  <rect x="26" y="34" width="123" height="15" fill="#334155" stroke="#0f172a" stroke-width="1.8"/>
  <path d="M32 34 Q 52 27, 72 34 T 112 34 T 144 34 L 144 43 L 32 43 Z" fill="{froth_color}" stroke="#0f172a" stroke-width="1"/>
  <path d="M34 49 L141 49 L141 96 L118 118 L57 118 L34 96 Z" fill="{color_main}" stroke="#0f172a" stroke-width="2"/>
  <line x1="87.5" y1="28" x2="87.5" y2="96" stroke="#0f172a" stroke-width="3.5"/>
  <rect x="69" y="84" width="37" height="16" rx="2" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>
  <circle cx="62" cy="74" r="2.2" fill="#ffffff" opacity="0.85"/>
  <circle cx="113" cy="72" r="2.2" fill="#ffffff" opacity="0.85"/>
  <circle cx="68" cy="60" r="2.5" fill="#ffffff" opacity="0.85"/>
  <circle cx="107" cy="58" r="2.5" fill="#ffffff" opacity="0.85"/>
  <rect x="40" y="96" width="8" height="32" fill="#0f172a"/>
  <rect x="127" y="96" width="8" height="32" fill="#0f172a"/>
  <line x1="28" y1="128" x2="147" y2="128" stroke="#0f172a" stroke-width="3"/>
</svg>
"""


def svg_tolva():
    return """
<svg width="165" height="115" viewBox="0 0 180 125" xmlns="http://www.w3.org/2000/svg">
  <polygon points="36,24 65,6 115,6 144,24" fill="#57534e" stroke="#1c1917" stroke-width="1.5"/>
  <polygon points="28,24 152,24 128,74 52,74" fill="#64748b" stroke="#0f172a" stroke-width="2"/>
  <rect x="24" y="21" width="132" height="5" fill="#1e293b"/>
  <rect x="58" y="74" width="64" height="14" fill="#334155" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="14" y="92" width="152" height="18" rx="9" fill="#1e293b" stroke="#0f172a" stroke-width="2"/>
  <circle cx="24" cy="101" r="6.5" fill="#eab308"/>
  <circle cx="156" cy="101" r="6.5" fill="#eab308"/>
  <line x1="32" y1="110" x2="32" y2="122" stroke="#0f172a" stroke-width="3"/>
  <line x1="148" y1="110" x2="148" y2="122" stroke="#0f172a" stroke-width="3"/>
  <line x1="20" y1="122" x2="160" y2="122" stroke="#0f172a" stroke-width="2.5"/>
</svg>
"""


def svg_molino():
    return """
<svg width="195" height="118" viewBox="0 0 210 130" xmlns="http://www.w3.org/2000/svg">
  <polygon points="8,36 28,36 28,66 14,66" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="26" y="48" width="16" height="24" fill="#94a3b8" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="22" y="72" width="24" height="38" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>
  <polygon points="42,40 56,22 56,98 42,80" fill="#475569" stroke="#0f172a" stroke-width="2"/>
  <rect x="56" y="22" width="96" height="76" fill="#94a3b8" stroke="#0f172a" stroke-width="2"/>
  <rect x="132" y="16" width="12" height="88" rx="2" fill="#eab308" stroke="#854d0e" stroke-width="1.8"/>
  <rect x="128" y="88" width="20" height="22" fill="#ca8a04" stroke="#0f172a" stroke-width="1.5"/>
  <polygon points="152,22 166,40 166,80 152,98" fill="#475569" stroke="#0f172a" stroke-width="2"/>
  <rect x="166" y="48" width="16" height="24" fill="#94a3b8" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="182" y="45" width="18" height="30" rx="2" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="162" y="72" width="24" height="38" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="14" y="110" width="182" height="12" fill="#0f172a"/>
</svg>
"""


def svg_acondicionador():
    return """
<svg width="155" height="118" viewBox="0 0 165 135" xmlns="http://www.w3.org/2000/svg">
  <rect x="69" y="4" width="27" height="16" rx="3" fill="#eab308" stroke="#0f172a" stroke-width="1.6"/>
  <rect x="74" y="20" width="17" height="8" fill="#334155" stroke="#0f172a" stroke-width="1.4"/>
  <rect x="26" y="28" width="113" height="6" fill="#1e293b"/>
  <rect x="34" y="34" width="97" height="84" fill="#94a3b8" stroke="#0f172a" stroke-width="2"/>
  <rect x="40" y="46" width="85" height="68" fill="#10b981" opacity="0.8"/>
  <line x1="82.5" y1="28" x2="82.5" y2="100" stroke="#0f172a" stroke-width="3.5"/>
  <polygon points="56,96 82.5,91 109,96 105,103 82.5,98 60,103" fill="#eab308" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="30" y="118" width="105" height="9" fill="#0f172a"/>
</svg>
"""


def svg_espesador():
    return """
<svg width="168" height="108" viewBox="0 0 180 120" xmlns="http://www.w3.org/2000/svg">
  <rect x="16" y="18" width="148" height="6" fill="#0f172a"/>
  <rect x="78" y="6" width="24" height="12" rx="2" fill="#dc2626" stroke="#0f172a" stroke-width="1.5"/>
  <path d="M22 24 L158 24 L158 64 L90 92 L22 64 Z" fill="#cbd5e1" stroke="#0f172a" stroke-width="2"/>
  <path d="M25 32 L155 32 L155 62 L90 89 L25 62 Z" fill="#64748b" opacity="0.85"/>
  <line x1="90" y1="24" x2="90" y2="85" stroke="#0f172a" stroke-width="3"/>
  <rect x="30" y="68" width="7" height="40" fill="#1e293b"/>
  <rect x="143" y="68" width="7" height="40" fill="#1e293b"/>
  <line x1="18" y1="108" x2="162" y2="108" stroke="#0f172a" stroke-width="3"/>
</svg>
"""


def svg_filtro():
    return """
<svg width="162" height="100" viewBox="0 0 180 115" xmlns="http://www.w3.org/2000/svg">
  <rect x="16" y="18" width="18" height="72" fill="#1e293b" stroke="#0f172a" stroke-width="2"/>
  <rect x="146" y="18" width="18" height="72" fill="#1e293b" stroke="#0f172a" stroke-width="2"/>
  <rect x="16" y="22" width="148" height="8" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>
  <rect x="38" y="30" width="6" height="52" fill="#eab308" stroke="#0f172a"/>
  <rect x="46" y="30" width="6" height="52" fill="#ca8a04" stroke="#0f172a"/>
  <rect x="54" y="30" width="6" height="52" fill="#eab308" stroke="#0f172a"/>
  <rect x="62" y="30" width="6" height="52" fill="#ca8a04" stroke="#0f172a"/>
  <rect x="70" y="30" width="6" height="52" fill="#eab308" stroke="#0f172a"/>
  <rect x="78" y="30" width="6" height="52" fill="#ca8a04" stroke="#0f172a"/>
  <rect x="86" y="30" width="6" height="52" fill="#eab308" stroke="#0f172a"/>
  <rect x="94" y="30" width="6" height="52" fill="#ca8a04" stroke="#0f172a"/>
  <rect x="102" y="26" width="12" height="58" fill="#334155" stroke="#0f172a"/>
  <rect x="114" y="48" width="32" height="14" fill="#94a3b8" stroke="#0f172a"/>
  <polygon points="44,96 96,96 106,108 34,108" fill="#b45309" stroke="#78350f" stroke-width="1.5"/>
</svg>
"""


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

    pfd_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: transparent; margin: 0; padding: 4px; }}
  .pfd-canvas {{ width: 100%; overflow-x: auto; background: transparent; }}
  .eq-unit {{ text-align: center; background: transparent; border: none; padding: 0; font-size: 11px; line-height: 1.3; }}
  .eq-name {{ font-weight: 800; font-size: 11.5px; color: #0f172a; text-transform: uppercase; margin-bottom: 2px; }}
  .eq-params {{ font-size: 10.8px; color: #1e293b; margin-top: 2px; font-weight: 600; }}
  .eq-grade {{ font-weight: 800; font-size: 11.5px; color: #b45309; }}
  .eq-rec {{ font-weight: 700; font-size: 10.5px; color: #15803d; }}
  .stream-lbl {{ font-size: 10.5px; font-weight: 700; fill: #0f172a; }}
  .reag-lbl {{ font-size: 10.5px; font-weight: 700; fill: #047857; }}
  table.clean-table {{ width: 100%; border-collapse: collapse; font-size: 11.5px; text-align: center; background: transparent; }}
  table.clean-table th {{ border-bottom: 2px solid #0f172a; color: #0f172a; padding: 5px 4px; font-weight: 800; }}
  table.clean-table td {{ border-bottom: 1px solid #cbd5e1; padding: 4.5px 4px; color: #1e293b; }}
</style>
</head>
<body>
<div class="pfd-canvas">
<svg width="1740" height="750" viewBox="0 0 1740 750" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#1e293b"/></marker>
    <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/></marker>
    <marker id="arr-orange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#ea580c"/></marker>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#2563eb"/></marker>
    <marker id="arr-gold" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#b45309"/></marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/></marker>
  </defs>

  <text x="15" y="24" font-size="16" font-weight="800" fill="#0f172a">DIAGRAMA DE FLUJO (PFD) — PRUEBA BATCH F.S. | FLOTACION Cu (6 CICLOS CLEANER)</text>
  <line x1="15" y1="32" x2="1725" y2="32" stroke="#0f172a" stroke-width="1.8"/>

  <line x1="345" y1="48" x2="345" y2="95" stroke="#059669" stroke-width="2.5" marker-end="url(#arr-green)"/>
  <text x="345" y="44" text-anchor="middle" class="reag-lbl">+ Cal CaO ({cal_molienda_g:.1f} g) a Molienda</text>
  <line x1="605" y1="48" x2="605" y2="95" stroke="#059669" stroke-width="2.5" marker-end="url(#arr-green)"/>
  <text x="605" y="44" text-anchor="middle" class="reag-lbl">Z-11 ({z11_gt:.0f} g/t) + MIBC ({mibc_gt:.0f} g/t) + Cal ({cal_acond_g:.1f} g)</text>

  <line x1="185" y1="180" x2="242" y2="180" stroke="#1e293b" stroke-width="3" marker-end="url(#arr-dark)"/>
  <text x="213" y="170" text-anchor="middle" class="stream-lbl">{masa_alimento_g:.0f} g</text>
  <line x1="448" y1="180" x2="515" y2="180" stroke="#059669" stroke-width="3" marker-end="url(#arr-green)"/>
  <text x="481" y="170" text-anchor="middle" class="stream-lbl">t={tiempo_molienda_min}'</text>
  <line x1="692" y1="180" x2="765" y2="180" stroke="#ea580c" stroke-width="3" marker-end="url(#arr-orange)"/>
  <text x="728" y="170" text-anchor="middle" class="stream-lbl">pH {ph_pulpa:.1f}</text>

  <line x1="862" y1="302" x2="862" y2="365" stroke="#dc2626" stroke-width="3" marker-end="url(#arr-red)"/>
  <text x="870" y="340" class="stream-lbl" fill="#dc2626">Relave Ro: {masa_rlv_ro:.1f} g</text>

  <line x1="960" y1="180" x2="1032" y2="180" stroke="#2563eb" stroke-width="3" marker-end="url(#arr-blue)"/>
  <text x="996" y="168" text-anchor="middle" class="stream-lbl" fill="#1d4ed8">Conc Ro</text>
  <text x="996" y="195" text-anchor="middle" class="stream-lbl" fill="#1d4ed8">{ley_cu_ro:.2f}%</text>

  <line x1="1218" y1="180" x2="1282" y2="180" stroke="#2563eb" stroke-width="3" marker-end="url(#arr-blue)"/>
  <text x="1250" y="168" text-anchor="middle" class="stream-lbl" fill="#1d4ed8">{c1['ley_cu']:.2f}%</text>

  <line x1="1468" y1="180" x2="1528" y2="180" stroke="#2563eb" stroke-width="3" marker-end="url(#arr-blue)"/>
  <text x="1498" y="168" text-anchor="middle" class="stream-lbl" fill="#1d4ed8">{c2['ley_cu']:.2f}%</text>

  <path d="M 1625 302 L 1625 375 L 1125 375 L 1125 422" fill="none" stroke="#1e40af" stroke-width="3" marker-end="url(#arr-blue)"/>
  <text x="1375" y="367" text-anchor="middle" class="stream-lbl" fill="#1e40af">Concentrado Cleaner III: {c3['masa_conc']:.2f} g ({c3['ley_cu']:.2f}% Cu) &rarr; Cleaner IV</text>

  <line x1="1218" y1="515" x2="1282" y2="515" stroke="#b45309" stroke-width="3" marker-end="url(#arr-gold)"/>
  <text x="1250" y="503" text-anchor="middle" class="stream-lbl" fill="#92400e">{c4['ley_cu']:.2f}%</text>

  <line x1="1468" y1="515" x2="1528" y2="515" stroke="#b45309" stroke-width="3" marker-end="url(#arr-gold)"/>
  <text x="1498" y="503" text-anchor="middle" class="stream-lbl" fill="#92400e">{c5['ley_cu']:.2f}%</text>

  <path d="M 1528 615 L 1465 615" fill="none" stroke="#b45309" stroke-width="3" marker-end="url(#arr-gold)"/>

  <line x1="1125" y1="302" x2="1125" y2="342" stroke="#64748b" stroke-width="2" stroke-dasharray="4,3"/>
  <text x="1132" y="335" font-size="9.5" font-weight="600" fill="#475569">Cola Cl-I ({c1['ley_rlv']:.2f}% Cu)</text>
  <line x1="1375" y1="302" x2="1375" y2="342" stroke="#64748b" stroke-width="2" stroke-dasharray="4,3"/>
  <text x="1382" y="335" font-size="9.5" font-weight="600" fill="#475569">Cola Cl-II ({c2['ley_rlv']:.2f}% Cu)</text>

  <foreignObject x="10" y="92" width="175" height="215">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name">1. Tolva / Apron Feeder</div>
      {svg_tolva()}
      <div class="eq-params">Alimento: {masa_alimento_g:.0f} g</div>
      <div class="eq-grade">Cabeza: {ley_cu_cab:.2f}% Cu | {ley_fe_cab:.2f}% Fe</div>
    </div>
  </foreignObject>

  <foreignObject x="242" y="92" width="206" height="215">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name">2. Molino de Bolas + Cal</div>
      {svg_molino()}
      <div class="eq-params">Tiempo: {tiempo_molienda_min} min | Cal: {cal_molienda_g:.1f} g</div>
      <div class="eq-rec">P80: {p80_actual:.0f} um (-200m: {m200_actual:.1f}%)</div>
    </div>
  </foreignObject>

  <foreignObject x="515" y="92" width="177" height="215">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name">3. Tanque Acondicionador</div>
      {svg_acondicionador()}
      <div class="eq-params">Z-11: {z11_gt:.0f} g/t | MIBC: {mibc_gt:.0f} g/t</div>
      <div class="eq-rec">Cal: {cal_acond_g:.1f} g | pH {ph_pulpa:.1f}</div>
    </div>
  </foreignObject>

  <foreignObject x="765" y="92" width="195" height="218">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#c2410c;">4. TankCell Rougher (1 Ciclo)</div>
      {ro_svg}
      <div class="eq-params">Conc: {masa_conc_ro:.1f} g ({ley_cu_ro:.2f}% Cu)</div>
      <div class="eq-rec">Recup. Rougher: {rec_ro:.1f}% Cu</div>
    </div>
  </foreignObject>

  <foreignObject x="1032" y="92" width="186" height="218">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#1d4ed8;">5. TankCell Cleaner I</div>
      {cl_blue}
      <div class="eq-params">Peso: {c1['masa_conc']:.2f} g | Rec: {c1['rec_global']:.1f}%</div>
      <div class="eq-grade">Ley Cu: {c1['ley_cu']:.2f} %</div>
    </div>
  </foreignObject>

  <foreignObject x="1282" y="92" width="186" height="218">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#1d4ed8;">6. TankCell Cleaner II</div>
      {cl_blue}
      <div class="eq-params">Peso: {c2['masa_conc']:.2f} g | Rec: {c2['rec_global']:.1f}%</div>
      <div class="eq-grade">Ley Cu: {c2['ley_cu']:.2f} %</div>
    </div>
  </foreignObject>

  <foreignObject x="1528" y="92" width="190" height="218">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#1e40af;">7. TankCell Cleaner III</div>
      {cl_blue}
      <div class="eq-params">Peso: {c3['masa_conc']:.2f} g | Rec: {c3['rec_global']:.1f}%</div>
      <div class="eq-grade">Ley Cu: {c3['ley_cu']:.2f} %</div>
    </div>
  </foreignObject>

  <foreignObject x="765" y="365" width="195" height="185">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#b91c1c;">Espesador Relave Rougher</div>
      {svg_espesador()}
      <div class="eq-params">Relave: {masa_rlv_ro:.2f} g</div>
      <div class="eq-params" style="color:#b91c1c;">Ley Cola: {ley_cu_rlv_ro:.3f}% Cu</div>
    </div>
  </foreignObject>

  <foreignObject x="1032" y="422" width="186" height="218">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#92400e;">8. TankCell Cleaner IV</div>
      {cl_gold}
      <div class="eq-params">Peso: {c4['masa_conc']:.2f} g | Rec: {c4['rec_global']:.1f}%</div>
      <div class="eq-grade">Ley Cu: {c4['ley_cu']:.2f} %</div>
    </div>
  </foreignObject>

  <foreignObject x="1282" y="422" width="186" height="218">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#92400e;">9. TankCell Cleaner V</div>
      {cl_gold}
      <div class="eq-params">Peso: {c5['masa_conc']:.2f} g | Rec: {c5['rec_global']:.1f}%</div>
      <div class="eq-grade">Ley Cu: {c5['ley_cu']:.2f} %</div>
    </div>
  </foreignObject>

  <foreignObject x="1528" y="422" width="190" height="218">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#78350f;">10. TankCell Cleaner VI</div>
      {cl_gold}
      <div class="eq-params">Peso: {c6['masa_conc']:.2f} g | Rec: {c6['rec_global']:.1f}%</div>
      <div class="eq-grade" style="font-size:12.5px;">Ley Final: {c6['ley_cu']:.2f} % Cu</div>
    </div>
  </foreignObject>

  <foreignObject x="1275" y="585" width="190" height="160">
    <div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">
      <div class="eq-name" style="color:#78350f;">11. Filtro Prensa Conc. Cu</div>
      {svg_filtro()}
      <div class="eq-grade">Torta Final: {c6['masa_conc']:.2f} g | {c6['ley_cu']:.2f}% Cu</div>
    </div>
  </foreignObject>

  <foreignObject x="15" y="375" width="715" height="330">
    <div xmlns="http://www.w3.org/1999/xhtml">
      <div style="font-weight:800; font-size:13px; color:#0f172a; margin-bottom:6px;">
        RESUMEN DE ENRIQUECIMIENTO DE COBRE POR CICLO (PRUEBA BATCH F.S.)
      </div>
      <table class="clean-table">
        <thead>
          <tr>
            <th>Etapa</th>
            <th>Peso Conc. (g)</th>
            <th>Ley Cu (%)</th>
            <th>Ley Fe (%)</th>
            <th>Au (g/t)</th>
            <th>Ag (g/t)</th>
            <th>Recup. Global Cu (%)</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td style="font-weight:700;">Rougher (1 Ciclo)</td>
            <td>{masa_conc_ro:.2f}</td>
            <td style="font-weight:700; color:#c2410c;">{ley_cu_ro:.2f} %</td>
            <td>31.80 %</td>
            <td>0.48</td>
            <td>14.20</td>
            <td>{rec_ro:.2f} %</td>
          </tr>
          <tr>
            <td style="font-weight:700;">Cleaner I (Ciclo 1)</td>
            <td>{c1['masa_conc']:.2f}</td>
            <td style="font-weight:700; color:#1d4ed8;">{c1['ley_cu']:.2f} %</td>
            <td>{c1['ley_fe']:.2f} %</td>
            <td>{c1['au']:.2f}</td>
            <td>{c1['ag']:.2f}</td>
            <td>{c1['rec_global']:.2f} %</td>
          </tr>
          <tr>
            <td style="font-weight:700;">Cleaner II (Ciclo 2)</td>
            <td>{c2['masa_conc']:.2f}</td>
            <td style="font-weight:700; color:#1d4ed8;">{c2['ley_cu']:.2f} %</td>
            <td>{c2['ley_fe']:.2f} %</td>
            <td>{c2['au']:.2f}</td>
            <td>{c2['ag']:.2f}</td>
            <td>{c2['rec_global']:.2f} %</td>
          </tr>
          <tr>
            <td style="font-weight:700;">Cleaner III (Ciclo 3)</td>
            <td>{c3['masa_conc']:.2f}</td>
            <td style="font-weight:700; color:#1e40af;">{c3['ley_cu']:.2f} %</td>
            <td>{c3['ley_fe']:.2f} %</td>
            <td>{c3['au']:.2f}</td>
            <td>{c3['ag']:.2f}</td>
            <td>{c3['rec_global']:.2f} %</td>
          </tr>
          <tr>
            <td style="font-weight:700;">Cleaner IV (Ciclo 4)</td>
            <td>{c4['masa_conc']:.2f}</td>
            <td style="font-weight:700; color:#b45309;">{c4['ley_cu']:.2f} %</td>
            <td>{c4['ley_fe']:.2f} %</td>
            <td>{c4['au']:.2f}</td>
            <td>{c4['ag']:.2f}</td>
            <td>{c4['rec_global']:.2f} %</td>
          </tr>
          <tr>
            <td style="font-weight:700;">Cleaner V (Ciclo 5)</td>
            <td>{c5['masa_conc']:.2f}</td>
            <td style="font-weight:700; color:#92400e;">{c5['ley_cu']:.2f} %</td>
            <td>{c5['ley_fe']:.2f} %</td>
            <td>{c5['au']:.2f}</td>
            <td>{c5['ag']:.2f}</td>
            <td>{c5['rec_global']:.2f} %</td>
          </tr>
          <tr>
            <td style="font-weight:800; color:#78350f;">Cleaner VI (Final)</td>
            <td style="font-weight:800;">{c6['masa_conc']:.2f}</td>
            <td style="font-weight:800; color:#78350f; font-size:12.5px;">{c6['ley_cu']:.2f} %</td>
            <td style="font-weight:800;">{c6['ley_fe']:.2f} %</td>
            <td style="font-weight:800;">{c6['au']:.2f}</td>
            <td style="font-weight:800;">{c6['ag']:.2f}</td>
            <td style="font-weight:800;">{c6['rec_global']:.2f} %</td>
          </tr>
        </tbody>
      </table>
    </div>
  </foreignObject>
</svg>
</div>
</body>
</html>"""
    components.html(pfd_html, height=765, scrolling=True)


# ==============================================================================
# TAB 2: BALANCES METALURGICOS Y GRAFICOS DE RECUPERACION Y LEY (6 CICLOS)
# ==============================================================================
with tab_bal:
    st.subheader(
        f"Balance Metalurgico Completo — Prueba Batch F.S. (Molienda {tiempo_molienda_min} min)"
    )
    st.dataframe(
        df_balance_fs.style.format({
            "Peso (g)": "{:.2f}",
            "Ley Cu (%)": "{:.2f}",
            "Ley Fe (%)": "{:.2f}",
            "Au (g/t)": "{:.2f}",
            "Ag (g/t)": "{:.2f}",
            "Fino Cu (g)": "{:.3f}",
            "Recup. Global Cu (%)": "{:.2f}",
            "Recup. Etapa Cu (%)": "{:.2f}",
            "Ratio Enriquecimiento": "{:.2f}",
        })
    )

    df_plot_etapas = df_balance_fs[df_balance_fs["Etapa"] != "Alimento Fresco"]
    col_b1, col_b2 = st.columns(2)

    with col_b1:
        fig_ley_rec = go.Figure()
        fig_ley_rec.add_trace(
            go.Bar(
                x=df_plot_etapas["Etapa"],
                y=df_plot_etapas["Ley Cu (%)"],
                name="Ley Concentrado Cu (%)",
                marker_color="#d97706",
                text=df_plot_etapas["Ley Cu (%)"].apply(lambda v: f"{v:.2f}%"),
                textposition="outside",
            )
        )
        fig_ley_rec.add_trace(
            go.Scatter(
                x=df_plot_etapas["Etapa"],
                y=df_plot_etapas["Recup. Global Cu (%)"],
                name="Recuperacion Global Cu (%)",
                yaxis="y2",
                mode="lines+markers+text",
                text=df_plot_etapas["Recup. Global Cu (%)"].apply(lambda v: f"{v:.1f}%"),
                textposition="top center",
                line=dict(color="#1d4ed8", width=3),
                marker=dict(size=9),
            )
        )
        fig_ley_rec.update_layout(
            title="Curva Ley-Recuperacion por Etapa (Rougher -> Cleaner I a VI)",
            xaxis_title="Etapa de Flotacion",
            yaxis=dict(title="Ley de Cobre (% Cu)", range=[0, 35]),
            yaxis2=dict(
                title="Recuperacion Global Cu (%)",
                overlaying="y",
                side="right",
                range=[60, 105],
            ),
            xaxis_tickangle=-20,
            legend=dict(x=0.01, y=0.99),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_ley_rec)

    with col_b2:
        fig_depresion = go.Figure()
        fig_depresion.add_trace(
            go.Scatter(
                x=df_plot_etapas["Etapa"],
                y=df_plot_etapas["Ley Cu (%)"],
                name="Ley Cu (%)",
                mode="lines+markers",
                line=dict(color="#ca8a04", width=3),
                marker=dict(size=8),
            )
        )
        fig_depresion.add_trace(
            go.Scatter(
                x=df_plot_etapas["Etapa"],
                y=df_plot_etapas["Ley Fe (%)"],
                name="Ley Fe / Pirita (%)",
                mode="lines+markers",
                line=dict(color="#dc2626", width=3, dash="dash"),
                marker=dict(size=8),
            )
        )
        fig_depresion.update_layout(
            title="Selectividad Cu vs. Depresion de Pirita (Fe) por Cal en 6 Ciclos Cleaner",
            xaxis_title="Etapa de Flotacion",
            yaxis_title="Ley en Concentrado (%)",
            yaxis=dict(range=[0, 36]),
            xaxis_tickangle=-20,
            legend=dict(x=0.01, y=0.99),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_depresion)

    col_b3, col_b4 = st.columns(2)
    with col_b3:
        fig_precious = go.Figure()
        fig_precious.add_trace(
            go.Bar(
                x=df_plot_etapas["Etapa"],
                y=df_plot_etapas["Ag (g/t)"],
                name="Plata Ag (g/t)",
                marker_color="#64748b",
                text=df_plot_etapas["Ag (g/t)"].apply(lambda v: f"{v:.1f}"),
                textposition="outside",
            )
        )
        fig_precious.add_trace(
            go.Scatter(
                x=df_plot_etapas["Etapa"],
                y=df_plot_etapas["Au (g/t)"],
                name="Oro Au (g/t)",
                yaxis="y2",
                mode="lines+markers+text",
                text=df_plot_etapas["Au (g/t)"].apply(lambda v: f"{v:.2f}"),
                textposition="top center",
                line=dict(color="#eab308", width=3),
                marker=dict(size=8),
            )
        )
        fig_precious.update_layout(
            title="Enriquecimiento de Subproductos Valiosos (Au y Ag) en Etapas Cleaner",
            yaxis=dict(title="Ley Ag (g/t)", range=[0, 62]),
            yaxis2=dict(title="Ley Au (g/t)", overlaying="y", side="right", range=[0, 2.0]),
            xaxis_tickangle=-20,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_precious)

    with col_b4:
        fig_masa = px.bar(
            df_plot_etapas,
            x="Etapa",
            y="Peso (g)",
            text_auto=".2f",
            title="Reduccion de Masa de Concentrado (g) por Etapa de Limpieza",
            color="Ley Cu (%)",
            color_continuous_scale="YlOrBr",
        )
        fig_masa.update_layout(
            xaxis_tickangle=-20,
            yaxis_title="Peso Concentrado (g)",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_masa)


# ==============================================================================
# TAB 3: ANALISIS GRANULOMETRICO (VARIABLES DE MOLIENDA: 5, 10 Y 15 MINUTOS)
# ==============================================================================
with tab_gran:
    st.subheader("Analisis Granulometrico Comparativo (Molienda a 5, 10 y 15 Minutos)")
    st.markdown(
        "Evaluacion del perfil granulometrico del alimento molido (`1000 g` + Cal) "
        "para determinar el grado de liberacion optimo previo al acondicionamiento."
    )

    mallas_df = pd.DataFrame({
        "Malla Tyler": ["+65 m", "+100 m", "+150 m", "+200 m", "+270 m", "+325 m", "-325 m (Fondo)"],
        "Abertura (um)": [212, 150, 106, 75, 53, 45, 25],
        "Pasante Acum. 5 min (%)": [94.2, 81.5, 63.0, 48.5, 36.2, 29.8, 18.0],
        "Pasante Acum. 10 min (%)": [99.1, 94.8, 83.5, 66.8, 52.4, 44.1, 28.5],
        "Pasante Acum. 15 min (%)": [100.0, 98.9, 93.2, 81.4, 68.5, 59.3, 41.2],
    })

    col_g1, col_g2 = st.columns([1.15, 1.35])
    with col_g1:
        st.markdown("**Tabla de Distribucion Granulometrica Acumulada (% Pasante)**")
        st.dataframe(
            mallas_df.style.format({
                "Pasante Acum. 5 min (%)": "{:.1f}",
                "Pasante Acum. 10 min (%)": "{:.1f}",
                "Pasante Acum. 15 min (%)": "{:.1f}",
            })
        )
        resumen_p80 = pd.DataFrame({
            "Tiempo Molienda": ["5 minutos", "10 minutos (Optimo)", "15 minutos"],
            "P80 (um)": [148.0, 96.0, 68.0],
            "% Pasante Malla 200 (-75 um)": [48.5, 66.8, 81.4],
            "Estado Metalurgico": [
                "Sub-molienda (mixtos gruesos)",
                "Liberacion optima Calcopirita/Pirita",
                "Riesgo de lamas finas (-325m)",
            ],
        })
        st.table(resumen_p80)

    with col_g2:
        fig_gran = go.Figure()
        fig_gran.add_trace(
            go.Scatter(
                x=mallas_df["Abertura (um)"],
                y=mallas_df["Pasante Acum. 5 min (%)"],
                mode="lines+markers",
                name="Molienda 5 min (P80 = 148 um)",
                line=dict(color="#f97316", width=3),
                marker=dict(size=8),
            )
        )
        fig_gran.add_trace(
            go.Scatter(
                x=mallas_df["Abertura (um)"],
                y=mallas_df["Pasante Acum. 10 min (%)"],
                mode="lines+markers",
                name="Molienda 10 min (P80 = 96 um - Optimo)",
                line=dict(color="#16a34a", width=3.5),
                marker=dict(size=9),
            )
        )
        fig_gran.add_trace(
            go.Scatter(
                x=mallas_df["Abertura (um)"],
                y=mallas_df["Pasante Acum. 15 min (%)"],
                mode="lines+markers",
                name="Molienda 15 min (P80 = 68 um)",
                line=dict(color="#2563eb", width=3),
                marker=dict(size=8),
            )
        )
        fig_gran.add_hline(
            y=80,
            line_dash="dash",
            line_color="#dc2626",
            annotation_text="Linea P80 (80% Pasante)",
        )
        fig_gran.add_vline(
            x=75,
            line_dash="dot",
            line_color="#475569",
            annotation_text="Malla 200 (75 um)",
        )
        fig_gran.update_xaxes(
            type="log",
            title="Abertura de Tamiz (micras, escala logaritmica)",
            autorange="reversed",
        )
        fig_gran.update_yaxes(title="% Acumulado Pasante", range=[0, 105])
        fig_gran.update_layout(
            title="Curvas Granulometricas Gaudin-Schuhmann / Rosin-Rammler (5, 10 y 15 min)",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_gran)


# ==============================================================================
# TAB 4: CARACTERIZACION MINERALOGICA (INFOGRAFIA LIMPIA SIN CAJAS)
# ==============================================================================
with tab_min:
    st.subheader("Infografia de Caracterizacion Mineralogica de la Mena")
    infografia_html = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { font-family: 'Segoe UI', Arial, sans-serif; background: transparent; margin: 0; padding: 8px; }
  .info-header { border-bottom: 2.5px solid #0f172a; padding-bottom: 8px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: baseline; }
  .info-grid { display: grid; grid-template-columns: 1fr 290px 1fr; gap: 24px; align-items: center; }
  .side-col { display: flex; flex-direction: column; gap: 18px; }
  .min-item { border-left: 4px solid #2563eb; padding-left: 12px; background: transparent; }
  .min-item h4 { margin: 0 0 4px 0; font-size: 13.5px; color: #0f172a; display: flex; justify-content: space-between; }
  .min-item p { margin: 2px 0; font-size: 12px; color: #334155; line-height: 1.4; }
  .pct-val { font-weight: 800; color: #1e40af; font-size: 12px; }
  .center-hub { text-align: center; background: transparent; }
  .center-specs { margin-top: 8px; font-size: 11.8px; text-align: left; }
  .center-specs div { display: flex; justify-content: space-between; padding: 3px 0; border-bottom: 1px solid #cbd5e1; }
  .bottom-notes { margin-top: 22px; padding-top: 12px; border-top: 1.5px solid #cbd5e1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; font-size: 11.8px; color: #1e293b; }
</style>
</head>
<body>
  <div class="info-header">
    <div>
      <div style="font-size:16px; font-weight:800; color:#0f172a;">CARACTERIZACION MINERALOGICA Y TEXTURAL — PRUEBA BATCH F.S.</div>
      <div style="font-size:12px; color:#475569;">Especies Sulfuradas de Cobre, Sulfuros de Hierro y Ganga Silicatada</div>
    </div>
    <div style="font-weight:800; color:#b45309; font-size:12.5px;">Mena Porfiritica / Polimetalica de Cu</div>
  </div>

  <div class="info-grid">
    <div class="side-col">
      <div class="min-item" style="border-left-color:#eab308;">
        <h4><span>1. Calcopirita (CuFeS2) — Mena Principal</span> <span class="pct-val" style="color:#b45309;">~1.65 % Modal</span></h4>
        <p><b>Aporte de Cobre:</b> Representa el <b>82.4% del Cu total</b> de cabeza.</p>
        <p><b>Comportamiento:</b> Alta flotabilidad con <b>Z-11</b> a pH 10.5.</p>
      </div>
      <div class="min-item" style="border-left-color:#7e22ce;">
        <h4><span>2. Bornita (Cu5FeS4) y Covelita (CuS)</span> <span class="pct-val" style="color:#6b21a8;">~0.22 % Modal</span></h4>
        <p><b>Aporte de Cobre:</b> Aportan el <b>14.8% del Cu total</b> (supergeno).</p>
        <p><b>Asociacion:</b> Elevan la ley del concentrado en <b>Cleaner I - VI</b>.</p>
      </div>
      <div class="min-item" style="border-left-color:#0284c7;">
        <h4><span>3. Enargita / Tenantita + Au-Ag</span> <span class="pct-val" style="color:#0369a1;">~0.05 % Modal</span></h4>
        <p><b>Preciosos:</b> Plata (<b>2.16 g/t</b>) y Oro (<b>0.15 g/t</b>) en cabeza.</p>
        <p><b>Recuperacion:</b> Alcanzan <b>1.58 g/t Au</b> y <b>51.6 g/t Ag</b>.</p>
      </div>
    </div>

    <div class="center-hub">
      <svg width="245" height="245" viewBox="0 0 270 270" xmlns="http://www.w3.org/2000/svg">
        <circle cx="135" cy="130" r="118" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5,5"/>
        <polygon points="48,182 65,105 118,62 182,78 214,132 195,192 115,206" fill="#475569" stroke="#0f172a" stroke-width="3.5"/>
        <polygon points="95,112 128,94 146,125 112,138" fill="#eab308" stroke="#854d0e" stroke-width="2"/>
        <polygon points="148,145 176,136 184,162 154,168" fill="#eab308" stroke="#854d0e" stroke-width="2"/>
        <polygon points="78,152 104,144 112,172 82,178" fill="#7e22ce" stroke="#4c1d95" stroke-width="2"/>
        <rect x="148" y="96" width="22" height="22" transform="rotate(14 159 107)" fill="#fef08a" stroke="#ca8a04" stroke-width="2"/>
        <polygon points="118,162 136,152 145,182 122,188" fill="#ffffff" opacity="0.9" stroke="#94a3b8" stroke-width="1.5"/>
        <text x="135" y="232" text-anchor="middle" font-size="12.5" font-weight="800" fill="#0f172a">MENA SULFURADA DE COBRE</text>
        <text x="135" y="248" text-anchor="middle" font-size="11" font-weight="600" fill="#475569">Cabeza: 0.69% Cu | 5.30% Fe | Au-Ag</text>
      </svg>
      <div class="center-specs">
        <div><span><b>Gravedad Especifica:</b></span><span>2.84 g/cm3</span></div>
        <div><span><b>Indice de Trabajo (BWi):</b></span><span>14.2 kWh/t</span></div>
        <div><span><b>Tamano Liberacion:</b></span><span>P80 = 96 um (10 min)</span></div>
        <div><span><b>Grado Liberacion Cu:</b></span><span>86.5 % libre en -200m</span></div>
        <div><span><b>Regulador de pH:</b></span><span>Cal CaO (pH 10.5)</span></div>
      </div>
    </div>

    <div class="side-col">
      <div class="min-item" style="border-left-color:#dc2626;">
        <h4><span>4. Pirita (FeS2) — Sulfuro de Hierro</span> <span class="pct-val" style="color:#b91c1c;">~9.85 % Modal</span></h4>
        <p><b>Impacto:</b> Principal diluyente de hierro (5.30% Fe en cabeza).</p>
        <p><b>Control:</b> Deprimida con <b>Cal</b> (pH 10.5) y rechazada en Cleaners.</p>
      </div>
      <div class="min-item" style="border-left-color:#475569;">
        <h4><span>5. Cuarzo (SiO2) y Feldespatos</span> <span class="pct-val" style="color:#334155;">~64.5 % Modal</span></h4>
        <p><b>Matriz Silicatada:</b> Requiere <b>10 min de molienda</b> para liberar.</p>
        <p><b>Descarte:</b> Se elimina en el <b>Relave Rougher</b> (888 g).</p>
      </div>
      <div class="min-item" style="border-left-color:#059669;">
        <h4><span>6. Sericita, Clorita y Arcillas</span> <span class="pct-val" style="color:#047857;">~23.7 % Modal</span></h4>
        <p><b>Efecto en Pulpa:</b> Generan lamas si la molienda excede <b>15 min</b>.</p>
        <p><b>Mitigacion:</b> Los <b>6 ciclos Cleaner</b> lavan el arrastre mecanico.</p>
      </div>
    </div>
  </div>

  <div class="bottom-notes">
    <div><b>1. Amarre Textural (Molienda 5, 10, 15 min):</b><br/>A <b>10 min</b> (P80 = 96 um) se logra la liberacion optima sin sobremolienda.</div>
    <div><b>2. Accion Selectiva de Reactivos:</b><br/>La <b>Cal</b> pasiva la pirita mientras <b>Z-11</b> y <b>MIBC</b> flotan el cobre.</div>
    <div><b>3. Justificacion de los 6 Ciclos Cleaner:</b><br/>Escalan la ley desde <b>5.69% Cu</b> (Rougher) hasta <b>29.35% Cu</b> final.</div>
  </div>
</body>
</html>"""
    components.html(infografia_html, height=710, scrolling=True)
