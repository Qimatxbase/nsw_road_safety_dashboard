import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (
    DAY_COL,
    DAY_ORDER,
    TIME_COL,
    TIME_ORDER,
    make_count_df,
)


TIMED_INTERVALS = [interval for interval in TIME_ORDER if interval != "Unknown"]
START_HOURS = [interval[:2] for interval in TIMED_INTERVALS]


def render_crash_heatmap(filtered_df: pd.DataFrame) -> None:
    st.markdown("#### Crashes by weekday and hour")
    counts = (
        filtered_df.groupby([DAY_COL, TIME_COL], observed=True)
        .size()
        .unstack(fill_value=0)
        .reindex(index=DAY_ORDER, columns=TIMED_INTERVALS, fill_value=0)
    )
    timed_count = int(counts.to_numpy().sum())
    if not timed_count:
        st.info("No selected crashes have both a recorded weekday and a two-hour interval.")
        return

    fig = go.Figure(
        go.Heatmap(
            x=TIMED_INTERVALS,
            y=DAY_ORDER,
            z=counts.to_numpy(),
            zmin=0,
            colorscale=[[0, "#eef5fc"], [0.5, "#afd2ee"], [1, "#639bd0"]],
            showscale=False,
            xgap=2,
            ygap=2,
            text=counts.astype(str).where(counts.ne(0), "").to_numpy(),
            texttemplate="%{text}",
            textfont=dict(color="#0f172a", size=12),
            hovertemplate="<b>%{y}</b><br>%{x}<br>%{z:,} crashes<extra></extra>",
        )
    )
    fig.update_layout(height=340, margin=dict(l=4, r=4, t=4, b=50))
    fig.update_xaxes(
        title="Start hour (24-hour clock)",
        tickmode="array",
        tickvals=TIMED_INTERVALS,
        ticktext=START_HOURS,
        tickangle=0,
        showgrid=False,
    )
    fig.update_yaxes(
        autorange="reversed",
        tickmode="array",
        tickvals=DAY_ORDER,
        ticktext=[day[:3] for day in DAY_ORDER],
        showgrid=False,
    )

    st.plotly_chart(fig, use_container_width=True)
    st.caption("Darker cells show more recorded crashes. Hover over a cell to see the full interval.")
    missing = len(filtered_df) - timed_count
    if missing == 1:
        st.caption("1 record has a missing or unrecognised weekday or time interval.")
    elif missing:
        st.caption(f"{missing:,} records have missing or unrecognised weekdays or time intervals.")

    observed = counts.stack().loc[lambda values: values.gt(0)]
    if len(observed) == 1:
        st.caption("Only one weekday and time interval is represented. Widen the selection to compare periods.")
    else:
        peak = int(observed.max())
        peak_count = int(observed.eq(peak).sum())
        day, interval = observed.idxmax()
        finding = (
            f"{day}, {interval} has the highest count with {peak:,} crashes."
            if peak_count == 1
            else f"The highest count is {peak:,} crashes, shared by {peak_count} cells."
        )
        st.caption(f"{finding} Compare traffic volumes for the same periods to assess risk.")


def render_time_risk_tab(filtered_df: pd.DataFrame) -> None:
    st.markdown(
        '<div class="section-title">3. Day and time risk pattern</div>',
        unsafe_allow_html=True,
    )

    if filtered_df.empty:
        st.info("No crash records match these filters. Broaden the selection to explore timing.")
        return

    if DAY_COL in filtered_df.columns and TIME_COL in filtered_df.columns:
        render_crash_heatmap(filtered_df)

    c1, c2 = st.columns(2)

    with c1:
        if DAY_COL in filtered_df.columns:
            day_df = make_count_df(filtered_df, DAY_COL)

            day_df[DAY_COL] = pd.Categorical(
                day_df[DAY_COL],
                categories=DAY_ORDER,
                ordered=True,
            )

            day_df = day_df.sort_values(DAY_COL)

            fig_day = px.bar(
                day_df,
                x=DAY_COL,
                y="crash_count",
                text="crash_count",
                title="Crash count by weekday",
            )

            fig_day.update_layout(
                template="plotly_dark",
                xaxis_title="Day of week",
                yaxis_title="Crash count",
                title_x=0.02,
                height=460,
            )

            fig_day.update_xaxes(automargin=True)
            fig_day.update_yaxes(automargin=True)

            st.plotly_chart(fig_day, use_container_width=True)
            leading = day_df.loc[day_df["crash_count"].idxmax()]
            day_label = leading[DAY_COL] if pd.notna(leading[DAY_COL]) else "Unspecified weekday"
            st.caption(
                f"{day_label} accounts for {int(leading['crash_count']):,} selected crashes. "
                + (
                    "Only one weekday is represented. Select additional days for comparison."
                    if len(day_df) == 1
                    else "Traffic volumes are needed to compare risk across weekdays."
                )
            )

    with c2:
        if TIME_COL in filtered_df.columns:
            time_df = make_count_df(filtered_df, TIME_COL)

            time_df[TIME_COL] = pd.Categorical(
                time_df[TIME_COL],
                categories=TIME_ORDER,
                ordered=True,
            )

            time_df = time_df.sort_values(TIME_COL)

            fig_time = px.bar(
                time_df,
                x=TIME_COL,
                y="crash_count",
                text="crash_count",
                title="Crash count by two-hour interval",
            )

            fig_time.update_layout(
                template="plotly_dark",
                xaxis_title="Start hour (24-hour clock)",
                yaxis_title="Crash count",
                title_x=0.02,
                height=460,
                margin=dict(l=10, r=10, t=60, b=50),
            )

            fig_time.update_xaxes(
                tickmode="array",
                tickvals=TIME_ORDER,
                ticktext=[*START_HOURS, "N/A"],
                tickangle=0,
                automargin=True,
            )

            fig_time.update_yaxes(automargin=True)

            st.plotly_chart(fig_time, use_container_width=True)
            leading = time_df.loc[time_df["crash_count"].idxmax()]
            st.caption(
                f"{leading[TIME_COL]} contains {int(leading['crash_count']):,} selected crashes. "
                + (
                    "Only one interval is represented. Widen the selection for comparison."
                    if len(time_df) == 1
                    else "Comparing risk requires traffic counts for the same intervals."
                )
            )

    if "time_band" in filtered_df.columns:
        band_df = make_count_df(filtered_df, "time_band")

        fig_band = px.bar(
            band_df,
            x="crash_count",
            y="time_band",
            orientation="h",
            text="crash_count",
            title="Crash count by policy time band",
        )

        fig_band.update_layout(
            template="plotly_dark",
            yaxis=dict(autorange="reversed"),
            xaxis_title="Crash count",
            yaxis_title="Time band",
            title_x=0.02,
            height=420,
        )

        st.plotly_chart(fig_band, use_container_width=True)
        leading = band_df.iloc[0]
        st.caption(
            f"{leading['time_band']} contains {int(leading['crash_count']):,} selected crashes. "
            + (
                "Only one band is represented."
                if len(band_df) == 1
                else "Band durations vary. Comparing risk requires matched exposure data."
            )
        )

        peak_count = int(filtered_df["is_peak_commute"].sum())
        peak_share = peak_count / len(filtered_df) * 100 if len(filtered_df) else 0

        st.markdown(
            f"""
            <div class="insight-box">
            <b>Peak-hour check:</b> {peak_count:,} crashes ({peak_share:.1f}%) occurred in broad commute/school peak windows
            based on 06:00-09:59 and 16:00-19:59 intervals. Compare these counts with traffic volumes before drawing conclusions about risk.
            </div>
            """,
            unsafe_allow_html=True,
        )
