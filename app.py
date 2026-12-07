import html as py_html
import os
import pandas as pd
import requests
import streamlit as st
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

st.set_page_config(
    page_title="국회 법안·입법예고 / 보도자료 통합 대시보드",
    page_icon="📰",
    layout="wide",
)

CSS_STYLE = """
<style>
[data-testid="stStatusWidget"] { visibility: hidden !important; display: none !important; }

html, body, [data-testid="stAppViewContainer"], .stApp, .main {
    background-color: #f8fafc !important;
    color: #000000 !important;
    -webkit-font-smoothing: antialiased !important;
}

.block-container {
    max-width: 1440px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
}

.hero-card {
    background: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%);
    border: 1px solid #94a3b8;
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 14px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}

.hero-main {
    font-size: 1.6rem;
    font-weight: 800;
    color: #000000 !important;
    letter-spacing: -0.02em;
    line-height: 1.3;
    word-break: keep-all;
    margin: 0;
}

.hero-sub {
    font-size: 1.05rem;
    font-weight: 700;
    color: #1d4ed8 !important;
    margin-top: 4px;
    word-break: keep-all;
}

.hero-badge {
    background-color: #ffffff;
    border: 1px solid #1d4ed8;
    color: #1e3a8a !important;
    font-size: 0.85rem;
    font-weight: 800;
    padding: 6px 12px;
    border-radius: 999px;
    white-space: nowrap;
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 14px;
}

.kpi-box {
    background-color: #ffffff;
    border: 1px solid #94a3b8;
    border-radius: 12px;
    padding: 14px 18px;
}

.kpi-label {
    font-size: 0.85rem;
    font-weight: 700;
    color: #334155 !important;
    margin-bottom: 4px;
}

.kpi-value {
    font-size: 1.35rem;
    font-weight: 800;
    color: #000000 !important;
}

div[data-testid="stTextInput"] label,
div[data-testid="stTextInput"] label p {
    color: #000000 !important;
    font-weight: 800 !important;
    font-size: 0.95rem !important;
}

div[data-testid="stTextInput"] input {
    background-color: #ffffff !important;
    color: #000000 !important;
    font-weight: 600 !important;
    border: 1.5px solid #64748b !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    font-size: 0.95rem !important;
}

.stButton > button {
    width: 100%;
    background-color: #ffffff !important;
    color: #000000 !important;
    border: 1.5px solid #64748b !important;
    border-radius: 10px !important;
    padding: 0.55rem 0.9rem !important;
    font-weight: 800 !important;
}

.stButton > button:hover {
    background-color: #1d4ed8 !important;
    color: #ffffff !important;
    border-color: #1d4ed8 !important;
}

div[data-baseweb="tab-list"] {
    background-color: #e2e8f0 !important;
    border: 1px solid #94a3b8 !important;
    border-radius: 12px !important;
    padding: 6px !important;
    gap: 6px !important;
    margin-top: 10px !important;
    flex-wrap: nowrap !important;
    overflow-x: auto !important;
}

div[data-baseweb="tab-highlight"],
div[data-baseweb="tab-border"] {
    background-color: transparent !important;
    display: none !important;
}

div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="false"] {
    background-color: #ffffff !important;
    color: #000000 !important;
    border: 1.5px solid #64748b !important;
    border-radius: 8px !important;
    padding: 9px 15px !important;
    white-space: nowrap !important;
    opacity: 1 !important;
}

div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="false"] [data-testid="stMarkdownContainer"] p,
div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="false"] span,
div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="false"] div {
    color: #000000 !important;
    font-weight: 800 !important;
    font-size: 0.96rem !important;
    opacity: 1 !important;
}

div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="false"]:hover {
    background-color: #dbeafe !important;
    border-color: #1d4ed8 !important;
}

div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] {
    background-color: #1d4ed8 !important;
    color: #ffffff !important;
    border: 1.5px solid #1e3a8a !important;
    border-radius: 8px !important;
    padding: 9px 15px !important;
    white-space: nowrap !important;
    opacity: 1 !important;
}

div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] [data-testid="stMarkdownContainer"] p,
div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] span,
div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] div {
    color: #ffffff !important;
    font-weight: 800 !important;
    font-size: 0.96rem !important;
    opacity: 1 !important;
}

.result-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 14px 0 10px 0;
    font-size: 0.94rem;
    font-weight: 700;
    color: #000000 !important;
}

.result-count strong {
    color: #1d4ed8 !important;
    font-weight: 800;
}

.table-card {
    width: 100%;
    background-color: #ffffff !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
    margin-bottom: 1.5rem !important;
}

.custom-table {
    width: 100%;
    border-collapse: collapse;
    background-color: #ffffff !important;
}

.custom-table th {
    background-color: #cbd5e1 !important;
    color: #000000 !important;
    font-weight: 800 !important;
    font-size: 0.92rem !important;
    padding: 13px 14px !important;
    border-bottom: 2px solid #64748b !important;
    text-align: left !important;
    white-space: nowrap !important;
}

.custom-table td {
    padding: 13px 14px !important;
    border-bottom: 1px solid #cbd5e1 !important;
    color: #000000 !important;
    font-size: 0.95rem !important;
    font-weight: 600 !important;
    vertical-align: middle !important;
    opacity: 1 !important;
}

.custom-table tbody tr:last-child td {
    border-bottom: none !important;
}

.custom-table tbody tr:hover {
    background-color: #eff6ff !important;
}

.nowrap-col {
    white-space: nowrap !important;
}

.org-pill {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 0.85rem;
    font-weight: 800;
    background-color: #f1f5f9;
    color: #000000 !important;
    border: 1px solid #64748b;
}

.org-pill.bill {
    background-color: #e0e7ff;
    color: #0f172a !important;
    border-color: #4f46e5;
}

.org-pill.leg {
    background-color: #fef3c7;
    color: #0f172a !important;
    border-color: #d97706;
}

.dash-link,
.custom-table a.dash-link {
    color: #000000 !important;
    font-weight: 700 !important;
    font-size: 0.98rem !important;
    text-decoration: none !important;
    line-height: 1.45 !important;
    display: inline-block !important;
    opacity: 1 !important;
}

.dash-link:hover,
.custom-table a.dash-link:hover {
    color: #1d4ed8 !important;
    text-decoration: underline !important;
}

@media screen and (max-width: 768px) {
    .kpi-grid {
        grid-template-columns: 1fr;
        gap: 8px;
    }
    .hero-card {
        padding: 16px 18px;
    }
    .hero-main {
        font-size: 1.25rem;
    }
    .hero-sub {
        font-size: 1rem;
    }
    .table-card {
        background: transparent !important;
        border: none !important;
    }
    .custom-table,
    .custom-table thead,
    .custom-table tbody,
    .custom-table th,
    .custom-table td,
    .custom-table tr {
        display: block !important;
    }
    .custom-table thead {
        display: none !important;
    }
    .custom-table tr {
        margin-bottom: 12px !important;
        border: 1.5px solid #94a3b8 !important;
        border-radius: 12px !important;
        padding: 12px 14px !important;
        background-color: #ffffff !important;
    }
    .custom-table td {
        border: none !important;
        border-bottom: 1px solid #e2e8f0 !important;
        position: static !important;
        padding: 7px 0 !important;
        text-align: left !important;
        white-space: normal !important;
        word-break: break-word !important;
        font-size: 0.94rem !important;
    }
    .custom-table td:last-child {
        border-bottom: none !important;
        padding-bottom: 0 !important;
    }
    .custom-table td::before {
        content: attr(data-label) !important;
        display: block !important;
        font-weight: 800 !important;
        color: #334155 !important;
        font-size: 0.78rem !important;
        margin-bottom: 2px !important;
    }
}
</style>
"""

