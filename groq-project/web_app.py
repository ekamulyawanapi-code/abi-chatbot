import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Konfigurasi Halaman
st.set_page_config(
    page_title="Groq AI Chatbot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk tampilan yang lebih bagus
st.markdown("""
<style>
    .stChatMessage {
        border-radius: 10px;
        padding: 10px;
    }
    .stTextInput > div > div > input {
        border-radius: 10px;
    }
    .stButton > button {
        border-radius: 10px;
        background-color: #FF4B4B;
        color: white;
    }
    div[data-testid="stSidebar"] {
        background-color: #f0f2f6;
    }
</style>
""", unsafe_allow_html=True)

# Setup Groq client
api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    st.error("❌ API Key tidak ditemukan! Pastikan file .env sudah berisi GROQ_API_KEY")
    st.stop()

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

# Daftar model yang tersedia
MODELS = {
    "qwen/qwen3.8-27b": "⭐ Qwen 3.8 27B - Terbaik (Rekomendasi)",
    "openai/gpt-oss-120b": "GPT-oss 120B - Paling Powerful",
    "groq/compound": "Groq Compound",
    "qwen/qwen3.6-27b": "Qwen 3.6 27B",
    "openai/gpt-oss-20b": "GPT-oss 20B - Lebih Cepat",
    "groq/compound-mini": "Groq Compound Mini - Tercepat",
}

# Judul Halaman
st.title("🚀 Groq AI Chatbot")
st.markdown("### Chatbot super cepat dengan Groq Cloud")
st.markdown("---")

# Sidebar untuk pengaturan
with st.sidebar:
    st.header("⚙️ Pengaturan")
    
    # Pilih model
    selected_model = st.selectbox(
        "Pilih Model AI:",
        options=list(MODELS.keys()),
        format_func=lambda x: MODELS[x],
        index=0
    )
    
    st.markdown(f"**Model aktif:** `{selected_model}`")
    
    # Temperature slider
    temperature = st.slider(
        "Temperature (Kreativitas):",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="0 = Jawaban pasti, 1 = Jawaban sangat kreatif"
    )
    
    # Max tokens
    max_tokens = st.slider(
        "Panjang Maksimal Jawaban:",
        min_value=100,
        max_value=4096,
        value=1024,
        step=100
    )
    
    st.markdown("---")
    
    # Tombol clear chat
    if st.button("🗑️ Hapus Riwayat Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("### ️ Info")
    st.markdown("""
    - **Powered by:** Groq Cloud
    - **Kecepatan:** Super cepat! ⚡
    - **Bahasa:** Indonesia & English
    """)

# Inisialisasi session state untuk chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "Kamu adalah asisten AI yang ramah dan membantu. Jawab dalam bahasa Indonesia yang baik dan benar."}
    ]

# Tampilkan chat history (kecuali system message)
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Input area untuk user
if prompt := st.chat_input("Ketik pesan Anda di sini..."):
    # Tambahkan pesan user ke history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Tampilkan pesan user
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response dari AI
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # Streaming response
            stream = client.chat.completions.create(
                model=selected_model,
                messages=st.session_state.messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            # Tampilkan response secara real-time
            with st.spinner("AI sedang mengetik..."):
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                        message_placeholder.markdown(full_response + "▌")
                
                message_placeholder.markdown(full_response)
            
            # Tambahkan response AI ke history
            st.session_state.messages.append({
                "role": "assistant", 
                "content": full_response
            })
            
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            st.info("💡 Coba pilih model lain atau periksa koneksi internet")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>Built with ❤️ using Streamlit & Groq Cloud</p>
    </div>
    """,
    unsafe_allow_html=True
)