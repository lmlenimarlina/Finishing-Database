import urllib.parse
import streamlit as st
import pandas as pd
from datetime import datetime
import pytz

st.set_page_config(
    page_title="Dashboard WIP Finishing",
    page_icon="📊",
    layout="wide"
)

SPREADSHEET_ID = "1Mfb4gXbdpWGoHhBGh4c90uVhRlOLXbJe3wGTMgBvEhs"

# Palet Warna Kustom
PALETTE = {
    "bg_dark": "#1F3123",     # Hijau tua
    "accent": "#BE6C11",      # Oranye tembaga
    "sand": "#CFAC7F",        # Krem keemasan
    "cream": "#F0DFC1",       # Krem terang
}

BULAN_ID = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
    5: "Mei", 6: "Jun", 7: "Jul", 8: "Agu",
    9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"
}

def apply_custom_theme():
    st.markdown(
        f"""
        <style>
            .stApp {{
                background-color: {PALETTE["bg_dark"]};
                color: {PALETTE["cream"]};
            }}
            [data-testid="stSidebar"] {{
                background-color: #162419;
                border-right: 1px solid {PALETTE["sand"]};
            }}
            [data-testid="stSidebar"] * {{
                color: {PALETTE["cream"]};
            }}
            h1, h2, h3, h4, p, label, .stMarkdown {{
                color: {PALETTE["cream"]} !important;
            }}
            [data-testid="stMetric"] {{
                background-color: {PALETTE["cream"]};
                border: 2px solid {PALETTE["sand"]};
                border-left: 6px solid {PALETTE["accent"]};
                border-radius: 10px;
                padding: 12px 16px;
            }}
            [data-testid="stMetricLabel"] {{
                color: {PALETTE["bg_dark"]} !important;
                font-weight: 700;
            }}
            [data-testid="stMetricValue"] {{
                color: {PALETTE["accent"]} !important;
                font-weight: 800;
            }}
            .stButton > button {{
                background-color: {PALETTE["accent"]};
                color: {PALETTE["cream"]} !important;
                border: 1px solid {PALETTE["sand"]};
                border-radius: 8px;
                font-weight: 700;
            }}
            .stButton > button:hover {{
                background-color: {PALETTE["sand"]};
                color: {PALETTE["bg_dark"]} !important;
            }}
            .stTabs [data-baseweb="tab-list"] {{
                gap: 8px;
            }}
            .stTabs [data-baseweb="tab"] {{
                background-color: #29402E;
                color: {PALETTE["cream"]} !important;
                border: 1px solid {PALETTE["sand"]};
                border-radius: 8px 8px 0 0;
                padding: 8px 16px;
                font-weight: 600;
            }}
            .stTabs [aria-selected="true"] {{
                background-color: {PALETTE["accent"]} !important;
                color: {PALETTE["cream"]} !important;
                border-color: {PALETTE["sand"]} !important;
            }}
            hr {{
                border-color: {PALETTE["sand"]} !important;
                opacity: 0.45;
            }}
        </style>
        """,
        unsafe_allow_html=True
    )

def get_today_sheet_name():
    tz = pytz.timezone("Asia/Jakarta")
    now = datetime.now(tz)
    return f"{now.day} {BULAN_ID[now.month]}"

def build_csv_url(sheet_name: str) -> str:
    encoded_sheet = urllib.parse.quote(sheet_name)
    return (
        f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}"
        f"/gviz/tq?tqx=out:csv&sheet={encoded_sheet}"
    )

@st.cache_data(ttl=60)
def load_sheet_by_name(sheet_name: str):
    url = build_csv_url(sheet_name)
    df = pd.read_csv(url, header=None, dtype=str).fillna("")
    return df.values.tolist()

def style_wip_table(df):
    def highlight_rows(row):
        row_str = " ".join(str(v) for v in row.values).upper()
        if "TOTAL WIP FINISH" in row_str:
            return [f"background-color: {PALETTE['accent']}; font-weight: bold; color: {PALETTE['cream']}"] * len(row)
        elif "TOTAL" in row_str:
            return [f"background-color: {PALETTE['sand']}; font-weight: bold; color: {PALETTE['bg_dark']}"] * len(row)
        elif "BARANG FINISH" in row_str:
            return [f"background-color: {PALETTE['cream']}; font-weight: bold; color: {PALETTE['bg_dark']}"] * len(row)
        elif "NO" in str(row.iloc[0]).upper() and "PROSES" in str(row.iloc[1]).upper():
            return [f"background-color: {PALETTE['bg_dark']}; font-weight: bold; color: {PALETTE['cream']}"] * len(row)
        return [f"background-color: {PALETTE['cream']}; color: {PALETTE['bg_dark']}"] * len(row)

    return df.style.apply(highlight_rows, axis=1)

