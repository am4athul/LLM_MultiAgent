import streamlit as st
import requests
import base64

# Ollama API endpoint
OLLAMA_API_URL = "http://localhost:11434/api/generate"

st.set_page_config(page_title="Ollama Multi-Modal Assistant", layout="wide")
st.title("🧠 Ollama Multi-Modal Assistant (Text + Image)")

# Sidebar configuration
st.sidebar.header("Settings")
mode = st.sidebar.radio("Mode", ["Text", "Image"])
model = st.sidebar.selectbox(
    "Choose Ollama Model",
    ["llama3.1", "mistral", "gemma2", "llava"],
    index=0
)
temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.7, 0.1)

# Conversation state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Send request to Ollama
def query_ollama(payload):
    try:
        response = requests.post(OLLAMA_API_URL, json=payload)
        if response.status_code == 200:
            data = response.json()
            return data.get("response", "⚠️ No response received.")
        else:
            return f"⚠️ Error {response.status_code}: {response.text}"
    except requests.exceptions.ConnectionError:
        return "❌ Could not connect to Ollama. Make sure it's running: `ollama serve`"

# --- Text mode ---
if mode == "Text":
    user_input = st.text_input("💬 Ask something (Text):", "")

    if st.button("Send") and user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.spinner("Thinking..."):
            payload = {
                "model": model,
                "prompt": user_input,
                "stream": False,
                "options": {"temperature": temperature}
            }
            reply = query_ollama(payload)

        st.session_state.messages.append({"role": "assistant", "content": reply})

# --- Image mode ---
elif mode == "Image":
    prompt = st.text_input("Describe your query about the image:")
    uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])

    if uploaded_file and st.button("Analyze"):
        img_bytes = uploaded_file.read()
        b64_image = base64.b64encode(img_bytes).decode("utf-8")

        payload = {
            "model": "llava",  # Vision model
            "prompt": prompt,
            "images": [b64_image],
            "stream": False,
            "options": {"temperature": temperature}
        }
        st.session_state.messages.append({"role": "user", "content": f"{prompt} [Image Uploaded]"})

        with st.spinner("Analyzing Image..."):
            reply = query_ollama(payload)

        st.session_state.messages.append({"role": "assistant", "content": reply})

# Display chat history
st.markdown("## Chat History")
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"**🧑 You:** {msg['content']}")
    else:
        st.markdown(f"**🤖 Bot:** {msg['content']}")

st.markdown("---")
st.caption("Built with ❤️ using Streamlit + Ollama")
