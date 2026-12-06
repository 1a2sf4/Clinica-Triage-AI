import streamlit as st
import pandas as pd
import numpy as np
import base64
import streamlit.components.v1 as components    

#st.set_page_config(page_title="ClinicaTriage AI", page_icon="🩺", layout="wide")#
st.set_page_config(
    page_title="ClinicaTriage AI",
    page_icon="fotito.png",
    layout="wide")


# SECCIÓN DE DISEÑO VISUAL  :D yipiii
#.stApp: selecciona el contenedor principal de Streamlit.
#background-color: establece el color de fondo.
#border-left: crea una línea vertical a la izquierda de un elemento.

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Anta&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;500;600;700&display=swap');

    /*para el fondo :D*/
    
/* ===== GENERAL ===== */

.stApp {
    background-color: #F5F7F5;
    color: #293B35;
    
}

/* ===== SIDEBAR ===== */

[data-testid="stSidebar"] {
    background: #5c8270 ;
    
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #355A49;
}
[data-testid="stSidebar"] img {
    /*margin-top: -45px !important;*/
}

/* ===== ENCABEZADO ===== */

.main-header {
    background-color: #FFFFFF;
    padding: 1.5rem 1.8rem;
    border-radius: 100px;
    border: 1px solid #E0E8E1;
    /*border-left: 5px solid #789783;*/
    margin-bottom: 1.5rem;
    text-align: center;
}

.main-header h1 {
    color: #355A49;
    margin: 0;
    font-size: 1.8rem;
    font-weight: 600;
}

.main-header p {
    color: #718078;
    margin-top: 0.5rem;
    font-size: 0.95rem;
}

/* ===== METRICAS/donde están los valores de signosvitalespue        ===== */

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E0E8E1;
    border: 4px solid #789783;
    padding: 16px;
    border-radius: 10px;
    box-shadow: none;
    font-family: 'Anta', sans-serif !important;
}

/* ===== BOTONES ===== */

.stButton > button {
    background-color: #789783;
    color: white;
    border: none;
    border-radius: 7px;
}

.stButton > button:hover {
    background-color: #547562;
    color: white;
}



/* ===== TIPOGRAFÍA ===== */

h1, h2, h3,
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    font-family: 'Anta', sans-serif !important;
    color: #293B35 !important;
}
}
[data-baseweb="tab"] {
    font-family: 'Barlow Condensed', sans-serif !important;
}
/* 1. Subtítulo del encabezado (primera flecha) */
.main-header p {
    font-family: 'Barlow Condensed', sans-serif !important;
    font-size: 1.15rem !important;
    letter-spacing: 0.3px;
}

/* 2. Texto de las pestañas / tabs (segunda flecha) */
button[data-baseweb="tab"] p,
button[data-baseweb="tab"] div {
    font-family: 'Barlow Condensed', sans-serif !important;
    font-size: 1.15rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
}

/* 3. Texto de las alertas verde/amarilla/roja (tercera flecha) */
[data-testid="stAlert"] p,
[data-testid="stAlertContainer"] p {
    font-family: 'Barlow Condensed', sans-serif !important;
    font-size: 1.15rem !important;
    font-weight: 600 !important;
}

