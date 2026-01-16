import streamlit as st
from lyricsgenius import Genius
from openai import OpenAI, RateLimitError
from deep_translator import GoogleTranslator
from unidecode import unidecode
from mood_model import predict_mood
import auth
import time

# ---------------- CONFIG & STYLES ----------------
st.set_page_config(page_title="RythmChat", page_icon="🎵", layout="wide")

# Custom CSS for "Attractive" / "Premium" UI
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

    /* Global Reset & Body */
    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }

    /* Main Background - Modern Gradient */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }

    /* Headings */
    h1, h2, h3 {
        color: #2c3e50;
        font-weight: 700;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        box-shadow: 2px 0 10px rgba(0,0,0,0.05);
        border-right: none;
    }

    /* Input Fields */
    .stTextInput>div>div>input {
        background-color: #ffffff !important;
        border: 2px solid #e0e0e0;
        border-radius: 12px;
        padding: 12px 15px;
        color: #333;
        box-shadow: 0 4px 6px rgba(0,0,0,0.02);
        transition: all 0.3s ease;
    }
    .stTextInput>div>div>input:focus {
        border-color: #6a11cb;
        box-shadow: 0 4px 12px rgba(106, 17, 203, 0.15);
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #6a11cb 0%, #2575fc 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 30px !important;
        padding: 0.6rem 2rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 15px rgba(37, 117, 252, 0.3) !important;
        transition: transform 0.2s, box-shadow 0.2s !important;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(37, 117, 252, 0.4) !important;
    }
    .stButton>button:active {
        transform: translateY(1px);
    }

    /* Auth Card & Content Cards (Glassmorphismish) */
    .auth-container, .content-card {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        padding: 40px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.08);
        border: 1px solid rgba(255,255,255,0.5);
        margin-bottom: 2rem;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 15px;
        background-color: transparent;
        margin-bottom: 20px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 45px;
        border-radius: 30px;
        background-color: rgba(255,255,255,0.6);
        color: #555;
        font-weight: 600;
        border: 1px solid #eee;
        padding: 0 25px;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #6a11cb 0%, #2575fc 100%) !important;
        color: white !important;
        border: none;
    }

    /* Success/Error Alerts */
    .stAlert {
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05);
    }

