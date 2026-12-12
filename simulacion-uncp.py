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

st.title("Prueba Batch F.S. — Flotacion de Sulfuros de Cobre (Circuito de 6 Ciclos)")
st.markdown(
    "**Secuencia Experimental:** Alimento ($1000\\text{ g}$) $\\rightarrow$ Molienda ($5', 10', 15'$) + Cal $\\rightarrow$ "
    "Acondicionamiento ($\\text{Z-11} + \\text{MIBC} + \\text{Cal}$) $\\rightarrow$ **Rougher (1 Ciclo)** $\\rightarrow$ "
    "**Cleaner I $\\rightarrow$ Cleaner II $\\rightarrow$ Cleaner III $\\rightarrow$ Cleaner IV $\\rightarrow$ Cleaner V $\\rightarrow$ Cleaner VI**"
)

st.sidebar.header("1. Variables de Molienda y Acondicionamiento")
masa_alimento_g = st.sidebar.number_input("Alimento Mineral Fresco (g)", value=1000.0, step=10.0)
tiempo_molienda_min = st.sidebar.select_slider(
    "Tiempo de Molienda Variable (min):",
    options=[5, 10, 15],
    value=10,
    format_func=lambda t: f"{t} min ({'Grueso' if t==5 else 'Optimo -200m' if t==10 else 'Fino'})"
)
cal_molienda_g = st.sidebar.number_input("Cal en Molienda CaO (g)", value=4.0, step=0.5)

st.sidebar.subheader("Acondicionamiento Previo a Flotacion")
z11_gt = st.sidebar.number_input("Colector Z-11 (g/t)", value=18.0, step=1.0)
mibc_gt = st.sidebar.number_input("Espumante MIBC (g/t)", value=12.0, step=1.0)
cal_acond_g = st.sidebar.number_input("Cal en Acondicionamiento (g)", value=2.0, step=0.5)
ph_pulpa = st.sidebar.slider("pH de Acondicionamiento / Flotacion", 8.0, 12.0, 10.5, 0.1)

st.sidebar.header("2. Visualizacion de Etapas Cleaner (1 a 6)")
ciclo_limpieza_vista = st.sidebar.slider(
    "Etapa de Limpieza (Cleaner) Activa:",
    min_value=1,
    max_value=6,
    value=6,
    format="Cleaner %d"
)

tab_flow, tab_bal, tab_gran, tab_min = st.tabs([
    "1. Flowsheet Prueba Batch F.S. (Maquinaria Industrial)",
    "2. Balances Metalurgicos (Rougher + 6 Ciclos Cleaner)",
    "3. Analisis Granulometrico (5, 10 y 15 min)",
    "4. Caracterizacion Mineralogica (Infografia)"
])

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
masa_conc_ro = 112.0 if tiempo_molienda_min == 10 else (118.0 if tiempo_molienda_min == 5 else 124.0)
ley_cu_ro = (fino_cu_ro / masa_conc_ro) * 100.0

masa_rlv_ro = masa_alimento_g - masa_conc_ro
fino_cu_rlv_ro = fino_cu_alim - fino_cu_ro
ley_cu_rlv_ro = (fino_cu_rlv_ro / masa_rlv_ro) * 100.0

etapas_cleaner_config = [
    {"num": 1, "nombre": "Cleaner I",   "tiempo": "6.0 min", "masa_base": 64.0, "ley_cu_base": 9.65,  "ley_fe": 29.4, "au": 0.68, "ag": 21.5},
    {"num": 2, "nombre": "Cleaner II",  "tiempo": "5.0 min", "masa_base": 43.5, "ley_cu_base": 14.05, "ley_fe": 27.1, "au": 0.92, "ag": 29.8},
    {"num": 3, "nombre": "Cleaner III", "tiempo": "4.0 min", "masa_base": 31.8, "ley_cu_base": 18.95, "ley_fe": 24.5, "au": 1.15, "ag": 37.4},
    {"num": 4, "nombre": "Cleaner IV",  "tiempo": "3.5 min", "masa_base": 25.6, "ley_cu_base": 23.25, "ley_fe": 21.8, "au": 1.32, "ag": 43.2},
    {"num": 5, "nombre": "Cleaner V",   "tiempo": "3.0 min", "masa_base": 22.1, "ley_cu_base": 26.60, "ley_fe": 19.6, "au": 1.46, "ag": 47.9},
    {"num": 6, "nombre": "Cleaner VI",  "tiempo": "2.5 min", "masa_base": 19.8, "ley_cu_base": 29.35, "ley_fe": 17.9, "au": 1.58, "ag": 51.6},
]

