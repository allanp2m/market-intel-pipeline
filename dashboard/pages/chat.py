"""Chat page — RAG-powered chat with streaming."""

import json

import httpx
import streamlit as st


def render(api_base: str) -> None:
    """Render the chat page with streaming support."""
    st.title("💬 Market Intelligence Chat")

    agent = st.sidebar.selectbox(
        "Agent",
        ["general", "macro", "commodities", "equities"],
        help="Choose a specialized agent or general for broad queries.",
    )

    # Chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                st.caption(f"Sources: {', '.join(msg['sources'])}")

    # Input
    if prompt := st.chat_input("Ask about financial markets..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            _stream_response(api_base, prompt, agent)


def _stream_response(api_base: str, query: str, agent: str) -> None:
    """Stream the assistant response via SSE."""
    payload = {"query": query}
    if agent != "general":
        payload["agent"] = agent

    full_response = ""
    sources: list[str] = []
    placeholder = st.empty()

    try:
        with httpx.stream(
            "POST",
            f"{api_base}/chat/stream",
            json=payload,
            timeout=60,
        ) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if not line:
                    continue

                if line.startswith("event: metadata"):
                    continue
                if line.startswith("event: done"):
                    break

                if line.startswith("data: "):
                    data_str = line[6:]
                    try:
                        data = json.loads(data_str)
                    except json.JSONDecodeError:
                        continue

                    if "content" in data:
                        full_response += data["content"]
                        placeholder.markdown(full_response + "▌")
                    elif "sources" in data:
                        sources = data["sources"]
                    elif "error" in data:
                        st.error(data["error"])
                        return

    except Exception as exc:
        # Fallback to sync endpoint
        try:
            resp = httpx.post(
                f"{api_base}/chat",
                json=payload,
                timeout=60,
            )
            resp.raise_for_status()
            result = resp.json()
            full_response = result["answer"]
            sources = result.get("sources", [])
        except Exception as sync_exc:
            st.error(f"Chat failed: {sync_exc}")
            return

    placeholder.markdown(full_response)
    if sources:
        st.caption(f"Sources: {', '.join(sources)}")

    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response,
        "sources": sources,
    })