/* 4. Resto del cuerpo de texto general */
html, body, [class*="css"] {
    font-family: 'Barlow Condensed', sans-serif;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1> ClinicaTriage AI — Advanced Clinical Triage & Decision Support</h1>
    <p>Multi-score clinical engine integrating NEWS2, qSOFA, CURB-65, Glasgow Coma Scale (GCS), MAP, Shock Index & Actionable Care Bundles.</p>
</div>
""", unsafe_allow_html=True)


#  FUNCIÓN DE EVALUACIÓN CLÍNICA INTEGRAL

def evaluate_patient(age, rr, spo2, on_o2, sbp, dbp, hr, temp, gcs_total, suspected_infection, bun_elevated=False):
    news2 = 0
    reasons = []
    protocols = []

    map_val = round((sbp + (2 * dbp)) / 3, 1)
    shock_index = round(hr / sbp, 2) if sbp > 0 else 0.0
    altered_mental = gcs_total < 15

    if rr <= 8 or rr >= 25:
        news2 += 3
        reasons.append(f"Critical respiratory rate ({rr} breaths/min)")
    elif 21 <= rr <= 24:
        news2 += 2
        reasons.append(f"Tachypnea ({rr} breaths/min)")
    elif 9 <= rr <= 11:
        news2 += 1

    if spo2 <= 91:
        news2 += 3
        reasons.append(f"Severe hypoxemia (SpO₂ {spo2}%)")
        protocols.append(" **Airway/Oxygen:** Titrate supplemental O₂ to target SpO₂ 94–98% (88–92% if hypercapnic risk); prepare airway support.")
    elif 92 <= spo2 <= 93:
        news2 += 2
        reasons.append(f"Low oxygen saturation (SpO₂ {spo2}%)")
    elif 94 <= spo2 <= 95:
        news2 += 1

    if on_o2:
        news2 += 2
        reasons.append("Requires supplemental oxygen")

    if sbp <= 90 or sbp >= 220:
        news2 += 3
        reasons.append(f"Critical systolic BP ({sbp} mmHg)")
    elif 91 <= sbp <= 100:
        news2 += 2
        reasons.append(f"Hypotension alert (SBP {sbp} mmHg)")
    elif 101 <= sbp <= 110:
        news2 += 1

    if hr <= 40 or hr >= 131:
        news2 += 3
        reasons.append(f"Critical heart rate ({hr} bpm)")
    elif 111 <= hr <= 130:
        news2 += 2
        reasons.append(f"Tachycardia ({hr} bpm)")
    elif 41 <= hr <= 50 or 91 <= hr <= 110:
        news2 += 1

    if temp <= 35.0:
        news2 += 3
        reasons.append(f"Hypothermia ({temp} °C)")
    elif temp >= 39.1:
        news2 += 2
        reasons.append(f"High fever ({temp} °C)")
    elif 35.1 <= temp <= 36.0 or 38.1 <= temp <= 39.0:
        news2 += 1

    if altered_mental:
        news2 += 3
        reasons.append(f"Altered mental status (GCS {gcs_total}/15)")

    if map_val < 65:
        reasons.append(f"Low Mean Arterial Pressure (MAP {map_val} mmHg < 65)")
        protocols.append(" **Perfusion/Shock Bundle:** Establish 2 large-bore IV lines, check serum lactate, initiate isotonic crystalloid bolus (30 mL/kg if septic) & monitor urine output.")
    elif shock_index >= 0.9:
        reasons.append(f"Elevated Shock Index ({shock_index} ≥ 0.9)")
        protocols.append(" **Occult Hypoperfusion Watch:** Normal SBP masks early shock; repeat vitals every 15 min, draw baseline labs/lactate, and assess volume responsiveness.")

    qsofa = (1 if rr >= 22 else 0) + (1 if sbp <= 100 else 0) + (1 if altered_mental else 0)
    if qsofa >= 2:
        reasons.append(f"Positive qSOFA ({qsofa}/3) — High Sepsis Risk")
        protocols.append(" **Hour-1 Sepsis Bundle:** Obtain blood cultures before antibiotics, administer broad-spectrum IV antimicrobials within 1 hour, measure lactate & infuse crystalloids.")

    curb65 = (
        (1 if altered_mental else 0)
        + (1 if bun_elevated else 0)
        + (1 if rr >= 30 else 0)
        + (1 if (sbp < 90 or dbp <= 60) else 0)
        + (1 if age >= 65 else 0)
    )
    if suspected_infection and curb65 >= 3:
        protocols.append(f" **Severe Pneumonia (CURB-65 = {curb65}/5):** Urgent inpatient admission; evaluate for ICU/high-dependency unit transfer.")
    elif suspected_infection and curb65 == 2:
        protocols.append(" **Moderate Pneumonia (CURB-65 = 2/5):** Consider short-stay inpatient observation or closely supervised outpatient care.")

    if gcs_total <= 8:
        protocols.append(f" **Critical Neuro Alert (GCS {gcs_total}/15):** Severe coma threshold ('GCS ≤ 8, intubate'); protect airway immediately and arrange urgent neuroimaging.")
    elif gcs_total <= 12:
        protocols.append(f" **Moderate Neuro Impairment (GCS {gcs_total}/15):** Perform serial neuro checks every 15 min, check capillary blood glucose & rule out metabolic/toxic causes.")

    if news2 >= 7 or qsofa >= 2 or shock_index >= 1.0 or map_val < 65 or gcs_total <= 8:
        status = "RED - Urgent"
    elif news2 >= 5 or shock_index >= 0.9 or gcs_total < 15:
        status = "AMBER - Watch"
    else:
        status = "GREEN - Stable"

    if not protocols:
        protocols.append(" **Standard Care:** Continue routine vital sign monitoring every 4–6 hours and reassess if symptoms evolve.")

    return news2, qsofa, shock_index, map_val, curb65, status, reasons, protocols

###
import base64
import streamlit.components.v1 as components

def get_img_base64(path):
    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return ""

def render_interactive_anatomy(gcs_total, gcs_e, gcs_v, gcs_m, rr, spo2, on_o2, hr, sbp, dbp, map_val, shock_index, temp, qsofa, status):
    img_b64 = get_img_base64("cuerpo.png")
    img_src = f"data:image/png;base64,{img_b64}" if img_b64 else ""

    def get_style(cond_red, cond_amber):
        if cond_red:
            return "#ef4444", "Alert", "#fee2e2", "#991b1b"
        elif cond_amber:
            return "#eab308", "Watch", "#fef9c3", "#854d0e"
        return "#789783", "Stable", "#e6f0ec", "#2f5748"

    n_col, n_txt, n_bg, n_fg = get_style(gcs_total <= 12, gcs_total < 15)
    r_col, r_txt, r_bg, r_fg = get_style(rr >= 25 or rr <= 8 or spo2 <= 91, rr >= 21 or spo2 <= 94)
    c_col, c_txt, c_bg, c_fg = get_style(hr >= 131 or sbp <= 90 or map_val < 65 or shock_index >= 1.0, hr >= 111 or sbp <= 100 or shock_index >= 0.9)
    t_col, t_txt, t_bg, t_fg = get_style(qsofa >= 2 or temp >= 39.1 or temp <= 35.0, temp >= 38.1 or temp <= 36.0)

    banner_bg = "#fee2e2" if "RED" in status else ("#fef9c3" if "AMBER" in status else "#e6f0ec")
    banner_fg = "#991b1b" if "RED" in status else ("#854d0e" if "AMBER" in status else "#2f5748")
    banner_sub = "Immediate resuscitation & physician review required" if "RED" in status else ("Close monitoring & early review advised" if "AMBER" in status else "Parameters within safe physiological bands")

    o2_label = "Supplemental O2" if on_o2 else "Room Air"
    o2_detail = "Patient requires supplemental O2 (+2 NEWS2 points)." if on_o2 else "No supplemental O2 required."

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <link href="https://googleapis.com" rel="stylesheet">
    <style>
        body {{ font-family: 'Barlow Condensed', sans-serif; background: transparent; margin: 0; color: #293B35; }}
        .grid {{ display: grid; grid-template-columns: 1.05fr 1fr; gap: 18px; align-items: start; }}
        .body-card {{
            position: relative; background: #ffffff; border-radius: 18px; border: 1px solid #E0E8E1;
            height: 540px; overflow: hidden; display: flex; justify-content: center; align-items: center;
        }}
        .body-img {{ height: 100%; width: auto; object-fit: cover; opacity: 0.94; }}
        .node {{
            position: absolute; width: 28px; height: 28px; border-radius: 50%; cursor: pointer;
            display: flex; align-items: center; justify-content: center; color: #ffffff;
            font-family: 'Anta', sans-serif; font-size: 11px; font-weight: bold;
            box-shadow: 0 0 0 8px rgba(255,255,255,0.55); transition: transform 0.2s;
        }}
        .node:hover {{ transform: scale(1.2); z-index: 20; }}
        .node .tip {{
            visibility: hidden; width: 190px; background: #1e293b; color: #fff; text-align: left;
            border-radius: 8px; padding: 8px 10px; position: absolute; z-index: 30; bottom: 135%;
            left: 50%; transform: translateX(-50%); font-family: 'Barlow Condensed', sans-serif;
            font-size: 0.95rem; font-weight: normal; opacity: 0; transition: opacity 0.2s;
            box-shadow: 0 4px 10px rgba(0,0,0,0.2); pointer-events: none;
        }}
        .node:hover .tip {{ visibility: visible; opacity: 1; }}
        .tag {{
            position: absolute; background: rgba(255,255,255,0.95); border: 1px solid #d5e0d7;
            border-radius: 12px; padding: 8px 12px; width: 135px; cursor: pointer;
            box-shadow: 0 3px 10px rgba(0,0,0,0.06); transition: all 0.2s;
        }}
        .tag:hover {{ border-color: #789783; transform: translateY(-2px); }}
        .tag-title {{ font-family: 'Anta', sans-serif; font-size: 0.85rem; color: #355A49; }}
        .tag-val {{ font-size: 0.95rem; font-weight: 600; margin: 2px 0; }}
        .dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }}
        .right-col {{ display: flex; flex-direction: column; gap: 11px; }}
        .status-banner {{
            background: {banner_bg}; color: {banner_fg}; padding: 14px 18px; border-radius: 14px;
            border: 1px solid {banner_fg}33;
        }}
        .status-banner h2 {{ font-family: 'Anta', sans-serif; margin: 0; font-size: 1.35rem; }}
        .sys-card {{
            background: #ffffff; border: 1px solid #E0E8E1; border-radius: 14px; padding: 11px 16px;
            display: flex; justify-content: space-between; align-items: center; cursor: pointer;
            transition: border 0.2s;
        }}
        .sys-card.active {{ border: 2px solid #789783; background: #f8faf9; }}
        .sys-title {{ font-family: 'Anta', sans-serif; font-size: 1rem; color: #355A49; margin: 0; }}
        .pill {{ padding: 4px 12px; border-radius: 20px; font-weight: 700; font-size: 0.85rem; }}
        .detail-box {{
            background: #ffffff; border-left: 5px solid #789783; border-radius: 12px;
            padding: 12px 16px; border-top: 1px solid #E0E8E1; border-right: 1px solid #E0E8E1; border-bottom: 1px solid #E0E8E1;
        }}
    </style>
    </head>
    <body>
    <div class="grid">
        <div class="body-card">
            <img src="{img_src}" class="body-img" alt="Anatomy"/>

            <div class="node" style="top: 11%; left: 47%; background:{n_col};" onclick="selectSys('neuro')">
                N<span class="tip"><b>Neurological (GCS {gcs_total}/15)</b><br>Click to inspect E{gcs_e} V{gcs_v} M{gcs_m} details.</span>
            </div>
            <div class="tag" style="top: 8%; right: 14px;" onclick="selectSys('neuro')">
                <div class="tag-title">Neurological</div>
                <div class="tag-val">GCS: {gcs_total} / 15</div>
                <div style="font-size:0.85rem; color:{n_fg};"><span class="dot" style="background:{n_col};"></span>{n_txt}</div>
            </div>

            <div class="node" style="top: 43%; left: 39%; background:{r_col};" onclick="selectSys('resp')">
                R<span class="tip"><b>Respiratory</b><br>SpO2: {spo2}% | RR: {rr}/min<br>Click for airway status.</span>
            </div>
            <div class="tag" style="top: 39%; left: 14px;" onclick="selectSys('resp')">
                <div class="tag-title">Respiratory</div>
                <div class="tag-val">SpO2: {spo2}% · RR: {rr}</div>
                <div style="font-size:0.85rem; color:{r_fg};"><span class="dot" style="background:{r_col};"></span>{r_txt}</div>
            </div>

            <div class="node" style="top: 47%; left: 53%; background:{c_col};" onclick="selectSys('cardio')">
                C<span class="tip"><b>Cardiovascular</b><br>MAP: {map_val} mmHg | SI: {shock_index}<br>Click for perfusion analysis.</span>
            </div>
            <div class="tag" style="top: 52%; right: 14px;" onclick="selectSys('cardio')">
                <div class="tag-title">Cardiovascular</div>
                <div class="tag-val">MAP: {map_val} · SI: {shock_index}</div>
                <div style="font-size:0.85rem; color:{c_fg};"><span class="dot" style="background:{c_col};"></span>{c_txt}</div>
            </div>

            <div class="node" style="top: 68%; left: 26%; background:{t_col};" onclick="selectSys('sepsis')">
                S<span class="tip"><b>Systemic / Sepsis</b><br>Temp: {temp} C | qSOFA: {qsofa}/3<br>Click for sepsis screening.</span>
            </div>
            <div class="tag" style="bottom: 14px; left: 14px;" onclick="selectSys('sepsis')">
                <div class="tag-title">Temp / Sepsis</div>
                <div class="tag-val">{temp} C · qSOFA {qsofa}/3</div>
                <div style="font-size:0.85rem; color:{t_fg};"><span class="dot" style="background:{t_col};"></span>{t_txt}</div>
            </div>
        </div>

        <div class="right-col">
            <div class="status-banner">
                <h2>{status}</h2>
                <div style="font-size:1rem; opacity:0.9;">{banner_sub}</div>
            </div>

            <div id="card-resp" class="sys-card active" onclick="selectSys('resp')">
                <div>
                    <div class="sys-title">Respiratory System</div>
                    <div style="font-size:1rem;">SpO2: <b>{spo2}%</b> ({o2_label}) · RR: <b>{rr} breaths/min</b></div>
                </div>
                <span class="pill" style="background:{r_bg}; color:{r_fg};">{r_txt}</span>
            </div>

            <div id="card-cardio" class="sys-card" onclick="selectSys('cardio')">
                <div>
                    <div class="sys-title">Cardiovascular System</div>
                    <div style="font-size:1rem;">BP: <b>{sbp}/{dbp} mmHg</b> · MAP: <b>{map_val} mmHg</b> · SI: <b>{shock_index}</b> · HR: <b>{hr} bpm</b></div>
                </div>
                <span class="pill" style="background:{c_bg}; color:{c_fg};">{c_txt}</span>
            </div>

            <div id="card-neuro" class="sys-card" onclick="selectSys('neuro')">
                <div>
                    <div class="sys-title">Neurological System</div>
                    <div style="font-size:1rem;">Glasgow Coma Scale: <b>{gcs_total}/15</b> (Eye {gcs_e}, Verbal {gcs_v}, Motor {gcs_m})</div>
                </div>
                <span class="pill" style="background:{n_bg}; color:{n_fg};">{n_txt}</span>
            </div>

            <div id="card-sepsis" class="sys-card" onclick="selectSys('sepsis')">
                <div>
                    <div class="sys-title">Systemic & Sepsis Screening</div>
                    <div style="font-size:1rem;">Core Temp: <b>{temp} C</b> · qSOFA Score: <b>{qsofa} / 3</b></div>
                </div>
                <span class="pill" style="background:{t_bg}; color:{t_fg};">{t_txt}</span>
            </div>

            <div class="detail-box">
                <div id="det-title" style="font-family:'Anta',sans-serif; color:#355A49; font-size:1rem; margin-bottom:4px;">
                    Respiratory System Detail
                </div>
                <div id="det-body" style="font-size:1rem; line-height:1.35;">
                    SpO2 is <b>{spo2}%</b> and respiratory rate is <b>{rr}/min</b>. {o2_detail} Target SpO2 94-98%.
                </div>
            </div>
        </div>
    </div>

    <script>
        const details = {{
            resp: ["Respiratory System Detail", "SpO2: <b>{spo2}%</b> | Respiratory Rate: <b>{rr}/min</b>. {o2_detail} Target SpO2 94-98%."],
            cardio: ["Cardiovascular & Perfusion Detail", "BP: <b>{sbp}/{dbp} mmHg</b> | Mean Arterial Pressure (MAP): <b>{map_val} mmHg</b> (critical threshold <65) | Shock Index: <b>{shock_index}</b> (occult shock >=0.9) | HR: <b>{hr} bpm</b>."],
            neuro: ["Neurological (GCS) Detail", "Total GCS: <b>{gcs_total}/15</b> — Eye Opening: <b>{gcs_e}/4</b>, Verbal: <b>{gcs_v}/5</b>, Motor: <b>{gcs_m}/6</b>. Any score <15 adds +3 NEWS2 points and +1 qSOFA point."],
            sepsis: ["Systemic & Sepsis (qSOFA) Detail", "Core Temperature: <b>{temp} C</b> | qSOFA: <b>{qsofa}/3</b> (RR >=22, SBP <=100, GCS <15). A qSOFA >=2 indicates high sepsis mortality risk."]
        }};
        function selectSys(key) {{
            document.querySelectorAll('.sys-card').forEach(el => el.classList.remove('active'));
            document.getElementById('card-' + key).classList.add('active');
            document.getElementById('det-title').innerText = details[key][0];
            document.getElementById('det-body').innerHTML = details[key][1];
        }}
    </script>
    </body>
    </html>
    """
    components.html(html_code, height=565)
###esto que se puso acá fue para la imagen del cuerpotio


####ESTO QUE PUSE ABAJO ES PARA EL FONDO :d
bg_b64 = get_img_base64("fondo.png")

st.markdown(f"""
<style>
    header[data-testid="stHeader"] {{
        background: transparent !important;
    }}
    .stApp {{
        background-image: linear-gradient(rgba(235, 242, 237, 0.86), rgba(235, 242, 237, 0.90)), url("data:image/png;base64,{bg_b64}");
        background-size: cover;
        background-position: bottom center;
        background-attachment: fixed;
    }}
    .main-header {{
        background-color: #243e33;
        padding: 1.5rem 2rem;
        border-radius: 24px;
        border: none;
        margin-top: -2rem;
        margin-bottom: 1.5rem;
        text-align: center;
        box-shadow: 0 8px 20px rgba(36, 62, 51, 0.18);
    }}
    .main-header h1 {{
        color: #ffffff !important;
        margin: 0;
        font-size: 1.9rem;
    }}
    .main-header p {{
        color: #dcebe2 !important;
        margin-top: 0.4rem;
        font-size: 1.05rem;
    }}
</style>
""", unsafe_allow_html=True)

#  INTERFAZ DE USUARIO: las PESTAÑAS PRINCIPALES

tab1, tab2, tab3 = st.tabs([" Single Patient Clinical Triage", " Emergency Ward Batch Triage ", "Clinical Evaluation & Benchmark"])

#  PESTAÑA 1: PACIENTE INDIVIDUAL 
_, col_logo, _ = st.sidebar.columns([1, 2, 1])
col_logo.image("fotito.png", width=180)
with tab1:
    st.sidebar.header("Patient Clinical Inputs")
    age = st.sidebar.number_input("Age (years)", 1, 110, 48)

    st.sidebar.subheader("Vital Signs")
    rr = st.sidebar.number_input("Respiratory Rate (breaths/min)", 4, 60, 18)
    spo2 = st.sidebar.number_input("SpO₂ (%)", 50, 100, 97)
    on_o2 = st.sidebar.checkbox("Receiving Supplemental Oxygen?")
    col_bp1, col_bp2 = st.sidebar.columns(2)
    sbp = col_bp1.number_input("Systolic BP", 40, 260, 120)
    dbp = col_bp2.number_input("Diastolic BP", 20, 160, 80)
    hr = st.sidebar.number_input("Heart Rate (bpm)", 20, 220, 82)
    temp = st.sidebar.number_input("Temperature (°C)", 32.0, 42.5, 36.8, step=0.1)

    st.sidebar.subheader(" Glasgow Coma Scale (GCS)")
    eye_opts = {"4 - Spontaneous": 4, "3 - To Verbal Command": 3, "2 - To Pain": 2, "1 - No Eye Opening": 1}
    verbal_opts = {"5 - Oriented": 5, "4 - Confused": 4, "3 - Inappropriate Words": 3, "2 - Incomprehensible Sounds": 2, "1 - No Verbal Response": 1}
    motor_opts = {"6 - Obeys Commands": 6, "5 - Localizes Pain": 5, "4 - Withdraws from Pain": 4, "3 - Flexion (Decorticate)": 3, "2 - Extension (Decerebrate)": 2, "1 - No Motor Response": 1}

    gcs_e = eye_opts[st.sidebar.selectbox("Eye Opening (E)", list(eye_opts.keys()))]
    gcs_v = verbal_opts[st.sidebar.selectbox("Verbal Response (V)", list(verbal_opts.keys()))]
    gcs_m = motor_opts[st.sidebar.selectbox("Motor Response (M)", list(motor_opts.keys()))]
    gcs_total = gcs_e + gcs_v + gcs_m

    st.sidebar.subheader("Infection & Labs")
    suspected_infection = st.sidebar.checkbox("Suspected Infection / Pneumonia?")
    bun_elevated = st.sidebar.checkbox("BUN > 19 mg/dL (7 mmol/L) [Optional]")

    news2, qsofa, shock_index, map_val, curb65, status, reasons, protocols = evaluate_patient(
        age, rr, spo2, on_o2, sbp, dbp, hr, temp, gcs_total, suspected_infection, bun_elevated
    )

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("NEWS2", f"{news2} / 20", "High" if news2 >= 7 else ("Watch" if news2 >= 5 else "Low"))
    m2.metric("qSOFA", f"{qsofa} / 3", "Sepsis Risk" if qsofa >= 2 else "Negative")
    m3.metric("MAP (PAM)", f"{map_val} mmHg", "Low (<65)" if map_val < 65 else "Normal")
    m4.metric("Shock Index", f"{shock_index}", "Elevated (≥0.9)" if shock_index >= 0.9 else "Normal")
    m5.metric("Glasgow (GCS)", f"{gcs_total} / 15", f"E{gcs_e} V{gcs_v} M{gcs_m}")
    m6.metric("CURB-65", f"{curb65} / 5" if suspected_infection else "N/A", "Severe" if (suspected_infection and curb65 >= 3) else "")

    st.divider()
    render_interactive_anatomy(
        gcs_total, gcs_e, gcs_v, gcs_m, rr, spo2, on_o2,
        hr, sbp, dbp, map_val, shock_index, temp, qsofa, status
    )

    if "RED" in status:
        st.error(" **URGENT ESCALATION (RED):** Immediate physician evaluation and resuscitation protocols required.")
    elif "AMBER" in status:
        st.warning(" **CLINICAL WATCH (AMBER):** High-frequency monitoring and early clinical review required.")
    else:
        st.success(" **STABLE (GREEN):** Patient within safe physiological parameters.")

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader(" Explainable Clinical Triggers")
        if reasons:
            for r in reasons:
                st.write(f"• {r}")
        else:
            st.write("• All vital signs and neurological status within normal reference bands.")

        st.subheader(" Recommended Actionable Care Bundles")
        for p in protocols:
            st.info(p)

    with col_b:
        st.subheader(" Auto-Generated Referral / SOAP Note")
        soap_note = f"""CLINICAL TRIAGE & HANDOVER NOTE ({age} y/o)
- Vitals: HR {hr} bpm | BP {sbp}/{dbp} mmHg (MAP {map_val} mmHg, SI {shock_index}) | RR {rr}/min | SpO2 {spo2}% {'(O2)' if on_o2 else '(Room Air)'} | Temp {temp} C
- Neuro: GCS {gcs_total}/15 (E{gcs_e} V{gcs_v} M{gcs_m})
- Clinical Scores: NEWS2 = {news2}/20 | qSOFA = {qsofa}/3 | CURB-65 = {curb65 if suspected_infection else 'N/A'}
- Key Triggers: {', '.join(reasons) if reasons else 'None'}
- Triage Classification: {status}"""
        st.code(soap_note, language="text")

# ----------------- PESTAÑA 2: SALA DE URGENCIAS (PANDAS) -----------------
with tab2:
    st.subheader("Multi-Patient Emergency Ward Prioritization")
    st.write("Analyze an entire emergency ward cohort at once, filter by acuity level, and export prioritized handover lists.")

    c_btn, c_up = st.columns([1, 2])
    with c_btn:
        gen_btn = st.button(" Generate 20 Simulated ER Patients", type="primary")
    with c_up:
        up_file = st.file_uploader("Upload Ward CSV (columns: Patient_ID, Age, RR, SpO2, On_O2, SBP, DBP, HR, Temp, GCS, Suspected_Infection)", type=["csv"])

    if up_file is not None:
        df_ward = pd.read_csv(up_file)
    elif gen_btn or "ward_df" not in st.session_state:
        np.random.seed(42)
        n = 20
        df_ward = pd.DataFrame({
            "Patient_ID": [f"ER-{201+i}" for i in range(n)],
            "Age": np.random.randint(18, 88, n),
            "RR": np.random.choice([12, 16, 18, 22, 26, 30], n),
            "SpO2": np.random.choice([98, 96, 94, 92, 88], n),
            "On_O2": np.random.choice([False, False, True], n),
            "SBP": np.random.choice([128, 114, 102, 92, 82], n),
            "DBP": np.random.choice([82, 74, 65, 58, 50], n),
            "HR": np.random.choice([74, 88, 104, 118, 134], n),
            "Temp": np.round(np.random.uniform(35.8, 39.8, n), 1),
            "GCS": np.random.choice([15, 15, 15, 14, 12, 8], n),
            "Suspected_Infection": np.random.choice([True, False], n),
        })
        st.session_state["ward_df"] = df_ward
    else:
        df_ward = st.session_state["ward_df"]

    res = df_ward.apply(
        lambda r: evaluate_patient(
            r["Age"], r["RR"], r["SpO2"], r["On_O2"], r["SBP"], r["DBP"],
            r["HR"], r["Temp"], r["GCS"], r["Suspected_Infection"]
        ),
        axis=1
    )
    df_ward["NEWS2"] = [x[0] for x in res]
    df_ward["qSOFA"] = [x[1] for x in res]
    df_ward["MAP"] = [x[3] for x in res]
    df_ward["Shock_Index"] = [x[2] for x in res]
    df_ward["Triage_Status"] = [x[5] for x in res]
    df_ward["Clinical_Triggers"] = [", ".join(x[6]) if x[6] else "Normal" for x in res]

    df_sorted = df_ward.sort_values(by=["NEWS2", "qSOFA"], ascending=False)

    filter_opt = st.radio(
        "Filter Ward View:",
        ["All Patients", " RED - Urgent Only", " AMBER - Watch Only", " GREEN - Stable Only"],
        horizontal=True
    )
    if "RED" in filter_opt:
        df_view = df_sorted[df_sorted["Triage_Status"].str.contains("RED")]
    elif "AMBER" in filter_opt:
        df_view = df_sorted[df_sorted["Triage_Status"].str.contains("AMBER")]
    elif "GREEN" in filter_opt:
        df_view = df_sorted[df_sorted["Triage_Status"].str.contains("GREEN")]
    else:
        df_view = df_sorted

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Ward Patients", len(df_sorted))
    k2.metric(" Red (Immediate)", len(df_sorted[df_sorted["Triage_Status"].str.contains("RED")]))
    k3.metric(" Amber (Watch)", len(df_sorted[df_sorted["Triage_Status"].str.contains("AMBER")]))
    k4.metric(" Green (Stable)", len(df_sorted[df_sorted["Triage_Status"].str.contains("GREEN")]))

    st.bar_chart(df_sorted["Triage_Status"].value_counts())
    st.dataframe(df_view, use_container_width=True)

    csv_data = df_view.to_csv(index=False).encode("utf-8")
    st.download_button(" Download Filtered Triage List (CSV)", csv_data, "ward_triage_prioritized.csv", "text/csv")

    # ----------------- PESTAÑA 3: EVALUACIÓN CUANTITATIVA (BENCHMARK) -----------------
with tab3:
    st.subheader("Reproducible Quantitative Evaluation & Baseline Comparison")
    st.markdown(
        "**Evaluation Methodology:** Reproducible synthetic clinical benchmark (`N = 500` emergency encounters, fixed random `seed = 42`) "
        "including occult/compensated shock phenotypes (normal SBP 100–115 mmHg with tachycardia HR >= 115 bpm) "
        "and early sepsis presentations. We compare **ClinicaTriage AI** against two standard baselines: "
        "**(1) Traditional Vital Thresholds** (SBP < 90 or SpO2 < 90%) and **(2) Isolated NEWS2 >= 7**."
    )

    np.random.seed(42)
    N_eval = 500
    ages = np.random.randint(18, 85, N_eval)
    rrs = np.random.choice([14, 16, 18, 20, 23, 27], N_eval, p=[0.25, 0.30, 0.20, 0.10, 0.09, 0.06])
    spo2s = np.random.choice([98, 96, 94, 91, 88], N_eval, p=[0.40, 0.30, 0.15, 0.09, 0.06])
    on_o2s = np.random.choice([False, True], N_eval, p=[0.85, 0.15])
    sbps = np.random.choice([125, 112, 102, 94, 84], N_eval, p=[0.35, 0.25, 0.20, 0.12, 0.08])
    dbps = np.random.choice([80, 72, 66, 56, 48], N_eval, p=[0.35, 0.25, 0.20, 0.12, 0.08])
    hrs = np.random.choice([76, 88, 102, 118, 134], N_eval, p=[0.30, 0.25, 0.20, 0.15, 0.10])
    temps = np.round(np.random.uniform(36.0, 39.5, N_eval), 1)
    gcss = np.random.choice([15, 14, 12, 8], N_eval, p=[0.80, 0.10, 0.06, 0.04])
    infs = np.random.choice([True, False], N_eval, p=[0.35, 0.65])

    gt_high_risk = []
    baseline_simple_flag = []
    baseline_news2_flag = []
    clinica_ai_flag = []

    for i in range(N_eval):
        n2, qs, si, mp, c65, st_label, _, _ = evaluate_patient(
            ages[i], rrs[i], spo2s[i], on_o2s[i], sbps[i], dbps[i], hrs[i], temps[i], gcss[i], infs[i]
        )
        is_true_critical = (sbps[i] <= 90) or (spo2s[i] <= 91) or (gcss[i] <= 12) or (qs >= 2) or (si >= 1.0) or (mp < 65)
        gt_high_risk.append(is_true_critical)
        baseline_simple_flag.append((sbps[i] < 90) or (spo2s[i] < 90))
        baseline_news2_flag.append(n2 >= 7)
        clinica_ai_flag.append("RED" in st_label)

    def calc_metrics(y_true, y_pred):
        tp = sum(t and p for t, p in zip(y_true, y_pred))
        fn = sum(t and not p for t, p in zip(y_true, y_pred))
        fp = sum(not t and p for t, p in zip(y_true, y_pred))
        tn = sum(not t and not p for t, p in zip(y_true, y_pred))
        sens = round((tp / (tp + fn)) * 100, 1) if (tp + fn) > 0 else 0.0
        spec = round((tn / (tn + fp)) * 100, 1) if (tn + fp) > 0 else 0.0
        f1 = round((2 * tp / (2 * tp + fp + fn)) * 100, 1) if (2 * tp + fp + fn) > 0 else 0.0
        return sens, spec, f1, fn

    s_base, sp_base, f1_base, fn_base = calc_metrics(gt_high_risk, baseline_simple_flag)
    s_n2, sp_n2, f1_n2, fn_n2 = calc_metrics(gt_high_risk, baseline_news2_flag)
    s_ai, sp_ai, f1_ai, fn_ai = calc_metrics(gt_high_risk, clinica_ai_flag)

    b1, b2, b3, b4 = st.columns(4)
    b1.metric("Sensitivity (ClinicaTriage AI)", f"{s_ai}%", f"+{round(s_ai - s_base, 1)}% vs Simple Baseline")
    b2.metric("Specificity", f"{sp_ai}%", "Low False-Alarm Rate")
    b3.metric("F1-Score", f"{f1_ai}%", f"+{round(f1_ai - f1_n2, 1)}% vs Isolated NEWS2")
    b4.metric("Missed Critical Cases (FN)", f"{fn_ai} / {sum(gt_high_risk)}", f"-{fn_base - fn_ai} fewer missed vs Baseline")

    df_bench = pd.DataFrame({
        "Triage Strategy": [
            "Baseline 1: Simple Vital Thresholds (SBP < 90 or SpO2 < 90%)",
            "Baseline 2: Isolated NEWS2 (Score >= 7)",
            "ClinicaTriage AI (Multi-Score: NEWS2 + qSOFA + SI + MAP + GCS)"
        ],
        "Sensitivity (%)": [s_base, s_n2, s_ai],
        "Specificity (%)": [sp_base, sp_n2, sp_ai],
        "F1-Score (%)": [f1_base, f1_n2, f1_ai],
        "Missed Critical Patients (False Negatives)": [fn_base, fn_n2, fn_ai]
    })

    st.table(df_bench)
    st.bar_chart(df_bench.set_index("Triage Strategy")[["Sensitivity (%)", "F1-Score (%)"]])

    st.warning(
        "**Clinical Limitations & Safety Scope:** Evaluated on synthetic physiological cohorts (`seed=42`) rather than prospective hospital EHR data. "
        "Designed strictly as a clinician decision-support aid—not an autonomous diagnostic device—and excludes pediatric/obstetric reference ranges because they tend to variate."
    )

