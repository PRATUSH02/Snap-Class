import streamlit as st



def style_background_home():

    st.markdown("""
        <style>
        
            .stApp {
                background: #5865F2 !important;
            }
            
            .stApp div[data-testid="stColumn"]:has(.st-key-student_card),
            .stApp div[data-testid="stColumn"]:has(.st-key-teacher_card) {

                background: #FFFFFF !important;
                padding: 2.5rem !important;
                border-radius: 5rem !important;
                box-sizing: border-box !important;

                border: 2px solid transparent;
                transform: scale(0.96);

                transition: all 0.3s ease-in-out !important;
            }

            .stApp div[data-testid="stColumn"]:has(.st-key-student_card):hover {

                transform: scale(1.04) !important;
                border-color: #00BFFF !important;

                box-shadow:
                    0 0 8px #00BFFF,
                    0 0 20px #008CFF,
                    0 0 40px rgba(0, 140, 255, 0.5) !important;
            }

            .stApp div[data-testid="stColumn"]:has(.st-key-teacher_card):hover {

                transform: scale(1.04) !important;
                border-color: #B45CFF !important;

                box-shadow:
                    0 0 8px #B45CFF,
                    0 0 20px #8A2BE2,
                    0 0 40px rgba(138, 43, 226, 0.5) !important;
            }

                    </style>
                """, unsafe_allow_html=True)
    
def style_background_dashboard():

    st.markdown("""
        <style>
            .stApp {
                background: #E0E3FF !important;
            }
        </style>
    """, unsafe_allow_html=True)

def style_base_layout():
    
    st.markdown("""
        <style>
        
        @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@100..900&display=swap');
                
            #MainMenu, footer, header {
                visibility: hidden;
            }
            
            div[data-testid="stHeading"] a {
                display: none !important;
                visibility: hidden !important;
                pointer-events: none !important;
            }
            
            .block-container {
                padding-top:1.5rem !important;    
            }
            
            /* Keep keyboard instruction visible with proper spacing */
            div[data-testid="InputInstructions"] {
                display: block !important;
                right: 4rem !important;
            }

            h1 {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 3.5rem !important;
                font-weight: 800 !important;
                line-height: 1.1 !important;
                margin-bottom: 0rem !important;
            }
                
            h2 {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 2rem !important;
                line-height:0.9 !important;
                margin-bottom:0rem !important;
            }
                
            h3, h4, p {
                font-family: 'Outfit', sans-serif;    
            }
                
            button,
            button[kind="secondary"],
            button[kind="tertiary"] {
                border-radius: 1.5rem !important;
                color: white !important;
                padding: 10px 20px !important;
                border: none !important;
                transition: transform 0.25s ease-in-out !important;
            }

            button {
                background-color: #5865F2 !important;
            }

            button[kind="secondary"] {
                background-color: #EB459E !important;
            }

            button[kind="tertiary"] {
                background-color: black !important;
            }
            
            button:hover {
                transform :scale(1.05)}
      
            div[data-testid="stSpinner"] {

                background: linear-gradient(
                    120deg,
                    rgba(88, 101, 242, 0.12),
                    rgba(180, 92, 255, 0.09),
                    rgba(235, 69, 158, 0.06)
                ) !important;

                border: 1px solid rgba(88, 101, 242, 0.22) !important;

                border-radius: 16px !important;

                padding: 16px 20px !important;

                box-shadow:
                    0 4px 12px rgba(88, 101, 242, 0.08),
                    0 8px 24px rgba(88, 101, 242, 0.06) !important;

                backdrop-filter: blur(12px) !important;

                transition: all 0.3s ease !important;
            }

            div[data-testid="stSpinner"] svg {

                color: #5865F2 !important;

                filter: drop-shadow(
                    0 0 4px rgba(88, 101, 242, 0.35)
                ) !important;

            }

            div[data-testid="stSpinner"] p {

                color: #4653D8 !important;

                font-family: 'Outfit', sans-serif !important;

                font-size: 15px !important;

                font-weight: 600 !important;

                letter-spacing: 0.2px !important;

                line-height: 1.5 !important;

            }
            
            div[data-testid="stFullScreenFrame"] div[data-testid="stElementToolbar"] {
                display: none !important;
            }
            
            div[data-testid="stAudioInput"] div[data-testid="stElementToolbar"] {
                display: none !important;
            }

            div[data-testid="stCameraInput"] img {
                display: block !important;
                width: 100% !important;
                border-radius: 15px 15px 0 0 !important;
            }

            div[data-testid="stCameraInput"] button[data-testid="stCameraInputButton"] {
                width: 100% !important;
                box-sizing: border-box !important;
                border-radius: 0 0 15px 15px !important;
                margin-top: 0 !important;
                min-height: 48px !important;
            }
          
            div[data-testid="stMarkdownContainer"] h1 a,
            div[data-testid="stMarkdownContainer"] h2 a {
                display: none !important;
                visibility: hidden !important;
                pointer-events: none !important;
            }
            
            .snap-glow {
                border: 2px solid transparent;
                border-radius: 18px;
                background:
                    linear-gradient(white, white) padding-box,
                    linear-gradient(
                        120deg,
                        #5865F2,
                        #E0E3FF,
                        #EB459E,
                        #5865F2
                    ) border-box;
                background-size: 300% 300%;
                animation: snapGlow 5s ease infinite;
                box-shadow:
                    0 0 8px rgba(88, 101, 242, 0.25),
                    0 0 16px rgba(235, 69, 158, 0.15);
            }

            .snap-hover-glow {
                border: 2px solid transparent;
                border-radius: 18px;
                transition: all 0.3s ease;
            }

            .snap-hover-glow:hover {
                background:
                    linear-gradient(white, white) padding-box,
                    linear-gradient(
                        120deg,
                        #5865F2,
                        #E0E3FF,
                        #EB459E
                    ) border-box;
                box-shadow:
                    0 0 10px rgba(88, 101, 242, 0.35),
                    0 0 20px rgba(235, 69, 158, 0.25);
            }

            @keyframes snapGlow {
                0%   { background-position: 0% 50%; }
                50%  { background-position: 100% 50%; }
                100% { background-position: 0% 50%; }
            }
      
            div[data-testid="stDialog"] {
                background: transparent !important;
                backdrop-filter: none !important;
            }
        
            div[data-testid="stDialog"] .st-emotion-cache-16uxmws {
                background-color: #FFFFFF !important;
            }
            
            div[data-testid="stDialog"] h2[slot="title"] {
                background-color: #FFFFFF !important;
            }
                        
            div[data-rac][role="group"]:has(input[role="combobox"]) {
                border: 1.5px solid #5865F2 !important;
                border-radius: 8px !important;
                box-sizing: border-box !important;
            }


            div[data-testid="stTextInputRootElement"] {
                border: 1.5px solid #5865F2 !important;
                border-radius: 8px !important;
                box-sizing: border-box !important;
            }


            div[data-testid="stTextInputRootElement"] input[data-testid="stTextInputField"] {
                border: none !important;
                outline: none !important;
                box-shadow: none !important;
            }


            div[data-testid="stTextInputRootElement"]:focus-within {
                border: 1.5px solid #5865F2 !important;
                outline: none !important;
                box-shadow: none !important;
            }

        </style>  
                """,unsafe_allow_html=True)