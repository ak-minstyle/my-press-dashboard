import html as py_html
import os
import pandas as pd
import requests
import streamlit as st
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

st.set_page_config(
    page_title="국회 법안·입법예고 / 보도자료 통합 대시보드",
    page_icon="🏛️",
    layout="wide",
)

CSS = """
<style>
[data-testid="stStatusWidget"] { visibility: hidden !important; display: none !important; }

html, body, [data-testid="stAppViewContainer"], .stApp, .main {
    background-color: #f1f5f9 !important;
    color: #000000 !important;
    font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Malgun Gothic", sans-serif !important;
}

.block-container {
    max-width: 1440px !important;
    padding-top: 1.2rem !important;
    padding-bottom: 3rem !important;
}

/* 상단 네이비 헤더 */
.exec-header {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    border-radius: 12px;
    padding: 22px 26px;
    margin-bottom: 16px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}
.exec-title {
    font-size: 1.55rem;
    font-weight: 800;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    margin: 0;
    line-height: 1.35;
}
.exec-sub {
    font-size: 0.95rem;
    font-weight: 500;
    color: #e2e8f0 !important;
    -webkit-text-fill-color: #e2e8f0 !important;
    margin-top: 4px;
}
.exec-badge {
    background-color: #1e40af;
    border: 1px solid #93c5fd;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-size: 0.82rem;
    font-weight: 800;
    padding: 6px 14px;
    border-radius: 999px;
    white-space: nowrap;
}

/* 4단 KPI 요약 카드 */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 16px;
}
.kpi-card {
    background-color: #ffffff !important;
    border: 1.5px solid #cbd5e1;
    border-top: 4px solid #1e3a8a;
    border-radius: 10px;
    padding: 14px 18px;
}
.kpi-card.bill { border-top-color: #4338ca; }
.kpi-card.leg { border-top-color: #d97706; }
.kpi-card.date { border-top-color: #0f766e; }
.kpi-label {
    font-size: 0.85rem;
    font-weight: 700;
    color: #334155 !important;
    -webkit-text-fill-color: #334155 !important;
    margin-bottom: 4px;
}
.kpi-val {
    font-size: 1.45rem;
    font-weight: 800;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}

/* 검색창 & 새로고침 버튼 */
div[data-testid="stTextInput"] label p {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 800 !important;
    font-size: 0.95rem !important;
}
div[data-testid="stTextInput"] input {
    background-color: #ffffff !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 600 !important;
    font-size: 0.96rem !important;
    border: 1.5px solid #64748b !important;
    border-radius: 8px !important;
    padding: 10px 14px !important;
}
.stButton > button {
    width: 100%;
    background-color: #ffffff !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    border: 1.5px solid #64748b !important;
    border-radius: 8px !important;
    padding: 0.55rem 0.9rem !important;
    font-weight: 800 !important;
}
.stButton > button:hover {
    background-color: #0f172a !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-color: #0f172a !important;
}

/* 탭 영역: 투명도 완전 제거 + 2줄 자동 줄바꿈 */
div[data-baseweb="tab-list"] {
    background-color: #e2e8f0 !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 10px !important;
    padding: 8px !important;
    gap: 6px !important;
    margin-top: 10px !important;
    flex-wrap: wrap !important;
    overflow: visible !important;
}
div[data-baseweb="tab-highlight"],
div[data-baseweb="tab-border"] {
    display: none !important;
}
button[role="tab"],
div[data-baseweb="tab-list"] button[data-baseweb="tab"] {
    background-color: #ffffff !important;
    border: 1.5px solid #64748b !important;
    border-radius: 8px !important;
    padding: 8px 14px !important;
    margin: 0 !important;
    opacity: 1 !important;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06) !important;
}
button[role="tab"] *,
div[data-baseweb="tab-list"] button[data-baseweb="tab"] * {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 800 !important;
    font-size: 0.94rem !important;
    opacity: 1 !important;
}
button[role="tab"]:hover,
div[data-baseweb="tab-list"] button[data-baseweb="tab"]:hover {
    background-color: #dbeafe !important;
    border-color: #1d4ed8 !important;
}
button[role="tab"][aria-selected="true"],
div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] {
    background-color: #0f172a !important;
    border-color: #0f172a !important;
    opacity: 1 !important;
}
button[role="tab"][aria-selected="true"] *,
div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-weight: 800 !important;
    opacity: 1 !important;
}

/* 결과 메타 바 */
.meta-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 14px 0 8px 0;
    font-size: 0.94rem;
    color: #000000 !important;
    font-weight: 700;
}
.meta-bar strong {
    color: #1d4ed8 !important;
    font-weight: 800;
}

/* 고대비 테이블 */
.table-wrap {
    width: 100%;
    background-color: #ffffff !important;
    border: 1.5px solid #94a3b8;
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 1.5rem;
}
.pro-table {
    width: 100%;
    border-collapse: collapse;
    background-color: #ffffff !important;
}
.pro-table th {
    background-color: #cbd5e1 !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 800;
    font-size: 0.92rem;
    padding: 13px 14px;
    border-bottom: 2px solid #64748b;
    text-align: left;
    white-space: nowrap;
}
.pro-table td {
    padding: 13px 14px;
    border-bottom: 1px solid #cbd5e1;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-size: 0.95rem;
    font-weight: 600;
    vertical-align: middle;
}
.pro-table tbody tr:nth-child(even) {
    background-color: #f8fafc !important;
}
.pro-table tbody tr:hover {
    background-color: #eff6ff !important;
}
.nowrap-col { white-space: nowrap; }

/* 시맨틱 배지 */
.badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 0.84rem;
    font-weight: 800;
    background-color: #e2e8f0;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    border: 1px solid #64748b;
}
.badge.bill {
    background-color: #e0e7ff;
    color: #1e1b4b !important;
    -webkit-text-fill-color: #1e1b4b !important;
    border-color: #6366f1;
}
.badge.leg {
    background-color: #fef3c7;
    color: #451a03 !important;
    -webkit-text-fill-color: #451a03 !important;
    border-color: #d97706;
}

/* 표 제목 링크 */
a.pro-link {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 700 !important;
    font-size: 0.98rem !important;
    text-decoration: none !important;
    line-height: 1.5;
    display: inline-block;
    opacity: 1 !important;
}
a.pro-link:hover {
    color: #1d4ed8 !important;
    -webkit-text-fill-color: #1d4ed8 !important;
    text-decoration: underline !important;
}

/* 모바일 반응형 카드 */
@media screen and (max-width: 768px) {
    .kpi-grid { grid-template-columns: repeat(2, 1fr); gap: 8px; }
    .exec-header { padding: 16px 18px; }
    .exec-title { font-size: 1.2rem; }
    .table-wrap { background: transparent !important; border: none !important; }
    .pro-table, .pro-table thead, .pro-table tbody,
    .pro-table th, .pro-table td, .pro-table tr { display: block !important; }
    .pro-table thead { display: none !important; }
    .pro-table tr {
        margin-bottom: 12px;
        border: 1.5px solid #94a3b8;
        border-radius: 10px;
        padding: 12px 14px;
        background-color: #ffffff !important;
    }
    .pro-table td {
        border: none;
        border-bottom: 1px solid #e2e8f0;
        padding: 7px 0;
        white-space: normal !important;
        word-break: break-word;
    }
    .pro-table td:last-child { border-bottom: none; padding-bottom: 0; }
    .pro-table td::before {
        content: attr(data-label);
        display: block;
        font-weight: 800;
        color: #334155 !important;
        -webkit-text-fill-color: #334155 !important;
        font-size: 0.78rem;
        margin-bottom: 2px;
    }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    '<div class="exec-header">'
    '<div>'
    '<div class="exec-title">🏛️ 국회 발의 법안 · 입법·행정예고 · 보도자료 통합 대시보드</div>'
    '<div class="exec-sub">국회 주요 상임위 법안 및 정부·지자체 정책 동향 실시간 모니터링</div>'
    '</div>'
    '<div class="exec-badge">LIVE MONITORING</div>'
    '</div>',
    unsafe_allow_html=True,
)

ASSEMBLY_API_KEY = "4771fb319fc6421c96f412002daa0e91"


@st.cache_data(ttl=60)
def load_csv_data():
    if not os.path.exists("data.csv"):
        return pd.DataFrame(columns=["기관", "담당부서", "날짜", "제목", "링크"])
    return pd.read_csv("data.csv").fillna("")


@st.cache_data(ttl=1800, show_spinner="📜 국회 최신 법안 데이터를 불러오는 중입니다...")
def fetch_live_assembly_bills():
    bills = []
    try:
        url = "https://open.assembly.go.kr/portal/openapi/nzmimeepazxkubdpn"
        params = {"KEY": ASSEMBLY_API_KEY, "Type": "json", "pIndex": 1, "pSize": 500, "AGE": "22"}
        resp = requests.get(url, params=params, timeout=10, verify=False)
        data = resp.json()
        if "nzmimeepazxkubdpn" in data:
            for r in data["nzmimeepazxkubdpn"][1]["row"]:
                bill_id = r.get("BILL_ID", "")
                comm = r.get("COMMITTEE", "") or ""
                title = r.get("BILL_NAME", "")
                if not bill_id:
                    continue
                link = f"https://likms.assembly.go.kr/bill/bi/billDetailPage.do?billId={bill_id}"

                is_kokto = "국토" in comm or (
                    not comm and any(kw in title for kw in ["국토", "건축", "주택", "도로", "철도", "토지", "부동산", "교통", "물류"])
                )
                is_hwan = any(kw in comm for kw in ["환경", "노동", "기후"]) or (
                    not comm and any(kw in title for kw in ["기후", "환경", "폐기물", "대기", "노동", "고용", "근로", "에너지", "전력", "신재생", "탄소", "생태", "수질"])
                )
                is_jungmu = "정무" in comm or (
                    not comm and any(kw in title for kw in ["금융", "공정거래", "보훈", "자본시장", "가상자산", "가맹", "하도급"])
                )

                base = {
                    "담당부서": f"발의: {r.get('PROPOSER', '국회의원')}",
                    "날짜": r.get("PROPOSE_DT", ""),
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
    return pd.DataFrame(bills, columns=["기관", "담당부서", "날짜", "제목", "링크"])


col_search, col_btn = st.columns([8.2, 1.8])
with col_btn:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if st.button("🔄 데이터 새로고침"):
        st.cache_data.clear()
        st.rerun()

with col_search:
    search_kw = st.text_input(
        "🔍 통합 검색 (제목, 담당부서, 대표발의자)",
        "",
        placeholder="키워드를 입력하세요...",
    )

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

    bill_cnt = int(df_total["기관"].astype(str).str.contains("📜", na=False).sum())
    leg_cnt = int(df_total["기관"].astype(str).str.contains("⚖️", na=False).sum())
    valid_dates = pd.to_datetime(
        df_total["날짜"].astype(str).str.extract(r"(\d{4}[-./]\d{2}[-./]\d{2})")[0],
        errors="coerce",
    ).dropna()
    latest_dt = valid_dates.max().strftime("%Y-%m-%d") if not valid_dates.empty else "-"

    st.markdown(
        f'<div class="kpi-grid">'
        f'<div class="kpi-card"><div class="kpi-label">전체 모니터링 건수</div><div class="kpi-val">{len(df_total):,}건</div></div>'
        f'<div class="kpi-card bill"><div class="kpi-label">국회 발의 법안</div><div class="kpi-val">{bill_cnt:,}건</div></div>'
        f'<div class="kpi-card leg"><div class="kpi-label">입법 · 행정예고</div><div class="kpi-val">{leg_cnt:,}건</div></div>'
        f'<div class="kpi-card date"><div class="kpi-label">최신 기준일</div><div class="kpi-val">{latest_dt}</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    tab_names = [
        "전체 보기",
        "📜 국토교통위원회",
        "📜 기후에너지환경노동위원회",
        "📜 정무위원회",
        "⚖️ 입법예고",
        "⚖️ 행정예고",
        "국토교통부",
        "기후에너지환경부",
        "행정안전부",
        "국방부",
        "공정거래위원회",
        "산림청",
        "서울특별시",
    ]
    tabs = st.tabs(tab_names)

    def get_badge_cls(org_str: str) -> str:
        if "📜" in org_str:
            return "badge bill"
        if "⚖️" in org_str:
            return "badge leg"
        return "badge"

    def render_table(filtered_df, tab_name="전체 보기"):
        if filtered_df.empty:
            st.info("해당 조건의 데이터가 없습니다.")
            return

        st.markdown(
            f'<div class="meta-bar">'
            f'<div>총 <strong>{len(filtered_df):,}</strong>건</div>'
            f'<div>제목 클릭 시 원문 새 창 열림</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if "📜" in tab_name:
            col1, col2, col3, col4 = "상임위 구분", "대표발의자", "날짜", "법안명"
        elif "⚖️" in tab_name:
            col1, col2, col3, col4 = "구분", "소관부처", "접수기간", "예고명"
        elif tab_name == "전체 보기":
            col1, col2, col3, col4 = "기관 / 구분", "담당부서 / 발의자", "날짜(접수기간)", "보도자료 제목 / 법안·입법예고명"
        else:
            col1, col2, col3, col4 = "기관명", "담당부서", "날짜", "보도자료 제목"

        c1, c2, c3, c4 = py_html.escape(col1), py_html.escape(col2), py_html.escape(col3), py_html.escape(col4)
        rows = []
        for _, r in filtered_df.iterrows():
            org_s = str(r["기관"])
            b_cls = get_badge_cls(org_s)
            rows.append(
                f"<tr>"
                f"<td class='nowrap-col' data-label='{c1}'><span class='{b_cls}'>{py_html.escape(org_s)}</span></td>"
                f"<td class='nowrap-col' data-label='{c2}'>{py_html.escape(str(r['담당부서']))}</td>"
                f"<td class='nowrap-col' data-label='{c3}'>{py_html.escape(str(r['날짜']))}</td>"
                f"<td data-label='{c4}'><a href='{py_html.escape(str(r['링크']))}' target='_blank' rel='noreferrer noopener' class='pro-link'>{py_html.escape(str(r['제목']))}</a></td>"
                f"</tr>"
            )

        st.markdown(
            f"<div class='table-wrap'><table class='pro-table'><thead><tr>"
            f"<th style='width: 175px;'>{c1}</th>"
            f"<th style='width: 185px;'>{c2}</th>"
            f"<th style='width: 135px;'>{c3}</th>"
            f"<th>{c4}</th>"
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div>",
            unsafe_allow_html=True,
        )

    with tabs[0]:
        render_table(df_total, "전체 보기")
    for i, name in enumerate(tab_names[1:], start=1):
        with tabs[i]:
            render_table(df_total[df_total["기관"] == name], name)
