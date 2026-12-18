
import streamlit as st
from app import ask_wiki_with_tracking

st.set_page_config(
    page_title="LLM Wiki Chatbot",
    page_icon="📚",
    layout="centered",
)

st.title("📚 LLM Wiki Chatbot")
st.caption("Ask questions about Svastha-AI documentation stored in AWS S3.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("View wiki sources"):
                for source in message["sources"]:
                    st.write(f"- {source}")

question = st.chat_input("Ask a question about Svastha-AI...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question,
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Reading wiki from S3 and generating answer..."):
            try:
                answer, sources = ask_wiki_with_tracking(question)
                st.markdown(answer)

                source_names = [
                    source["page"] for source in sources
                ]

                if source_names:
                    with st.expander("View wiki sources"):
                        for source in source_names:
                            st.write(f"- {source}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": source_names,
                })

            except Exception as error:
                st.error(f"Something went wrong: {error}")

