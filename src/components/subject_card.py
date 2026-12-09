import streamlit as st
from html import escape
import hashlib



SUBJECT_VISUALS = {

    "data structure": "mdi:graph",
    "algorithm": "mdi:graph-outline",
    "programming": "mdi:code-braces",
    "computer science": "mdi:laptop",
    "software": "mdi:application-braces",
    "python": "simple-icons:python",
    "java": "simple-icons:java",
    "database": "mdi:database",
    "artificial intelligence": "mdi:robot",
    "machine learning": "mdi:brain",
    "network": "mdi:lan",
    "cyber security": "mdi:shield-lock",
    "web development": "mdi:web",
    "operating system": "mdi:monitor",
    "cloud computing": "mdi:cloud",
    "mechanical": "mdi:cog",
    "civil": "mdi:bridge",
    "electrical": "mdi:lightning-bolt",
    "electronics": "mdi:chip",
    "chemical engineering": "mdi:flask",
    "automobile": "mdi:car",
    "aerospace": "mdi:airplane",
    "robotics": "mdi:robot-industrial",
    "physics": "mdi:atom",
    "chemistry": "mdi:flask-outline",
    "biology": "mdi:dna",
    "mathematics": "mdi:function",
    "math": "mdi:calculator",
    "statistics": "mdi:chart-bell-curve",
    "environment": "mdi:leaf",
    "geology": "mdi:earth",
    "business": "mdi:briefcase",
    "management": "mdi:account-tie",
    "economics": "mdi:chart-line",
    "finance": "mdi:finance",
    "accounting": "mdi:calculator-variant",
    "marketing": "mdi:bullhorn",
    "psychology": "mdi:head-cog",
    "sociology": "mdi:account-group",
    "history": "mdi:book-open-page-variant",
    "geography": "mdi:earth",
    "political science": "mdi:bank",
    "law": "mdi:scale-balance",
    "education": "mdi:school",
    "philosophy": "mdi:lightbulb",
    "architecture": "mdi:office-building",
    "design": "mdi:palette",
    "art": "mdi:palette",
    "music": "mdi:music",
    "photography": "mdi:camera",
    "fashion": "mdi:tshirt",
    "literature": "mdi:book-open",
    "medicine": "mdi:medical-bag",
    "medical": "mdi:medical-bag",
    "nursing": "mdi:heart-pulse",
    "pharmacy": "mdi:pill",
    "dentistry": "mdi:tooth",
    "english": "mdi:alphabetical",
    "language": "mdi:translate",
    "linguistics": "mdi:translate",
    
}

def subject_card(
    name,
    code,
    section,
    stats=None,
    share_callback=None,
    delete_callback=None,
    footer_callback=None
):

    name = escape(str(name))
    code = escape(str(code))
    section = escape(str(section))

    student_stat = stats[0] if stats and len(stats) > 0 else None
    class_stat = stats[1] if stats and len(stats) > 1 else None

    students = escape(str(student_stat[2])) if student_stat else "0"
    classes = escape(str(class_stat[2])) if class_stat else "0"

    label1 = escape(str(student_stat[1])) if student_stat else "Students"
    label2 = escape(str(class_stat[1])) if class_stat else "Classes"

    card_id = hashlib.md5(
        f"{name}_{code}_{section}".encode()
    ).hexdigest()[:10]

    card_key = f"snapclass_subject_{card_id}"

    st.html(f"""
        <style>
            .st-key-{card_key} {{
                background-color: #FFFFFF !important;
                background-image: none !important;
                border-radius: 24px !important;
            }}

            .st-key-{card_key}_delete button {{
                background-color: #FFF1F1 !important;
                color: #DC4545 !important;
                border: 1px solid #F5CACA !important;
            }}

            .st-key-{card_key}_delete button:hover {{
                background-color: #FDE3E3 !important;
                color: #C93636 !important;
                border-color: #EBAAAA !important;
            }}
        </style>
    """)

    with st.container(border=True, key=card_key):

        st.html(f"""
            <div style="
                width:100%;
                font-size:24px;
                font-weight:700;
                color:#202939;
                margin-bottom:1px;
                white-space:nowrap;
            ">
                {name}
            </div>
        """)

        col1, col2 = st.columns(2, gap="medium")

        with col1:

            st.html(f"""
                <div style="width:100%;">

                    <div style="
                        display:flex;
                        align-items:center;
                        flex-wrap:wrap;
                        gap:5px;
                        font-size:17px;
                        color:#718096;
                        margin-bottom:16px;
                    ">
                        <span>Code:</span>

                        <span style="
                            background:#E8E9FF;
                            color:#5865F2;
                            padding:3px 10px;
                            border-radius:7px;
                        ">
                            {code}
                        </span>

                        <span>| Section: {section}</span>
                    </div>

                    <div style="
                        display:flex;
                        align-items:center;
                        gap:10px;
                        flex-wrap:wrap;
                    ">

                        <div style="
                            background:#FFF3F8;
                            padding:9px 15px;
                            border-radius:15px;
                            color:#343434;
                            font-size:15px;
                        ">
                            🫂 {students} {label1}
                        </div>

                        <div style="
                            background:#FFF3F8;
                            padding:9px 15px;
                            border-radius:15px;
                            color:#343434;
                            font-size:15px;
                        ">
                            🕰️ {classes} {label2}
                        </div>

                    </div>
                </div>
            """)

        with col2:

            subject_name = name.lower()

            selected_icon = "mdi:book-education"

            for keyword, icon in SUBJECT_VISUALS.items():
                if keyword in subject_name:
                    selected_icon = icon
                    break
                            
            icon_url = selected_icon.replace(":", "/")

            st.html(f"""
                <div style="
                    width:100%;
                    display:flex;
                    justify-content:center;
                    align-items:flex-start;
                    margin:0 0 -80px 0;
                    padding:0;
                    line-height:1;
                    transform:translateY(25px);
                ">

                <div style="
                    width:100%;
                    display:flex;
                    justify-content:center;
                    align-items:flex-start;
                    margin:0;
                    padding:0;
                    line-height:1;
                    transform:translateY(-60px);
                ">
                    <img
                        src="https://api.iconify.design/{icon_url}.svg?color=%23EB4599"
                        style="
                            width:135px;
                            height:135px;
                            object-fit:contain;
                        "
                    />
                </div>
            """)

        if footer_callback:

            footer_callback()

        else:

            button_col1, button_col2 = st.columns(
                2,
                gap="small"
            )

            with button_col1:

                if share_callback:

                    if st.button(
                        "Share",
                        key=f"{card_key}_share",
                        icon=":material/share:",
                        width="stretch",
                        type="primary"
                    ):
                        share_callback()

            with button_col2:

                if delete_callback:

                    with st.container(key=f"{card_key}_delete"):

                        if st.button(
                            "Delete",
                            key=f"{card_key}_delete_btn",
                            icon=":material/delete:",
                            width="stretch",
                            type="secondary"
                        ):
                            delete_callback()
