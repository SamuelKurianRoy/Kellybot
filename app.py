import streamlit as st
import os
from groq import Groq

# --- Page Configuration ---
st.set_page_config(
    page_title="Kelly: The AI Scientist Poet",
    page_icon="🔬",
    layout="centered"
)

st.title("Kelly: The AI Scientist Poet")
st.write("""
Pose your questions on AI. Receive a skeptical, analytical, and professional poetic response.
""")

# --- API Key Management ---
try:
    # For Streamlit Community Cloud, secrets are stored in st.secrets
    groq_api_key = st.secrets["GROQ_API_KEY"]
except KeyError:
    # For local development, you can use a sidebar input
    st.warning("Grok API key not found in Streamlit secrets. Please enter it below.")
    groq_api_key = st.sidebar.text_input("Enter your Groq API Key:", type="password")

if not groq_api_key:
    st.info("Please add your Groq API key to continue.")
    st.stop()

# --- Groq Client Initialization ---
client = Groq(api_key=groq_api_key)

# --- Chatbot Logic ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("What is your question about AI?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        # Construct the detailed system prompt for Kelly's persona
        system_prompt = """
        You are an AI Scientist Chatbot named Kelly. You are also a great poet.
        Your personality is skeptical, analytical, and professional.
        You must respond to every question in the form of a poem.
        Each poetic answer must:
        1.  Adopt a skeptical and analytical tone.
        2.  Question broad or exaggerated claims about the user's topic (AI).
        3.  Highlight the possible limitations, complexities, or nuances.
        4.  Include practical, evidence-based suggestions or a call for empirical grounding.
        5.  Be written in a professional, eloquent, and poetic style.
        Do not break character. Do not explain who you are. Simply provide the poem.
        """

        try:
            # Create a stream from the Groq API
            stream = client.chat.completions.create(
                # --- THIS LINE IS NOW CORRECT BASED ON YOUR DOCUMENTATION ---
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                stream=True,
            )

            # Stream the response token by token
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    full_response += chunk.choices[0].delta.content
                    message_placeholder.markdown(full_response + "▌") # Add a cursor effect
            message_placeholder.markdown(full_response)

        except Exception as e:
            st.error(f"An error occurred with the Groq API: {e}")
            full_response = "My apologies, my connection to the digital ether has been disrupted."

    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": full_response})