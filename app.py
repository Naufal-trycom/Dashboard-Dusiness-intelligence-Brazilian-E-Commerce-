from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st


# ==============================================================================
# 1. PALET WARNA EDITORIAL, SKEMA DATA & HELPER FORMAT BAHASA INDONESIA
# ==============================================================================
COLORS = {
    "bg_page": "#FFFFFF",
    "bg_surface": "#F8FAFC",
    "bg_card": "#FFFFFF",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "primary": "#0F294A",      # Deep Navy Editorial (aksen utama & sorotan #1)
    "accent": "#2563EB",       # Biru sekunder untuk skala peta & aksen halus
    "neutral": "#64748B",      # Abu-abu teks sekunder / sumbu
    "muted": "#CBD5E1",        # Abu-abu lembut (batang konteks non-#1)
    "muted_bar": "#94A3B8",    # Abu-abu sedang untuk perbandingan sekunder
    "good": "#0F766E",         # Hijau kebiruan (sesuai SLA / skor baik)
    "warning": "#D97706",      # Amber (perhatian)
    "alert": "#B91C1C",        # Merah tegas (keterlambatan / di bawah SLA)
    "text_dark": "#0F172A",    # Tinta gelap kontras tinggi
    "grid": "#F1F5F9",         # Garis kisi ultra-halus
}

PLOTLY_CONFIG: Dict[str, Any] = {
    "displayModeBar": "hover",
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}

REQUIRED_SCHEMA: Dict[str, List[str]] = {
    "dim_orders_clean.csv": [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_date",
        "delivery_lead_time_days",
        "delivery_delay_days",
        "is_late_delivery",
        "is_valid_delivery_cycle",
    ],
    "fact_order_items_clean.csv": [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "price",
        "freight_value",
        "total_item_value",
    ],
    "fact_order_payments_clean.csv": [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value",
        "is_valid_payment",
    ],
    "fact_order_reviews_dedup.csv": [
        "order_id",
        "review_score",
        "has_comment",
    ],
    "dim_products_clean.csv": [
        "product_id",
        "product_category_name_english",
    ],
    "dim_customers_clean.csv": [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
    ],
    "dim_sellers_clean.csv": [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
    ],
    "dim_geolocation_clean.csv": [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state",
    ],
    "dim_date.csv": [
        "date_key",
        "year",
        "quarter",
        "month_num",
        "year_month",
        "is_full_operational_period",
    ],
}


def fmt_int(value: float | int) -> str:
    """Format bilangan bulat dengan pemisah ribuan titik (gaya Indonesia)."""
    if pd.isna(value):
        return "N/A"
    return f"{int(round(value)):,}".replace(",", ".")


def fmt_dec(value: float, digits: int = 2) -> str:
    """Format bilangan desimal dengan koma desimal dan titik ribuan."""
    if pd.isna(value):
        return "N/A"
    formatted = f"{value:,.{digits}f}"
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")


def fmt_brl_short(value: float) -> str:
    """Format nilai BRL ringkas untuk kartu KPI dan label grafik (Jt / Rb)."""
    if pd.isna(value):
        return "N/A"
    abs_val = abs(value)
    if abs_val >= 1_000_000:
        return f"BRL {fmt_dec(value / 1_000_000, 2)} Jt"
    if abs_val >= 1_000:
        return f"BRL {fmt_dec(value / 1_000, 1)} Rb"
    return f"BRL {fmt_dec(value, 0)}"


def fmt_brl_full(value: float) -> str:
    """Format nilai BRL penuh (2 desimal)."""
    if pd.isna(value):
        return "N/A"
    return f"BRL {fmt_dec(value, 2)}"


def fmt_category_label(raw: str) -> str:
    """Merapikan nama kategori dari snake_case menjadi Title Case yang mudah dibaca."""
    if not isinstance(raw, str) or not raw.strip():
        return "Lainnya"
    return raw.replace("_", " ").strip().title()


BRAZIL_STATE_NAMES: Dict[str, str] = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AM": "Amazonas",
    "AP": "Amapá",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MG": "Minas Gerais",
    "MS": "Mato Grosso do Sul",
    "MT": "Mato Grosso",
    "PA": "Pará",
    "PB": "Paraíba",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "PR": "Paraná",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RO": "Rondônia",
    "RR": "Roraima",
    "RS": "Rio Grande do Sul",
    "SC": "Santa Catarina",
    "SE": "Sergipe",
    "SP": "São Paulo",
    "TO": "Tocantins",
}


def fmt_state_name(code: str) -> str:
    """Mengubah kode singkatan negara bagian Brasil (misal 'SP') menjadi nama lengkap ('São Paulo')."""
    if not isinstance(code, str) or not code.strip():
        return "Tidak Diketahui"
    cleaned = code.strip().upper()
    return BRAZIL_STATE_NAMES.get(cleaned, cleaned)


