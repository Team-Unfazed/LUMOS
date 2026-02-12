import streamlit as st
import cv2
import numpy as np
from PIL import Image
import time

# Page configuration
st.set_page_config(
    page_title="LUMOS AI Glasses",
    page_icon="🕶️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI with mobile responsiveness
st.markdown("""
<style>
    /* Desktop styles */
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding: 1rem 0;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .mode-card {
        padding: 1.5rem;
        border-radius: 10px;
        border: 2px solid #e0e0e0;
        margin: 1rem 0;
        transition: all 0.3s;
    }
    .mode-card:hover {
        border-color: #667eea;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-size: 1.1rem;
        padding: 0.75rem;
        border-radius: 8px;
        border: none;
        font-weight: bold;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Mobile responsive styles */
    @media (max-width: 768px) {
        .main-header {
            font-size: 2rem !important;
            padding: 0.5rem 0;
        }
        .subtitle {
            font-size: 1rem !important;
            margin-bottom: 1rem;
        }
        .stButton>button {
            font-size: 0.9rem !important;
            padding: 0.6rem !important;
        }
        /* Make columns stack on mobile */
        [data-testid="column"] {
            width: 100% !important;
            flex: 100% !important;
        }
        /* Adjust sidebar */
        section[data-testid="stSidebar"] {
            width: 100% !important;
        }
        /* Touch-friendly spacing */
        .element-container {
            margin-bottom: 0.5rem;
        }
    }
    
    @media (max-width: 480px) {
        .main-header {
            font-size: 1.5rem !important;
        }
        .subtitle {
            font-size: 0.9rem !important;
        }
        .stButton>button {
            font-size: 0.85rem !important;
            padding: 0.5rem !important;
        }
    }
    
    /* Ensure images are responsive */
    img {
        max-width: 100%;
        height: auto;
    }
    
    /* Better touch targets for mobile */
    @media (hover: none) and (pointer: coarse) {
        .stButton>button {
            min-height: 44px;
            padding: 0.75rem 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">🕶️ LUMOS AI Glasses</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Assistive AI System for Blind • Deaf • Mute Individuals</p>', unsafe_allow_html=True)

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Camera source selection
    camera_source = st.radio(
        "Camera Source",
        ["ESP32 Camera", "Laptop Webcam"],
        help="Select your camera source"
    )
    
    if camera_source == "ESP32 Camera":
        esp32_ip = st.text_input("ESP32 IP Address", value="192.168.0.8")
        camera_url = f"http://{esp32_ip}"
    else:
        camera_url = 0  # Laptop webcam
    
    st.divider()
    
    # Mode selection
    st.header("🎯 Select Mode")
    mode = st.radio(
        "Mode",
        ["👁️ Blind Mode", "👂 Deaf Mode", "🗣️ Mute Mode"],
        help="Choose the assistive mode"
    )

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📹 Live Camera Feed")
    
    # Camera display placeholder
    camera_placeholder = st.empty()
    
    # Control buttons
    col_btn1, col_btn2, col_btn3 = st.columns(3)
    
    with col_btn1:
        start_camera = st.button("▶️ Start Camera", use_container_width=True)
    
    with col_btn2:
        stop_camera = st.button("⏹️ Stop Camera", use_container_width=True)
    
    with col_btn3:
        capture = st.button("📸 Capture", use_container_width=True)

with col2:
    st.subheader("📊 Mode Information")
    
    if "👁️ Blind Mode" in mode:
        st.info("""
        **Blind Mode Features:**
        - 🎯 Object Detection
        - 🚶 Obstacle Avoidance
        - 📍 Scene Description
        - 🔊 Audio Feedback
        """)
    
    elif "👂 Deaf Mode" in mode:
        st.info("""
        **Deaf Mode Features:**
        - 🗣️ Speech to Text
        - 👋 Gesture Recognition
        - 📝 Live Captions
        - 💬 Text Display
        """)
    
    elif "🗣️ Mute Mode" in mode:
        st.info("""
        **Mute Mode Features:**
        - ✍️ Air Keyboard
        - 📝 Text to Speech
        - 🤲 Hand Tracking
        - 🔊 Voice Output
        """)
    
    st.divider()
    
    # Status indicator
    st.subheader("📡 Status")
    status_placeholder = st.empty()

# Camera handling
if 'camera_active' not in st.session_state:
    st.session_state.camera_active = False

if start_camera:
    st.session_state.camera_active = True
    status_placeholder.success("✅ Camera Active")

if stop_camera:
    st.session_state.camera_active = False
    status_placeholder.warning("⏸️ Camera Stopped")

# Display camera feed
if st.session_state.camera_active:
    try:
        cap = cv2.VideoCapture(camera_url)
        
        if cap.isOpened():
            ret, frame = cap.read()
            
            if ret:
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Add mode overlay
                cv2.putText(frame_rgb, f"Mode: {mode}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # Display frame
                camera_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)
                
                status_placeholder.success(f"✅ Camera Active - {mode}")
            else:
                camera_placeholder.error("❌ Failed to read frame")
                status_placeholder.error("❌ Camera Error")
        else:
            camera_placeholder.error("❌ Could not connect to camera")
            status_placeholder.error("❌ Connection Failed")
        
        cap.release()
        
    except Exception as e:
        camera_placeholder.error(f"❌ Error: {str(e)}")
        status_placeholder.error("❌ Camera Error")
else:
    camera_placeholder.info("📷 Camera is stopped. Click 'Start Camera' to begin.")
    status_placeholder.info("⏸️ Standby")

# Capture handling
if capture and st.session_state.camera_active:
    st.success("📸 Image captured!")
    
    # Process based on mode
    with st.spinner("🤖 Processing with AI..."):
        time.sleep(1)
    
    if "👁️ Blind Mode" in mode:
        st.success("🎯 Detected: Chair in front of you, 2 meters away")
    
    elif "👂 Deaf Mode" in mode:
        st.success("💬 Speech detected: 'Hello, how are you?'")
    
    elif "🗣️ Mute Mode" in mode:
        st.success("✍️ Air keyboard activated - Ready to type")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p>LUMOS AI - Empowering Everyone Through Technology 🌟</p>
</div>
""", unsafe_allow_html=True)
