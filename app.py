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

        /* 요약 KPI 스트립 */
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

        /* 검색창 및 버튼 */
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

        /* 탭 영역 - 비선택 탭까지 글씨를 진하고 선명하게 */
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
        div[data-baseweb="tab-highlight"] {
            background-color: transparent !important;
            display: none !important;
        }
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
        div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="false"],
        div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="false"] *,
        div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="false"] p,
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
        div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"],
        div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] *,
        div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] p,
        div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] span,
        div[data-baseweb="tab-list"] button[data-baseweb="tab"][aria-selected="true"] div {
            color: #ffffff !important;
            font-weight: 800 !important;
            font-size: 0.96rem !important;
            opacity: 1 !important;
        }

        /* 결과 카운트 바 */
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

        /* 데스크톱 테이블 스타일 */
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

        /* 표 제목(링크) - 선명하고 진하게 */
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

        /* 스마트폰 모바일 카드 UI */
        @media screen