st.markdown(CSS_STYLE, unsafe_allow_html=True)

HERO_HTML = """
<div class="hero-card">
    <div>
        <div class="hero-main">📜 국회 발의 법안 · ⚖️ 정부 입법·행정예고</div>
        <div class="hero-sub">📰 정부·지자체 보도자료 통합 대시보드</div>
    </div>
    <div class="hero-badge">실시간 법안 + 수집 데이터 연동</div>
</div>
"""

st.markdown(HERO_HTML, unsafe_allow_html=True)

ASSEMBLY_API_KEY = "4771fb319fc6421c96f412002daa0e91"


@st.cache_data(ttl=60)
def load_csv_data():
    if not os.path.exists("data.csv"):
        return pd.DataFrame()
    df = pd.read_csv("data.csv")
    df = df.fillna("")
    return df


@st.cache_data(ttl=1800, show_spinner="📜 최신 데이터를 불러오는 중입니다...")
def fetch_live_assembly_bills():
    bills = []
    try:
        url = "https://open.assembly.go.kr/portal/openapi/nzmimeepazxkubdpn"
        params = {
            "KEY": ASSEMBLY_API_KEY,
            "Type": "json",
            "pIndex": 1,
            "pSize": 500,
            "AGE": "22",
        }
        resp = requests.get(url, params=params, timeout=10, verify=False)
        resp.raise_for_status()
        data = resp.json()
        if "nzmimeepazxkubdpn" in data and len(data["nzmimeepazxkubdpn"]) > 1:
            rows = data["nzmimeepazxkubdpn"][1].get("row", [])
            for r in rows:
                bill_id = str(r.get("BILL_ID", "") or "").strip()
                comm = str(r.get("COMMITTEE", "") or "").strip()
                title = str(r.get("BILL_NAME", "") or "").strip()
                if not bill_id or not title:
                    continue
                link = f"https://likms.assembly.go.kr/bill/bi/billDetailPage.do?billId={bill_id}"

                is_kokto = "국토" in comm or (
                    not comm
                    and any(
                        kw in title
                        for kw in [
                            "국토",
                            "건축",
                            "주택",
                            "도로",
                            "철도",
                            "토지",
                            "부동산",
                            "교통",
                            "물류",
                        ]
                    )
                )
                is_hwan = any(kw in comm for kw in ["환경", "노동", "기후"]) or (
                    not comm
                    and any(
                        kw in title
                        for kw in [
                            "기후",
                            "환경",
                            "폐기물",
                            "대기",
                            "노동",
                            "고용",
                            "근로",
                            "에너지",
                            "전력",
                            "신재생",
                            "탄소",
                            "생태",
                            "수질",
                        ]
                    )
                )
                is_jungmu = "정무" in comm or (
                    not comm
                    and any(
                        kw in title
                        for kw in [
                            "금융",
                            "공정거래",
                            "보훈",
                            "자본시장",
                            "가상자산",
                            "가맹",
                            "하도급",
                        ]
                    )
                )

                base = {
                    "담당부서": f"발의: {r.get('PROPOSER', '국회의원')}",
                    "날짜": str(r.get("PROPOSE_DT", "") or ""),
                    "제목": title,
                    "링크": link,
                }
                if is_kokto:
                    bills.append({"기관": "📜 국토교통위원회", **base})
                elif is_hwan:
                    bills.append({"기관": "📜 기후에너지환경노동위원회", **base})
                elif is_jungmu:
                    bills.append({"기관": "📜 정무위원회", **base})
    except Exception:
        pass
    return pd.DataFrame(bills)


