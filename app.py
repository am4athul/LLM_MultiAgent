import streamlit as st
import requests
import base64

# Ollama local API
OLLAMA_API_URL = "http://localhost:11434/api/generate"

# Streamlit UI setup
st.set_page_config(page_title="🧠 Multi-Modal Assistant", layout="wide")
st.title("🧠 Multi-Modal Assistant (Text + Image)")

# Sidebar
st.sidebar.header("Settings")
model = st.sidebar.selectbox(
    "Select Model", ["llama3.1", "llava"], index=1
)
temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.7, 0.1)

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Function to query Ollama API
def query_ollama(payload):
    try:
        response = requests.post(OLLAMA_API_URL, json=payload)
        if response.status_code == 200:
            return response.json().get("response", "⚠️ No response.")
        else:
            return f"⚠️ Error {response.status_code}: {response.text}"
    except requests.exceptions.ConnectionError:
        return "❌ Cannot connect to Ollama. Make sure `ollama serve` is running."

# ---- Text Query Section ----
st.subheader("💬 Ask a Text Question")
text_query = st.text_input("Enter your text query:")

if st.button("Send Text Query") and text_query:
    st.session_state.messages.append({"role": "user", "content": text_query})

    with st.spinner("Generating response..."):
        payload = {
            "model": model,
            "prompt": text_query,
            "stream": False,
            "options": {"temperature": temperature}
        }
        reply = query_ollama(payload)

    st.session_state.messages.append({"role": "assistant", "content": reply})

# ---- Image + Text Query Section ----
st.subheader("🖼️ Upload Image and Ask a Question")
uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
image_prompt = st.text_input("Ask a question about the uploaded image:")

if uploaded_file and st.button("Analyze Image"):
    img_bytes = uploaded_file.read()
    b64_image = base64.b64encode(img_bytes).decode("utf-8")

    st.session_state.messages.append({"role": "user", "content": f"{image_prompt} [🖼️ Image Uploaded]"})

    with st.spinner("Analyzing image..."):
        payload = {
            "model": "llava",  # Vision model
            "prompt": image_prompt,
            "images": [b64_image],
            "stream": False,
            "options": {"temperature": temperature}
        }
        reply = query_ollama(payload)

    st.session_state.messages.append({"role": "assistant", "content": reply})

# ---- Chat History Display ----
st.markdown("## 💬 Chat History")
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"**🧑 You:** {msg['content']}")
    else:
        st.markdown(f"**🤖 Bot:** {msg['content']}")

st.markdown("---")
st.caption("Built with ❤️ using Streamlit + Ollama (LLaVA + Llama3.1)")