</style>
""", unsafe_allow_html=True)

# ---------------- KEYS & CLIENTS ----------------
GENIUS_API_KEY = "J0RtF2PbgCYR2J72tOFqUag6KRqCqv0ye2l9wFvMagpshsjshP58iqD1Q3c1d7rn"
OPENAI_API_KEY = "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"

client = OpenAI(api_key=OPENAI_API_KEY)
genius = Genius(GENIUS_API_KEY)

# ---------------- AUTH INIT ----------------
auth.init_db()

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "username" not in st.session_state:
    st.session_state["username"] = None


# ---------------- LOGIN / SIGNUP FUNCTIONS ----------------
def login_form():
    st.markdown("<div class='auth-container'>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align: center; margin-bottom: 20px;'>Welcome Back 👋</h2>", unsafe_allow_html=True)
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Log In", use_container_width=True)
        
        if submitted:
            if auth.verify_user(username, password):
                st.session_state["logged_in"] = True
                st.session_state["username"] = username
                st.success("Login successful!")
                time.sleep(0.5)
                st.rerun()
            else:
                st.error("Invalid credentials.")
    st.markdown("</div>", unsafe_allow_html=True)

def signup_form():
    st.markdown("<div class='auth-container'>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align: center; margin-bottom: 20px;'>Create Account 🚀</h2>", unsafe_allow_html=True)
    
    with st.form("signup_form"):
        new_user = st.text_input("Username", placeholder="Choose a username")
        new_password = st.text_input("Password", type="password", placeholder="Choose a secure password")
        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("Sign Up Now", use_container_width=True)
        
        if submitted:
            if auth.create_user(new_user, new_password):
                st.success("Account created! Go ahead and log in.")
            else:
                st.error("That username is taken.")
    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- APP LOGIC ----------------
if not st.session_state["logged_in"]:
    # HERO SECTION LAYOUT
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    
    # Use columns to center the auth card
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col1:
        pass # Empty Spacer
        
    with col2:
        # Title above card
        st.markdown("<h1 style='text-align: center; color: #6a11cb; font-size: 3rem;'>RythmChat</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: gray; margin-bottom: 30px;'>Your AI-Powered Musical Companion</p>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Log In", "Sign Up"])
        with tab1:
            login_form()
        with tab2:
            signup_form()
            
    with col3:
        pass # Empty spacer

else:
    # ---------------- MAIN APP (Logged In) ----------------
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state['username']}")
        if st.button("Log Out"):
            st.session_state["logged_in"] = False
            st.session_state["username"] = None
            st.rerun()
        st.markdown("---")
        st.markdown("### 🎵 RythmChat")
        st.info("Experience music like never before.")

    # Main Content
    st.title("Search Lyrics 🔎")
    st.markdown("Find lyrics, understand meanings, and vibe with the music.")

    col_search1, col_search2 = st.columns([3, 1])
    with col_search1:
        song_name = st.text_input("Enter song name", placeholder="e.g. Tum Hi Ho", label_visibility="collapsed")
    with col_search2:
        search_btn = st.button("Search Song", use_container_width=True)

    if search_btn and song_name:
        with st.spinner("Searching the musical universe..."):
            try:
                song = genius.search_song(song_name) 

                if song:
                    st.session_state["lyrics"] = song.lyrics
                    st.session_state["lyrics_original"] = song.lyrics
                    st.session_state["current_song"] = song.title
                    st.session_state["current_artist"] = song.artist
                    st.session_state["view_mode"] = "Original" 
                    st.rerun()
                else:
                    st.error("Song not found. Please try another keyword.")
            except Exception as e:
                st.error(f"Error: {e}")

    if "lyrics" in st.session_state:
        st.markdown("---")
        st.markdown(f"## 🎧 {st.session_state['current_song']} <span style='font-size:0.6em; color:gray'>by {st.session_state['current_artist']}</span>", unsafe_allow_html=True)
        
        col_lyrics, col_actions = st.columns([1.6, 1])
        
        with col_lyrics:
            st.markdown("<div class='content-card'>", unsafe_allow_html=True)
            
            # Label
            lbl = "📜 Original Lyrics" if st.session_state.get("view_mode", "Original") == "Original" else "🔤 Hinglish Lyrics"
            st.markdown(f"#### {lbl}")
            
            lyrics_display = st.session_state["lyrics"]
            st.text_area("Lyrics Content", lyrics_display, height=600, label_visibility="collapsed")
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col_actions:
            st.markdown("<div class='content-card' style='position: sticky; top: 20px;'>", unsafe_allow_html=True)
            st.subheader("✨ AI Tools")
            
            # Hinglish Toggle
            if st.session_state.get("view_mode") == "Original":
                if st.button("🔤 Convert to Hinglish", use_container_width=True):
                    with st.spinner("Converting..."):
                        try:
                            hinglish_text = unidecode(st.session_state["lyrics_original"])
                            st.session_state["lyrics"] = hinglish_text
                            st.session_state["view_mode"] = "Hinglish"
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
            else:
                if st.button("↩️ Show Original", use_container_width=True):
                    st.session_state["lyrics"] = st.session_state["lyrics_original"]
                    st.session_state["view_mode"] = "Original"
                    st.rerun()

            st.markdown("---")
            
            # Mood Analysis
            if st.button("🎭 Analyze Mood", use_container_width=True):
                with st.spinner("Feeling the vibes..."):
                    try:
                        mood = predict_mood(st.session_state["lyrics_original"])
                        st.session_state["mood_result"] = mood
                        
                        mood_prompt = f"""
                        Lyrics:
                        {st.session_state['lyrics_original']}
                        
                        Mood detected: {mood}
                        
                        Explain why this song has this mood in simple English. Keep it brief.
                        """
                        
                        mood_exp_response = client.chat.completions.create(
                            model="gpt-3.5-turbo",
                            messages=[{"role": "user", "content": mood_prompt}]
                        )
                        st.session_state["mood_explanation"] = mood_exp_response.choices[0].message.content
                    except RateLimitError:
                        st.error("⚠️ AI limit reached. Check billing.")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")

            if "mood_result" in st.session_state:
                st.success(f"**Mood Detected:** {st.session_state['mood_result']}")
                if "mood_explanation" in st.session_state:
                    st.info(st.session_state["mood_explanation"])
            
            # REMOVED CHAT FEATURE AS REQUESTED
            
            st.markdown("</div>", unsafe_allow_html=True)