col_search, col_btn = st.columns([8.2, 1.8])
with col_btn:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if st.button("🔄 화면 새로고침 (즉시로딩)"):
        load_csv_data.clear()
        st.rerun()

df_csv = load_csv_data()
df_bills = fetch_live_assembly_bills()
df_total = pd.concat([df_csv, df_bills], ignore_index=True)

if df_total.empty:
    st.info("데이터 수집 로봇이 작동 중입니다. 잠시 후 새로고침 해주세요.")
else:
    for col in ["기관", "담당부서", "날짜", "제목", "링크"]:
        if col not in df_total.columns:
            df_total[col] = ""
    df_total = df_total.fillna("")
    df_total = df_total.drop_duplicates(subset=["기관", "제목", "날짜"], keep="first")
    df_total["sort_date"] = pd.to_datetime(
        df_total["날짜"].astype(str).str.extract(r"(\d{4}[-./]\d{2}[-./]\d{2})")[0],
        errors="coerce",
    )
    df_total = (
        df_total.sort_values(by="sort_date", ascending=False, na_position="last")
        .drop(columns=["sort_date"])
        .reset_index(drop=True)
    )

    with col_search:
        search_kw = st.text_input(
            "🔍 실시간 통합 검색 (제목, 담당부서, 대표발의자)",
            "",
            placeholder="검색어를 입력하면 전체 목록에서 즉시 필터링됩니다...",
        )

    if search_kw:
        df_total = df_total[
            df_total["제목"].astype(str).str.contains(search_kw, case=False, na=False, regex=False)
            | df_total["담당부서"].astype(str).str.contains(search_kw, case=False, na=False, regex=False)
        ]

    valid_dates = pd.to_datetime(
        df_total["날짜"].astype(str).str.extract(r"(\d{4}[-./]\d{2}[-./]\d{2})")[0],
        errors="coerce",
    ).dropna()
    latest_date_label = valid_dates.max().strftime("%Y-%m-%d") if not valid_dates.empty else "-"
    org_count = df_total["기관"].nunique()

    kpi_html = f"""
    <div class="kpi-grid">
        <div class="kpi-box">
