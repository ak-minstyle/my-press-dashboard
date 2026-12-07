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
            color: #0f172a !important;
            -webkit-font-smoothing: antialiased !important;
        }

        .block-container {
            max-width: 1440px !important;
            padding-top: 1.5rem !important;
            padding-bottom: 3rem !important;
        }

        /* 상단 히어로 헤더 */
        .hero-card {
            background: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%);
            border: 1px solid #cbd5e1;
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
            color: #0f172a !important;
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
            border: 1px solid #93c5fd;
            color: #1e3a8a !important;
            font-size: 0.85rem;
            font-weight: 800;
            padding: 6px 12px;
            border-radius: 999px;
            white-space: nowrap;
        }

        /* 요약 KPI 스트립 */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 12px;
            margin-bottom: 14px;
        }
        .kpi-box {
            background-color: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 12px;
            padding: 14px 18px;
        }
        .kpi-label {
            font-size: 0.85rem;
            font-weight: 700;
            color: #475569 !important;
            margin-bottom: 4px;
        }
        .kpi-value {
            font-size: 1.35rem;
            font-weight: 800;
            color: #0f172a !important;
        }

        /* 검색창 및 버튼 */
        div[data-testid="stTextInput"] label,
        div[data-testid="stTextInput"] label p {
            color: #0f172a !important;
            font-weight: 700 !important;
            font-size: 0.92rem !important;
        }
        div[data-testid="stTextInput"] input {
            background-color: #ffffff !important;
            color: #0f172a !important;
            font-weight: 600 !important;
            border: 1px solid #94a3b8 !important;
            border-radius: 10px !important;
            padding: 10px 14px !important;
            font-size: 0.95rem !important;
        }
        .stButton > button {
            width: 100%;
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #94a3b8 !important;
            border-radius: 10px !important;
            padding: 0.55rem 0.9rem !important;
            font-weight: 800 !important;
        }
        .stButton > button:hover {
            background-color: #1d4ed8 !important;
            color: #ffffff !important;
            border-color: #1d4ed8 !important;
        }

        /* 탭 디자인 - 글씨 진하고 선명하게 */
        div[data-baseweb="tab-list"] {
            background-color: #f1f5f9 !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 12px !important;
            padding: 6px !important;
            gap: 6px !important;
            margin-top: 10px !important;
            flex-wrap: nowrap !important;
            overflow-x: auto !important;
        }
        div[data-baseweb="tab-list"] button[data-baseweb="tab"] {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 8px !important;
            padding: 9px 16px !important;
            white-space: nowrap !important;
            opacity: 1 !important;
        }
        div[data-baseweb="tab-list"] button[data-baseweb="tab"] *,
        div[data-baseweb="tab-list"] button[data-baseweb="tab"] p,
        div[data-baseweb="tab-list"] button[data-baseweb="tab"] span,
        div[data-baseweb="tab-list"] button[data-baseweb="tab"] div {
            color: #0f172a !important;
            font-weight: 800 !important;
            font-size: 0.94rem !important;
            opacity: 1 !important;
        }
        div[data-baseweb="tab-list"] button[data-baseweb="tab"]:hover {
            background-color: #e2e8f0 !important;
            border-color: #64748b !important;
        }
        div[data-baseweb="tab-list"] button[aria-selected="true"] {
            background-color: #1d4ed8 !important;
            border-color: #1d4ed8 !important;
            opacity: 1 !important;
        }
        div[data-baseweb="tab-list"] button[aria-selected="true"] *,
        div[data-baseweb="tab-list"] button[aria-selected="true"] p,
        div[data-baseweb="tab-list"] button[aria-selected="true"] span,
        div[data-baseweb="tab-list"] button[aria-selected="true"] div {
            color: #ffffff !important;
            font-weight: 800 !important;
            opacity: 1 !important;
        }

        /* 결과 카운트 바 */
        .result-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin: 14px 0 10px 0;
            font-size: 0.92rem;
            font-weight: 600;
            color: #1e293b !important;
        }
        .result-count strong {
            color: #1d4ed8 !important;
            font-weight: 800;
        }

        /* 데스크톱 테이블 스타일 */
        .table-card {
            width: 100%;
            background-color: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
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
            background-color: #e2e8f0 !important;
            color: #0f172a !important;
            font-weight: 800 !important;
            font-size: 0.9rem !important;
            padding: 13px 14px !important;
            border-bottom: 2px solid #94a3b8 !important;
            text-align: left !important;
            white-space: nowrap !important;
        }
        .custom-table td {
            padding: 13px 14px !important;
            border-bottom: 1px solid #e2e8f0 !important;
            color: #0f172a !important;
            font-size: 0.93rem !important;
            font-weight: 500 !important;
            vertical-align: middle !important;
            opacity: 1 !important;
        }
        .custom-table tbody tr:last-child td {
            border-bottom: none !important;
        }
        .custom-table tbody tr:hover {
            background-color: #f1f5f9 !important;
        }
        .nowrap-col {
            white-space: nowrap !important;
        }
        .org-pill {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 0.84rem;
            font-weight: 800;
            background-color: #f1f5f9;
            color: #0f172a !important;
            border: 1px solid #94a3b8;
        }
        .org-pill.bill {
            background-color: #e0e7ff;
            color: #1e1b4b !important;
            border-color: #818cf8;
        }
        .org-pill.leg {
            background-color: #fef3c7;
            color: #451a03 !important;
            border-color: #f59e0b;
        }

        /* 표 제목(링크) - 선명하고 진하게 */
        .dash-link,
        .custom-table a.dash-link {
            color: #0f172a !important;
            font-weight: 700 !important;
            font-size: 0.96rem !important;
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

        /* 스마트폰 모바일 카드 UI */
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
                border: 1px solid #cbd5e1 !important;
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
                font-size: 0.92rem !important;
            }
            .custom-table td:last-child {
                border-bottom: none !important;
                padding-bottom: 0 !important;
            }
            .custom-table td::before {
                content: attr(data-label) !important;
                display: block !important;
                font-weight: 800 !important;
                color: #475569 !important;
                font-size: 0.78rem !important;
                margin-bottom: 2px !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-card">
        <div>
            <div class="hero-main">📜 국회 발의 법안 · ⚖️ 정부 입법·행정예고</div>
            <div class="hero-sub">📰 정부·지자체 보도자료 통합 대시보드</div>
        </div>
        <div class="hero-badge">실시간 법안 + 수집 데이터 연동</div>
    </div>
    """,
    unsafe_allow_html=True,
)

ASSEMBLY_API_KEY = "4771fb319fc6421c96f412002daa0e91"


@st.cache_data(ttl=60)
def load_csv_data():
    if not os.path.exists("data.csv"):
        return pd.DataFrame()
    df = pd.read_csv("data.csv")
    df.fillna("", inplace=True)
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
    return pd.DataFrame(bills)


col_search, col_btn = st.columns([8.2, 1.8])
with col_btn:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if st.button("🔄 화면 새로고침 (즉시로딩)"):
        st.cache_data.clear()
        st.rerun()

df_csv = load_csv_data()
df_bills = fetch_live_assembly_bills()
df_total = pd.concat([df_csv, df_bills], ignore_index=True)

if df_total.empty:
    st.info("데이터 수집 로봇이 작동 중입니다. 잠시 후 새로고침 해주세요.")
else:
    df_total = df_total.drop_duplicates(subset=["기관", "제목", "날짜"], keep="first")
    df_total["sort_date"] = pd.to_datetime(
        df_total["날짜"].str.extract(r"(\d{4}[-.\/]\d{2}[-.\/]\d{2})")[0],
        errors="coerce",
    )
    df_total = (
        df_total.sort_values(by="sort_date", ascending=False, na_position="last")
        .drop(columns=["sort_date"])
    )
    df_total.fillna("", inplace=True)

    with col_search:
        search_kw = st.text_input(
            "🔍 실시간 통합 검색 (제목, 담당부서, 대표발의자)",
            "",
            placeholder="검색어를 입력하면 전체 목록에서 즉시 필터링됩니다...",
        )

    if search_kw:
        df_total = df_total[
            df_total["제목"].str.contains(search_kw, case=False, na=False)
            | df_total["담당부서"].str.contains(search_kw, case=False, na=False)
        ]

    valid_dates = pd.to_datetime(
        df_total["날짜"].str.extract(r"(\d{4}[-.\/]\d{2}[-.\/]\d{2})")[0],
        errors="coerce",
    ).dropna()
    latest_date_label = valid_dates.max().strftime("%Y-%m-%d") if not valid_dates.empty else "-"
    org_count = df_total["기관"].nunique()

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-box">
                <div class="kpi-label">현재 검색 기준 전체 건수</div>
                <div class="kpi-value">{len(df_total):,}건</div>
            </div>
            <div class="kpi-box">
                <div class="kpi-label">최신 게시·발의일</div>
                <div class="kpi-value">{latest_date_label}</div>
            </div>
            <div class="kpi-box">
                <div class="kpi-label">포함 기관·상임위 수</div>
                <div class="kpi-value">{org_count:,}곳</div>
            </div>
        </div>
        """,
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

    def pill_class(org_text: str) -> str:
        if "📜" in org_text:
            return "org-pill bill"
        if "⚖️" in org_text:
            return "org-pill leg"
        return "org-pill"

    def render_custom_table(filtered_df, tab_name="전체 보기"):
        if filtered_df.empty:
            st.info("해당 조건의 데이터가 없습니다.")
            return

        st.markdown(
            f"""
            <div class="result-bar">
                <div class="result-count">총 <strong>{len(filtered_df):,}</strong>건 표시 중</div>
                <div>원문 제목 클릭 시 새 창으로 열림</div>
            </div>
            """,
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

        c1_e = py_html.escape(col1)
        c2_e = py_html.escape(col2)
        c3_e = py_html.escape(col3)
        c4_e = py_html.escape(col4)

        rows_html = []
        for _, r in filtered_df.iterrows():
            org_raw = str(r["기관"])
            dept_raw = str(r["담당부서"])
            date_raw = str(r["날짜"])
            title_raw = str(r["제목"])
            link_raw = str(r["링크"])

            p_cls = pill_class(org_raw)
            rows_html.append(
                f"<tr>"
                f"<td class='nowrap-col' data-label='{c1_e}'><span class='{p_cls}'>{py_html.escape(org_raw)}</span></td>"
                f"<td class='nowrap-col' data-label='{c2_e}'>{py_html.escape(dept_raw)}</td>"
                f"<td class='nowrap-col' data-label='{c3_e}'>{py_html.escape(date_raw)}</td>"
                f"<td data-label='{c4_e}'><a href='{py_html.escape(link_raw)}' target='_blank' rel='noreferrer noopener' class='dash-link'>{py_html.escape(title_raw)}</a></td>"
                f"</tr>"
            )

        table_html = (
            f"<div class='table-card'><table class='custom-table'><thead><tr>"
            f"<th style='width: 175px;'>{c1_e}</th>"
            f"<th style='width: 185px;'>{c2_e}</th>"
            f"<th style='width: 135px;'>{c3_e}</th>"
            f"<th>{c4_e}</th>"
            f"</tr></thead><tbody>{''.join(rows_html)}</tbody></table></div>"
        )
        st.markdown(table_html, unsafe_allow_html=True)

    with tabs[0]:
        render_custom_table(df_total, "전체 보기")
    for idx, name in enumerate(tab_names[1:], start=1):
        with tabs[idx]:
            render_custom_table(df_total[df_total["기관"] == name], name)
