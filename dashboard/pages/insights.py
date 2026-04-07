"""Insights page — display generated market insights."""

import httpx
import streamlit as st


def render(api_base: str) -> None:
    """Render the insights page."""
    st.title("🧠 Market Insights")

    col1, col2 = st.columns([1, 4])
    with col1:
        insight_type = st.selectbox(
            "Type",
            ["all", "daily_summary", "trend_analysis", "topic_clusters"],
        )

    params: dict = {"limit": 20}
    if insight_type != "all":
        params["insight_type"] = insight_type

    try:
        resp = httpx.get(f"{api_base}/insights", params=params, timeout=10)
        resp.raise_for_status()
        insights = resp.json()
    except Exception as exc:
        st.error(f"Failed to fetch insights: {exc}")
        return

    if not insights:
        st.info("No insights found. Run the pipeline first.")
        return

    with col2:
        st.caption(f"Showing {len(insights)} insights")

    for insight in insights:
        icon = {"daily_summary": "📋", "trend_analysis": "📈", "topic_clusters": "🗂️"}.get(
            insight["insight_type"], "💡"
        )
        with st.container(border=True):
            st.subheader(f"{icon} {insight['title']}")
            st.markdown(insight["content"])
            if insight.get("topics"):
                cats = insight["topics"].get("categories", [])
                if cats:
                    st.caption(f"Categories: {', '.join(cats)}")
            st.caption(f"{insight['insight_date']} · {insight['insight_type']}")