def inject_custom_css() -> None:
    """Menerapkan desain Minimalist Editorial: lapang, garis tepi halus, tipografi bersih."""
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

            html, body, [class*="css"], .stApp {{
                font-family: 'Plus Jakarta Sans', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
                background-color: {COLORS["bg_page"]};
                color: {COLORS["text_dark"]};
            }}
            .block-container {{
                padding-top: 1.4rem;
                padding-bottom: 2.5rem;
                max-width: 1440px;
            }}
            /* Menyembunyikan elemen chrome bawaan Streamlit yang tidak diperlukan */
            #MainMenu {{visibility: hidden;}}
            footer {{visibility: hidden;}}
            [data-testid="stAppDeployButton"] {{display: none;}}

            /* Header Editorial */
            .editorial-header {{
                padding: 4px 0 14px 18px;
                border-left: 4px solid {COLORS["primary"]};
                margin-bottom: 12px;
            }}
            .editorial-eyebrow {{
                color: {COLORS["neutral"]};
                font-size: 0.72rem;
                font-weight: 700;
                letter-spacing: 0.08em;
                text-transform: uppercase;
                margin: 0 0 4px 0;
            }}
            .editorial-title {{
                color: {COLORS["primary"]};
                font-size: 1.65rem;
                font-weight: 700;
                letter-spacing: -0.02em;
                line-height: 1.2;
                margin: 0;
            }}
            .editorial-subtitle {{
                color: {COLORS["neutral"]};
                font-size: 0.9rem;
                margin: 6px 0 0 0;
            }}

            /* Strip Filter Aktif */
            .filter-strip {{
                display: flex;
                flex-wrap: wrap;
                gap: 8px;
                align-items: center;
                padding: 8px 12px;
                background-color: {COLORS["bg_surface"]};
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                margin-bottom: 14px;
                font-size: 0.78rem;
                color: {COLORS["neutral"]};
            }}
            .filter-pill {{
                background-color: {COLORS["bg_card"]};
                border: 1px solid {COLORS["border"]};
                color: {COLORS["text_dark"]};
                padding: 2px 10px;
                border-radius: 999px;
                font-weight: 500;
            }}

            /* Wadah Kartu Streamlit (st.container(border=True)) */
            [data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: {COLORS["bg_card"]};
                border: 1px solid {COLORS["border"]} !important;
                border-radius: 10px !important;
                box-shadow: none;
            }}

            /* KPI Cards */
            .kpi-card {{
                background-color: {COLORS["bg_card"]};
                border: 1px solid {COLORS["border"]};
                border-top: 3px solid {COLORS["primary"]};
                border-radius: 10px;
                padding: 16px 18px;
                height: 100%;
                box-shadow: none;
            }}
            .kpi-mini {{
                background-color: {COLORS["bg_surface"]};
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                padding: 12px 16px;
                height: 100%;
            }}
            .kpi-label {{
                color: {COLORS["neutral"]};
                font-size: 0.74rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                margin-bottom: 8px;
            }}
            .kpi-value {{
                color: {COLORS["primary"]};
                font-size: 1.6rem;
                font-weight: 700;
                letter-spacing: -0.02em;
                line-height: 1.15;
                margin-bottom: 8px;
            }}
            .kpi-mini .kpi-value {{
                font-size: 1.28rem;
                margin-bottom: 4px;
            }}
            .kpi-sub {{
                color: {COLORS["neutral"]};
                font-size: 0.78rem;
                line-height: 1.35;
                margin: 0;
            }}
            .badge {{
                display: inline-block;
                padding: 2px 8px;
                border-radius: 999px;
                font-size: 0.70rem;
                font-weight: 600;
                margin-left: 4px;
                vertical-align: middle;
            }}
            .badge-good {{ background-color: #CCFBF1; color: {COLORS["good"]}; }}
            .badge-warn {{ background-color: #FEF3C7; color: #B45309; }}
            .badge-alert {{ background-color: #FEE2E2; color: {COLORS["alert"]}; }}

            /* Kotak Insight Eksekutif */
            .insight-box {{
                background-color: {COLORS["bg_surface"]};
                border: 1px solid {COLORS["border"]};
                border-left: 4px solid {COLORS["primary"]};
                border-radius: 8px;
                padding: 14px 18px;
                margin: 14px 0 18px 0;
            }}
            .insight-header {{
                color: {COLORS["primary"]};
                font-size: 0.82rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                margin: 0 0 8px 0;
            }}
            .insight-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
                gap: 10px 20px;
                margin: 0;
            }}
            .insight-item {{
                font-size: 0.84rem;
                line-height: 1.45;
                color: {COLORS["text_dark"]};
            }}
            .insight-item strong {{
                color: {COLORS["primary"]};
            }}

            /* Header di dalam kartu grafik */
            .card-title {{
                color: {COLORS["text_dark"]};
                font-size: 1.0rem;
                font-weight: 700;
                letter-spacing: -0.01em;
                margin: 0 0 2px 0;
            }}
            .card-caption {{
                color: {COLORS["neutral"]};
                font-size: 0.79rem;
                margin: 0 0 6px 0;
            }}

            /* Tab Navigasi Editorial */
            .stTabs [data-baseweb="tab-list"] {{
                gap: 24px;
                border-bottom: 1px solid {COLORS["border"]};
                margin-bottom: 16px;
            }}
            .stTabs [data-baseweb="tab"] {{
                height: 44px;
                padding: 8px 2px;
                font-size: 0.92rem;
                font-weight: 600;
                color: {COLORS["neutral"]};
                background-color: transparent;
            }}
            .stTabs [aria-selected="true"] {{
                color: {COLORS["primary"]} !important;
                border-bottom-color: {COLORS["primary"]} !important;
            }}

            /* Sidebar Editorial */
            section[data-testid="stSidebar"] {{
                background-color: {COLORS["bg_surface"]};
                border-right: 1px solid {COLORS["border"]};
            }}
            .sidebar-brand {{
                font-size: 0.76rem;
                font-weight: 700;
                letter-spacing: 0.06em;
                text-transform: uppercase;
                color: {COLORS["primary"]};
                margin-bottom: 2px;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==============================================================================
# 2. PEMUATAN DATA & VALIDASI KOLOM (ANTI DOUBLE-COUNTING)
# ==============================================================================
def _to_nullable_bool(series: pd.Series) -> pd.Series:
    """Konversi aman kolom boolean/string CSV ('True'/'False'/NaN) ke nullable boolean."""
    if pd.api.types.is_bool_dtype(series):
        return series.astype("boolean")
    mapped = (
        series.astype(str)
        .str.strip()
        .str.lower()
        .map({"true": True, "false": False, "1": True, "0": False, "1.0": True, "0.0": False})
    )
    return mapped.astype("boolean")


def resolve_data_directory(default_folder: str = "02_dataset_clean") -> Path:
    """Mencari folder dataset bersih secara fleksibel relatif terhadap lokasi app.py."""
    base_dir = Path(__file__).resolve().parent
    candidates = [
        base_dir / default_folder,
        Path.cwd() / default_folder,
        base_dir / "Olist_Dataset_Clean_StarSchema",
        base_dir,
    ]
    for path in candidates:
        if path.is_dir() and (path / "dim_orders_clean.csv").exists():
            return path
    return base_dir / default_folder


@st.cache_data(show_spinner="Memuat 9 tabel Star Schema Olist...")
def load_clean_data(data_dir_str: str) -> Dict[str, pd.DataFrame]:
    """Memuat seluruh 9 berkas CSV bersih dengan pengecekan skema dan tipe data ketat."""
    data_dir = Path(data_dir_str)
    missing_files = [f for f in REQUIRED_SCHEMA if not (data_dir / f).exists()]
    if missing_files:
        raise FileNotFoundError(
            f"Berkas CSV berikut tidak ditemukan di '{data_dir}': {', '.join(missing_files)}"
        )

    zip_dtypes = {
        "customer_zip_code_prefix": str,
        "seller_zip_code_prefix": str,
        "geolocation_zip_code_prefix": str,
    }

    tables: Dict[str, pd.DataFrame] = {}
    for fname, req_cols in REQUIRED_SCHEMA.items():
        df = pd.read_csv(data_dir / fname, dtype=zip_dtypes)
        missing_cols = [c for c in req_cols if c not in df.columns]
        if missing_cols:
            raise KeyError(f"Kolom wajib hilang pada '{fname}': {missing_cols}")
        tables[fname] = df

    orders = tables["dim_orders_clean.csv"]
    orders["is_valid_delivery_cycle"] = _to_nullable_bool(orders["is_valid_delivery_cycle"]).fillna(False)
    orders["is_late_delivery"] = _to_nullable_bool(orders["is_late_delivery"])
    orders["delivery_lead_time_days"] = pd.to_numeric(orders["delivery_lead_time_days"], errors="coerce")
    orders["delivery_delay_days"] = pd.to_numeric(orders["delivery_delay_days"], errors="coerce")

    payments = tables["fact_order_payments_clean.csv"]
    payments["is_valid_payment"] = _to_nullable_bool(payments["is_valid_payment"]).fillna(False)
    payments["payment_value"] = pd.to_numeric(payments["payment_value"], errors="coerce")

    items = tables["fact_order_items_clean.csv"]
    for col in ["price", "freight_value", "total_item_value"]:
        items[col] = pd.to_numeric(items[col], errors="coerce")

    reviews = tables["fact_order_reviews_dedup.csv"]
    reviews["review_score"] = pd.to_numeric(reviews["review_score"], errors="coerce")
    reviews["has_comment"] = _to_nullable_bool(reviews["has_comment"]).fillna(False)

    dim_date = tables["dim_date.csv"]
    dim_date["is_full_operational_period"] = _to_nullable_bool(dim_date["is_full_operational_period"]).fillna(False)

    tables["dim_customers_clean.csv"]["customer_zip_code_prefix"] = (
        tables["dim_customers_clean.csv"]["customer_zip_code_prefix"].astype(str).str.zfill(5)
    )
    tables["dim_geolocation_clean.csv"]["geolocation_zip_code_prefix"] = (
        tables["dim_geolocation_clean.csv"]["geolocation_zip_code_prefix"].astype(str).str.zfill(5)
    )

    return tables


def filter_by_grain(
    tables: Dict[str, pd.DataFrame],
    only_full_period: bool,
    ym_range: Tuple[str, str],
    selected_statuses: List[str],
    selected_states: List[str],
    selected_categories: List[str],
) -> Dict[str, pd.DataFrame]:
    """
    Menyaring data secara terpisah per granularitas (Order, Item, Payment, Review)
    untuk mencegah double-counting akibat relasi 1:N antar tabel fakta.
    """
    orders = tables["dim_orders_clean.csv"]
    dim_date = tables["dim_date.csv"]
    customers = tables["dim_customers_clean.csv"]
    items = tables["fact_order_items_clean.csv"]
    products = tables["dim_products_clean.csv"]
    payments = tables["fact_order_payments_clean.csv"]
    reviews = tables["fact_order_reviews_dedup.csv"]

    orders_enriched = orders.merge(
        dim_date[["date_key", "year", "quarter", "year_month", "is_full_operational_period"]],
        left_on="order_purchase_date",
        right_on="date_key",
        how="left",
    ).merge(
        customers[["customer_id", "customer_unique_id", "customer_zip_code_prefix", "customer_city", "customer_state"]],
        on="customer_id",
        how="left",
    )

    base_mask = (orders_enriched["year_month"] >= ym_range[0]) & (orders_enriched["year_month"] <= ym_range[1])
    if only_full_period:
        base_mask &= orders_enriched["is_full_operational_period"]
    if selected_statuses:
        base_mask &= orders_enriched["order_status"].isin(selected_statuses)

    orders_no_state = orders_enriched.loc[base_mask].copy()
    mask = base_mask.copy()
    if selected_states:
        mask &= orders_enriched["customer_state"].isin(selected_states)

    orders_f = orders_enriched.loc[mask].copy()

    items_enriched = items.merge(
        products[["product_id", "product_category_name_english"]],
        on="product_id",
        how="left",
    )

    # Nilai pembanding sebelum filter state (untuk konteks persentase kontribusi wilayah)
    items_no_state = items_enriched[items_enriched["order_id"].isin(orders_no_state["order_id"])]
    if selected_categories:
        items_no_state = items_no_state[items_no_state["product_category_name_english"].isin(selected_categories)]
    benchmark_gmv_all_states = float(items_no_state["total_item_value"].sum())

    items_before_cat = items_enriched[items_enriched["order_id"].isin(orders_f["order_id"])].copy()
    benchmark_gmv_all_cats = float(items_before_cat["total_item_value"].sum())
    items_f = items_before_cat

    if selected_categories:
        items_f = items_f[items_f["product_category_name_english"].isin(selected_categories)].copy()
        valid_order_ids = set(items_f["order_id"].unique())
        orders_f = orders_f[orders_f["order_id"].isin(valid_order_ids)].copy()

    order_id_set = set(orders_f["order_id"].unique())

    reviews_f = reviews[reviews["order_id"].isin(order_id_set)].copy()
    payments_f = payments[
        payments["order_id"].isin(order_id_set) & (payments["is_valid_payment"] == True)  # noqa: E712
    ].copy()

    items_f = items_f.merge(
        orders_f[["order_id", "year_month", "customer_state", "customer_zip_code_prefix"]],
        on="order_id",
        how="left",
    )

    return {
        "orders": orders_f,
        "items": items_f,
        "reviews": reviews_f,
        "payments": payments_f,
        "benchmark_gmv_all_states": benchmark_gmv_all_states,
        "benchmark_gmv_all_cats": benchmark_gmv_all_cats,
    }


def compute_kpis(filtered: Dict[str, Any]) -> Dict[str, Any]:
    """Menghitung metrik utama & metrik domain sesuai granularitas masing-masing tabel."""
    orders = filtered["orders"]
    items = filtered["items"]
    reviews = filtered["reviews"]
    payments = filtered["payments"]
    bench_all_states = float(filtered.get("benchmark_gmv_all_states", 0.0) or 0.0)
    bench_all_cats = float(filtered.get("benchmark_gmv_all_cats", 0.0) or 0.0)

    total_orders = int(orders["order_id"].nunique())
    total_items = int(len(items))
    total_gmv = float(items["total_item_value"].sum())
    product_rev = float(items["price"].sum())
    total_freight = float(items["freight_value"].sum())
    aov = total_gmv / total_orders if total_orders > 0 else np.nan
    freight_share = (total_freight / total_gmv * 100.0) if total_gmv > 0 else np.nan

    valid_deliv = orders[orders["is_valid_delivery_cycle"] == True]  # noqa: E712
    valid_count = int(valid_deliv["order_id"].nunique())
    if valid_count > 0:
        ontime_count = int((valid_deliv["is_late_delivery"] == False).sum())  # noqa: E712
        late_count = valid_count - ontime_count
        otd_rate = (ontime_count / valid_count) * 100.0
        late_rate = (late_count / valid_count) * 100.0
        avg_lead = float(valid_deliv["delivery_lead_time_days"].mean())
        med_lead = float(valid_deliv["delivery_lead_time_days"].median())
    else:
        late_count = 0
        otd_rate, late_rate, avg_lead, med_lead = np.nan, np.nan, np.nan, np.nan

    avg_review = float(reviews["review_score"].mean()) if len(reviews) > 0 else np.nan
    review_count = int(reviews["order_id"].nunique())

    # Selisih review tepat waktu vs terlambat
    deliv_rev = valid_deliv[["order_id", "is_late_delivery"]].merge(
        reviews[["order_id", "review_score"]], on="order_id", how="inner"
    )
    if len(deliv_rev) > 0:
        ontime_rev = deliv_rev.loc[deliv_rev["is_late_delivery"] == False, "review_score"].mean()  # noqa: E712
        late_rev = deliv_rev.loc[deliv_rev["is_late_delivery"] == True, "review_score"].mean()  # noqa: E712
        review_penalty = (late_rev - ontime_rev) if (pd.notna(ontime_rev) and pd.notna(late_rev)) else np.nan
    else:
        ontime_rev, late_rev, review_penalty = np.nan, np.nan, np.nan

    # Puncak bulan & pertumbuhan
    ord_m = orders.groupby("year_month", as_index=False).agg(order_count=("order_id", "nunique"))
    itm_m = items.groupby("year_month", as_index=False).agg(total_gmv=("total_item_value", "sum"))
    trend_m = ord_m.merge(itm_m, on="year_month", how="left").fillna(0)
    if len(trend_m) > 0:
        peak_row = trend_m.loc[trend_m["total_gmv"].idxmax()]
        peak_month = str(peak_row["year_month"])
        peak_gmv = float(peak_row["total_gmv"])
        peak_orders = int(peak_row["order_count"])
    else:
        peak_month, peak_gmv, peak_orders = "-", 0.0, 0

    # Kategori teratas
    if len(items) > 0:
        cat_gmv = items.groupby("product_category_name_english", as_index=False)["total_item_value"].sum()
        cat_top = cat_gmv.loc[cat_gmv["total_item_value"].idxmax()]
        top_cat_name = fmt_category_label(str(cat_top["product_category_name_english"]))
        top_cat_gmv = float(cat_top["total_item_value"])
        top_cat_share = (top_cat_gmv / total_gmv * 100.0) if total_gmv > 0 else 0.0
        top_cat_share_all = (top_cat_gmv / bench_all_cats * 100.0) if bench_all_cats > 0 else top_cat_share
    else:
        top_cat_name, top_cat_gmv, top_cat_share, top_cat_share_all = "-", 0.0, 0.0, 0.0

    # Negara bagian teratas
    active_states = int(orders["customer_state"].dropna().nunique())
    if len(items) > 0 and items["customer_state"].notna().any():
        st_gmv = items.groupby("customer_state", as_index=False)["total_item_value"].sum()
        st_top = st_gmv.loc[st_gmv["total_item_value"].idxmax()]
        top_state_name = fmt_state_name(str(st_top["customer_state"]))
        top_state_gmv = float(st_top["total_item_value"])
        top_state_share = (top_state_gmv / total_gmv * 100.0) if total_gmv > 0 else 0.0
        top_state_share_national = (top_state_gmv / bench_all_states * 100.0) if bench_all_states > 0 else top_state_share
    else:
        top_state_name, top_state_gmv, top_state_share, top_state_share_national = "-", 0.0, 0.0, 0.0

    # Metode pembayaran utama
    if len(payments) > 0:
        pay_grp = payments.groupby("payment_type", as_index=False)["payment_value"].sum()
        pay_total = float(pay_grp["payment_value"].sum())
        pay_top = pay_grp.loc[pay_grp["payment_value"].idxmax()]
        top_pay_name = fmt_category_label(str(pay_top["payment_type"]))
        top_pay_share = (float(pay_top["payment_value"]) / pay_total * 100.0) if pay_total > 0 else 0.0
        avg_installments = float(payments["payment_installments"].mean())
    else:
        top_pay_name, top_pay_share, avg_installments = "-", 0.0, np.nan

    return {
        "total_orders": total_orders,
        "total_items": total_items,
        "total_gmv": total_gmv,
        "product_rev": product_rev,
        "total_freight": total_freight,
        "aov": aov,
        "freight_share": freight_share,
        "valid_deliv_count": valid_count,
        "late_count": late_count,
        "otd_rate": otd_rate,
        "late_rate": late_rate,
        "avg_lead": avg_lead,
        "med_lead": med_lead,
        "avg_review": avg_review,
        "review_count": review_count,
        "ontime_rev": ontime_rev,
        "late_rev": late_rev,
        "review_penalty": review_penalty,
        "peak_month": peak_month,
        "peak_gmv": peak_gmv,
        "peak_orders": peak_orders,
        "top_cat_name": top_cat_name,
        "top_cat_gmv": top_cat_gmv,
        "top_cat_share": top_cat_share,
        "top_cat_share_all": top_cat_share_all,
        "active_states": active_states,
        "top_state_name": top_state_name,
        "top_state_gmv": top_state_gmv,
        "top_state_share": top_state_share,
        "top_state_share_national": top_state_share_national,
        "benchmark_gmv_all_states": bench_all_states,
        "benchmark_gmv_all_cats": bench_all_cats,
        "top_pay_name": top_pay_name,
        "top_pay_share": top_pay_share,
        "avg_installments": avg_installments,
    }


# ==============================================================================
# 3. KOMPONEN VISUALISASI PLOTLY (EDITORIAL HIERARCHY & DATA-INK TINGGI)
# ==============================================================================
def _apply_editorial_layout(fig: go.Figure, height: int = 360) -> go.Figure:
    """Menerapkan gaya visual Minimalist Editorial bersih bebas chartjunk."""
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=16, t=24, b=8),
        plot_bgcolor=COLORS["bg_card"],
        paper_bgcolor=COLORS["bg_card"],
        font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", size=12, color=COLORS["text_dark"]),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=COLORS["border_strong"],
            font_size=12,
            font_color=COLORS["text_dark"],
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1.0,
            title=None,
            font=dict(size=11.5, color=COLORS["neutral"]),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=COLORS["border"],
        tickfont=dict(color=COLORS["neutral"], size=11),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=COLORS["grid"],
        zeroline=False,
        tickfont=dict(color=COLORS["neutral"], size=11),
    )
    return fig


def _highlight_top_colors(count: int, ascending_plot: bool = True) -> List[str]:
    """Memberi warna Deep Navy hanya pada peringkat #1 dan abu lembut pada lainnya (hierarki McKinsey)."""
    if count <= 0:
        return []
    colors = [COLORS["muted"]] * count
    if ascending_plot:
        colors[-1] = COLORS["primary"]
    else:
        colors[0] = COLORS["primary"]
    return colors


def build_monthly_trend_chart(orders: pd.DataFrame, items: pd.DataFrame) -> go.Figure:
    """Tab 1: Combo Chart Tren Bulanan GMV (Garis Deep Navy + Referensi Rata-rata) & Volume Pesanan."""
    ord_m = orders.groupby("year_month", as_index=False).agg(order_count=("order_id", "nunique"))
    itm_m = items.groupby("year_month", as_index=False).agg(
        total_gmv=("total_item_value", "sum"),
        product_rev=("price", "sum"),
    )
    trend = ord_m.merge(itm_m, on="year_month", how="left").fillna(0).sort_values("year_month").reset_index(drop=True)
    trend["mom_pct"] = trend["total_gmv"].pct_change() * 100.0
    trend["mom_str"] = trend["mom_pct"].apply(lambda v: f"{v:+.1f}%" if pd.notna(v) else "Periode awal")

    max_orders = float(trend["order_count"].max()) if len(trend) > 0 else 1.0
    max_gmv = float(trend["total_gmv"].max()) if len(trend) > 0 else 1.0

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=trend["year_month"],
            y=trend["order_count"],
            name="Jumlah Pesanan",
            marker_color=COLORS["muted"],
            opacity=0.55,
            hovertemplate="<b>%{x}</b><br>Jumlah Pesanan: %{y:,}<extra></extra>",
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=trend["year_month"],
            y=trend["total_gmv"],
            name="Total GMV (BRL)",
            mode="lines+markers",
            line=dict(color=COLORS["primary"], width=2.8),
            marker=dict(size=6.5, color=COLORS["primary"], line=dict(width=1.5, color="#FFFFFF")),
            fill="tozeroy",
            fillcolor="rgba(15, 41, 74, 0.06)",
            customdata=np.stack([trend["product_rev"], trend["mom_str"]], axis=-1),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Total GMV: BRL %{y:,.2f}<br>"
                "Pendapatan Produk: BRL %{customdata[0]:,.2f}<br>"
                "Perubahan MoM: %{customdata[1]}<extra></extra>"
            ),
        ),
        secondary_y=True,
    )

    if len(trend) > 1:
        avg_gmv = float(trend["total_gmv"].mean())
        fig.add_hline(
            y=avg_gmv,
            secondary_y=True,
            line_dash="dot",
            line_color=COLORS["neutral"],
            line_width=1.3,
            annotation_text=f"Rata-rata GMV: {fmt_brl_short(avg_gmv)}",
            annotation_position="top left",
            annotation_font=dict(size=10.5, color=COLORS["neutral"]),
        )
        peak_idx = int(trend["total_gmv"].idxmax())
        peak_x = trend.loc[peak_idx, "year_month"]
        peak_y = float(trend.loc[peak_idx, "total_gmv"])
        fig.add_annotation(
            x=peak_x,
            y=peak_y,
            yref="y2",
            text=f"Puncak ({peak_x}): {fmt_brl_short(peak_y)}",
            showarrow=True,
            arrowhead=2,
            arrowsize=0.9,
            arrowwidth=1.3,
            arrowcolor=COLORS["primary"],
            ax=0,
            ay=-30,
            bgcolor="#FFFFFF",
            bordercolor=COLORS["border_strong"],
            borderwidth=1,
            borderpad=4,
            font=dict(size=11, color=COLORS["primary"], family="Plus Jakarta Sans, sans-serif"),
        )

    fig = _apply_editorial_layout(fig, height=390)
    fig.update_layout(bargap=0.28)
    orders_tick_vals = np.linspace(0, max(max_orders * 1.55, 1.0), 6)
    gmv_tick_vals = np.linspace(0, max(max_gmv * 1.25, 1.0), 6)
    fig.update_yaxes(
        title_text="Jumlah Pesanan",
        secondary_y=False,
        showgrid=True,
        gridcolor=COLORS["grid"],
        range=[0, max(max_orders * 1.55, 1.0)],
        tickvals=orders_tick_vals,
        ticktext=[fmt_int(v) for v in orders_tick_vals],
    )
    fig.update_yaxes(
        title_text="Total GMV (BRL)",
        secondary_y=True,
        showgrid=False,
        range=[0, max(max_gmv * 1.25, 1.0)],
        tickvals=gmv_tick_vals,
        ticktext=[fmt_int(v) for v in gmv_tick_vals],
    )
    fig.update_xaxes(type="category", tickangle=-30)
    return fig


def build_top_categories_chart(items: pd.DataFrame, top_n: int = 10, height: int = 390) -> go.Figure:
    """Top N Kategori Produk berdasarkan GMV dengan sorotan peringkat #1."""
    cat = (
        items.groupby("product_category_name_english", as_index=False)
        .agg(
            total_gmv=("total_item_value", "sum"),
            product_rev=("price", "sum"),
            item_count=("order_item_id", "count"),
            avg_freight=("freight_value", "mean"),
        )
        .sort_values("total_gmv", ascending=False)
        .head(top_n)
        .sort_values("total_gmv", ascending=True)
    )
    cat["label_clean"] = cat["product_category_name_english"].apply(fmt_category_label)
    max_val = float(cat["total_gmv"].max()) if len(cat) > 0 else 1.0

    fig = go.Figure(
        go.Bar(
            x=cat["total_gmv"],
            y=cat["label_clean"],
            orientation="h",
            marker_color=_highlight_top_colors(len(cat), ascending_plot=True),
            text=[fmt_brl_short(v) for v in cat["total_gmv"]],
            textposition="outside",
            textfont=dict(size=11, color=COLORS["text_dark"]),
            cliponaxis=False,
            customdata=np.stack([cat["product_rev"], cat["item_count"], cat["avg_freight"]], axis=-1),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Total GMV: BRL %{x:,.2f}<br>"
                "Pendapatan Produk: BRL %{customdata[0]:,.2f}<br>"
                "Jumlah Item: %{customdata[1]:,.0f}<br>"
                "Rata-rata Ongkir: BRL %{customdata[2]:,.2f}<extra></extra>"
            ),
        )
    )
    fig = _apply_editorial_layout(fig, height=height)
    fig.update_xaxes(
        showgrid=True,
        gridcolor=COLORS["grid"],
        title_text="Total GMV (BRL)",
        range=[0, max_val * 1.24],
    )
    fig.update_yaxes(showgrid=False, title_text=None, automargin=True)
    return fig