resultados_etapas = [
    {
        "Etapa": "Alimento Fresco", "Tiempo": "-", "Peso (g)": round(masa_alimento_g, 2),
        "Ley Cu (%)": round(ley_cu_cab, 2), "Ley Fe (%)": round(ley_fe_cab, 2),
        "Au (g/t)": round(ley_au_cab, 2), "Ag (g/t)": round(ley_ag_cab, 2),
        "Fino Cu (g)": round(fino_cu_alim, 3), "Recup. Global Cu (%)": 100.00,
        "Recup. Etapa Cu (%)": 100.00, "Ratio Enriquecimiento": 1.00
    },
    {
        "Etapa": "Rougher (1 Ciclo)", "Tiempo": "10.0 min", "Peso (g)": round(masa_conc_ro, 2),
        "Ley Cu (%)": round(ley_cu_ro, 2), "Ley Fe (%)": 31.80,
        "Au (g/t)": 0.48, "Ag (g/t)": 14.20,
        "Fino Cu (g)": round(fino_cu_ro, 3), "Recup. Global Cu (%)": round(rec_ro, 2),
        "Recup. Etapa Cu (%)": round(rec_ro, 2), "Ratio Enriquecimiento": round(ley_cu_ro / ley_cu_cab, 2)
    }
]

fino_previo = fino_cu_ro
masa_previa = masa_conc_ro
cleaners_dict = {}

for cfg in etapas_cleaner_config:
    n = cfg["num"]
    ley_cu_c = round(cfg["ley_cu_base"] * (0.96 if tiempo_molienda_min == 5 else 1.00 if tiempo_molienda_min == 10 else 0.985), 2)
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
        "nombre": cfg["nombre"], "tiempo": cfg["tiempo"], "masa_conc": masa_c,
        "ley_cu": ley_cu_c, "ley_fe": cfg["ley_fe"], "au": cfg["au"], "ag": cfg["ag"],
        "fino_cu": fino_cu_c, "rec_global": rec_global_c, "rec_etapa": rec_etapa_c,
        "masa_rlv": masa_rlv_c, "ley_rlv": ley_rlv_c
    }

    resultados_etapas.append({
        "Etapa": cfg["nombre"], "Tiempo": cfg["tiempo"], "Peso (g)": masa_c,
        "Ley Cu (%)": ley_cu_c, "Ley Fe (%)": cfg["ley_fe"], "Au (g/t)": cfg["au"],
        "Ag (g/t)": cfg["ag"], "Fino Cu (g)": round(fino_cu_c, 3),
        "Recup. Global Cu (%)": round(rec_global_c, 2), "Recup. Etapa Cu (%)": round(rec_etapa_c, 2),
        "Ratio Enriquecimiento": round(ley_cu_c / ley_cu_cab, 2)
    })

    fino_previo = fino_cu_c
    masa_previa = masa_c

df_balance_fs = pd.DataFrame(resultados_etapas)
c_final = cleaners_dict[ciclo_limpieza_vista]