def main():
    apply_custom_theme()
    today_sheet = get_today_sheet_name()

    with st.sidebar:
        st.header("⚙️ Pengaturan Sheet")
        mode_tanggal = st.radio(
            "Mode Pemilihan Sheet:",
            ["Otomatis (Tanggal Hari Ini)", "Input Nama Sheet Manual"],
            index=0
        )
        if mode_tanggal == "Input Nama Sheet Manual":
            target_sheet = st.text_input("Nama Sheet (contoh: 15 Des)", value=today_sheet).strip()
        else:
            target_sheet = today_sheet

        if st.button("🔄 Refresh Data Sekarang"):
            st.cache_data.clear()
            st.rerun()

    try:
        raw_data = load_sheet_by_name(target_sheet)
    except Exception as e:
        st.error(
            f"Gagal memuat sheet **{target_sheet}**. Pastikan:\n"
            "1. Pengaturan Share Google Sheets sudah **Anyone with the link — Viewer**.\n"
            "2. Nama tab sheet sesuai format (misalnya `15 Des`) dan sudah tersedia di spreadsheet."
        )
        st.exception(e)
        return

    if not raw_data:
        st.warning("Sheet kosong.")
        return

    max_cols = max(len(r) for r in raw_data)
    padded_data = [r + [""] * (max_cols - len(r)) for r in raw_data]
    df_full = pd.DataFrame(padded_data)

    date_val = df_full.iloc[1, 1] if len(df_full) > 1 and max_cols > 1 else target_sheet
    time_val = df_full.iloc[2, 1] if len(df_full) > 2 and max_cols > 1 else "-"

    st.title(f"📋 WIP FINISHING — Sheet: {target_sheet}")
    col_info1, col_info2, col_info3 = st.columns(3)
    col_info1.metric("📅 Date (Sheet)", date_val if date_val else target_sheet)
    col_info2.metric("⏰ Time Update", time_val if time_val else "-")
    col_info3.metric("📄 Active Tab", target_sheet)

    st.divider()

    # Siapkan tabel utama (Kolom A-K)
    df_left = df_full.iloc[3:, :11].copy()
    headers_left = [
        "NO", "PROSES", "No. PO", "COLOUR", "S/G",
        "GRADE", "THICKNESS", "SIZE", "LBR", "SF", "KET"
    ]
    df_left.columns = headers_left
    df_left = df_left.iloc[2:].reset_index(drop=True)
    df_left = df_left[df_left.apply(lambda r: any(str(x).strip() != "" for x in r), axis=1)]

    tab_penuh, tab_terpisah = st.tabs([
        "🖥️ Tampilan Penuh Sheet",
        "📑 Tampilan Per Blok Tabel"
    ])

    with tab_penuh:
        st.subheader("Data WIP Finishing & Barang Finish")
        st.dataframe(
            style_wip_table(df_left),
            use_container_width=True,
            height=850,
            hide_index=True
        )

    with tab_terpisah:
        split_idx = None
        for idx, row in df_left.iterrows():
            if "BARANG FINISH" in " ".join(str(v) for v in row.values).upper():
                split_idx = idx
                break

        if split_idx is not None:
            df_wip_only = df_left.iloc[:split_idx].copy()
            df_finish_only = df_left.iloc[split_idx + 2:].copy()
            df_finish_only.columns = [
                "NO", "TGL KIRIM", "No. PO", "COLOUR", "S/G",
                "GRADE", "THICKNESS", "SIZE", "LBR", "SF", "KET"
            ]

            st.subheader("A. Tabel WIP Finishing")
            st.dataframe(style_wip_table(df_wip_only), use_container_width=True, height=550, hide_index=True)

            st.subheader("B. Tabel Barang Finish (Reproses / Embos)")
            st.dataframe(style_wip_table(df_finish_only), use_container_width=True, height=350, hide_index=True)
        else:
            st.dataframe(style_wip_table(df_left), use_container_width=True, height=750, hide_index=True)

if __name__ == "__main__":
    main()