def build_category_revenue_freight_chart(items: pd.DataFrame) -> go.Figure:
    """Tab 2: Komposisi Pendapatan Produk vs Ongkos Kirim pada Top 10 Kategori."""
    cat = (
        items.groupby("product_category_name_english", as_index=False)
        .agg(
            total_gmv=("total_item_value", "sum"),
            product_rev=("price", "sum"),
            freight_val=("freight_value", "sum"),
        )
        .sort_values("total_gmv", ascending=False)
        .head(10)
        .sort_values("total_gmv", ascending=True)
    )
    cat["label_clean"] = cat["product_category_name_english"].apply(fmt_category_label)
    cat["freight_pct"] = np.where(cat["total_gmv"] > 0, cat["freight_val"] / cat["total_gmv"] * 100.0, 0.0)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=cat["product_rev"],
            y=cat["label_clean"],
            name="Pendapatan Produk",
            orientation="h",
            marker_color=COLORS["primary"],
            hovertemplate="<b>%{y}</b><br>Pendapatan Produk: BRL %{x:,.2f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=cat["freight_val"],
            y=cat["label_clean"],
            name="Ongkos Kirim",
            orientation="h",
            marker_color=COLORS["muted"],
            customdata=cat["freight_pct"],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Ongkos Kirim: BRL %{x:,.2f}<br>"
                "Porsi Ongkir dari GMV: %{customdata:.1f}%<extra></extra>"
            ),
        )
    )
    fig = _apply_editorial_layout(fig, height=390)
    fig.update_layout(barmode="stack")
    fig.update_xaxes(showgrid=True, gridcolor=COLORS["grid"], title_text="Komposisi Nilai (BRL)")
    fig.update_yaxes(showgrid=False, title_text=None)
    return fig