# ------------------------------------------------------------------------------
# TAB 1: FLOWSHEET DE MAQUINARIA DE GRAN MINERIA SIN CAJAS (PFD LIMPIO)
# ------------------------------------------------------------------------------
with tab_flow:
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Alimento Mineral", f"{masa_alimento_g:.0f} g", f"Cabeza: {ley_cu_cab:.2f}% Cu")
    k2.metric("Molienda + Cal", f"{tiempo_molienda_min} min | {cal_molienda_g:.1f} g Cal", f"P80: {p80_actual:.0f} um (-200m: {m200_actual:.1f}%)")
    k3.metric("Rougher (1 Ciclo)", f"{masa_conc_ro:.1f} g Conc.", f"Ley: {ley_cu_ro:.2f}% Cu | Rec: {rec_ro:.1f}%")
    k4.metric(f"Concentrado {c_final['nombre']}", f"{c_final['masa_conc']:.2f} g", f"Ley Final: {c_final['ley_cu']:.2f}% Cu")
    k5.metric("Enriquecimiento Cu", f"{c_final['ley_cu']/ley_cu_cab:.1f}x Cabeza", f"Recup. Global: {c_final['rec_global']:.2f}% Cu")

    c1, c2, c3, c4, c5, c6 = cleaners_dict[1], cleaners_dict[2], cleaners_dict[3], cleaners_dict[4], cleaners_dict[5], cleaners_dict[6]

    def tankcell_svg(color_main, color_top, froth_color):
        return (
            '<svg width="150" height="118" viewBox="0 0 175 140" xmlns="http://www.w3.org/2000/svg">'
            f'<rect x="74" y="4" width="27" height="17" rx="3" fill="{color_top}" stroke="#0f172a" stroke-width="1.6"/>'
            '<rect x="78" y="21" width="19" height="7" fill="#334155" stroke="#0f172a" stroke-width="1.4"/>'
            '<rect x="20" y="28" width="135" height="6" fill="#0f172a"/>'
            '<line x1="24" y1="19" x2="151" y2="19" stroke="#eab308" stroke-width="1.5"/>'
            '<line x1="24" y1="19" x2="24" y2="28" stroke="#eab308" stroke-width="1.5"/>'
            '<line x1="151" y1="19" x2="151" y2="28" stroke="#eab308" stroke-width="1.5"/>'
            '<rect x="26" y="34" width="123" height="15" fill="#334155" stroke="#0f172a" stroke-width="1.8"/>'
            f'<path d="M32 34 Q 52 27, 72 34 T 112 34 T 144 34 L 144 43 L 32 43 Z" fill="{froth_color}" stroke="#0f172a" stroke-width="1"/>'
            f'<path d="M34 49 L141 49 L141 96 L118 118 L57 118 L34 96 Z" fill="{color_main}" stroke="#0f172a" stroke-width="2"/>'
            '<line x1="87.5" y1="28" x2="87.5" y2="96" stroke="#0f172a" stroke-width="3.5"/>'
            '<rect x="69" y="84" width="37" height="16" rx="2" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>'
            '<circle cx="62" cy="74" r="2.2" fill="#ffffff" opacity="0.85"/>'
            '<circle cx="113" cy="72" r="2.2" fill="#ffffff" opacity="0.85"/>'
            '<circle cx="68" cy="60" r="2.5" fill="#ffffff" opacity="0.85"/>'
            '<circle cx="107" cy="58" r="2.5" fill="#ffffff" opacity="0.85"/>'
            '<rect x="40" y="96" width="8" height="32" fill="#0f172a"/>'
            '<rect x="127" y="96" width="8" height="32" fill="#0f172a"/>'
            '<line x1="28" y1="128" x2="147" y2="128" stroke="#0f172a" stroke-width="3"/>'
            '</svg>'
        )

    svg_rougher = tankcell_svg("#ea580c", "#f97316", "#fed7aa")
    svg_clean_blue = tankcell_svg("#2563eb", "#3b82f6", "#dbeafe")
    svg_clean_gold = tankcell_svg("#b45309", "#eab308", "#fef08a")

    pfd_parts = [
        '<!DOCTYPE html><html><head><meta charset="utf-8"><style>',
        "body { font-family: 'Segoe UI', Arial, sans-serif; background: transparent; margin: 0; padding: 4px; }",
        ".pfd-canvas { width: 100%; overflow-x: auto; background: transparent; }",
        ".eq-unit { text-align: center; background: transparent; border: none; padding: 0; font-size: 11px; line-height: 1.3; }",
        ".eq-name { font-weight: 800; font-size: 11.5px; color: #0f172a; text-transform: uppercase; margin-bottom: 2px; }",
        ".eq-params { font-size: 10.8px; color: #1e293b; margin-top: 2px; font-weight: 600; }",
        ".eq-grade { font-weight: 800; font-size: 11.5px; color: #b45309; }",
        ".eq-rec { font-weight: 700; font-size: 10.5px; color: #15803d; }",
        ".stream-lbl { font-size: 10.5px; font-weight: 700; fill: #0f172a; }",
        ".reag-lbl { font-size: 10.5px; font-weight: 700; fill: #047857; }",
        "table.clean-table { width: 100%; border-collapse: collapse; font-size: 11.5px; text-align: center; background: transparent; }",
        "table.clean-table th { border-bottom: 2px solid #0f172a; color: #0f172a; padding: 5px 4px; font-weight: 800; }",
        "table.clean-table td { border-bottom: 1px solid #cbd5e1; padding: 4.5px 4px; color: #1e293b; }",
        '</style></head><body><div class="pfd-canvas">',
        '<svg width="1740" height="750" viewBox="0 0 1740 750" xmlns="http://www.w3.org/2000/svg">',
        '<defs>',
        '<marker id="arr-dark" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#1e293b"/></marker>',
        '<marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/></marker>',
        '<marker id="arr-orange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#ea580c"/></marker>',
        '<marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#2563eb"/></marker>',
        '<marker id="arr-gold" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#b45309"/></marker>',
        '<marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/></marker>',
        '</defs>',
        '<text x="15" y="24" font-size="16" font-weight="800" fill="#0f172a">DIAGRAMA DE FLUJO DE PROCESOS (PFD) — PRUEBA BATCH F.S. | CIRCUITO DE FLOTACION DE COBRE (6 CICLOS CLEANER)</text>',
        '<line x1="15" y1="32" x2="1725" y2="32" stroke="#0f172a" stroke-width="1.8"/>',
        '<line x1="345" y1="48" x2="345" y2="95" stroke="#059669" stroke-width="2.5" marker-end="url(#arr-green)"/>',
        f'<text x="345" y="44" text-anchor="middle" class="reag-lbl">+ Cal CaO ({cal_molienda_g:.1f} g) a Molienda</text>',
        '<line x1="605" y1="48" x2="605" y2="95" stroke="#059669" stroke-width="2.5" marker-end="url(#arr-green)"/>',
        f'<text x="605" y="44" text-anchor="middle" class="reag-lbl">Z-11 ({z11_gt:.0f} g/t) + MIBC ({mibc_gt:.0f} g/t) + Cal ({cal_acond_g:.1f} g)</text>',
        '<line x1="185" y1="180" x2="242" y2="180" stroke="#1e293b" stroke-width="3" marker-end="url(#arr-dark)"/>',
        f'<text x="213" y="170" text-anchor="middle" class="stream-lbl">{masa_alimento_g:.0f} g</text>',
        '<line x1="448" y1="180" x2="515" y2="180" stroke="#059669" stroke-width="3" marker-end="url(#arr-green)"/>',
        f'<text x="481" y="170" text-anchor="middle" class="stream-lbl">t={tiempo_molienda_min}\'</text>',
        '<line x1="692" y1="180" x2="765" y2="180" stroke="#ea580c" stroke-width="3" marker-end="url(#arr-orange)"/>',
        f'<text x="728" y="170" text-anchor="middle" class="stream-lbl">pH {ph_pulpa:.1f}</text>',
        '<line x1="862" y1="302" x2="862" y2="365" stroke="#dc2626" stroke-width="3" marker-end="url(#arr-red)"/>',
        f'<text x="870" y="340" class="stream-lbl" fill="#dc2626">Relave Ro: {masa_rlv_ro:.1f} g</text>',
        '<line x1="960" y1="180" x2="1032" y2="180" stroke="#2563eb" stroke-width="3" marker-end="url(#arr-blue)"/>',
        f'<text x="996" y="168" text-anchor="middle" class="stream-lbl" fill="#1d4ed8">Conc Ro</text><text x="996" y="195" text-anchor="middle" class="stream-lbl" fill="#1d4ed8">{ley_cu_ro:.2f}%</text>',
        '<line x1="1218" y1="180" x2="1282" y2="180" stroke="#2563eb" stroke-width="3" marker-end="url(#arr-blue)"/>',
        f'<text x="1250" y="168" text-anchor="middle" class="stream-lbl" fill="#1d4ed8">{c1["ley_cu"]:.2f}%</text>',
        '<line x1="1468" y1="180" x2="1528" y2="180" stroke="#2563eb" stroke-width="3" marker-end="url(#arr-blue)"/>',
        f'<text x="1498" y="168" text-anchor="middle" class="stream-lbl" fill="#1d4ed8">{c2["ley_cu"]:.2f}%</text>',
        '<path d="M 1625 302 L 1625 375 L 1125 375 L 1125 422" fill="none" stroke="#1e40af" stroke-width="3" marker-end="url(#arr-blue)"/>',
        f'<text x="1375" y="367" text-anchor="middle" class="stream-lbl" fill="#1e40af">Concentrado Cleaner III: {c3["masa_conc"]:.2f} g ({c3["ley_cu"]:.2f}% Cu) &rarr; Alimenta Cleaner IV</text>',
        '<line x1="1218" y1="515" x2="1282" y2="515" stroke="#b45309" stroke-width="3" marker-end="url(#arr-gold)"/>',
        f'<text x="1250" y="503" text-anchor="middle" class="stream-lbl" fill="#92400e">{c4["ley_cu"]:.2f}%</text>',
        '<line x1="1468" y1="515" x2="1528" y2="515" stroke="#b45309" stroke-width="3" marker-end="url(#arr-gold)"/>',
        f'<text x="1498" y="503" text-anchor="middle" class="stream-lbl" fill="#92400e">{c5["ley_cu"]:.2f}%</text>',
        '<path d="M 1528 615 L 1465 615" fill="none" stroke="#b45309" stroke-width="3" marker-end="url(#arr-gold)"/>',
        '<line x1="1125" y1="302" x2="1125" y2="342" stroke="#64748b" stroke-width="2" stroke-dasharray="4,3"/>',
        f'<text x="1132" y="335" font-size="9.5" font-weight="600" fill="#475569">Cola Cl-I ({c1["ley_rlv"]:.2f}% Cu)</text>',
        '<line x1="1375" y1="302" x2="1375" y2="342" stroke="#64748b" stroke-width="2" stroke-dasharray="4,3"/>',
        f'<text x="1382" y="335" font-size="9.5" font-weight="600" fill="#475569">Cola Cl-II ({c2["ley_rlv"]:.2f}% Cu)</text>',
        '<foreignObject x="10" y="92" width="175" height="215"><div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">',
        '<div class="eq-name">1. Tolva / Apron Feeder</div>',
        '<svg width="165" height="115" viewBox="0 0 180 125" xmlns="http://www.w3.org/2000/svg">',
        '<polygon points="36,24 65,6 115,6 144,24" fill="#57534e" stroke="#1c1917" stroke-width="1.5"/>',
        '<polygon points="28,24 152,24 128,74 52,74" fill="#64748b" stroke="#0f172a" stroke-width="2"/>',
        '<rect x="24" y="21" width="132" height="5" fill="#1e293b"/>',
        '<rect x="58" y="74" width="64" height="14" fill="#334155" stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="14" y="92" width="152" height="18" rx="9" fill="#1e293b" stroke="#0f172a" stroke-width="2"/>',
        '<circle cx="24" cy="101" r="6.5" fill="#eab308"/><circle cx="156" cy="101" r="6.5" fill="#eab308"/>',
        '<line x1="32" y1="110" x2="32" y2="122" stroke="#0f172a" stroke-width="3"/><line x1="148" y1="110" x2="148" y2="122" stroke="#0f172a" stroke-width="3"/>',
        '<line x1="20" y1="122" x2="160" y2="122" stroke="#0f172a" stroke-width="2.5"/></svg>',
        f'<div class="eq-params">Alimento: {masa_alimento_g:.0f} g</div>',
        f'<div class="eq-grade">Cabeza: {ley_cu_cab:.2f}% Cu | {ley_fe_cab:.2f}% Fe</div></div></foreignObject>',
        '<foreignObject x="242" y="92" width="206" height="215"><div xmlns="http://www.w3.org/1999/xhtml" class="eq-unit">',
        '<div class="eq-name">2. Molino de Bolas + Cal</div>',
        '<svg width="195" height="118" viewBox="0 0 210 130" xmlns="http://www.w3.org/2000/svg">',
        '<polygon points="8,36 28,36 28,66 14,66" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="26" y="48" width="16" height="24" fill="#94a3b8" stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="22" y="72" width="24" height="38" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>',
        '<polygon points="42,40 56,22 56,98 42,80" fill="#475569" stroke="#0f172a" stroke-width="2"/>',
        '<rect x="56" y="22" width="96" height="76" fill="#94a3b8" stroke="#0f172a" stroke-width="2"/>',
        '<rect x="132" y="16" width="12" height="88" rx="2" fill="#eab308" stroke="#854d0e" stroke-width="1.8"/>',
        '<rect x="128" y="88" width="20" height="22" fill="#ca8a04" stroke="#0f172a" stroke-width="1.5"/>',
        '<polygon points="152,22 166,40 166,80 152,98" fill="#475569" stroke="#0f172a" stroke-width="2"/>',
        '<rect x="166" y="48" width="16" height="24" fill="#94a3b8" stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="182" y="45" width="18" height="30" rx="2" fill="#475569" stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="162" y="72" width="24" height="38" fill="#1e293b" stroke="#0f172a" stroke-width="1.5"/>',
        '<rect x="14" y="110" width="182" height="12" fill="#0f172a"/></svg>',
        f'<div class="eq-params">Tiempo: {tiempo_molienda_min} min | Cal: {cal_molienda_g:.1f} g</div>',
        f'<div class="eq-rec">P80: {p80_actual:.0f} um (-200m: {m200_actual:.1f}%)</div></div></foreignObject>',
        '<foreignObject x="515" y="92" width="177" height="215"><div xmlns="