import html
import time
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

st.set_page_config(
    page_title="BreathSafe — Smart Air Quality Digital Twin",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ======================== LIGHT BEIGE THEME + DARK READABLE FONTS ========================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Noto+Sans+Devanagari:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    :root {
        --bg-main: #F6EFE4;
        --bg-sidebar: #EDE2D1;
        --bg-card: #FFFDF9;
        --bg-soft: #EFE6D7;
        --border-warm: #DDD0BC;
        --border-strong: #C5B090;
        --text-dark: #1E1A16;
        --text-body: #332C24;
        --text-muted: #63584B;
        --accent-brown: #8B6843;
    }

    /* Main light beige canvas & dark typography */
    .stApp {
        background-color: var(--bg-main);
        color: var(--text-dark);
        font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', -apple-system, sans-serif;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }
    #MainMenu, footer {
        visibility: hidden;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: var(--bg-sidebar);
        border-right: 1px solid var(--border-warm);
    }
    section[data-testid="stSidebar"] * {
        color: var(--text-dark);
    }

    /* Headings, labels & body in dark charcoal/espresso */
    h1, h2, h3, h4, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: var(--text-dark) !important;
        font-family: 'Plus Jakarta Sans', 'Noto Sans Devanagari', sans-serif !important;
        letter-spacing: -0.01em;
    }
    .stMarkdown p, .stMarkdown li, label, [data-testid="stWidgetLabel"] p {
        color: var(--text-dark) !important;
        font-weight: 500;
    }
    .stCaption, [data-testid="stCaptionContainer"] p {
        color: var(--text-muted) !important;
        font-size: 0.86rem !important;
    }

    /* Text inputs & Selectbox (Breathing Mode / Language) — DARK FONT GUARANTEED */
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        background-color: var(--bg-card) !important;
        border: 1.5px solid var(--border-strong) !important;
        color: var(--text-dark) !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div,
    div[data-baseweb="select"] input,
    div[data-baseweb="input"] input {
        color: var(--text-dark) !important;
        -webkit-text-fill-color: var(--text-dark) !important;
        font-weight: 500 !important;
    }
    div[data-baseweb="select"] svg {
        fill: var(--text-dark) !important;
        color: var(--text-dark) !important;
    }

    /* Dropdown popup list (fixes white-on-white unreadable options) */
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    ul[role="listbox"],
    div[role="listbox"] {
        background-color: var(--bg-card) !important;
        border: 1px solid var(--border-strong) !important;
        border-radius: 10px !important;
    }
    li[role="option"],
    li[role="option"] *,
    div[role="option"],
    div[role="option"] * {
        background-color: var(--bg-card) !important;
        color: var(--text-dark) !important;
        -webkit-text-fill-color: var(--text-dark) !important;
        font-weight: 500 !important;
    }
    li[role="option"]:hover,
    li[role="option"]:hover *,
    li[role="option"][aria-selected="true"],
    li[role="option"][aria-selected="true"] *,
    div[role="option"]:hover,
    div[role="option"]:hover * {
        background-color: #E8DBC7 !important;
        color: #14110E !important;
        -webkit-text-fill-color: #14110E !important;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background-color: var(--bg-card);
        border: 1px solid var(--border-warm);
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: 0 3px 10px rgba(74, 56, 36, 0.06);
    }
    div[data-testid="stMetricLabel"] p {
        color: var(--text-muted) !important;
        font-size: 0.80rem !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        font-weight: 700 !important;
    }
    div[data-testid="stMetricValue"] {
        color: var(--text-dark) !important;
        font-weight: 700 !important;
        font-size: 1.58rem !important;
    }
    div[data-testid="stMetricDelta"] {
        color: var(--accent-brown) !important;
        font-weight: 600 !important;
    }

    /* Buttons */
    .stButton > button, .stDownloadButton > button {
        background-color: var(--bg-card) !important;
        color: var(--text-dark) !important;
        border: 1.5px solid var(--border-strong) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.45rem 1rem !important;
        transition: all 0.2s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #3B2E22 !important;
        color: #FFFDF9 !important;
        border-color: #3B2E22 !important;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: var(--text-muted) !important;
        font-weight: 600 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--text-dark) !important;
        border-bottom-color: var(--accent-brown) !important;
    }

    hr {
        border-color: var(--border-warm) !important;
    }

    /* Executive Light Hero Header */
    .hero-bar {
        background: linear-gradient(135deg, #FFFDF9 0%, #F2E8D8 100%);
        border: 1px solid var(--border-warm);
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 18px;
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        box-shadow: 0 4px 14px rgba(74, 56, 36, 0.08);
    }
    .hero-title {
        font-size: 1.65rem;
        font-weight: 700;
        color: var(--text-dark);
        margin: 0;
        line-height: 1.25;
    }
    .hero-sub {
        font-size: 0.92rem;
        color: var(--text-muted);
        margin-top: 4px;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }
    .status-pill {
        padding: 6px 13px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        border: 1px solid transparent;
    }
    .pill-green { background: #E3F5EC; color: #0F5132; border-color: #A3D9BE; }
    .pill-amber { background: #FEF3C7; color: #78350F; border-color: #F5C663; }
    .pill-red   { background: #FEE2E2; color: #7F1D1D; border-color: #F4A3A3; }
    .pill-beige { background: #EFE4D2; color: #3B2E22; border-color: #CBB696; }

    /* High-Contrast Light Banners */
    .bs-banner {
        border-radius: 12px;
        padding: 13px 16px;
        margin-bottom: 14px;
        font-size: 0.94rem;
        color: var(--text-dark);
        border: 1px solid var(--border-warm);
        border-left-width: 5px;
    }
    .banner-ok   { background: #ECF8F1; border-left-color: #16A34A; }
    .banner-warn { background: #FFF8E6; border-left-color: #D97706; }
    .banner-crit { background: #FEF2F2; border-left-color: #DC2626; }

    /* Section Headers */
    .sec-header {
        font-size: 1.15rem;
        font-weight: 700;
        color: var(--text-dark);
        margin: 8px 0 12px 0;
        padding-bottom: 6px;
        border-bottom: 1.5px solid var(--border-warm);
    }
    .sec-tag {
        color: var(--accent-brown);
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.88rem;
        margin-right: 8px;
    }

    /* Info & Action Cards */
    .bs-card {
        background-color: var(--bg-card);
        border: 1px solid var(--border-warm);
        border-radius: 14px;
        padding: 16px 18px;
        height: 100%;
        box-shadow: 0 3px 10px rgba(74, 56, 36, 0.05);
    }
    .bs-card-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--text-muted);
        font-weight: 700;
        margin-bottom: 8px;
    }
    .bs-card-value {
        font-size: 1.04rem;
        font-weight: 600;
        color: var(--text-dark);
        line-height: 1.45;
    }
    .card-accent-ok   { border-top: 4px solid #16A34A; }
    .card-accent-warn { border-top: 4px solid #D97706; }
    .card-accent-crit { border-top: 4px solid #DC2626; }
    .card-accent-sand { border-top: 4px solid var(--accent-brown); }

    /* Realistic Physical 0.96-inch OLED Bezel (stays dark like real hardware) */
    .oled-bezel {
        background: #1C1917;
        border: 3px solid #A8967E;
        border-radius: 14px;
        padding: 11px;
        box-shadow: 0 6px 16px rgba(40, 30, 20, 0.18);
    }
    .oled-screen {
        background-color: #060B14;
        border: 1px solid rgba(125, 211, 252, 0.35);
        border-radius: 8px;
        padding: 13px 15px;
        font-family: 'JetBrains Mono', 'Courier New', monospace;
        color: #7DD3FC;
        line-height: 1.55;
        font-size: 13.5px;
    }
    .oled-screen.offline {
        background-color: #18181B;
        border-color: #52525B;
        color: #A1A1AA;
    }
    .oled-top-band {
        color: #F4EAD8;
        font-weight: 600;
    }
    .oled-divider {
        border-top: 1px solid currentColor;
        margin: 6px 0;
        opacity: 0.45;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ======================== MULTI-LANGUAGE DICTIONARY (EN / HI / MR) ========================

TEXT = {
    "en": {
        "lang_label": "Language / भाषा",
        "controls_title": "BreathSafe Controls",
        "backend_url": "Backend API URL",
        "breathing_title": "Breathing Sensitivity Mode",
        "select_profile": "Select user profile",
        "profiles": {
            "standard": "No Breathing Condition (Standard)",
            "allergy": "Allergies / Sinus Sensitivity",
            "asthma": "Asthma / Chronic Breathing Problem",
            "sensitive": "Children / Elderly (Sensitive Group)",
        },
        "sync_settings": "Live Sync Settings",
        "auto_refresh": "Auto-refresh Digital Twin",
        "refresh_interval": "Refresh interval (seconds)",
        "btn_refresh": "Refresh Now",
        "btn_fetch_cpcb": "Fetch CPCB",
        "cpcb_requested": "External refresh requested.",
        "backend_unreachable_short": "Backend unreachable.",
        "backend_err_title": "BACKEND UNREACHABLE:",
        "backend_err_body": "Cannot connect to {url}. Start `python backend/app.py` in Terminal 1.",
        "hero_title": "BreathSafe — Smart Air Quality Digital Twin",
        "hero_sub": "Real-time synchronization of local ESP32 MQ-135 sensing and external CPCB station air-quality data",
        "pill_online": "ESP32 ONLINE",
        "pill_offline": "ESP32 OFFLINE",
        "pill_sim": "MODE: SIMULATED TEST",
        "pill_live": "MODE: LIVE TELEMETRY",
        "pill_alert": "ALERT: {sev}",
        "sim_banner_title": "SIMULATED TEST DATA ACTIVE:",
        "sim_banner_body": "One or more streams are in test mode (labeled below) and do not represent live CPCB or live hardware readings.",
        "off_banner_title": "PHYSICAL DEVICE OFFLINE:",
        "off_banner_body": "The ESP32 is not currently sending live packets. {last_seen} Local MQ-135 values below are historical, not live.",
        "last_sync_ago": "Last synchronized at {ts} ({sec}s ago).",
        "no_heartbeat": "No ESP32 heartbeat received yet.",
        "never": "Never",
        "sec_01": "Air Quality Overview",
        "sec_02": "Personal Respiratory Shield — {profile}",
        "sec_03": "Virtual Device — Synchronized ESP32 Digital Twin",
        "sec_04": "Historical Monitoring & Telemetry Export",
        "sec_05": "Alert Management & Event Log",
        "sec_06": "Data Quality & System Connectivity",
        "gauge_sim": "SIMULATED STATION AQI",
        "gauge_live": "CPCB STATION AQI",
        "aqi_cats": {
            "none": "Unavailable",
            "good": "Good",
            "sat": "Satisfactory",
            "mod": "Moderate",
            "poor": "Poor",
            "vpoor": "Very Poor",
            "sev": "Severe",
        },
        "ext_caption": "External CPCB Monitoring Station — {station} (Area station, not your exact room)",
        "m_aqi": "Station AQI",
        "m_pm25": "PM2.5 (µg/m³)",
        "m_pm10": "PM10 (µg/m³)",
        "loc_caption": "Local ESP32 MQ-135 Gas Sensor (Raw 12-bit ADC response — Not PM2.5 or AQI)",
        "m_mq135": "MQ-135 Raw (0–4095)",
        "m_loc_time": "Local Reading Time",
        "state_live": "LIVE",
        "state_stale": "STALE (OFFLINE)",
        "risk_high": "HIGH RISK",
        "risk_out": "OUTDOOR RISK",
        "risk_in": "INDOOR TRIGGER",
        "risk_ok": "COMFORTABLE",
        "msg_high": "Both outdoor station AQI and local MQ-135 gas levels are high. Minimize exposure immediately.",
        "msg_out": "External station AQI ({aqi}) crossed the early threshold ({limit}) for this profile.",
        "msg_in_spike": "Sudden indoor MQ-135 jump (+{delta} raw) detected compared to recent room baseline.",
        "msg_in_level": "Local MQ-135 ({mq}) crossed the early sensitivity threshold ({limit}).",
        "msg_ok": "Both external station AQI and local MQ-135 readings are comfortable for the selected profile.",
        "lbl_mask": "Mask Guidance",
        "lbl_vent": "Ventilation Action",
        "lbl_ready": "Readiness Reminder",
        "lbl_sens": "Sensitive Group Guidance",
        "lbl_act": "Activity Guidance",
        "mask_high": "Wear N95 / KN95 Mask Immediately",
        "mask_out": "MASK ON (N95 / KN95 Outdoors)",
        "mask_in": "Avoid Room Fumes / Mask Optional Outdoors",
        "mask_ok": "No Mask Needed",
        "vent_high": "Move to Cleaner Air / Purify Room",
        "vent_out": "Keep Windows Closed (Indoor Air Cleaner)",
        "vent_in": "Open Windows Now (Cross-Ventilate)",
        "vent_ok": "Normal Ventilation Suitable",
        "tip_asthma": "Keep prescribed rescue inhaler accessible and avoid heavy exertion.",
        "tip_sens": "Limit prolonged outdoor exertion until air quality improves.",
        "tip_ok": "Routine indoor and outdoor activities are suitable.",
        "disclaimer": "Informational air-quality guidance only — personalized sensitivity thresholds do not constitute medical diagnosis or treatment advice.",
        "oled_cap": "Live Mirror of Physical 0.96-inch OLED Display",
        "v_conn": "ESP32 Connectivity",
        "v_sync": "Last Sync Time",
        "v_buzz": "Buzzer Status",
        "v_mq": "MQ-135 Sensor",
        "v_oled": "OLED Hardware",
        "v_wifi": "Wi-Fi Signal",
        "buzz_on": "ACTIVE",
        "buzz_off": "SILENT",
        "tab_cpcb": "External CPCB Trends (AQI, PM2.5, PM10)",
        "tab_mq": "Local MQ-135 Sensor Trend",
        "chart_aqi": "External Station AQI Trend",
        "chart_pm": "External Station PM2.5 & PM10 Trend",
        "chart_mq": "Local MQ-135 Raw ADC Response Trend",
        "dl_cpcb": "Download CPCB Station History (CSV)",
        "dl_mq": "Download Local MQ-135 History (CSV)",
        "no_cpcb": "No external CPCB history recorded yet.",
        "no_mq": "No local ESP32 MQ-135 readings recorded yet.",
        "no_alerts": "No alert events triggered yet.",
        "col_ts": "Timestamp",
        "col_sev": "Severity",
        "col_src": "Source",
        "col_bz": "Buzzer Triggered",
        "col_det": "Details",
        "yes": "YES",
        "no": "NO",
        "dq_station": "CPCB Monitoring Station",
        "dq_ts": "CPCB Source Timestamp",
        "dq_fresh": "External Data Freshness",
        "dq_link": "Link Health",
    },
    "hi": {
        "lang_label": "भाषा / Language",
        "controls_title": "ब्रीथसेफ नियंत्रण (Controls)",
        "backend_url": "बैकएंड API URL",
        "breathing_title": "श्वास संवेदनशीलता मोड",
        "select_profile": "उपयोगकर्ता प्रोफ़ाइल चुनें",
        "profiles": {
            "standard": "कोई श्वास समस्या नहीं (सामान्य)",
            "allergy": "एलर्जी / साइनस संवेदनशीलता",
            "asthma": "अस्थमा / पुरानी श्वास समस्या",
            "sensitive": "बच्चे / बुजुर्ग (संवेदनशील वर्ग)",
        },
        "sync_settings": "लाइव सिंक सेटिंग्स",
        "auto_refresh": "ऑटो-रिफ्रेश डिजिटल ट्विन",
        "refresh_interval": "रिफ्रेश अंतराल (सेकंड)",
        "btn_refresh": "अभी रिफ्रेश करें",
        "btn_fetch_cpcb": "CPCB डेटा लाएँ",
        "cpcb_requested": "बाहरी डेटा रिफ्रेश का अनुरोध किया गया।",
        "backend_unreachable_short": "बैकएंड से संपर्क नहीं हो सका।",
        "backend_err_title": "बैकएंड से कनेक्शन नहीं:",
        "backend_err_body": "{url} से जुड़ नहीं सका। टर्मिनल 1 में `python backend/app.py` चालू करें।",
        "hero_title": "BreathSafe — स्मार्ट वायु गुणवत्ता डिजिटल ट्विन",
        "hero_sub": "लोकल ESP32 MQ-135 सेंसर और बाहरी CPCB स्टेशन वायु गुणवत्ता डेटा का रियल-टाइम समन्वय",
        "pill_online": "ESP32 ऑनलाइन",
        "pill_offline": "ESP32 ऑफ़लाइन",
        "pill_sim": "मोड: टेस्ट (SIMULATED)",
        "pill_live": "मोड: लाइव डेटा",
        "pill_alert": "अलर्ट: {sev}",
        "sim_banner_title": "सिमुलेटेड टेस्ट डेटा सक्रिय:",
        "sim_banner_body": "एक या अधिक डेटा स्ट्रीम टेस्ट मोड में हैं और वास्तविक लाइव CPCB या हार्डवेयर रीडिंग नहीं दर्शाती हैं।",
        "off_banner_title": "हार्डवेयर डिवाइस ऑफ़लाइन:",
        "off_banner_body": "ESP32 अभी लाइव डेटा नहीं भेज रहा है। {last_seen} नीचे दिए गए लोकल MQ-135 मान पुराने (historical) हैं।",
        "last_sync_ago": "अंतिम सिंक: {ts} ({sec} सेकंड पहले)।",
        "no_heartbeat": "अभी तक ESP32 से कोई डेटा नहीं मिला है।",
        "never": "कभी नहीं",
        "sec_01": "वायु गुणवत्ता सारांश (Air Quality Overview)",
        "sec_02": "व्यक्तिगत श्वास सुरक्षा कवच — {profile}",
        "sec_03": "वर्चुअल डिवाइस — सिंक्रोनाइज़्ड ESP32 डिजिटल ट्विन",
        "sec_04": "ऐतिहासिक निगरानी और CSV डाउनलोड",
        "sec_05": "अलर्ट प्रबंधन और लॉग",
        "sec_06": "डेटा गुणवत्ता और कनेक्टिविटी",
        "gauge_sim": "सिमुलेटेड स्टेशन AQI",
        "gauge_live": "CPCB स्टेशन AQI",
        "aqi_cats": {
            "none": "अनुपलब्ध",
            "good": "अच्छा",
            "sat": "संतोषजनक",
            "mod": "मध्यम",
            "poor": "खराब",
            "vpoor": "बहुत खराब",
            "sev": "गंभीर",
        },
        "ext_caption": "बाहरी CPCB मॉनिटरिंग स्टेशन — {station} (क्षेत्रीय स्टेशन, आपके कमरे के अंदर का नहीं)",
        "m_aqi": "स्टेशन AQI",
        "m_pm25": "PM2.5 (µg/m³)",
        "m_pm10": "PM10 (µg/m³)",
        "loc_caption": "लोकल ESP32 MQ-135 गैस सेंसर (कच्चा 12-बिट ADC मान — यह PM2.5 या AQI नहीं है)",
        "m_mq135": "MQ-135 कच्चा मान (0–4095)",
        "m_loc_time": "लोकल रीडिंग समय",
        "state_live": "लाइव",
        "state_stale": "पुराना (ऑफ़लाइन)",
        "risk_high": "उच्च जोखिम",
        "risk_out": "बाहरी हवा खराब",
        "risk_in": "कमरे में धुआँ/गैस",
        "risk_ok": "सुरक्षित स्तर",
        "msg_high": "बाहरी स्टेशन AQI और लोकल MQ-135 गैस स्तर दोनों अधिक हैं। तुरंत सुरक्षित हवा में जाएँ।",
        "msg_out": "बाहरी स्टेशन AQI ({aqi}) इस प्रोफ़ाइल की प्रारंभिक सीमा ({limit}) से ऊपर है।",
        "msg_in_spike": "कमरे के हालिया स्तर की तुलना में MQ-135 में अचानक उछाल (+{delta}) दिखा है।",
        "msg_in_level": "लोकल MQ-135 ({mq}) इस प्रोफ़ाइल की संवेदनशील सीमा ({limit}) से ऊपर है।",
        "msg_ok": "चयनित प्रोफ़ाइल के लिए बाहरी AQI और लोकल MQ-135 दोनों आरामदायक स्तर पर हैं।",
        "lbl_mask": "मास्क सुझाव",
        "lbl_vent": "वेंटिलेशन / खिड़की सलाह",
        "lbl_ready": "तैयारी अनुस्मारक",
        "lbl_sens": "संवेदनशील वर्ग सलाह",
        "lbl_act": "गतिविधि सुझाव",
        "mask_high": "तुरंत N95 / KN95 मास्क पहनें",
        "mask_out": "बाहर जाते समय N95 मास्क पहनें",
        "mask_in": "कमरे के धुएँ से बचें / बाहर मास्क वैकल्पिक",
        "mask_ok": "मास्क आवश्यक नहीं",
        "vent_high": "स्वच्छ हवा में जाएँ / एयर प्यूरीफायर चलाएँ",
        "vent_out": "खिड़कियाँ बंद रखें (अंदर की हवा बेहतर है)",
        "vent_in": "खिड़कियाँ तुरंत खोलें (ताज़ी हवा आने दें)",
        "vent_ok": "सामान्य वेंटिलेशन उपयुक्त है",
        "tip_asthma": "अपना निर्धारित इन्हेलर पास रखें और भारी व्यायाम से बचें।",
        "tip_sens": "वायु गुणवत्ता सुधरने तक बाहर अधिक परिश्रम से बचें।",
        "tip_ok": "सामान्य इनडोर और आउटडोर गतिविधियाँ उपयुक्त हैं।",
        "disclaimer": "यह केवल वायु गुणवत्ता की जानकारी हेतु मार्गदर्शन है, चिकित्सकीय निदान या उपचार की सलाह नहीं है।",
        "oled_cap": "हार्डवेयर 0.96-इंच OLED स्क्रीन का लाइव मिरर",
        "v_conn": "ESP32 कनेक्टिविटी",
        "v_sync": "अंतिम सिंक समय",
        "v_buzz": "बज़र स्थिति",
        "v_mq": "MQ-135 सेंसर",
        "v_oled": "OLED हार्डवेयर",
        "v_wifi": "वाई-फ़ाई सिग्नल",
        "buzz_on": "चालू (अलर्ट)",
        "buzz_off": "शांत",
        "tab_cpcb": "बाहरी CPCB रुझान (AQI, PM2.5, PM10)",
        "tab_mq": "लोकल MQ-135 सेंसर रुझान",
        "chart_aqi": "बाहरी स्टेशन AQI ग्राफ़",
        "chart_pm": "बाहरी स्टेशन PM2.5 और PM10 ग्राफ़",
        "chart_mq": "लोकल MQ-135 कच्चा ADC ग्राफ़",
        "dl_cpcb": "CPCB स्टेशन इतिहास डाउनलोड करें (CSV)",
        "dl_mq": "लोकल MQ-135 इतिहास डाउनलोड करें (CSV)",
        "no_cpcb": "अभी तक कोई CPCB डेटा रिकॉर्ड नहीं हुआ है।",
        "no_mq": "अभी तक कोई लोकल MQ-135 रीडिंग रिकॉर्ड नहीं हुई है।",
        "no_alerts": "अभी तक कोई अलर्ट ट्रिगर नहीं हुआ है।",
        "col_ts": "समय",
        "col_sev": "गंभीरता",
        "col_src": "स्रोत",
        "col_bz": "बज़र बजा",
        "col_det": "विवरण",
        "yes": "हाँ",
        "no": "नहीं",
        "dq_station": "CPCB मॉनिटरिंग स्टेशन",
        "dq_ts": "CPCB स्रोत समय",
        "dq_fresh": "बाहरी डेटा ताज़गी",
        "dq_link": "सिस्टम कनेक्टिविटी",
    },
    "mr": {
        "lang_label": "भाषा / Language",
        "controls_title": "ब्रीथसेफ नियंत्रणे (Controls)",
        "backend_url": "बॅकएंड API URL",
        "breathing_title": "श्वसन संवेदनशीलता मोड",
        "select_profile": "वापरकर्ता प्रोफाइल निवडा",
        "profiles": {
            "standard": "श्वसन समस्या नाही (सामान्य)",
            "allergy": "अ‍ॅलर्जी / सायनस संवेदनशीलता",
            "asthma": "दमा (अस्थमा) / जुनाट श्वसन त्रास",
            "sensitive": "लहान मुले / ज्येष्ठ नागरिक (संवेदनशील गट)",
        },
        "sync_settings": "लाइव्ह सिंक सेटिंग्ज",
        "auto_refresh": "ऑटो-रिफ्रेश डिजिटल ट्विन",
        "refresh_interval": "रिफ्रेश अंतर (सेकंद)",
        "btn_refresh": "आता रिफ्रेश करा",
        "btn_fetch_cpcb": "CPCB डेटा घ्या",
        "cpcb_requested": "बाह्य डेटा रिफ्रेशची विनंती पाठवली.",
        "backend_unreachable_short": "बॅकएंडशी संपर्क झाला नाही.",
        "backend_err_title": "बॅकएंड उपलब्ध नाही:",
        "backend_err_body": "{url} शी जोडता आले नाही. टर्मिनल 1 मध्ये `python backend/app.py` सुरू करा.",
        "hero_title": "BreathSafe — स्मार्ट हवा गुणवत्ता डिजिटल ट्विन",
        "hero_sub": "लोकल ESP32 MQ-135 सेन्सर आणि बाह्य CPCB केंद्रातील हवा गुणवत्तेचे रिअल-टाइम एकत्रीकरण",
        "pill_online": "ESP32 ऑनलाइन",
        "pill_offline": "ESP32 ऑफलाइन",
        "pill_sim": "मोड: चाचणी (SIMULATED)",
        "pill_live": "मोड: लाइव्ह डेटा",
        "pill_alert": "सूचना: {sev}",
        "sim_banner_title": "चाचणी (SIMULATED) डेटा सक्रिय:",
        "sim_banner_body": "एक किंवा अधिक डेटा प्रवाह चाचणी मोडमध्ये आहेत आणि ते थेट CPCB किंवा हार्डवेअर वाचन दर्शवत नाहीत.",
        "off_banner_title": "हार्डवेअर डिव्हाइस ऑफलाइन:",
        "off_banner_body": "ESP32 सध्या थेट डेटा पाठवत नाही. {last_seen} खालील लोकल MQ-135 मूल्ये जुनी (historical) आहेत.",
        "last_sync_ago": "शेवटचे सिंक: {ts} ({sec} सेकंदांपूर्वी).",
        "no_heartbeat": "अद्याप ESP32 कडून कोणताही डेटा मिळालेला नाही.",
        "never": "कधीही नाही",
        "sec_01": "हवा गुणवत्ता आढावा (Air Quality Overview)",
        "sec_02": "वैयक्तिक श्वसन सुरक्षा कवच — {profile}",
        "sec_03": "व्हर्च्युअल डिव्हाइस — सिंक्रोनाइझ्ड ESP32 डिजिटल ट्विन",
        "sec_04": "ऐतिहासिक नोंदी व CSV डाउनलोड",
        "sec_05": "अलर्ट व्यवस्थापन व लॉग",
        "sec_06": "डेटा गुणवत्ता व कनेक्टिव्हिटी",
        "gauge_sim": "चाचणी केंद्र AQI",
        "gauge_live": "CPCB केंद्र AQI",
        "aqi_cats": {
            "none": "अनुपलब्ध",
            "good": "चांगली",
            "sat": "समाधानकारक",
            "mod": "मध्यम",
            "poor": "खराब",
            "vpoor": "अतिखराब",
            "sev": "गंभीर",
        },
        "ext_caption": "बाह्य CPCB मॉनिटरिंग केंद्र — {station} (परिसरातील केंद्र, खोलीतील अचूक वाचन नाही)",
        "m_aqi": "केंद्र AQI",
        "m_pm25": "PM2.5 (µg/m³)",
        "m_pm10": "PM10 (µg/m³)",
        "loc_caption": "लोकल ESP32 MQ-135 गॅस सेन्सर (कच्चे 12-बिट ADC वाचन — हे PM2.5 किंवा AQI नाही)",
        "m_mq135": "MQ-135 कच्चे मूल्य (0–4095)",
        "m_loc_time": "लोकल वाचन वेळ",
        "state_live": "लाइव्ह",
        "state_stale": "जुने (ऑफलाइन)",
        "risk_high": "अधिक धोका",
        "risk_out": "बाहेरची हवा खराब",
        "risk_in": "खोलीत धूर/गॅस",
        "risk_ok": "सुरक्षित पातळी",
        "msg_high": "बाहेरील केंद्राचा AQI आणि लोकल MQ-135 गॅस पातळी दोन्ही जास्त आहेत. त्वरित स्वच्छ हवेत जा.",
        "msg_out": "बाहेरील केंद्राचा AQI ({aqi}) या प्रोफाइलच्या प्रारंभिक मर्यादेपेक्षा ({limit}) जास्त आहे.",
        "msg_in_spike": "खोलीतील मागील पातळीपेक्षा MQ-135 मध्ये अचानक वाढ (+{delta}) दिसून आली.",
        "msg_in_level": "लोकल MQ-135 ({mq}) या प्रोफाइलच्या संवेदनशील मर्यादेपेक्षा ({limit}) जास्त आहे.",
        "msg_ok": "निवडलेल्या प्रोफाइलसाठी बाहेरील AQI आणि लोकल MQ-135 दोन्ही सुरक्षित पातळीवर आहेत.",
        "lbl_mask": "मास्क मार्गदर्शन",
        "lbl_vent": "खिडकी / हवा खेळती ठेवण्याचा सल्ला",
        "lbl_ready": "दक्षता सूचना",
        "lbl_sens": "संवेदनशील गट सल्ला",
        "lbl_act": "दैनंदिन कृती सल्ला",
        "mask_high": "त्वरित N95 / KN95 मास्क वापरा",
        "mask_out": "बाहेर जाताना N95 मास्क वापरा",
        "mask_in": "खोलीतील धुरापासून दूर राहा / बाहेर मास्क ऐच्छिक",
        "mask_ok": "मास्कची गरज नाही",
        "vent_high": "स्वच्छ हवेत जा / एअर प्युरिफायर वापरा",
        "vent_out": "खिडक्या बंद ठेवा (खोलीतील हवा तुलनेने स्वच्छ)",
        "vent_in": "खिडक्या त्वरित उघडा (हवा खेळती ठेवा)",
        "vent_ok": "सामान्य हवा खेळती राहणे योग्य आहे",
        "tip_asthma": "डॉक्टरांनी दिलेले इनहेलर जवळ ठेवा आणि जड व्यायाम टाळा.",
        "tip_sens": "हवा गुणवत्ता सुधार होईपर्यंत बाहेर जास्त श्रम टाळा.",
        "tip_ok": "नेहमीच्या घरातील व बाहेरील कृती योग्य आहेत.",
        "disclaimer": "ही केवळ हवा गुणवत्तेबाबत माहितीपूर्ण मार्गदर्शक सूचना आहे; वैद्यकीय निदान किंवा उपचाराचा सल्ला नाही.",
        "oled_cap": "हार्डवेअर 0.96-इंच OLED डिस्प्लेचा लाइव्ह मिरर",
        "v_conn": "ESP32 कनेक्टिव्हिटी",
        "v_sync": "शेवटचे सिंक वेळ",
        "v_buzz": "बझर स्थिती",
        "v_mq": "MQ-135 सेन्सर",
        "v_oled": "OLED हार्डवेअर",
        "v_wifi": "वाय-फाय सिग्नल",
        "buzz_on": "सुरू (अलर्ट)",
        "buzz_off": "शांत",
        "tab_cpcb": "बाह्य CPCB कल (AQI, PM2.5, PM10)",
        "tab_mq": "लोकल MQ-135 सेन्सर कल",
        "chart_aqi": "बाह्य केंद्र AQI आलेख",
        "chart_pm": "बाह्य केंद्र PM2.5 आणि PM10 आलेख",
        "chart_mq": "लोकल MQ-135 कच्चा ADC आलेख",
        "dl_cpcb": "CPCB केंद्र नोंदी डाउनलोड करा (CSV)",
        "dl_mq": "लोकल MQ-135 नोंदी डाउनलोड करा (CSV)",
        "no_cpcb": "अद्याप कोणत्याही CPCB नोंदी उपलब्ध नाहीत.",
        "no_mq": "अद्याप कोणतेही लोकल MQ-135 वाचन नोंदवलेले नाही.",
        "no_alerts": "अद्याप कोणताही अलर्ट ट्रिगर झालेला नाही.",
        "col_ts": "वेळ",
        "col_sev": "तीव्रता",
        "col_src": "स्रोत",
        "col_bz": "बझर वाजला",
        "col_det": "तपशील",
        "yes": "होय",
        "no": "नाही",
        "dq_station": "CPCB मॉनिटरिंग केंद्र",
        "dq_ts": "CPCB स्रोत वेळ",
        "dq_fresh": "बाह्य डेटा ताजेपणा",
        "dq_link": "सिस्टम कनेक्टिव्हिटी",
    },
}

LANG_DISPLAY = {
    "en": "English",
    "hi": "हिन्दी (Hindi)",
    "mr": "मराठी (Marathi)",
}


# ======================== HELPER FUNCTIONS ========================

def fmt_time(iso_str: str | None, never_label: str) -> str:
    if not iso_str:
        return never_label
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00")).astimezone()
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return str(iso_str)


def get_cpcb_aqi_category(aqi: float | None, t: dict) -> str:
    cats = t["aqi_cats"]
    if aqi is None:
        return cats["none"]
    if aqi <= 50:
        return cats["good"]
    if aqi <= 100:
        return cats["sat"]
    if aqi <= 200:
        return cats["mod"]
    if aqi <= 300:
        return cats["poor"]
    if aqi <= 400:
        return cats["vpoor"]
    return cats["sev"]


def style_plotly_light(fig: go.Figure, title_text: str) -> go.Figure:
    """Apply clean light-beige card styling with dark readable text to Plotly charts."""
    fig.update_layout(
        title=dict(text=title_text, font=dict(color="#1E1A16", size=15)),
        paper_bgcolor="#FFFDF9",
        plot_bgcolor="#FAF5EC",
        font=dict(color="#1E1A16", family="Plus Jakarta Sans, Noto Sans Devanagari, sans-serif"),
        margin=dict(l=20, r=20, t=48, b=20),
        legend=dict(font=dict(color="#1E1A16"), bgcolor="rgba(255,253,249,0.8)"),
        xaxis=dict(
            gridcolor="#E7DCCB",
            linecolor="#C5B090",
            tickfont=dict(color="#332C24"),
            title_font=dict(color="#1E1A16"),
        ),
        yaxis=dict(
            gridcolor="#E7DCCB",
            linecolor="#C5B090",
            tickfont=dict(color="#332C24"),
            title_font=dict(color="#1E1A16"),
        ),
    )
    return fig


def build_aqi_gauge(aqi_value: float | None, is_simulated: bool, t: dict) -> go.Figure:
    val = float(aqi_value) if aqi_value is not None else 0.0
    category = get_cpcb_aqi_category(aqi_value, t)
    title_text = t["gauge_sim"] if is_simulated else t["gauge_live"]

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=val,
            number={"suffix": f"  ({category})", "font": {"size": 20, "color": "#1E1A16"}},
            title={"text": title_text, "font": {"size": 14, "color": "#63584B"}},
            gauge={
                "axis": {
                    "range": [0, 500],
                    "tickwidth": 1,
                    "tickcolor": "#63584B",
                    "tickfont": {"color": "#332C24", "size": 11},
                },
                "bgcolor": "#FAF5EC",
                "borderwidth": 1,
                "bordercolor": "#DDD0BC",
                "bar": {"color": "#2C231A", "thickness": 0.22},
                "steps": [
                    {"range": [0, 50], "color": "#86EFAC"},
                    {"range": [50, 100], "color": "#BEF264"},
                    {"range": [100, 200], "color": "#FDE047"},
                    {"range": [200, 300], "color": "#FDBA74"},
                    {"range": [300, 400], "color": "#FCA5A5"},
                    {"range": [400, 500], "color": "#DC2626"},
                ],
            },
        )
    )
    fig.update_layout(
        height=265,
        paper_bgcolor="#FFFDF9",
        font=dict(color="#1E1A16", family="Plus Jakarta Sans, Noto Sans Devanagari, sans-serif"),
        margin=dict(l=22, r=22, t=48, b=10),
    )
    return fig


def render_virtual_oled(device: dict, local_sensor: dict, cpcb: dict, alert: dict) -> str:
    """Mirror the exact 5-line ASCII output on the physical 0.96-inch ESP32 OLED."""
    is_online = device["online"]
    screen_cls = "oled-screen" if is_online else "oled-screen offline"

    sync_tag = "[SYNC OK]" if is_online else "[OFFLINE]"
    mq_str = str(local_sensor["mq135_raw"]) if (is_online and local_sensor["mq135_raw"] is not None) else "---"

    if cpcb["aqi"] is not None:
        aqi_label = "SIM AQI" if cpcb["is_simulated"] else "CPCB AQI"
        aqi_line = f"{aqi_label}: {int(cpcb['aqi'])}"
        pm25_str = str(int(cpcb["pm25"])) if cpcb["pm25"] is not None else "--"
        pm10_str = str(int(cpcb["pm10"])) if cpcb["pm10"] is not None else "--"
        pm_line = f"PM2.5:{pm25_str}  PM10:{pm10_str}"
    else:
        aqi_line = "CPCB AQI: N/A"
        pm_line = "PM2.5:--  PM10:--"

    sev = html.escape(str(alert["severity"])) if is_online else "OFFLINE"
    bz = "ON" if device["buzzer_active"] else "OFF"
    top_cls = "oled-top-band" if is_online else ""

    return f"""
    <div class="oled-bezel">
        <div class="{screen_cls}">
            <div class="{top_cls}">BREATHSAFE {sync_tag}</div>
            <div class="oled-divider"></div>
            <div>MQ135 Raw: {html.escape(mq_str)}</div>
            <div>{html.escape(aqi_line)}</div>
            <div>{html.escape(pm_line)}</div>
            <div class="oled-divider"></div>
            <div>ST:{sev}    BZ:{bz}</div>
        </div>
    </div>
    """


def render_section_header(tag: str, title: str) -> None:
    st.markdown(
        f'<div class="sec-header"><span class="sec-tag">{html.escape(tag)}</span>{html.escape(title)}</div>',
        unsafe_allow_html=True,
    )


def render_info_card(label: str, value: str, accent: str = "sand") -> None:
    st.markdown(
        f"""
        <div class="bs-card card-accent-{accent}">
            <div class="bs-card-label">{html.escape(label)}</div>
            <div class="bs-card-value">{html.escape(value)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ======================== SIDEBAR CONTROLS (LANGUAGE FIRST) ========================

lang_code = st.sidebar.selectbox(
    "Language / भाषा",
    options=["en", "hi", "mr"],
    format_func=lambda code: LANG_DISPLAY[code],
)
t = TEXT[lang_code]

st.sidebar.divider()
st.sidebar.markdown(f"#### {t['breathing_title']}")
profile_key = st.sidebar.selectbox(
    t["select_profile"],
    options=["standard", "allergy", "asthma", "sensitive"],
    format_func=lambda k: t["profiles"][k],
)
profile_label = t["profiles"][profile_key]

st.sidebar.divider()
st.sidebar.markdown(f"#### {t['controls_title']}")
backend_url = st.sidebar.text_input(t["backend_url"], value="http://127.0.0.1:5000").rstrip("/")

st.sidebar.markdown(f"#### {t['sync_settings']}")
auto_refresh = st.sidebar.toggle(t["auto_refresh"], value=True)
refresh_sec = st.sidebar.slider(t["refresh_interval"], min_value=3, max_value=30, value=5)

col_btn1, col_btn2 = st.sidebar.columns(2)
if col_btn1.button(t["btn_refresh"]):
    st.rerun()

if col_btn2.button(t["btn_fetch_cpcb"]):
    try:
        requests.post(f"{backend_url}/refresh-cpcb", timeout=5)
        st.sidebar.success(t["cpcb_requested"])
    except requests.RequestException:
        st.sidebar.error(t["backend_unreachable_short"])


# ======================== FETCH SYNCHRONIZED STATE ========================

try:
    latest_resp = requests.get(f"{backend_url}/latest", timeout=5)
    latest_resp.raise_for_status()
    latest = latest_resp.json()

    history_resp = requests.get(f"{backend_url}/history?limit=100", timeout=5)
    history_resp.raise_for_status()
    history = history_resp.json()
except requests.RequestException as err:
    err_body = t["backend_err_body"].format(url=backend_url)
    st.markdown(
        f"""
        <div class="bs-banner banner-crit">
            <strong>{html.escape(t['backend_err_title'])}</strong> {html.escape(err_body)}<br/>
            <span style="opacity:0.8; font-size:0.85rem;">{html.escape(str(err))}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

device = latest["device"]
local_sensor = latest["local_sensor"]
cpcb = latest["cpcb"]
alert = latest["alert"]


# ======================== HERO HEADER WITH LIVE PILLS ========================

dev_pill_cls = "pill-green" if device["online"] else "pill-red"
dev_pill_txt = t["pill_online"] if device["online"] else t["pill_offline"]

mode_pill_cls = "pill-amber" if (cpcb["is_simulated"] or local_sensor["is_simulated"]) else "pill-beige"
mode_pill_txt = t["pill_sim"] if (cpcb["is_simulated"] or local_sensor["is_simulated"]) else t["pill_live"]

sev = alert["severity"]
sev_pill_cls = "pill-red" if sev == "CRITICAL" else ("pill-amber" if sev == "WARNING" else "pill-green")
sev_pill_txt = t["pill_alert"].format(sev=sev)

st.markdown(
    f"""
    <div class="hero-bar">
        <div>
            <div class="hero-title">{html.escape(t['hero_title'])}</div>
            <div class="hero-sub">{html.escape(t['hero_sub'])}</div>
        </div>
        <div class="badge-row">
            <span class="status-pill {dev_pill_cls}">{html.escape(dev_pill_txt)}</span>
            <span class="status-pill {mode_pill_cls}">{html.escape(mode_pill_txt)}</span>
            <span class="status-pill {sev_pill_cls}">{html.escape(sev_pill_txt)}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ======================== HONESTY & CONNECTIVITY BANNERS ========================

if cpcb["is_simulated"] or local_sensor["is_simulated"]:
    st.markdown(
        f"""
        <div class="bs-banner banner-warn">
            <strong>{html.escape(t['sim_banner_title'])}</strong> {html.escape(t['sim_banner_body'])}
        </div>
        """,
        unsafe_allow_html=True,
    )

if not device["online"]:
    last_seen_text = (
        t["last_sync_ago"].format(
            ts=fmt_time(device["last_seen"], t["never"]),
            sec=device.get("seconds_since_last_seen", "?"),
        )
        if device["last_seen"]
        else t["no_heartbeat"]
    )
    st.markdown(
        f"""
        <div class="bs-banner banner-crit">
            <strong>{html.escape(t['off_banner_title'])}</strong>
            {html.escape(t['off_banner_body'].format(last_seen=last_seen_text))}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# 01. AIR QUALITY OVERVIEW
# ==============================================================================

render_section_header("01", t["sec_01"])
ov_left, ov_right = st.columns([1.25, 1.75])

with ov_left:
    st.plotly_chart(build_aqi_gauge(cpcb["aqi"], cpcb["is_simulated"], t))

with ov_right:
    st.caption(t["ext_caption"].format(station=cpcb["station_name"]))
    m1, m2, m3 = st.columns(3)
    m1.metric(
        t["m_aqi"],
        f"{cpcb['aqi']:.0f}" if cpcb["aqi"] is not None else "N/A",
        delta=cpcb["freshness_status"],
        delta_color="off",
    )
    m2.metric(t["m_pm25"], f"{cpcb['pm25']:.1f}" if cpcb["pm25"] is not None else "N/A")
    m3.metric(t["m_pm10"], f"{cpcb['pm10']:.1f}" if cpcb["pm10"] is not None else "N/A")

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    st.caption(t["loc_caption"])
    l1, l2 = st.columns(2)
    mq_display = f"{local_sensor['mq135_raw']}" if local_sensor["mq135_raw"] is not None else "N/A"
    mq_state = t["state_live"] if local_sensor["is_live"] else t["state_stale"]
    l1.metric(t["m_mq135"], mq_display, delta=mq_state, delta_color="off")
    l2.metric(t["m_loc_time"], fmt_time(local_sensor["recorded_at"], t["never"]))

st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)


# ==============================================================================
# 02. PERSONAL RESPIRATORY SHIELD (BREATHING PROFILE + MASK & VENTILATION)
# ==============================================================================

PROFILES = {
    "standard":  {"aqi_warn": 200, "aqi_crit": 300, "mq_warn": 1800, "spike_jump": 350},
    "allergy":   {"aqi_warn": 150, "aqi_crit": 250, "mq_warn": 1550, "spike_jump": 250},
    "asthma":    {"aqi_warn": 100, "aqi_crit": 200, "mq_warn": 1350, "spike_jump": 200},
    "sensitive": {"aqi_warn": 100, "aqi_crit": 200, "mq_warn": 1450, "spike_jump": 220},
}

cfg = PROFILES[profile_key]
cur_aqi = cpcb["aqi"]
cur_mq = local_sensor["mq135_raw"] if local_sensor["is_live"] else None

sudden_spike = False
spike_delta = 0
sensor_hist = history.get("sensor_history", [])
if local_sensor["is_live"] and cur_mq is not None and len(sensor_hist) >= 4:
    recent_baseline = sum(r["mq135_raw"] for r in sensor_hist[-4:-1]) / 3.0
    spike_delta = int(cur_mq - recent_baseline)
    if spike_delta >= cfg["spike_jump"]:
        sudden_spike = True

outdoor_crit = cur_aqi is not None and cur_aqi >= cfg["aqi_crit"]
outdoor_warn = cur_aqi is not None and cur_aqi >= cfg["aqi_warn"]
indoor_high = cur_mq is not None and (cur_mq >= cfg["mq_warn"] or sudden_spike)

render_section_header("02", t["sec_02"].format(profile=profile_label))

if outdoor_crit and indoor_high:
    risk_state = "high"
    risk_badge = t["risk_high"]
    banner_cls = "banner-crit"
    card_accent = "crit"
    mask_action = t["mask_high"]
    room_action = t["vent_high"]
    banner_msg = t["msg_high"]
elif outdoor_crit or outdoor_warn:
    risk_state = "out"
    risk_badge = t["risk_out"]
    banner_cls = "banner-warn"
    card_accent = "warn"
    mask_action = t["mask_out"]
    room_action = t["vent_out"]
    banner_msg = t["msg_out"].format(aqi=f"{cur_aqi:.0f}", limit=cfg["aqi_warn"])
elif indoor_high:
    risk_state = "in"
    risk_badge = t["risk_in"]
    banner_cls = "banner-warn"
    card_accent = "warn"
    mask_action = t["mask_in"]
    room_action = t["vent_in"]
    banner_msg = (
        t["msg_in_spike"].format(delta=spike_delta)
        if sudden_spike
        else t["msg_in_level"].format(mq=cur_mq, limit=cfg["mq_warn"])
    )
else:
    risk_state = "ok"
    risk_badge = t["risk_ok"]
    banner_cls = "banner-ok"
    card_accent = "ok"
    mask_action = t["mask_ok"]
    room_action = t["vent_ok"]
    banner_msg = t["msg_ok"]

st.markdown(
    f'<div class="bs-banner {banner_cls}"><strong>{html.escape(risk_badge)}:</strong> {html.escape(banner_msg)}</div>',
    unsafe_allow_html=True,
)

p1, p2, p3 = st.columns(3)
with p1:
    render_info_card(t["lbl_mask"], mask_action, accent=card_accent)
with p2:
    render_info_card(t["lbl_vent"], room_action, accent=card_accent)
with p3:
    if profile_key == "asthma" and risk_state != "ok":
        render_info_card(t["lbl_ready"], t["tip_asthma"], accent="warn")
    elif profile_key != "standard" and risk_state != "ok":
        render_info_card(t["lbl_sens"], t["tip_sens"], accent="warn")
    else:
        render_info_card(t["lbl_act"], t["tip_ok"], accent="ok")

st.caption(t["disclaimer"])
st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)


# ==============================================================================
# 03. VIRTUAL DEVICE — SYNCHRONIZED ESP32 TWIN + LIVE OLED MIRROR
# ==============================================================================

render_section_header("03", t["sec_03"])
twin_oled_col, twin_metrics_col = st.columns([1.1, 2.2])

with twin_oled_col:
    st.caption(t["oled_cap"])
    st.markdown(render_virtual_oled(device, local_sensor, cpcb, alert), unsafe_allow_html=True)

with twin_metrics_col:
    r1c1, r1c2, r1c3 = st.columns(3)
    r1c1.metric(t["v_conn"], device["status"])
    r1c2.metric(t["v_sync"], fmt_time(device["last_seen"], t["never"]))
    r1c3.metric(t["v_buzz"], t["buzz_on"] if device["buzzer_active"] else t["buzz_off"])

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

    r2c1, r2c2, r2c3 = st.columns(3)
    r2c1.metric(t["v_mq"], device["mq135_status"])
    r2c2.metric(t["v_oled"], device["oled_status"])
    rssi_display = f"{device['wifi_rssi']} dBm" if device["wifi_rssi"] is not None else "N/A"
    r2c3.metric(t["v_wifi"], rssi_display)

st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)


# ==============================================================================
# 04. HISTORICAL MONITORING & CSV EXPORT
# ==============================================================================

render_section_header("04", t["sec_04"])
tab_cpcb, tab_mq = st.tabs([t["tab_cpcb"], t["tab_mq"]])

cpcb_df = pd.DataFrame(history.get("cpcb_history", []))
sensor_df = pd.DataFrame(sensor_hist)

with tab_cpcb:
    if not cpcb_df.empty:
        cpcb_df["fetched_at"] = pd.to_datetime(cpcb_df["fetched_at"])
        g1, g2 = st.columns(2)
        with g1:
            fig_aqi = px.line(
                cpcb_df,
                x="fetched_at",
                y="aqi",
                markers=True,
                color_discrete_sequence=["#8B6843"],
                labels={"fetched_at": "Time (UTC)", "aqi": "AQI"},
            )
            st.plotly_chart(style_plotly_light(fig_aqi, t["chart_aqi"]))
        with g2:
            fig_pm = px.line(
                cpcb_df,
                x="fetched_at",
                y=["pm25", "pm10"],
                markers=True,
                color_discrete_sequence=["#B45309", "#0369A1"],
                labels={"fetched_at": "Time (UTC)", "value": "µg/m³", "variable": "Pollutant"},
            )
            st.plotly_chart(style_plotly_light(fig_pm, t["chart_pm"]))

        st.download_button(
            label=t["dl_cpcb"],
            data=cpcb_df.to_csv(index=False).encode("utf-8"),
            file_name="breathsafe_cpcb_history.csv",
            mime="text/csv",
            key="dl_cpcb_csv",
        )
    else:
        st.caption(t["no_cpcb"])

with tab_mq:
    if not sensor_df.empty:
        sensor_df["recorded_at"] = pd.to_datetime(sensor_df["recorded_at"])
        fig_mq = px.line(
            sensor_df,
            x="recorded_at",
            y="mq135_raw",
            markers=True,
            color_discrete_sequence=["#3B2E22"],
            labels={"recorded_at": "Time (UTC)", "mq135_raw": "MQ-135 Raw ADC (0–4095)"},
        )
        st.plotly_chart(style_plotly_light(fig_mq, t["chart_mq"]))

        st.download_button(
            label=t["dl_mq"],
            data=sensor_df.to_csv(index=False).encode("utf-8"),
            file_name="breathsafe_mq135_history.csv",
            mime="text/csv",
            key="dl_mq_csv",
        )
    else:
        st.caption(t["no_mq"])

st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)


# ==============================================================================
# 05. ALERT MANAGEMENT
# ==============================================================================

render_section_header("05", t["sec_05"])

alert_banner_cls = "banner-crit" if sev == "CRITICAL" else ("banner-warn" if sev == "WARNING" else "banner-ok")
st.markdown(
    f'<div class="bs-banner {alert_banner_cls}"><strong>{html.escape(sev)} ({html.escape(alert["source"])}):</strong> {html.escape(alert["summary"])}</div>',
    unsafe_allow_html=True,
)

alerts_df = pd.DataFrame(history.get("alerts", []))
if not alerts_df.empty:
    alerts_df["created_at"] = alerts_df["created_at"].apply(lambda x: fmt_time(x, t["never"]))
    alerts_df["buzzer_triggered"] = alerts_df["buzzer_triggered"].apply(lambda x: t["yes"] if x else t["no"])
    alerts_df = alerts_df.rename(
        columns={
            "created_at": t["col_ts"],
            "severity": t["col_sev"],
            "source": t["col_src"],
            "buzzer_triggered": t["col_bz"],
            "message": t["col_det"],
        }
    )
    st.dataframe(
        alerts_df[[t["col_ts"], t["col_sev"], t["col_src"], t["col_bz"], t["col_det"]]],
        hide_index=True,
    )
else:
    st.caption(t["no_alerts"])

st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)


# ==============================================================================
# 06. DATA QUALITY & CONNECTIVITY
# ==============================================================================

render_section_header("06", t["sec_06"])
q1, q2, q3, q4 = st.columns(4)
with q1:
    render_info_card(t["dq_station"], str(cpcb["station_name"]), accent="sand")
with q2:
    render_info_card(t["dq_ts"], fmt_time(cpcb["source_timestamp"], t["never"]), accent="sand")
with q3:
    fresh_accent = "ok" if cpcb["freshness_status"] == "FRESH" else ("warn" if cpcb["freshness_status"] in ("DELAYED", "SIMULATED") else "crit")
    render_info_card(t["dq_fresh"], str(cpcb["freshness_status"]), accent=fresh_accent)
with q4:
    conn_accent = "ok" if device["online"] else "crit"
    render_info_card(
        t["dq_link"],
        f"Backend: ONLINE  |  ESP32: {device['status']}  |  Wi-Fi: {rssi_display}",
        accent=conn_accent,
    )


# ======================== AUTO-REFRESH LOOP ========================
if auto_refresh:
    time.sleep(refresh_sec)
    st.rerun()