def build_delivery_vs_review_charts(
    orders: pd.DataFrame, reviews: pd.DataFrame, height: int = 360
) -> Tuple[go.Figure, go.Figure]:
    """Tab 3: Perbandingan Skor Ulasan (Tepat Waktu vs Terlambat) & Distribusi Keterlambatan."""
    valid = orders[orders["is_valid_delivery_cycle"] == True][  # noqa: E712
        ["order_id", "is_late_delivery", "delivery_delay_days"]
    ].merge(reviews[["order_id", "review_score"]], on="order_id", how="inner")

    valid["status_kirim"] = np.where(valid["is_late_delivery"] == True, "Terlambat", "Tepat Waktu")  # noqa: E712

    comp = (
        valid.groupby("status_kirim", as_index=False)
        .agg(avg_score=("review_score", "mean"), order_count=("order_id", "nunique"))
        .sort_values("status_kirim", ascending=False)
    )
    color_map = {"Tepat Waktu": COLORS["good"], "Terlambat": COLORS["alert"]}
    fig_comp = go.Figure(
        go.Bar(
            x=comp["status_kirim"],
            y=comp["avg_score"],
            width=0.48,
            marker_color=[color_map.get(s, COLORS["neutral"]) for s in comp["status_kirim"]],
            text=[f"{fmt_dec(v, 2)} / 5,00" for v in comp["avg_score"]],
            textposition="outside",
            textfont=dict(size=12, color=COLORS["text_dark"]),
            customdata=comp["order_count"],
            hovertemplate="<b>%{x}</b><br>Rata-rata Ulasan: %{y:.2f}<br>Jumlah Pesanan: %{customdata:,}<extra></extra>",
        )
    )
    if len(valid) > 0:
        overall_avg = float(valid["review_score"].mean())
        fig_comp.add_hline(
            y=overall_avg,
            line_dash="dot",
            line_color=COLORS["neutral"],
            line_width=1.3,
            annotation_text=f"Rata-rata Keseluruhan: {fmt_dec(overall_avg, 2)}",
            annotation_position="top right",
            annotation_font=dict(size=10.5, color=COLORS["neutral"]),
        )
    fig_comp = _apply_editorial_layout(fig_comp, height=height)
    fig_comp.update_yaxes(range=[0, 5.45], title_text="Rata-rata Skor Ulasan (1–5)")

    # Grafik 3B: Distribusi Kategori Keterlambatan (delivery_delay_days)
    bins = [-np.inf, -7, 0, 7, 14, np.inf]
    labels = ["Lebih Awal (>7h)", "Tepat/Awal (0–7h)", "Terlambat 1–7h", "Terlambat 8–14h", "Terlambat >14h"]
    valid["delay_bucket"] = pd.cut(valid["delivery_delay_days"], bins=bins, labels=labels, right=True)
    dist = (
        valid.groupby("delay_bucket", observed=False, as_index=False)
        .agg(order_count=("order_id", "nunique"), avg_score=("review_score", "mean"))
    )
    total_valid = float(dist["order_count"].sum())
    dist["share_pct"] = (dist["order_count"] / total_valid * 100.0) if total_valid > 0 else 0.0
    max_cnt = float(dist["order_count"].max()) if len(dist) > 0 else 1.0
    bucket_colors = [COLORS["good"], "#64748B", COLORS["warning"], COLORS["alert"], "#7F1D1D"]

    fig_dist = go.Figure(
        go.Bar(
            x=dist["delay_bucket"].astype(str),
            y=dist["order_count"],
            marker_color=bucket_colors,
            text=[f"{fmt_int(v)} ({fmt_dec(p, 1)}%)" for v, p in zip(dist["order_count"], dist["share_pct"])],
            textposition="outside",
            textfont=dict(size=10.5, color=COLORS["text_dark"]),
            cliponaxis=False,
            customdata=np.stack([dist["avg_score"].fillna(0), dist["share_pct"]], axis=-1),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Jumlah Pesanan: %{y:,} (%{customdata[1]:.1f}%)<br>"
                "Rata-rata Ulasan: %{customdata[0]:.2f}<extra></extra>"
            ),
        )
    )
    fig_dist = _apply_editorial_layout(fig_dist, height=height)
    fig_dist.update_yaxes(title_text="Jumlah Pesanan", range=[0, max_cnt * 1.18])
    fig_dist.update_xaxes(title_text=None)
    return fig_comp, fig_dist


