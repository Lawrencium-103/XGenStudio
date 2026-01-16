import streamlit as st
import xgen_graph as graph
import xgen_llm as llm
import database as db
from typing import Dict, Any
import time
import json
import urllib.parse

# Page Config
st.set_page_config(
    page_title="XGen Studio",
    page_icon="🚀",
    layout="wide",
)

# Custom CSS for Luxury 'X' Studio Experience
st.markdown("""
<style>
    /* Space Optimization: Hide Streamlit Defaults */
    header {visibility: hidden !important;}
    footer {visibility: hidden !important;}
    #MainMenu {visibility: hidden !important;}
    .stApp {
        background-color: #000000;
        color: #E7E9EA;
        margin-top: -60px; /* Pull content up */
    }
    
    /* Remove padding from main container */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 0rem !important;
        max-width: 95% !important;
    }

    /* Glassmorphism Surface */
    .glass-card {
        background: rgba(22, 24, 28, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(47, 51, 54, 0.5);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: #1DA1F2;
        box-shadow: 0 8px 32px rgba(29, 161, 242, 0.15);
    }

    /* Premium X Buttons */
    .stButton>button {
        background: linear-gradient(45deg, #1DA1F2, #7856FF);
        color: white;
        border-radius: 9999px;
        padding: 0.6rem 2.5rem;
        font-weight: 800;
        border: none;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        text-transform: uppercase;
        letter-spacing: 1px;
        width: 100%;
        font-size: 1rem;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 20px rgba(120, 86, 255, 0.4);
        filter: brightness(1.1);
    }

    /* Typography Polish */
    h1, h2, h3 {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        color: #FFFFFF !important;
        letter-spacing: -0.5px;
        font-weight: 800;
    }
    p, span, label {
        color: #71767B !important;
        font-weight: 500;
    }
    .visible-text {
        color: #E7E9EA !important;
        line-height: 1.6;
    }

    /* Sidebar Unification */
    [data-testid="stSidebar"] {
        background-color: #000000 !important;
        border-right: 1px solid #2F3336;
    }
    [data-testid="stSidebarNav"] {
        padding-top: 0;
    }
    
    /* Input Styling */
    .stTextInput>div>div>input, .stSelectbox>div>div>div {
        background-color: #000000 !important;
        color: #FFFFFF !important;
        border: 1px solid #2F3336 !important;
        border-radius: 8px !important;
    }
    .stTextInput>div>div>input:focus {
        border-color: #1DA1F2 !important;
    }

    /* Special Result Container */
    .tweet-container {
        background: #000000;
        border: 1px solid #2F3336;
        padding: 2rem;
        border-radius: 16px;
        font-size: 1.25rem;
        line-height: 1.6;
        color: #FFFFFF;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Session State Initialization
if 'page' not in st.session_state:
    st.session_state.page = "Home"
if 'usage_count' not in st.session_state:
    st.session_state.usage_count = 0
if 'access_granted' not in st.session_state:
    st.session_state.access_granted = db.is_app_unlocked()

# Sidebar Navigation
with st.sidebar:
    st.title("𝕏 Gen Studio")
    
    # Decoupled navigation logic
    nav_options = ["Home", "𝕏 Gen App", "About Us"]
    
    # Calculate index based on current page
    try:
        current_index = nav_options.index(st.session_state.page)
    except ValueError:
        current_index = 0
        
    selected_page = st.sidebar.radio(
        "Navigation", 
        nav_options, 
        index=current_index,
        label_visibility="collapsed"
    )
    
    # If sidebar changes, update session state and rerun to sync
    if selected_page != st.session_state.page:
        st.session_state.page = selected_page
        st.rerun()
    
    st.divider()
    if not st.session_state.access_granted:
        st.caption(f"Free Tries Remaining: {max(0, 3 - st.session_state.usage_count)}")
        access_code = st.text_input("Enter Access Code", type="password", key="access_input")
        if st.button("Unlock Unlimited Access"):
            if db.validate_code(access_code):
                db.unlock_app() # Persist to DB
                st.session_state.access_granted = True
                st.success("Access Granted! Proceed to the App.")
                st.rerun()
            else:
                st.error("Invalid Access Code")
    else:
        st.success("Unlimited Access Active ✅")
    
    st.sidebar.markdown("---")
    st.sidebar.caption("XGen Studio v2.0 | Viral Growth Edition")

# --- PAGE: HOME ---
if st.session_state.page == "Home":
    st.markdown("""
    <div class="glass-card">
        <h1>Go Viral. Effortlessly. 🚀</h1>
        <p class="visible-text">Turn your ideas into posts that everyone wants to share. XGen Studio is your personal viral writing assistant, helping you capture attention and grow your brand with high-impact, humanized narratives.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    cols = st.columns(3)
    with cols[0]:
        st.markdown("""
        ### 📈 Viral Growth
        <p class="visible-text">Master the psychology of shareability to trigger the X algorithm and reach thousands.</p>
        """, unsafe_allow_html=True)
    with cols[1]:
        st.markdown("""
        ### 🔖 Bookmark Worthy
        <p class="visible-text">Generate deep insights that users feel compelled to save and revisit time and again.</p>
        """, unsafe_allow_html=True)
    with cols[2]:
        st.markdown("""
        ### 🤝 Real Connection
        <p class="visible-text">Ditch the AI slop for raw, human-sounding stories that build genuine trust.</p>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="glass-card">
        <h3>How to use XGen Studio:</h3>
        <p class="visible-text">
            1. <b>Define Your Topic</b>: Tell us what you want to talk about.<br>
            2. <b>Plug Your Product</b>: Tell us what you're selling.<br>
            3. <b>Go Viral</b>: Get a ready-to-post story with cinematic visuals.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🚀 Start Creating Now", use_container_width=True):
        st.session_state.page = "𝕏 Gen App"
        st.rerun()

# --- PAGE: APP ---
elif st.session_state.page == "𝕏 Gen App":
    if not st.session_state.access_granted and st.session_state.usage_count >= 3:
        st.markdown("""
        <div class="glass-card" style="border-color: #ff4b4b;">
            <h3 style="color: #ff4b4b !important;">⚠️ Access Limited</h3>
            <p class="visible-text">You've reached your 3 free tries. Please enter an access code in the sidebar to unlock the full XGen Studio experience.</p>
        </div>
        """, unsafe_allow_html=True)
        st.stop()

    st.markdown("""
    <div class="glass-card">
        <h1>𝕏 Content Studio</h1>
        <p class="visible-text">Architect your next viral hit with precision agents.</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        col1, col2 = st.columns([1, 1])
        
        with col1:
            topic = st.text_input("Main Topic", placeholder="e.g., Remote work, AI productivity")
            product = st.text_input("Product/Service", placeholder="e.g., Notion templates, SaaS platform")
        
        with col2:
            niche = st.selectbox("Niche", ["Tech/AI", "Business", "Personal Growth", "Crypto", "Alternative"])
            vibe = st.text_input("Cultural Vibe", placeholder="e.g., Silicon Valley, Gen-Z, Nigerian Pidgin")
        
        with st.expander("Control Panel"):
            audience = st.radio("Audience Level", ["Beginner", "Intermediate", "Expert"], horizontal=True)
            word_count = st.slider("Word Count Engine", 100, 800, 300)
            humanization = st.slider("Soul Injection (Humanization)", 0.0, 1.0, 0.7)
            fast_mode = st.toggle("Turbo Drive (Fast Mode)", value=True)
        
        generate_clicked = st.button("✨ Forge Viral Story", use_container_width=True, type="primary")
        st.markdown('</div>', unsafe_allow_html=True)

    if generate_clicked:
        if not topic or not product:
            st.error("Please fill in both the topic and the product.")
        else:
            if not st.session_state.access_granted:
                st.session_state.usage_count += 1
                
            initial_state = {
                "topic": topic,
                "niche": niche,
                "content_type": "Viral Brand Story",
                "audience_level": audience,
                "vibe": vibe,
                "product_to_sell": product,
                "word_count": word_count,
                "temperature": 0.8,
                "humanization_level": humanization,
                "use_fast_mode": fast_mode,
                "research_data": None,
                "selected_angle": None,
                "selected_hook": None,
                "raw_content": None,
                "humanized_content": None,
                "vibe_adapted_content": None,
                "image_prompts": [],
                "status": "Initializing...",
                "random_seed": llm.get_random_seed()
            }
            
            with st.status("Running Viral Agentic Workflow...", expanded=True) as status:
                result = graph.app.invoke(initial_state)
                status.update(label="Viral Post Ready!", state="complete", expanded=False)
            
            st.session_state.output = result

    # Display Results
    if 'output' in st.session_state:
        res = st.session_state.output
        content = res.get('vibe_adapted_content', "Error generating content.")
        
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("Your Ready-to-Post Content")
        st.markdown(f'<div class="tweet-container">{content}</div>', unsafe_allow_html=True)
        
        # Tweet Now Button
        tweet_text = urllib.parse.quote(content)
        tweet_url = f"https://twitter.com/intent/tweet?text={tweet_text}"
        st.markdown(f'<a href="{tweet_url}" target="_blank" style="text-decoration: none;"><button style="background: linear-gradient(45deg, #1DA1F2, #7856FF); color: white; border-radius: 9999px; padding: 1rem 2rem; font-weight: 800; border: none; cursor: pointer; width: 100%; margin-top: 1rem;">🐦 TWEET THIS NOW</button></a>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Visuals
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("🖼️ Visual Brand Assets")
        cols_img = st.columns(2)
        for i, prompt in enumerate(res.get('image_prompts', [])):
            with cols_img[i % 2]:
                st.markdown(f"""
                <div style="background: #000000; padding: 15px; border-radius: 12px; border: 1px solid #2F3336; margin-bottom: 15px;">
                    <p style="color: #1DA1F2 !important; font-size: 0.8rem; margin-bottom: 5px;">PROMPT {i+1}</p>
                    <p class="visible-text" style="font-size: 0.9rem;">{prompt}</p>
                </div>
                """, unsafe_allow_html=True)
        
        st.info("Copy the prompts above into Midjourney or DALL-E for cinematic results.")
        st.markdown('</div>', unsafe_allow_html=True)

# --- PAGE: ABOUT US ---
elif st.session_state.page == "About Us":
    st.markdown("""
    <div class="glass-card">
        <h1>Meet the Creator 👨‍💻</h1>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    col_a1, col_a2 = st.columns([1, 2])
    
    with col_a1:
        st.image("https://api.dicebear.com/7.x/avataaars/svg?seed=Lawrence", width=200) # Placeholder avatar
        st.markdown("""
        <div style="margin-top: 20px;">
            <h3 style="margin-bottom: 5px;">Lawrence Oladeji</h3>
            <p class="visible-text" style="color: #1DA1F2 !important; font-weight: 700;">Data Associate | Agentic Workflow & Automation Developer</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_a2:
        st.markdown("""
        ### Why XGen Studio?
        <p class="visible-text">Developing content that sticks is hard. Most AI tools produce generic, "safe" content that users scroll past. XGen Studio bridges the gap between AI and high-performance human psychology. By using multi-agent workflows, we simulate research, angle generation, and humanization to ensure every post has a soul.</p>
        
        ### Get in Touch
        <p class="visible-text">
            <b>Email</b>: <a href="mailto:oladeji.lawrence@gmail.com" style="color: #1DA1F2;">oladeji.lawrence@gmail.com</a><br>
            <b>WhatsApp</b>: <a href="https://wa.me/2349038819790" style="color: #1DA1F2;">+2349038819790</a><br>
            <b>Specialization</b>: Custom AI Automations, Agentic Workflows, and Advanced Data Analysis.
        </p>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")
st.caption("Built with ❤️ for viral creators.")
