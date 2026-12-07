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

st.markdown(
    """
    <style>
    [data-testid="stStatusWidget"] { visibility: hidden !important; display: none !important; }
    html, body, [data-testid="stAppViewContainer"], .stApp, .main {
        background-color: #f8fafc !important;
        color: #000000 !important;
    }
    .block-container {
        max-width: 1440px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
    }
    .hero-card {
        background: #ffffff;
        border: 1.5px solid #94a3b8;
        border-radius: 14px;
        padding: 18px 24px;
        margin-bottom: 14px;
    }
    .hero-main {
        font-size: 1.55rem;
        font-weight: 800;
        color: #000000 !important;
        margin: 0;
    }
    .hero-sub {
        font-size: 1.05rem;
        font-weight: 700;
        color: #1d4ed8 !important;
        margin-top: 4px;
    }
    .kpi-row {
        display: flex;
        gap: 12px;
        margin-bottom: 14px;
        flex-wrap: wrap;
    }
    .kpi-item {
        flex: 1;
        min-width: 180px;
        background: #ffffff;
        border: 1.5px solid #94a3b8;
        border-radius: 10px;
        padding: 12px 16px;
    }
    .kpi-title {
        font-size: 0.82rem;
        font-weight: 700;
        color: #334155;
    }
    .kpi-num {
        font-size: 1.3rem;
        font-weight: 800;
        color: #000000;
        margin-top: 2px;
    }
    div[data-baseweb="tab-list"] {
        background-color: #e2e8f0 !important;
        border: 1px solid #94a3b8 !important;
        border-radius: 10px !important;
        padding: 6px !important;
        gap: 6px !important;
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
    }
    div[data-baseweb="tab-highlight"],
    div[data-baseweb="tab-border"] {
        display: none !important;
    }
    div[data-baseweb="tab-list"] button[data-baseweb="tab"] {
        background-color: #ffffff !important;
        border: 1.5px solid #64748b !important;
        border-radius: 8px !important;
        padding: 8px 14px !important;
        white-space: nowrap !important;
        opacity: 1 !important;
    }
    div[data-baseweb="tab-list"] button[data-baseweb="tab"] * {
        color: #000000 !important;
        font-weight: 800 !important;
        font-size: 0.95rem !important;
        opacity: 1 !important;
    }
    div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #1d4ed8 !important;
        border-color: #1e3a8a !important;
    }
    div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] * {
        color: #ffffff !important;
    }
    .custom-table {
        width: 100%;
        border-collapse: collapse;
        background-color: #ffffff !important;
        border: 1.5px solid #94a3b8;
    }
    .custom-table th {
        background-color: #cbd5e1 !important;
        color: #000000 !important;
        font-weight: 800 !important;
        padding: 12px 14px;
        border-bottom: 2px solid #64748b;
        text-align: left;
        white-space: nowrap;
    }
    .custom-table td {
        padding: 12px 14px;
        border-bottom: 1px solid #cbd5e1;
        color: #000000 !important;
        font-weight: 600;
        vertical-align: middle;
    }
    .custom-table tr:hover {
        background-color: #eff6ff !important;
    }
    .nowrap-col {
        white-space: nowrap;
    }
    a.dash-link {
        color: #000000 !important;
        font-weight: 700 !important;
        font-size: 0.97rem !important;
        text-decoration: none !important;
        opacity: 1 !important;
    }
    a.dash-link:hover {
        color: #1d4ed8 !important;
        text-decoration: underline !important;
    }
    @media screen and (max-width: 768px) {
        .custom-table, .custom-table thead, .custom-table tbody,
        .custom-table th, .custom-table td, .custom-table tr {
            display: block !important;
        }
        .custom-table thead { display: none !important; }
        .custom-table tr {
            margin-bottom: 12px;
            border: 1.5px solid #94a3b8;
            border-radius: 10px;
            padding: 10px 12px;
            background: #ffffff !important;
        }
        .custom-table td {
            border: none !important;
            border-bottom: 1px solid #e2e8f0 !important;
            padding: 6px 0 !important;
            white-space: normal !important;
        }
        .custom-table td::before {
            content: attr(data-label);
            display: block;
            font-weight: 800;
            color: #334155;
            font-size: 0.78rem;
            margin-bottom: 2px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="hero-card">'
    '<div class="hero-main">📜 국회 발의 법안 · ⚖️ 정부 입법·행정예고</div>'
    '<div class="hero-sub">📰 정부·지자체 보도자료 통합 대시보드</div>'
    '</div>',
    unsafe_allow_html=True,
)

ASSEMBLY_API_KEY = "4771fb319fc6421c96f412002daa0e91"


@st.cache_data(ttl=60)
def load_csv_data():
    if not os.path.exists("data.csv"):
        return pd.DataFrame(columns=["기관", "담당부서", "날짜", "제목", "링크"])
    df = pd.read_csv("data.csv")
    return df.fillna("")


@st.cache_data(ttl=1800, show_spinner="📜 국회 법안 데이터를 불러오는 중입니다...")
def fetch_live_assembly_bills():
    bills = []
    try:
        url = "https://open.assembly.go.kr/portal/openapi/nzmimeepazxkubdpn"
        params = {"KEY": ASSEMBLY_API_KEY, "Type": "json", "pIndex": 1, "pSize": 500, "AGE": "22"}
        resp = requests.get(url, params=params, timeout=10, verify=False)
        resp.raise_for_status()
        data = resp.json()
        rows = data.get("nzmimeepazxkubdpn", [None, {}])[1].get("row", [])
        for r in rows:
            bill_id = str(r.get("BILL_ID", "") or "").strip()
            comm = str(r.get("COMMITTEE", "") or "").strip()
            title = str(r.get("BILL_NAME", "") or "").strip()
            if not bill_id or not title:
                continue
            link = f"https://likms.assembly.go.kr/bill/bi/billDetailPage.do?billId={bill_id}"

            is_kokto = "국토" in comm or (not comm and any(kw in title for kw in ["국토", "건축", "주택", "도로", "철도", "토지", "부동산", "교통", "물류"]))
            is_hwan = any(kw in comm for kw in ["환경", "노동", "기후"]) or (not comm and any(kw in title for kw in ["기후", "환경", "폐기물", "대기", "노동", "고용", "근로", "에너지", "전력", "신재생", "탄소", "생태", "수질"]))
            is_jungmu = "정무" in comm or (not comm and any(kw in title for kw in ["금융", "공정거래", "보훈", "자본시장", "가상자산", "가맹", "하도급"]))

            base = {"담당부서": f"발의: {r.get('PROPOSER', '국회의원')}", "날짜": str(r.get("PROPOSE_DT", "") or ""), "제목": title, "링크": link}
            if is_kokto:
                bills.append({"기관": "📜 국토교통위원회", **base})
            elif is_hwan:
                bills.append({"기관": "📜 기후에너지환경노동위원회", **base})
            elif is_jungmu:
                bills.append({"기관": "📜 정무위원회", **base})
    except Exception:
        pass
    return pd.DataFrame(bills, columns=["기관", "담당부서", "날짜", "제목", "링크"])


col_search, col_btn = st.columns([8.2, 1.8])
with col_btn:
    st.write("")
    if st.button("🔄 화면 새로고침 (즉시로딩)"):
        load_csv_data.clear()
        st.rerun()

with col_search:
    search_kw = st.text_input("🔍 실시간 통합 검색 (제목, 담당부서, 대표발의자)", "")

df_csv = load_csv_data()
df_bills = fetch_live_assembly_bills()
df_total = pd.concat([df_csv, df_bills], ignore_index=True)

if df_total.empty:
    st.info("데이터 수집 로봇이 작동 중입니다. 잠시 후 새로고침 해주세요.")
else:
    for col in ["기관", "담당부서", "날짜", "제목", "링크"]:
        if col not in df_total.columns:
            df_total[col] = ""
    df_total = df_total.fillna("").drop_duplicates(subset=["기관", "제목", "날짜"], keep="first")
    df_total["sort_date"] = pd.to_datetime(
        df_total["날짜"].astype(str).str.extract(r"(\d{4}[-./]\d{2}[-./]\d{2})")[0],
        errors="coerce",
    )
    df_total = df_total.sort_values(by="sort_date", ascending=False, na_position="last").drop(columns=["sort_date"]).reset_index(drop=True)

    if search_kw:
        df_total = df_total[
            df_total["제목"].astype(str).str.contains(search_kw, case=False, na=False, regex=False)
            | df_total["담당부서"].astype(str).str.contains(search_kw, case=False, na=False, regex=False)
        ]

    valid_dates = pd.to_datetime(
        df_total["날짜"].astype(str).str.extract(r"(\d{4}[-./]\d{2}[-./]\d{2})")[0],
        errors="coerce",
    ).dropna()
    latest_dt = valid_dates.max().strftime("%Y-%m-%d") if not valid_dates.empty else "-"

    st.markdown(
        f'<div class="kpi-row">'
        f'<div class="kpi-item"><div class="kpi-title">전체 건수</div><div class="kpi-num">{len(df_total):,}건</div></div>'
        f'<div class="kpi-item"><div class="kpi-title">최신 날짜</div><div class="kpi-num">{latest_dt}</div></div>'
        f'<div class="kpi-item"><div class="kpi-title">기관·상임위 수</div><div class="kpi-num">{df_total["기관"].nunique():,}곳</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    tab_names = [
        "전체 보기", "📜 국토교통위원회", "📜 기후에너지환경노동위원회", "📜 정무위원회",
        "⚖️ 입법예고", "⚖️ 행정예고", "국토교통부", "기후에너지환경부",
        "행정안전부", "국방부", "공정거래위원회", "산림청", "서울특별시",
    ]
    tabs = st.tabs(tab_names)

    def render_custom_table(filtered_df, tab_name="전체 보기"):
        if filtered_df.empty:
            st.info("해당 조건의 데이터가 없습니다.")
            return

        st.markdown(f"총 **{len(filtered_df):,}**건 표시 중")

        if "📜" in tab_name:
            col1, col2, col3, col4 = "상임위 구분", "대표발의자", "날짜", "법안명"
        elif "⚖️" in tab_name:
            col1, col2, col3, col4 = "구분", "소관부처", "접
