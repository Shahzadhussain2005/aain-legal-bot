import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="AAIN — Pakistan Legal AI",
    page_icon="⚖️",
    layout="wide"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = "user_session_1"

if "mode" not in st.session_state:
    st.session_state.mode = "Simple"

with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/scales.png", width=80)
    st.title("AAIN")
    st.caption("Pakistan Legal AI")
    st.divider()

    st.subheader("🎯 Select Mode")
    mode = st.radio(
        "",
        ["⚡ Simple Mode", "⚖️ Lawyer Mode"],
        index=0
    )
    st.session_state.mode = mode

    if "Simple" in mode:
        st.success("✅ Plain language answers\n\nPerfect for everyday citizens")
    else:
        st.info("📋 Formal legal analysis\n\nWith exact citations & amendments")

    st.divider()
    st.subheader("🔍 Filter Documents")

    doc_type = st.selectbox(
        "Document Type",
        ["All", "constitution", "criminal_law", "criminal_procedure", "traffic_law"],
        format_func=lambda x: {
            "All": "📚 All Documents",
            "constitution": "🏛️ Constitutions",
            "criminal_law": "⚠️ Criminal Law",
            "criminal_procedure": "📋 Criminal Procedure",
            "traffic_law": "🚗 Traffic Laws"
        }.get(x, x)
    )

    year = st.selectbox(
        "Filter by Year",
        ["All", 1973, 1962, 1956, 1898, 1860, 2000, 1969, 1965]
    )

    st.divider()
    st.subheader("📚 Available Sources")
    with st.expander("View All Sources"):
        st.caption("🏛️ Constitution 1973 (with all amendments)")
        st.caption("🏛️ Constitution 1962")
        st.caption("🏛️ Constitution 1956")
        st.caption("⚠️ Pakistan Penal Code 1860")
        st.caption("📋 CrPC 1898")
        st.caption("🚗 Motor Vehicles Ordinance 1965")
        st.caption("🚗 Motor Vehicles Rules 1969")
        st.caption("🛣️ National Highway Safety Ordinance 2000")

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    with col2:
        st.caption(f"💬 {len(st.session_state.messages)} messages")

if "Simple" in mode:
    st.markdown("""
        <div style='background: linear-gradient(90deg, #22c55e22, #16a34a11);
                    border-left: 4px solid #22c55e;
                    padding: 12px 20px;
                    border-radius: 8px;
                    margin-bottom: 16px;'>
            <h3 style='margin:0; color:#22c55e;'>⚡ Simple Mode</h3>
            <p style='margin:4px 0 0 0; color:#666; font-size:14px;'>
            Ask your legal question in plain English or Urdu — get a clear simple answer anyone can understand.</p>
        </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <div style='background: linear-gradient(90deg, #3b82f622, #1d4ed811);
                    border-left: 4px solid #3b82f6;
                    padding: 12px 20px;
                    border-radius: 8px;
                    margin-bottom: 16px;'>
            <h3 style='margin:0; color:#3b82f6;'>⚖️ Lawyer Mode</h3>
            <p style='margin:4px 0 0 0; color:#666; font-size:14px;'>
            Formal legal analysis with exact Article/Section citations, amendment references and professional terminology.</p>
        </div>
    """, unsafe_allow_html=True)

if not st.session_state.messages:
    st.markdown("### 💡 Suggested Questions")
    if "Simple" in mode:
        suggestions = [
            "Can police arrest me without a warrant?",
            "What are my fundamental rights as a Pakistani citizen?",
            "Can my landlord evict me without notice?",
            "What should I do if I am stopped by traffic police?",
        ]
    else:
        suggestions = [
            "What are the constitutional provisions regarding security of person?",
            "Cite all articles related to fundamental rights in Constitution 1973",
            "What does Section 302 of PPC say about murder?",
            "How has Article 10A evolved through constitutional amendments?",
        ]

    cols = st.columns(2)
    for i, suggestion in enumerate(suggestions):
        with cols[i % 2]:
            if st.button(suggestion, use_container_width=True, key=f"suggestion_{i}"):
                st.session_state.messages.append({"role": "user", "content": suggestion})
                st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "sources" in message:
            with st.expander("📚 Sources & Excerpts"):
                st.caption("Exact citations are mentioned within the answer above.")
                st.divider()
                st.caption("**Documents Referenced:**")
                for source in message["sources"]:
                    st.caption(f"• {source}")
                if "citations" in message:
                    st.divider()
                    st.caption("**Relevant Excerpts:**")
                    for i, citation in enumerate(message["citations"]):
                        st.caption(f"**{i+1}. {citation['source']} ({citation['year']})**")
                        st.caption(f"_{citation['preview']}..._")
                        st.divider()

placeholder = "اپنا قانونی سوال اردو یا انگریزی میں پوچھیں..." if "Simple" in mode else "Enter your legal query for formal analysis..."

if prompt := st.chat_input(placeholder):
    if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
        pending = st.session_state.messages[-1]["content"]
        if pending == prompt:
            st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("⚖️ Searching legal database..." if "Lawyer" in mode else "🔍 Finding your answer..."):
            try:
                selected_mode = "simple" if "Simple" in mode else "lawyer"
                selected_type = None if doc_type == "All" else doc_type
                selected_year = None if year == "All" else int(year)

                response = requests.post(
                    f"{API_URL}/ask",
                    json={
                        "question": prompt,
                        "mode": selected_mode,
                        "doc_type": selected_type,
                        "year": selected_year,
                        "session_id": st.session_state.session_id
                    },
                    timeout=60
                )

                if response.status_code == 200:
                    data = response.json()
                    answer = data["answer"]
                    sources = data["sources"]
                    citations = data.get("citations", [])

                    st.markdown(answer)

                    with st.expander("📚 Sources & Excerpts"):
                        st.caption("Exact citations are mentioned within the answer above.")
                        st.divider()
                        st.caption("**Documents Referenced:**")
                        for source in sources:
                            st.caption(f"• {source}")
                        if citations:
                            st.divider()
                            st.caption("**Relevant Excerpts:**")
                            for i, citation in enumerate(citations):
                                st.caption(f"**{i+1}. {citation['source']} ({citation['year']})**")
                                st.caption(f"_{citation['preview']}..._")
                                st.divider()

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                        "citations": citations
                    })

                else:
                    st.error("Backend error. Make sure FastAPI is running.")

            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to backend. Make sure FastAPI server is running on port 8000.")

            except Exception as e:
                st.error(f"Error: {str(e)}")