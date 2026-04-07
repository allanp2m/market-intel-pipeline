"""News page — list and filter financial news."""

import httpx
import streamlit as st


def render(api_base: str) -> None:
    """Render the news page."""
    st.title("📰 Financial News")

    col1, col2 = st.columns([1, 3])
    with col1:
        category = st.selectbox(
            "Category",
            ["all", "macro", "equities", "commodities", "crypto", "geopolitics"],
        )
        limit = st.slider("Articles", min_value=5, max_value=50, value=20)

    params: dict = {"limit": limit}
    if category != "all":
        params["category"] = category

    try:
        resp = httpx.get(f"{api_base}/news", params=params, timeout=10)
        resp.raise_for_status()
        articles = resp.json()
    except Exception as exc:
        st.error(f"Failed to fetch news: {exc}")
        return

    if not articles:
        st.info("No articles found. Run the pipeline first.")
        return

    with col2:
        st.caption(f"Showing {len(articles)} articles")

    for article in articles:
        with st.expander(f"**{article['title']}** — {article.get('source', 'Unknown')}"):
            if article.get("category"):
                st.caption(f"📌 {article['category']}")
            if article.get("summary"):
                st.markdown(f"**Summary:** {article['summary']}")
            st.markdown(article.get("content", "No content available."))
            if article.get("entities"):
                entities = article["entities"]
                cols = st.columns(3)
                if entities.get("companies"):
                    cols[0].markdown(f"🏢 **Companies:** {', '.join(entities['companies'])}")
                if entities.get("tickers"):
                    cols[1].markdown(f"📈 **Tickers:** {', '.join(entities['tickers'])}")
                if entities.get("commodities"):
                    cols[2].markdown(f"🛢️ **Commodities:** {', '.join(entities['commodities'])}")
            if article.get("published_at"):
                st.caption(f"Published: {article['published_at']}")