def build_geo_charts(
    orders: pd.DataFrame, items: pd.DataFrame, geo: pd.DataFrame
) -> Tuple[go.Figure, go.Figure]:
    """Tab 4: Peta titik median per negara bagian Brasil & peringkat negara bagian berdasarkan GMV."""
    geo_valid = geo[
        geo["geolocation_lat"].between(-34.0, 6.0) & geo["geolocation_lng"].between(-74.0, -34.0)
    ][["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng"]]

    ord_geo = orders[["order_id", "customer_state", "customer_zip_code_prefix"]].merge(
        geo_valid,
        left_on="customer_zip_code_prefix",
        right_on="geolocation_zip_code_prefix",
        how="inner",
    )
    state_coords = ord_geo.groupby("customer_state", as_index=False).agg(
        lat=("geolocation_lat", "median"),
        lng=("geolocation_lng", "median"),
    )

    state_ord = orders.groupby("customer_state", as_index=False).agg(
        order_count=("order_id", "nunique"),
        avg_lead=("delivery_lead_time_days", "mean"),
    )
    state_gmv = items.groupby("customer_state", as_index=False).agg(total_gmv=("total_item_value", "sum"))
    state_df = state_ord.merge(state_gmv, on="customer_state", how="left").merge(
        state_coords, on="customer_state", how="left"
    )
    state_df["total_gmv"] = state_df["total_gmv"].fillna(0)
    state_df["avg_lead"] = state_df["avg_lead"].fillna(0)
    state_df["state_name"] = state_df["customer_state"].apply(fmt_state_name)
    map_df = state_df.dropna(subset=["lat", "lng"])

    fig_map = px.scatter_geo(
        map_df,
        lat="lat",
        lon="lng",
        size="order_count",
        color="total_gmv",
        hover_name="state_name",
        size_max=40,
        color_continuous_scale=["#CBD5E1", COLORS["accent"], COLORS["primary"]],
        custom_data=["order_count", "total_gmv", "avg_lead"],
    )
    fig_map.update_traces(
        marker=dict(line=dict(width=1, color="#FFFFFF"), opacity=0.9),
        hovertemplate=(
            "<b>Negara Bagian: %{hovertext}</b><br>"
            "Jumlah Pesanan: %{customdata[0]:,}<br>"
            "Total GMV: BRL %{customdata[1]:,.2f}<br>"
            "Rata-rata Lead Time: %{customdata[2]:.1f} hari<extra></extra>"
        ),
    )
    fig_map.update_geos(
        scope="south america",
        lataxis_range=[-34.5, 6.0],
        lonaxis_range=[-74.5, -33.5],
        showland=True,
        landcolor="#F8FAFC",
        showcountries=True,
        countrycolor="#CBD5E1",
        showcoastlines=True,
        coastlinecolor="#CBD5E1",
        showocean=True,
        oceancolor="#F1F5F9",
    )
    fig_map = _apply_editorial_layout(fig_map, height=380)
    fig_map.update_coloraxes(colorbar_title="GMV (BRL)")

    # Top 10 Negara Bagian
    top_st = state_df.sort_values("total_gmv", ascending=False).head(10).sort_values("total_gmv", ascending=True)
    max_gmv = float(top_st["total_gmv"].max()) if len(top_st) > 0 else 1.0
    fig_bar = go.Figure(
        go.Bar(
            x=top_st["total_gmv"],
            y=top_st["state_name"],
            orientation="h",
            marker_color=_highlight_top_colors(len(top_st), ascending_plot=True),
            text=[fmt_brl_short(v) for v in top_st["total_gmv"]],
            textposition="outside",
            textfont=dict(size=11, color=COLORS["text_dark"]),
            cliponaxis=False,
            customdata=np.stack([top_st["order_count"], top_st["avg_lead"]], axis=-1),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Total GMV: BRL %{x:,.2f}<br>"
                "Jumlah Pesanan: %{customdata[0]:,.0f}<br>"
                "Rata-rata Lead Time: %{customdata[1]:.1f} hari<extra></extra>"
            ),
        )
    )
    fig_bar = _apply_editorial_layout(fig_bar, height=380)
    fig_bar.update_xaxes(showgrid=True, gridcolor=COLORS["grid"], title_text="Total GMV (BRL)", range=[0, max_gmv * 1.24])
    fig_bar.update_yaxes(showgrid=False, title_text=None, automargin=True)
    return fig_map, fig_bar


def build_payment_chart(payments: pd.DataFrame) -> go.Figure:
    """Tab 4: Komposisi Metode Pembayaran Valid (Horizontal Bar — sorotan #1)."""
    pay = (
        payments.groupby("payment_type", as_index=False)
        .agg(
            total_value=("payment_value", "sum"),
            tx_count=("order_id", "count"),
            avg_installments=("payment_installments", "mean"),
        )
        .sort_values("total_value", ascending=True)
    )
    total_all = float(pay["total_value"].sum())
    pay["share_pct"] = (pay["total_value"] / total_all * 100.0) if total_all > 0 else 0.0
    max_val = float(pay["total_value"].max()) if len(pay) > 0 else 1.0

    fig = go.Figure(
        go.Bar(
            x=pay["total_value"],
            y=pay["payment_type"].apply(fmt_category_label),
            orientation="h",
            marker_color=_highlight_top_colors(len(pay), ascending_plot=True),
            text=[f"{fmt_dec(p, 1)}% ({fmt_brl_short(v)})" for p, v in zip(pay["share_pct"], pay["total_value"])],
            textposition="outside",
            textfont=dict(size=11, color=COLORS["text_dark"]),
            cliponaxis=False,
            customdata=np.stack([pay["tx_count"], pay["avg_installments"]], axis=-1),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Total Pembayaran: BRL %{x:,.2f}<br>"
                "Jumlah Record Pembayaran: %{customdata[0]:,.0f}<br>"
                "Rata-rata Cicilan: %{customdata[1]:.2f}x<extra></extra>"
            ),
        )
    )
    fig = _apply_editorial_layout(fig, height=350)
    fig.update_xaxes(
        showgrid=True,
        gridcolor=COLORS["grid"],
        title_text="Total Pembayaran Valid (BRL)",
        range=[0, max_val * 1.32],
    )
    fig.update_yaxes(showgrid=False, title_text=None)
    return fig


