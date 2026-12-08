import streamlit as st


st.set_page_config(page_title="Research Agent", page_icon="🔎")
st.title("🔎 Research Agent with Web Search")
st.caption("Search the web, extract evidence, and write a cited report.")

question = st.text_area("What would you like to research?", height=120)

if st.button("Research", type="primary"):
    if not question.strip():
        st.warning("Enter a research question first.")
    else:
        st.info("The research pipeline will be implemented next.")
        st.write("Question:", question)
