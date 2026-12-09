import streamlit as st
import segno
import io
import html
import json
import base64



def copy_item(value):

    safe_value = html.escape(str(value))

    st.iframe(
        f"""
        <style>
            html, body {{
                margin: 0 !important;
                padding: 0 !important;
                overflow: hidden !important;
            }}
        </style>
        <div class="copy-card">
            <span class="copy-text">{safe_value}</span>

            <button class="copy-btn" onclick="copyText(this)">
                Copy
            </button>
        </div>

        <style>
            .copy-card {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 10px;
                padding: 10px 14px;
                min-height: 45px;
                background: #FFFFFF;
                border: 1px solid #E5E7F0;
                border-radius: 10px;
                box-sizing: border-box;
                font-family: sans-serif;
                box-shadow: 0 2px 6px rgba(30, 40, 90, 0.04);
                transition: all 0.25s ease;
            }}

            .copy-card:hover {{
                border-color: #AAB1FA;
                box-shadow: 0 4px 12px rgba(88, 101, 242, 0.10);
            }}

            .copy-text {{
                font-size: 14px;
                font-weight: 500;
                color: #343746;
                letter-spacing: 0.15px;
                line-height: 1.5;
                overflow: hidden;
                white-space: nowrap;
                text-overflow: ellipsis;
                flex: 1;
            }}

            .copy-btn {{
                opacity: 0;
                visibility: hidden;
                border: none;
                border-radius: 8px;
                padding: 8px 14px;
                background: #5865F2;
                color: white;
                font-size: 13px;
                font-weight: 600;
                letter-spacing: 0.2px;
                cursor: pointer;
                box-shadow: 0 2px 5px rgba(88, 101, 242, 0.18);
                transition: all 0.25s ease;
                white-space: nowrap;
            }}
            .copy-card:hover .copy-btn,
            .copy-card:focus-within .copy-btn {{
                opacity: 1;
                visibility: visible;
            }}

            .copy-btn:hover {{
                background: #4653DF;
            }}

            @media (hover: none) {{
                .copy-btn {{
                    opacity: 1;
                    visibility: visible;
                }}
            }}
            
            .copy-btn.is-hidden {{
                opacity: 0 !important;
                visibility: hidden !important;
                pointer-events: none;
                transition: opacity 0.3s ease, visibility 0s linear 0.3s;
            }}
        </style>

        <script>
            async function copyText(button) {{
                const text = {json.dumps(value)};

                try {{
                    await navigator.clipboard.writeText(text);
                }} catch (error) {{
                    const input = document.createElement("textarea");
                    input.value = text;
                    document.body.appendChild(input);
                    input.select();
                    document.execCommand("copy");
                    input.remove();
                }}
                
                button.innerText = "✓ Copied";

                setTimeout(() => {{
                    button.classList.add("is-hidden");
                    button.innerText = "Copy";
                }}, 1500);
            }}
            
            const copyCard = document.querySelector(".copy-card");
            const copyButton = copyCard.querySelector(".copy-btn");

            copyCard.addEventListener("mouseenter", () => {{
                copyButton.classList.remove("is-hidden");
            }});
        </script>
        """,
        height=45
    )

@st.dialog("Share Class Link")
def share_subject_dialog(class_join_id):

    st.html("""
        <style>
            [data-testid="stDialog"] h2,
            [data-testid="stDialog"] h2 * {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 25px !important;
                font-weight: 800 !important;
                color: rgb(41, 58, 139) !important;
                letter-spacing: 0.5px !important;
                line-height: 32px !important;
                margin: 0 0 0.1px 0 !important;
            }
        </style>
    """)
    app_domain = "snapclass-get.streamlit.app"
    join_url = f"{app_domain}/?class-join-id={class_join_id}"

    qr = segno.make(join_url)

    out = io.BytesIO()

    qr.save(out, kind='png', scale=10, border=1)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('### Class Link')
        copy_item(join_url)

        st.markdown('### Class Join ID')
        copy_item(class_join_id)

        st.caption("Share this unique Class Join ID with your students so they can join this subject's class.")

    with col2:

        qr_image = out.getvalue()
        out.close()

        qr_base64 = base64.b64encode(qr_image).decode()

        st.iframe(
            f"""
            <style>
                html, body {{
                    margin: 0 !important;
                    padding: 0 !important;
                    overflow: hidden !important;
                }}
            </style>
            <div style="
                display:flex;
                align-items:center;
                justify-content:space-between;
                width:100%;
                font-family:sans-serif;
            ">

                <span style="
                    font-size:18px;
                    font-weight:700;
                    color:#343746;
                    letter-spacing:-0.3px;
                    line-height:1.4;
                ">
                    Scan to Join
                </span>

                <div style="display:flex; gap:8px;">

                    <button onclick="shareQR()" title="Share QR Code"
                        style="
                            width:34px;
                            height:34px;
                            border:none;
                            border-radius:9px;
                            background:#5865F2;
                            color:white;
                            cursor:pointer;
                            display:flex;
                            align-items:center;
                            justify-content:center;
                        ">
                        <svg width="17" height="17" viewBox="0 0 24 24"
                            fill="none" stroke="currentColor"
                            stroke-width="2" stroke-linecap="round"
                            stroke-linejoin="round">
                            <circle cx="18" cy="5" r="3"/>
                            <circle cx="6" cy="12" r="3"/>
                            <circle cx="18" cy="19" r="3"/>
                            <path d="M8.7 10.7l6.6-4.4M8.7 13.3l6.6 4.4"/>
                        </svg>
                    </button>

                    <button onclick="downloadQR()" title="Download QR Code"
                        style="
                            width:34px;
                            height:34px;
                            border:none;
                            border-radius:9px;
                            background:#D95AA8;
                            color:white;
                            cursor:pointer;
                            display:flex;
                            align-items:center;
                            justify-content:center;
                        ">
                        <svg width="17" height="17" viewBox="0 0 24 24"
                            fill="none" stroke="currentColor"
                            stroke-width="2" stroke-linecap="round"
                            stroke-linejoin="round">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                            <path d="M7 10l5 5 5-5M12 15V3"/>
                        </svg>
                    </button>

                </div>
            </div>

            <script>
                const base64 = "{qr_base64}";

                function getQRFile() {{
                    const binary = atob(base64);
                    const bytes = Uint8Array.from(
                        binary, c => c.charCodeAt(0)
                    );

                    return new File(
                        [bytes],
                        "SnapClass_QR.png",
                        {{type:"image/png"}}
                    );
                }}

                async function shareQR() {{
                    const file = getQRFile();

                    if (navigator.canShare && navigator.canShare({{files:[file]}})) {{
                        try {{
                            await navigator.share({{
                                files:[file],
                                title:"SnapClass Class QR Code"
                            }});
                        }} catch(error) {{
                            if (error.name !== "AbortError") {{
                                alert("Unable to share QR Code.");
                            }}
                        }}
                    }} else {{
                        alert("QR image sharing is not supported in this browser.");
                    }}
                }}

                function downloadQR() {{
                    const link = document.createElement("a");
                    link.href = "data:image/png;base64," + base64;
                    link.download = "SnapClass_QR.png";
                    link.click();
                }}
            </script>
            """,
            height=45
        )

        with st.container(border=True):
            st.image(
                qr_image,
                caption="Scan this QR code to join the class."
            )
       
    st.info(
        "Share the class link or QR code with your students via WhatsApp or Email."
    )
        