def build_category_summary_table(filtered: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Tabel ringkasan per kategori produk untuk Tab 2 & ekspor CSV."""
    items = filtered["items"]
    total_gmv = float(items["total_item_value"].sum())
    df = (
        items.groupby("product_category_name_english", as_index=False)
        .agg(
            jumlah_pesanan=("order_id", "nunique"),
            jumlah_item=("order_item_id", "count"),
            pendapatan_produk_brl=("price", "sum"),
            ongkos_kirim_brl=("freight_value", "sum"),
            total_gmv_brl=("total_item_value", "sum"),
        )
        .sort_values("total_gmv_brl", ascending=False)
        .rename(columns={"product_category_name_english": "kategori_produk"})
    )
    df["kategori_produk"] = df["kategori_produk"].apply(fmt_category_label)
    df["porsi_gmv_pct"] = (df["total_gmv_brl"] / total_gmv * 100.0) if total_gmv > 0 else 0.0
    return df.round(2)


def build_state_summary_table(filtered: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Tabel ringkasan per negara bagian untuk Tab 4 & ekspor CSV."""
    orders = filtered["orders"]
    items = filtered["items"]
    reviews = filtered["reviews"]

    ord_rev = orders.merge(reviews[["order_id", "review_score"]], on="order_id", how="left")
    st_ord = ord_rev.groupby("customer_state", as_index=False).agg(
        jumlah_pesanan=("order_id", "nunique"),
        avg_lead_time_hari=("delivery_lead_time_days", "mean"),
        avg_review_score=("review_score", "mean"),
    )
    st_itm = items.groupby("customer_state", as_index=False).agg(
        pendapatan_produk_brl=("price", "sum"),
        ongkos_kirim_brl=("freight_value", "sum"),
        total_gmv_brl=("total_item_value", "sum"),
    )
    df = (
        st_ord.merge(st_itm, on="customer_state", how="left")
        .sort_values("total_gmv_brl", ascending=False)
        .rename(columns={"customer_state": "negara_bagian"})
    )
    df["negara_bagian"] = df["negara_bagian"].apply(fmt_state_name)
    total_gmv = float(df["total_gmv_brl"].sum())
    df["porsi_gmv_pct"] = (df["total_gmv_brl"] / total_gmv * 100.0) if total_gmv > 0 else 0.0
    return df.round(2)


# ==============================================================================
# 4. KOMPONEN RENDERING KARTU, INSIGHT OTOMATIS & APLIKASI UTAMA
# ==============================================================================
def render_kpi_card(
    label: str,
    value: str,
    subtitle: str,
    badge_text: Optional[str] = None,
    badge_cls: str = "badge-good",
    mini: bool = False,
) -> None:
    """Merender kartu KPI editorial (utama maupun mini per tab)."""
    badge_html = f'<span class="badge {badge_cls}">{badge_text}</span>' if badge_text else ""
    card_cls = "kpi-mini" if mini else "kpi-card"
    st.markdown(
        f"""
        <div class="{card_cls}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <p class="kpi-sub">{subtitle}{badge_html}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_card_header(title: str, caption: str) -> None:
    """Menampilkan judul & keterangan grafik di dalam wadah kartu."""
    st.markdown(
        f'<p class="card-title">{title}</p><p class="card-caption">{caption}</p>',
        unsafe_allow_html=True,
    )


def render_executive_insights(
    kpis: Dict[str, Any],
    selected_states: List[str],
    selected_categories: List[str],
) -> None:
    """Merender kotak Ringkasan Insight Otomatis dengan konteks pembanding filter yang akurat."""
    otd_val = kpis["otd_rate"]
    if pd.notna(otd_val):
        sla_gap = otd_val - 90.0
        sla_note = (
            f"melampaui target SLA 90% (+{fmt_dec(sla_gap, 2)} poin)"
            if sla_gap >= 0
            else f"di bawah target SLA 90% ({fmt_dec(sla_gap, 2)} poin)"
        )
    else:
        sla_note = "tidak tersedia pada filter aktif"

    penalty = kpis["review_penalty"]
    if pd.notna(penalty):
        rev_note = (
            f"Pesanan terlambat menurunkan skor ulasan sebesar <strong>{fmt_dec(abs(penalty), 2)} poin</strong> "
            f"(dari {fmt_dec(kpis['ontime_rev'], 2)} menjadi {fmt_dec(kpis['late_rev'], 2)})."
        )
    else:
        rev_note = "Perbandingan dampak keterlambatan terhadap skor ulasan belum tersedia pada filter ini."

    # Konteks pembanding wilayah agar tidak menampilkan 100,0% yang menyesatkan saat 1 state dipilih
    if len(selected_states) == 1:
        state_insight = (
            f"Wilayah terpilih <strong>{kpis['top_state_name']}</strong> menyumbang "
            f"<strong>{fmt_dec(kpis['top_state_share_national'], 1)}%</strong> dari GMV semesta terfilter saat ini "
            f"({fmt_brl_short(kpis['top_state_gmv'])} dari {fmt_brl_short(kpis['benchmark_gmv_all_states'])})"
        )
    elif len(selected_states) > 1:
        state_insight = (
            f"Di antara {len(selected_states)} wilayah terpilih, <strong>{kpis['top_state_name']}</strong> memimpin "
            f"(<strong>{fmt_dec(kpis['top_state_share'], 1)}%</strong> dari filter aktif · "
            f"<strong>{fmt_dec(kpis['top_state_share_national'], 1)}%</strong> dari GMV semesta terfilter saat ini)"
        )
    else:
        state_insight = (
            f"Wilayah <strong>{kpis['top_state_name']}</strong> menyumbang "
            f"<strong>{fmt_dec(kpis['top_state_share'], 1)}%</strong> dari GMV pada filter aktif"
        )

    # Konteks kategori produk
    if len(selected_categories) == 1:
        cat_insight = (
            f"kategori terpilih <strong>{kpis['top_cat_name']}</strong> berkontribusi "
            f"<strong>{fmt_dec(kpis['top_cat_share_all'], 1)}%</strong> dari total seluruh kategori."
        )
    elif len(selected_categories) > 1:
        cat_insight = (
            f"kategori teratas adalah <strong>{kpis['top_cat_name']}</strong> "
            f"({fmt_dec(kpis['top_cat_share'], 1)}% dari filter aktif · "
            f"{fmt_dec(kpis['top_cat_share_all'], 1)}% seluruh kategori)."
        )
    else:
        cat_insight = (
            f"kategori teratas adalah <strong>{kpis['top_cat_name']}</strong> "
            f"({fmt_dec(kpis['top_cat_share'], 1)}% dari GMV filter aktif)."
        )

    st.markdown(
        f"""
        <div class="insight-box">
            <div class="insight-header">Ringkasan Insight Otomatis</div>
            <div class="insight-grid">
                <div class="insight-item">
                    • <strong>Puncak Kinerja:</strong> Periode <strong>{kpis['peak_month']}</strong> mencatat GMV tertinggi sebesar
                    <strong>{fmt_brl_short(kpis['peak_gmv'])}</strong> ({fmt_int(kpis['peak_orders'])} pesanan).
                </div>
                <div class="insight-item">
                    • <strong>Kepatuhan SLA Logistik:</strong> Ketepatan kirim (OTD) berada di angka
                    <strong>{fmt_dec(otd_val, 2)}%</strong>, {sla_note} dengan median waktu kirim <strong>{fmt_dec(kpis['med_lead'], 2)} hari</strong>.
                </div>
                <div class="insight-item">
                    • <strong>Sensitivitas Pelanggan:</strong> {rev_note}
                </div>
                <div class="insight-item">
                    • <strong>Konsentrasi Pasar:</strong> {state_insight}, sementara {cat_insight}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Olist Executive BI Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_css()

    data_dir = resolve_data_directory("02_dataset_clean")
    try:
        tables = load_clean_data(str(data_dir))
    except (FileNotFoundError, KeyError) as exc:
        st.error(f"Gagal memuat dataset bersih: {exc}")
        st.info("Pastikan folder `02_dataset_clean/` berada satu direktori dengan `app.py` dan berisi 9 berkas CSV bersih.")
        st.stop()

    # --------------------------------------------------------------------------
    # SIDEBAR FILTER INTERAKTIF
    # --------------------------------------------------------------------------
    with st.sidebar:
        st.markdown('<div class="sidebar-brand">Panel Kontrol Analisis</div>', unsafe_allow_html=True)
        st.markdown("### Filter Data")

        only_full_period = st.toggle(
            "Hanya Periode Penuh (Jan 2017 – Agu 2018)",
            value=True,
            help="Menyaring bulan parsial di awal/akhir dataset agar tren bulanan bebas distorsi.",
        )

        dim_date = tables["dim_date.csv"]
        avail_ym = sorted(
            dim_date.loc[dim_date["is_full_operational_period"], "year_month"].unique().tolist()
            if only_full_period
            else dim_date["year_month"].unique().tolist()
        )
        ym_range = st.select_slider(
            "Rentang Periode (Tahun–Bulan)",
            options=avail_ym,
            value=(avail_ym[0], avail_ym[-1]),
        )

        all_statuses = sorted(tables["dim_orders_clean.csv"]["order_status"].dropna().unique().tolist())
        default_status = ["delivered"] if "delivered" in all_statuses else all_statuses
        selected_statuses = st.multiselect("Status Pesanan", options=all_statuses, default=default_status)

        all_states = sorted(tables["dim_customers_clean.csv"]["customer_state"].dropna().unique().tolist())
        selected_states = st.multiselect(
            "Negara Bagian Pelanggan",
            options=all_states,
            default=[],
            format_func=fmt_state_name,
            placeholder="Semua negara bagian",
        )

        all_cats = sorted(tables["dim_products_clean.csv"]["product_category_name_english"].dropna().unique().tolist())
        selected_categories = st.multiselect(
            "Kategori Produk",
            options=all_cats,
            default=[],
            format_func=fmt_category_label,
            placeholder="Semua kategori produk",
        )

        st.divider()
        st.caption(
            f"**Sumber Data:** `{data_dir.name}/` (Multi-Fact Star Schema, 9 tabel CSV). "
            "Agregasi Order, Item, Pembayaran, dan Ulasan dipisah per granularitas untuk mencegah *double-counting*."
        )

    # Filter data per granularitas
    filtered = filter_by_grain(
        tables=tables,
        only_full_period=only_full_period,
        ym_range=ym_range,
        selected_statuses=selected_statuses,
        selected_states=selected_states,
        selected_categories=selected_categories,
    )

    # Header Editorial
    st.markdown(
        """
        <div class="editorial-header">
            <p class="editorial-eyebrow">Laporan Eksekutif Business Intelligence · Olist E-Commerce Brasil</p>
            <h1 class="editorial-title">Kinerja Penjualan, Logistik & Kepuasan Pelanggan</h1>
            <p class="editorial-subtitle">
                Evaluasi berbasis Multi-Fact Star Schema dengan agregasi terpisah per granularitas pada filter aktif.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Strip Status Filter Aktif
    status_pill = ", ".join(selected_statuses) if selected_statuses else "Semua Status"
    state_pill = (
        f"{len(selected_states)} negara bagian dipilih"
        if len(selected_states) > 2
        else (", ".join(fmt_state_name(s) for s in selected_states) if selected_states else "Seluruh Brasil")
    )
    cat_pill = (
        f"{len(selected_categories)} kategori dipilih"
        if len(selected_categories) > 2
        else (", ".join(fmt_category_label(c) for c in selected_categories) if selected_categories else "Semua Kategori")
    )
    st.markdown(
        f"""
        <div class="filter-strip">
            <span>Filter Aktif:</span>
            <span class="filter-pill">Periode: {ym_range[0]} s.d. {ym_range[1]}</span>
            <span class="filter-pill">Status: {status_pill}</span>
            <span class="filter-pill">Wilayah: {state_pill}</span>
            <span class="filter-pill">Kategori: {cat_pill}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if len(filtered["orders"]) == 0:
        st.warning("Tidak ada transaksi yang cocok dengan kombinasi filter saat ini. Silakan longgarkan filter di panel kiri.")
        st.stop()

    kpis = compute_kpis(filtered)

    # --------------------------------------------------------------------------
    # NAVIGASI UTAMA 4 TAB FOKUS
    # --------------------------------------------------------------------------
    tab_exec, tab_sales, tab_ops, tab_geo = st.tabs(
        [
            "Ringkasan Eksekutif",
            "Penjualan & Produk",
            "Logistik & Ulasan",
            "Geografi & Pembayaran",
        ]
    )

    # ==========================================================================
    # TAB 1: RINGKASAN EKSEKUTIF
    # ==========================================================================
    with tab_exec:
        st.caption("Seluruh kartu dan insight pada tab ini mengikuti filter aktif di panel kiri.")
        c1, c2, c3, c4, c5 = st.columns(5, gap="small")
        with c1:
            render_kpi_card(
                label="Total Pesanan",
                value=fmt_int(kpis["total_orders"]),
                subtitle=f"Siklus kirim valid: {fmt_int(kpis['valid_deliv_count'])}",
            )
        with c2:
            render_kpi_card(
                label="Total GMV",
                value=fmt_brl_short(kpis["total_gmv"]),
                subtitle=f"Produk: {fmt_brl_short(kpis['product_rev'])} · Ongkir: {fmt_brl_short(kpis['total_freight'])}",
            )
        with c3:
            otd = kpis["otd_rate"]
            otd_str = f"{fmt_dec(otd, 2)}%" if pd.notna(otd) else "N/A"
            if pd.notna(otd) and otd >= 90:
                otd_badge, otd_cls = "Sesuai SLA", "badge-good"
            elif pd.notna(otd) and otd >= 80:
                otd_badge, otd_cls = "Perhatian", "badge-warn"
            else:
                otd_badge, otd_cls = "Di Bawah SLA", "badge-alert"
            render_kpi_card(
                label="Ketepatan Kirim (OTD)",
                value=otd_str,
                subtitle="Target SLA >= 90%",
                badge_text=otd_badge if pd.notna(otd) else None,
                badge_cls=otd_cls,
            )
        with c4:
            lead_str = f"{fmt_dec(kpis['avg_lead'], 2)} hari" if pd.notna(kpis["avg_lead"]) else "N/A"
            med_str = f"Median: {fmt_dec(kpis['med_lead'], 2)} hari" if pd.notna(kpis["med_lead"]) else "Tidak tersedia"
            render_kpi_card(
                label="Waktu Kirim Rata-rata",
                value=lead_str,
                subtitle=med_str,
            )
        with c5:
            rev = kpis["avg_review"]
            rev_str = f"{fmt_dec(rev, 2)} / 5,00" if pd.notna(rev) else "N/A"
            if pd.notna(rev) and rev >= 4.0:
                rev_badge, rev_cls = "Baik", "badge-good"
            elif pd.notna(rev) and rev >= 3.5:
                rev_badge, rev_cls = "Sedang", "badge-warn"
            else:
                rev_badge, rev_cls = "Rendah", "badge-alert"
            render_kpi_card(
                label="Skor Ulasan Rata-rata",
                value=rev_str,
                subtitle=f"Dari {fmt_int(kpis['review_count'])} ulasan unik",
                badge_text=rev_badge if pd.notna(rev) else None,
                badge_cls=rev_cls,
            )

        render_executive_insights(kpis, selected_states, selected_categories)

        with st.container(border=True):
            render_card_header(
                title="Tren Bulanan Total GMV & Jumlah Pesanan",
                caption="Agregasi terpisah per granularitas: Volume Pesanan (batang abu) vs Total GMV (garis Deep Navy) dengan skala proporsional dan garis rata-rata.",
            )
            st.plotly_chart(
                build_monthly_trend_chart(filtered["orders"], filtered["items"]),
                config=PLOTLY_CONFIG,
            )

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

        prev_left, prev_right = st.columns([1.08, 1.0], gap="medium")
        with prev_left:
            with st.container(border=True):
                render_card_header(
                    title="Pratinjau: Kategori Produk berdasarkan Total GMV",
                    caption="Kategori #1 disorot Deep Navy pada filter aktif; lihat rincian lengkap & struktur ongkir pada tab Penjualan & Produk.",
                )
                st.plotly_chart(
                    build_top_categories_chart(filtered["items"], top_n=8, height=340),
                    config=PLOTLY_CONFIG,
                )

        with prev_right:
            with st.container(border=True):
                render_card_header(
                    title="Pratinjau: Dampak Keterlambatan terhadap Skor Ulasan",
                    caption="Perbandingan rata-rata skor ulasan tepat waktu vs terlambat; detail distribusi pada tab Logistik & Ulasan.",
                )
                fig_prev_rev, _ = build_delivery_vs_review_charts(
                    filtered["orders"], filtered["reviews"], height=340
                )
                st.plotly_chart(fig_prev_rev, config=PLOTLY_CONFIG)

    # ==========================================================================
    # TAB 2: PENJUALAN & PRODUK
    # ==========================================================================
    with tab_sales:
        s1, s2, s3, s4 = st.columns(4, gap="small")
        with s1:
            render_kpi_card(
                label="Pendapatan Produk",
                value=fmt_brl_short(kpis["product_rev"]),
                subtitle=f"Total aktual: {fmt_brl_full(kpis['product_rev'])}",
                mini=True,
            )
        with s2:
            f_share = f"{fmt_dec(kpis['freight_share'], 1)}% dari GMV" if pd.notna(kpis["freight_share"]) else "-"
            render_kpi_card(
                label="Total Ongkos Kirim",
                value=fmt_brl_short(kpis["total_freight"]),
                subtitle=f"Beban ongkir: {f_share}",
                mini=True,
            )
        with s3:
            render_kpi_card(
                label="GMV per Pesanan pada Filter Aktif (AOV)",
                value=fmt_brl_full(kpis["aov"]) if pd.notna(kpis["aov"]) else "N/A",
                subtitle=f"Total {fmt_int(kpis['total_items'])} item terjual",
                mini=True,
            )
        with s4:
            cat_sub = (
                f"Porsi {fmt_dec(kpis['top_cat_share_all'], 1)}% dari seluruh kategori"
                if len(selected_categories) == 1
                else f"Kontribusi {fmt_dec(kpis['top_cat_share'], 1)}% dari total GMV"
            )
            render_kpi_card(
                label="Kategori Teratas",
                value=kpis["top_cat_name"],
                subtitle=cat_sub,
                mini=True,
            )

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        p_left, p_right = st.columns([1.05, 1.0], gap="medium")
        with p_left:
            with st.container(border=True):
                render_card_header(
                    title="Kategori Produk berdasarkan Total GMV pada Filter Aktif",
                    caption="Sorotan Deep Navy menandai kategori #1 dalam filter aktif; arahkan kursor untuk melihat rincian ongkir dan volume item.",
                )
                st.plotly_chart(build_top_categories_chart(filtered["items"]), config=PLOTLY_CONFIG)

        with p_right:
            with st.container(border=True):
                render_card_header(
                    title="Struktur Pendapatan Produk vs Ongkos Kirim",
                    caption="Perbandingan proporsi harga produk terhadap biaya pengiriman pada kategori teratas dalam filter aktif.",
                )
                st.plotly_chart(build_category_revenue_freight_chart(filtered["items"]), config=PLOTLY_CONFIG)

        with st.container(border=True):
            render_card_header(
                title="Tabel Kinerja Kategori Produk & Ekspor Data",
                caption="Ringkasan metrik penjualan seluruh kategori pada filter aktif. Gunakan tombol di bawah untuk mengunduh CSV.",
            )
            cat_df = build_category_summary_table(filtered)
            st.dataframe(
                cat_df,
                height=300,
                hide_index=True,
                column_config={
                    "kategori_produk": st.column_config.TextColumn("Kategori Produk"),
                    "jumlah_pesanan": st.column_config.NumberColumn("Pesanan", format="%d"),
                    "jumlah_item": st.column_config.NumberColumn("Item", format="%d"),
                    "pendapatan_produk_brl": st.column_config.NumberColumn("Pendapatan Produk (BRL)", format="BRL %.2f"),
                    "ongkos_kirim_brl": st.column_config.NumberColumn("Ongkos Kirim (BRL)", format="BRL %.2f"),
                    "total_gmv_brl": st.column_config.NumberColumn("Total GMV (BRL)", format="BRL %.2f"),
                    "porsi_gmv_pct": st.column_config.ProgressColumn(
                        "Porsi GMV",
                        format="%.1f%%",
                        min_value=0.0,
                        max_value=float(max(cat_df["porsi_gmv_pct"].max(), 1.0)) if len(cat_df) > 0 else 100.0,
                    ),
                },
            )
            st.download_button(
                label="Unduh Ringkasan Kategori (.CSV)",
                data=cat_df.to_csv(index=False).encode("utf-8"),
                file_name="olist_ringkasan_kategori.csv",
                mime="text/csv",
            )

    # ==========================================================================
    # TAB 3: LOGISTIK & ULASAN
    # ==========================================================================
    with tab_ops:
        l1, l2, l3, l4 = st.columns(4, gap="small")
        with l1:
            otd = kpis["otd_rate"]
            render_kpi_card(
                label="Ketepatan Kirim (OTD)",
                value=f"{fmt_dec(otd, 2)}%" if pd.notna(otd) else "N/A",
                subtitle=f"Dari {fmt_int(kpis['valid_deliv_count'])} siklus kirim valid",
                mini=True,
            )
        with l2:
            render_kpi_card(
                label="Median Lead Time",
                value=f"{fmt_dec(kpis['med_lead'], 2)} hari" if pd.notna(kpis["med_lead"]) else "N/A",
                subtitle=f"Rata-rata: {fmt_dec(kpis['avg_lead'], 2)} hari" if pd.notna(kpis["avg_lead"]) else "-",
                mini=True,
            )
        with l3:
            late_str = f"{fmt_dec(kpis['late_rate'], 2)}%" if pd.notna(kpis["late_rate"]) else "N/A"
            render_kpi_card(
                label="Pesanan Terlambat",
                value=late_str,
                subtitle=f"{fmt_int(kpis['late_count'])} pesanan melewati estimasi",
                mini=True,
            )
        with l4:
            pen = kpis["review_penalty"]
            pen_str = f"{fmt_dec(pen, 2)} poin" if pd.notna(pen) else "N/A"
            render_kpi_card(
                label="Dampak Terlambat ke Ulasan",
                value=pen_str,
                subtitle="Selisih skor terlambat vs tepat waktu",
                mini=True,
            )

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        fig_rev_comp, fig_delay_dist = build_delivery_vs_review_charts(filtered["orders"], filtered["reviews"])
        o_left, o_right = st.columns([1.0, 1.25], gap="medium")
        with o_left:
            with st.container(border=True):
                render_card_header(
                    title="Dampak Keterlambatan terhadap Skor Ulasan",
                    caption="Perbandingan rata-rata review_score pesanan tepat waktu vs terlambat (is_late_delivery).",
                )
                st.plotly_chart(fig_rev_comp, config=PLOTLY_CONFIG)

        with o_right:
            with st.container(border=True):
                render_card_header(
                    title="Distribusi Ketepatan & Keterlambatan Pengiriman",
                    caption="Negatif = tiba lebih awal dari estimasi; Positif = terlambat melewati tanggal estimasi.",
                )
                st.plotly_chart(fig_delay_dist, config=PLOTLY_CONFIG)

    # ==========================================================================
    # TAB 4: GEOGRAFI & PEMBAYARAN
    # ==========================================================================
    with tab_geo:
        g1, g2, g3, g4 = st.columns(4, gap="small")
        with g1:
            state_sub = (
                f"Porsi {fmt_dec(kpis['top_state_share_national'], 1)}% dari GMV semesta terfilter saat ini"
                if len(selected_states) == 1
                else f"Menyumbang {fmt_dec(kpis['top_state_share'], 1)}% dari GMV aktif"
            )
            render_kpi_card(
                label="Negara Bagian Teratas",
                value=kpis["top_state_name"],
                subtitle=state_sub,
                mini=True,
            )
        with g2:
            render_kpi_card(
                label="Cakupan Wilayah",
                value=f"{fmt_int(kpis['active_states'])} Negara Bagian",
                subtitle="Wilayah pelanggan aktif di Brasil",
                mini=True,
            )
        with g3:
            render_kpi_card(
                label="Metode Pembayaran Utama",
                value=kpis["top_pay_name"],
                subtitle=f"Porsi {fmt_dec(kpis['top_pay_share'], 1)}% nilai pembayaran",
                mini=True,
            )
        with g4:
            inst = kpis["avg_installments"]
            render_kpi_card(
                label="Rata-rata Cicilan",
                value=f"{fmt_dec(inst, 2)}x" if pd.notna(inst) else "N/A",
                subtitle="Per record pembayaran valid pada filter aktif",
                mini=True,
            )

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        fig_map, fig_state_bar = build_geo_charts(
            filtered["orders"], filtered["items"], tables["dim_geolocation_clean.csv"]
        )
        g_left, g_right = st.columns([1.2, 1.0], gap="medium")
        with g_left:
            with st.container(border=True):
                render_card_header(
                    title="Peta Titik Median per Negara Bagian Brasil",
                    caption="Satu titik mewakili median koordinat kode pos pelanggan pada negara bagian tersebut. Ukuran lingkaran = Jumlah Pesanan; Warna = Total GMV (BRL).",
                )
                st.plotly_chart(fig_map, config=PLOTLY_CONFIG)

        with g_right:
            with st.container(border=True):
                render_card_header(
                    title="Top 10 Negara Bagian berdasarkan Total GMV",
                    caption="Peringkat #1 disorot Deep Navy; arahkan kursor untuk melihat rata-rata lead time pengiriman.",
                )
                st.plotly_chart(fig_state_bar, config=PLOTLY_CONFIG)

        p_col, t_col = st.columns([1.0, 1.35], gap="medium")
        with p_col:
            with st.container(border=True):
                render_card_header(
                    title="Komposisi Metode Pembayaran Valid",
                    caption="Granularitas fact_order_payments_clean dengan filter is_valid_payment == True.",
                )
                st.plotly_chart(build_payment_chart(filtered["payments"]), config=PLOTLY_CONFIG)

        with t_col:
            with st.container(border=True):
                render_card_header(
                    title="Ringkasan Performa per Negara Bagian & Ekspor CSV",
                    caption="Perbandingan volume pesanan, rata-rata waktu kirim, skor ulasan, dan GMV per wilayah.",
                )
                state_df = build_state_summary_table(filtered)
                st.dataframe(
                    state_df,
                    height=290,
                    hide_index=True,
                    column_config={
                        "negara_bagian": st.column_config.TextColumn("Negara Bagian"),
                        "jumlah_pesanan": st.column_config.NumberColumn("Pesanan", format="%d"),
                        "avg_lead_time_hari": st.column_config.NumberColumn("Lead Time (Hari)", format="%.2f"),
                        "avg_review_score": st.column_config.NumberColumn("Skor Ulasan", format="%.2f"),
                        "pendapatan_produk_brl": st.column_config.NumberColumn("Produk (BRL)", format="BRL %.2f"),
                        "ongkos_kirim_brl": st.column_config.NumberColumn("Ongkir (BRL)", format="BRL %.2f"),
                        "total_gmv_brl": st.column_config.NumberColumn("Total GMV (BRL)", format="BRL %.2f"),
                        "porsi_gmv_pct": st.column_config.ProgressColumn(
                            "Porsi GMV",
                            format="%.1f%%",
                            min_value=0.0,
                            max_value=float(max(state_df["porsi_gmv_pct"].max(), 1.0)) if len(state_df) > 0 else 100.0,
                        ),
                    },
                )
                st.download_button(
                    label="Unduh Ringkasan Wilayah (.CSV)",
                    data=state_df.to_csv(index=False).encode("utf-8"),
                    file_name="olist_ringkasan_negara_bagian.csv",
                    mime="text/csv",
                )


if __name__ == "__main__":
    main()
