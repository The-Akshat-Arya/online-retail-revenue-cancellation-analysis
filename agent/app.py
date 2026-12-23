import pandas as pd
import streamlit as st

from assistant import ask

st.set_page_config(page_title="RetailOps AI", layout="centered")
st.title("RetailOps AI")
st.caption("Ask about sales and cancellations. Runs locally on your machine.")


def show_data(data):
    if isinstance(data, dict):
        columns = st.columns(3)
        for i, (key, value) in enumerate(data.items()):
            label = key.replace("_pct", " %").replace("_", " ").capitalize()
            columns[i % 3].metric(label, f"{value:,}")
        return

    frame = pd.DataFrame(data)
    if "month" in frame:
        st.line_chart(frame, x="month", y=["Revenue", "CancellationValue"])
        if frame["partial_month"].any():
            st.caption("The last month is incomplete, so don't compare it with full months.")
    else:
        label, value = frame.columns[:2]
        st.bar_chart(frame, x=label, y=value, horizontal=True)


question = st.text_input("Your question", placeholder="Which countries generated the highest revenue?")

if question:
    try:
        with st.spinner("Working..."):
            result = ask(question)
    except ConnectionError:
        st.error("Ollama isn't running. Start it and try again.")
        st.stop()

    st.markdown(result["answer"])

    if result["tool"]:
        if result["unverified"]:
            st.warning(f"Not found in the data: {', '.join(result['unverified'])}")
        else:
            st.success("Number check passed")

        show_data(result["data"])

        with st.expander("How this was calculated"):
            st.write(f"Tool: `{result['tool']}`")
            st.write(result["args"])
            st.json(result["data"])
