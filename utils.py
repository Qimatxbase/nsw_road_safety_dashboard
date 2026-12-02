import os
import re
from typing import Optional, Tuple

import pandas as pd
import streamlit as st


CSV_PATH = "data/nsw_crash_data_clean.csv"
FILTERED_OUTPUT_PATH = "data/nsw_crash_data_2024_onward.csv"

YEAR_COL = "year_of_crash"
MONTH_COL = "month_of_crash"
DAY_COL = "day_of_week_of_crash"
TIME_COL = "two-hour_intervals"
LGA_COL = "lga"
SEVERITY_COL = "degree_of_crash"
DETAIL_SEVERITY_COL = "degree_of_crash_-_detailed"
LAT_COL = "latitude"
LON_COL = "longitude"
SCHOOL_ZONE_LOCATION_COL = "school_zone_location"
SCHOOL_ZONE_ACTIVE_COL = "school_zone_active"
WEATHER_COL = "weather"
LIGHT_COL = "natural_lighting"
SURFACE_COL = "surface_condition"
ROAD_SURFACE_COL = "road_surface"
STREET_LIGHTING_COL = "street_lighting"
SPEED_COL = "speed_limit"
TYPE_LOCATION_COL = "type_of_location"

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

MONTH_TO_NUM = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12,
}

DAY_ORDER = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
]

TIME_ORDER = [
    "00:01 - 01:59",
    "02:00 - 03:59",
    "04:00 - 05:59",
    "06:00 - 07:59",
    "08:00 - 09:59",
    "10:00 - 11:59",
    "12:00 - 13:59",
    "14:00 - 15:59",
    "16:00 - 17:59",
    "18:00 - 19:59",
    "20:00 - 21:59",
    "22:00 - Midnight",
    "Unknown",
]


def clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardise column names for easier coding.
    """
    df = df.copy()

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    return df


def get_season(month_number: Optional[float]) -> str:
    """
    Australian seasons:
    Summer = Dec-Feb
    Autumn = Mar-May
    Winter = Jun-Aug
    Spring = Sep-Nov
    """
    if pd.isna(month_number):
        return "Unknown"

    month_number = int(month_number)

    if month_number in [12, 1, 2]:
        return "Summer"

    if month_number in [3, 4, 5]:
        return "Autumn"

    if month_number in [6, 7, 8]:
        return "Winter"

    if month_number in [9, 10, 11]:
        return "Spring"

    return "Unknown"


def extract_start_hour(interval: str) -> Optional[int]:
    """
    Extract starting hour from two-hour interval labels.
    Example: '08:00 - 09:59' -> 8
    """
    if pd.isna(interval):
        return None

    match = re.match(r"^(\d{2}):", str(interval))

    if match:
        return int(match.group(1))

    return None


def get_time_band(interval: str) -> str:
    """
    Create policy-friendly time bands from two-hour intervals.
    """
    hour = extract_start_hour(interval)

    if hour is None:
        return "Unknown"

    if hour in [6, 8]:
        return "AM peak / school commute"

    if hour in [16, 18]:
        return "PM peak / evening commute"

    if hour in [10, 12, 14]:
        return "Midday / afternoon"

    if hour in [20, 22]:
        return "Evening / night"

    if hour in [0, 2, 4]:
        return "Late night / early morning"

    return "Other"


def is_peak_time(interval: str) -> bool:
    """
    Broad Australian commute/school travel windows:
    06:00-09:59 and 16:00-19:59.
    """
    return get_time_band(interval) in [
        "AM peak / school commute",
        "PM peak / evening commute",
    ]


def is_yes_series(series: pd.Series) -> pd.Series:
    """
    Convert values such as Yes / Y / True / 1 into boolean True.
    """
    return (
        series.fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["yes", "y", "true", "1"])
    )


def add_engineered_fields(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add reusable fields used by dashboard charts.
    """
    df = df.copy()

    numeric_cols = [
        YEAR_COL,
        LAT_COL,
        LON_COL,
        "no._killed",
        "no._seriously_injured",
        "no._moderately_injured",
        "no._minor-other_injured",
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if MONTH_COL in df.columns:
        df["month_num"] = df[MONTH_COL].map(MONTH_TO_NUM)

        df["month_label"] = pd.Categorical(
            df[MONTH_COL],
            categories=MONTH_ORDER,
            ordered=True,
        )

        df["season"] = df["month_num"].apply(get_season)

    if DAY_COL in df.columns:
        df["day_label"] = pd.Categorical(
            df[DAY_COL],
            categories=DAY_ORDER,
            ordered=True,
        )

    if TIME_COL in df.columns:
        df["time_label"] = pd.Categorical(
            df[TIME_COL],
            categories=TIME_ORDER,
            ordered=True,
        )

        df["time_band"] = df[TIME_COL].apply(get_time_band)
        df["is_peak_commute"] = df[TIME_COL].apply(is_peak_time)

    if SEVERITY_COL in df.columns:
        sev = df[SEVERITY_COL].astype(str).str.lower()

        df["is_fatal"] = sev.str.contains("fatal", na=False)
        df["is_injury"] = sev.str.contains("injury", na=False)
        df["is_casualty"] = df["is_fatal"] | df["is_injury"]

    else:
        df["is_fatal"] = False
        df["is_injury"] = False
        df["is_casualty"] = False

    return df


def load_data(*, export_filtered: bool = True) -> pd.DataFrame:
    """
    Load clean CSV, keep 2024 onward, and add engineered fields.
    This function is intentionally not decorated with st.cache_data so that
    data_check.py can run as a normal Python script without Streamlit runtime warnings.
    """
    if not os.path.exists(CSV_PATH):
        st.error(
            f"Cannot find {CSV_PATH}. Put nsw_crash_data_clean.csv inside the data folder first."
        )
        st.stop()

    df = pd.read_csv(CSV_PATH, low_memory=False)
    df = clean_columns(df)

    if YEAR_COL not in df.columns:
        st.error(f"Cannot find required column: {YEAR_COL}")
        st.stop()

    df[YEAR_COL] = pd.to_numeric(df[YEAR_COL], errors="coerce")

    # Keep 2024 and later only.
    # This removes 2023 and earlier.
    df = df[df[YEAR_COL] >= 2024].copy()

    df = add_engineered_fields(df)

    if export_filtered:
        try:
            os.makedirs(os.path.dirname(FILTERED_OUTPUT_PATH), exist_ok=True)
            df.to_csv(FILTERED_OUTPUT_PATH, index=False)
        except OSError:
            pass

    return df


FILTER_FIELDS = (
    (MONTH_COL, "Month"),
    (LGA_COL, "LGA / Area"),
    (SEVERITY_COL, "Crash outcome"),
    (SCHOOL_ZONE_LOCATION_COL, "School zone location"),
    (SPEED_COL, "Speed limit"),
)


def clear_sidebar_filters() -> None:
    for field, _ in FILTER_FIELDS:
        key = f"crash_filter_{field}"
        if key in st.session_state:
            st.session_state[key] = []


def apply_sidebar_filters(df: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
    """Intersect independent filters. Return the selection and a fixed scenario value."""
    st.sidebar.markdown("## 🔎 Filters")
    st.sidebar.caption("Showing crashes from 2024 onward. An empty filter includes all values.")
    st.sidebar.button("Reset filters", on_click=clear_sidebar_filters)

    matches = pd.Series(True, index=df.index)
    for field, label in FILTER_FIELDS:
        if field not in df.columns:
            continue
        values = df[field].astype("string")
        options = sorted(values.dropna().unique())
        if field == MONTH_COL:
            options = [month for month in MONTH_ORDER if month in options] + [
                value for value in options if value not in MONTH_ORDER
            ]
        selected = st.sidebar.multiselect(label, options, key=f"crash_filter_{field}")
        if selected:
            matches &= values.isin(selected)

    filtered = df.loc[matches]
    st.sidebar.caption(f"{len(filtered):,} of {len(df):,} crash records shown")
    return filtered, 20


def format_int(value) -> str:
    """
    Python 3.9 compatible number formatter.
    """
    try:
        return f"{int(value):,}"
    except Exception:
        return "0"


def make_count_df(
    df: pd.DataFrame,
    col: str,
    top_n: Optional[int] = None,
) -> pd.DataFrame:
    out = df[col].fillna("Unknown").astype(str).value_counts().reset_index()
    out.columns = [col, "crash_count"]

    if top_n:
        out = out.head(top_n)

    return out


def make_condition_summary(
    df: pd.DataFrame,
    col: str,
    min_records: int = 20,
) -> pd.DataFrame:
    temp = df[[col, "is_fatal", "is_casualty"]].copy()
    temp[col] = temp[col].fillna("Unknown").astype(str)

    summary = (
        temp.groupby(col)
        .agg(
            crash_count=(col, "size"),
            fatal_crashes=("is_fatal", "sum"),
            casualty_crashes=("is_casualty", "sum"),
        )
        .reset_index()
    )

    summary["casualty_rate_%"] = (
        summary["casualty_crashes"] / summary["crash_count"] * 100
    ).round(1)

    summary["fatal_rate_%"] = (
        summary["fatal_crashes"] / summary["crash_count"] * 100
    ).round(2)

    summary = summary[summary["crash_count"] >= min_records]

    return summary.sort_values("crash_count", ascending=False)


def render_css() -> None:
    st.markdown(
        """
        <style>
        .section-title {
            font-size: 30px;
            font-weight: 800;
            margin-top: 14px;
            margin-bottom: 8px;
        }

        .insight-box, .action-box, .warning-box {
            color: #f8fafc;
            padding: 16px;
            border-left: 6px solid;
            border-radius: 12px;
            margin-top: 10px;
            margin-bottom: 18px;
        }

        .insight-box {
            background-color: #111827;
            border-color: #ef4444;
        }

        .action-box {
            background-color: #102a1f;
            border-color: #22c55e;
        }

        .warning-box {
            background-color: #2b1d12;
            border-color: #f59e0b;
        }

        .small-caption {
            color: inherit;
            font-size: 14px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
