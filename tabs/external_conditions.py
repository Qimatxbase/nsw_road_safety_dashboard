import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    LIGHT_COL,
    ROAD_SURFACE_COL,
    SPEED_COL,
    STREET_LIGHTING_COL,
    SURFACE_COL,
    TYPE_LOCATION_COL,
    WEATHER_COL,
    make_condition_summary,
    make_count_df,
)


def render_external_conditions_tab(filtered_df: pd.DataFrame) -> None:
    st.markdown(
        '<div class="section-title">4. External conditions and crash context</div>',
        unsafe_allow_html=True,
    )

    if filtered_df.empty:
        st.info("No crash records match these filters. Broaden the selection to compare conditions.")
        return

    st.markdown(
        """
        <div class="warning-box">
        <b>Important interpretation:</b> These charts show conditions recorded during crashes.
        Establishing cause or comparing risk requires exposure data such as traffic volume,
        weather duration and road use by condition.
        </div>
        """,
        unsafe_allow_html=True,
    )

    available_factors = [
        col
        for col in [
            WEATHER_COL,
            LIGHT_COL,
            SURFACE_COL,
            ROAD_SURFACE_COL,
            STREET_LIGHTING_COL,
            SPEED_COL,
            TYPE_LOCATION_COL,
        ]
        if col in filtered_df.columns
    ]

    if not available_factors:
        st.warning("No external condition columns were found.")
        return

    condition_choice = st.selectbox(
        "Choose external factor to inspect",
        options=available_factors,
        format_func=lambda x: x.replace("_", " ").replace("-", " ").title(),
    )

    condition_summary = make_condition_summary(
        filtered_df,
        condition_choice,
        min_records=10,
    )

    if condition_summary.empty:
        st.info(
            "No category has the 10 selected records needed for the condition-share comparison. "
            "The charts below still show the available recorded conditions."
        )
    else:
        c1, c2 = st.columns([1, 1])

        with c1:
            fig_condition = px.bar(
                condition_summary.sort_values("crash_count", ascending=True),
                x="crash_count",
                y=condition_choice,
                orientation="h",
                text="crash_count",
                title=f"Crash count by {condition_choice.replace('_', ' ')}",
            )

            fig_condition.update_layout(
                template="plotly_dark",
                xaxis_title="Crash count",
                yaxis_title=condition_choice.replace("_", " ").title(),
                title_x=0.02,
                height=520,
            )

            st.plotly_chart(fig_condition, use_container_width=True)
            leading = condition_summary.loc[condition_summary["crash_count"].idxmax()]
            st.caption(
                f"{leading[condition_choice]} contains {int(leading['crash_count']):,} selected crashes. "
                + (
                    "Only one category meets the 10-record display threshold."
                    if len(condition_summary) == 1
                    else "Only categories with at least 10 records are shown."
                )
            )

        with c2:
            fig_rate = px.bar(
                condition_summary.sort_values("casualty_rate_%", ascending=True),
                x="casualty_rate_%",
                y=condition_choice,
                orientation="h",
                text="casualty_rate_%",
                title="Casualty share of recorded crashes",
            )

            fig_rate.update_layout(
                template="plotly_dark",
                xaxis_title="Casualty share (%)",
                yaxis_title=condition_choice.replace("_", " ").title(),
                title_x=0.02,
                height=520,
            )

            st.plotly_chart(fig_rate, use_container_width=True)
            leading = condition_summary.loc[condition_summary["casualty_rate_%"].idxmax()]
            st.caption(
                f"{leading[condition_choice]} has {leading['casualty_rate_%']:.1f}% fatal/injury crashes "
                f"among {int(leading['crash_count']):,} records. Comparing crash likelihood requires exposure data."
            )

        st.markdown("#### External condition summary table")

        st.dataframe(
            condition_summary,
            use_container_width=True,
            hide_index=True,
        )
        st.caption("Percentages use recorded crashes within each condition as the denominator. Categories below 10 records are omitted.")

    st.markdown("#### Quick comparison across main external factors")

    main_factors = [
        WEATHER_COL,
        LIGHT_COL,
        SURFACE_COL,
        SPEED_COL,
    ]

    cols = st.columns(2)

    for i, factor in enumerate(main_factors):
        if factor in filtered_df.columns:
            with cols[i % 2]:
                temp = make_count_df(
                    filtered_df,
                    factor,
                    top_n=8,
                )

                fig = px.bar(
                    temp,
                    x="crash_count",
                    y=factor,
                    orientation="h",
                    text="crash_count",
                    title=factor.replace("_", " ").title(),
                )

                fig.update_layout(
                    template="plotly_dark",
                    yaxis=dict(autorange="reversed"),
                    xaxis_title="Crash count",
                    yaxis_title="",
                    title_x=0.02,
                    height=380,
                )

                st.plotly_chart(fig, use_container_width=True)
                leading = temp.iloc[0]
                share = leading["crash_count"] / len(filtered_df) * 100
                st.caption(
                    f"{leading[factor]} appears in {int(leading['crash_count']):,} selected records ({share:.1f}%). "
                    + (
                        "Only one value is represented."
                        if len(temp) == 1
                        else "Common conditions can reflect common road use."
                    )
                )
