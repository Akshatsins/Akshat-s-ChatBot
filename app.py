import streamlit as st
import google.generativeai as genai
import time


st.set_page_config(
    page_title="Akshat ka Chat Bot",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
    /* Remove default top padding */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 0rem;
    }
    /* Style the header */
    .header-text {
        font-family: 'Helvetica Neue', sans-serif;
        font-weight: 700;
        background: -webkit-linear-gradient(45deg, #4facfe, #00f2fe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    /* Chat bubbles specific styling */
    .stChatMessage {
        border-radius: 10px;
        padding: 10px;
    }
</style>
""", unsafe_allow_html=True)


with st.sidebar:
    st.title("⚙️ Control Panel")
    st.markdown("---")
    
    
    st.subheader("Select AI Model")
    model_choice = st.selectbox(
        "Choose Model Power:",
        [
            "gemini-2.5-flash",       
            "gemini-2.5-pro",         
            "gemini-3-pro-preview",   
            "gemini-2.0-flash-lite",  
        ],
        index=0,
        help="2.5 Flash is best for most tasks. 3.0 is experimental but smarter."
    )
    
    
    persona = st.radio(
        "AI Persona",
        ["General Assistant", "Code Wizard", "Creative Writer", "Math Tutor"],
        captions=["Helpful & Concise", "Python & Algorithms", "Stories & Poems", "Step-by-step logic"]
    )
    
    
    system_prompts = {
        "General Assistant": "You are a helpful and friendly AI assistant. Answer clearly.",
        "Code Wizard": "You are an expert software engineer. Provide clean, efficient, and commented Python code.",
        "Creative Writer": "You are a creative author. Use evocative language, metaphors, and vivid imagery.",
        "Math Tutor": "You are a patient math tutor. Explain problems step-by-step. Do not just give the answer."
    }

    st.markdown("---")
    
    
    if st.button("🗑️ Clear Conversation", type="primary"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("### About")
    st.caption("Powered by Google Gemini 2.0 Flash")


if "GEMINI_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
else:
    st.error("🚨 Missing API Key in .streamlit/secrets.toml")
    st.stop()


st.markdown(f"<h1 class='header-text'>✨ Akshat ka chat bot: {persona}</h1>", unsafe_allow_html=True)


if "messages" not in st.session_state:
    st.session_state.messages = []


for message in st.session_state.messages:
    
    avatar = "🧑‍💻" if message["role"] == "user" else "✨"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])


if prompt := st.chat_input("Type your message here..."):
    
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    
    with st.chat_message("assistant", avatar="✨"):
        message_placeholder = st.empty()
        full_response = ""
        
        
        with st.spinner("Thinking..."):
            try:
                
                model = genai.GenerativeModel(
                    model_choice,
                    system_instruction=system_prompts[persona]
                )

                
                history_for_api = [
                    {"role": m["role"], "parts": [m["content"]]}
                    for m in st.session_state.messages[:-1]
                ]

                chat = model.start_chat(history=history_for_api)
                response = chat.send_message(prompt, stream=True)

                
                for chunk in response:
                    if chunk.text:
                        full_response += chunk.text
                        message_placeholder.markdown(full_response + "▌")
                
                message_placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "model", "content": full_response})

            except Exception as e:
                st.error(f"Error: {e}")