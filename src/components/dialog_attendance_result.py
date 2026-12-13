import streamlit as st
from src.database.db import create_attendance
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import base64



def create_attendance_image(df):

    headers = [str(col) for col in df.columns]
    rows = [[str(value) for value in row] for row in df.values]

    scale = 2

    def load_font(size, bold=False):

        font_paths = (
            [
                "arialbd.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
            ]
            if bold else [
                "arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
            ]
        )

        for path in font_paths:
            try:
                return ImageFont.truetype(path, size * scale)
            except OSError:
                continue

        try:
            return ImageFont.load_default(size=size * scale)
        except TypeError:
            return ImageFont.load_default()

    font = load_font(20)
    header_font = load_font(22, bold=True)
    title_font = load_font(30, bold=True)

    padding = 22 * scale
    row_height = 52 * scale
    header_height = 56 * scale
    title_height = 76 * scale
    top_gap = 16 * scale

    temp_img = Image.new("RGB", (1, 1), "white")
    draw = ImageDraw.Draw(temp_img)

    col_widths = []

    for i, header in enumerate(headers):

        max_width = draw.textbbox(
            (0, 0), header, font=header_font
        )[2]

        for row in rows:

            value = row[i]

            if "absent" in value.lower():
                value = "Absent"
            elif "present" in value.lower():
                value = "Present"

            text_width = draw.textbbox(
                (0, 0), value, font=font
            )[2]

            max_width = max(max_width, text_width)

        col_widths.append(max_width + padding * 2)

    table_width = sum(col_widths)
    image_width = max(table_width, 650 * scale)

    extra_width = image_width - table_width

    if headers:
        extra_per_column = extra_width // len(headers)

        col_widths = [
            width + extra_per_column
            for width in col_widths
        ]

        col_widths[-1] += extra_width % len(headers)

    table_width = sum(col_widths)

    image_height = (
        top_gap
        + title_height
        + 14 * scale
        + header_height
        + len(rows) * row_height
        + 18 * scale
    )

    img = Image.new(
        "RGB",
        (table_width, image_height),
        "#FFFFFF"
    )

    draw = ImageDraw.Draw(img)

    title_y = top_gap

    draw.rounded_rectangle(
        [
            0,
            title_y,
            table_width - 1,
            title_y + title_height
        ],
        radius=16 * scale,
        fill="#F4F6FF",
        outline="#DDE2FF",
        width=2 * scale
    )

    draw.text(
        (28 * scale, title_y + 17 * scale),
        "Attendance Review",
        fill="#293A8B",
        font=title_font
    )

    table_y = title_y + title_height + 14 * scale

    x = 0

    for i, header in enumerate(headers):

        draw.rectangle(
            [
                x,
                table_y,
                x + col_widths[i],
                table_y + header_height
            ],
            fill="#5865F2"
        )

        bbox = draw.textbbox(
            (0, 0), header, font=header_font
        )

        text_height = bbox[3] - bbox[1]

        draw.text(
            (
                x + padding,
                table_y + (header_height - text_height) // 2 - bbox[1]
            ),
            header,
            fill="#FFFFFF",
            font=header_font
        )

        x += col_widths[i]

    for row_index, row in enumerate(rows):

        y = table_y + header_height + row_index * row_height
        x = 0

        for i, original_value in enumerate(row):

            value = original_value.strip()
            lower_value = value.lower()

            is_absent = "absent" in lower_value
            is_present = "present" in lower_value and not is_absent

            draw.rectangle(
                [
                    x,
                    y,
                    x + col_widths[i],
                    y + row_height
                ],
                fill="#E3E5FF" if row_index % 2 else "#FFFFFF",
                outline="#D9DDF5",
                width=scale
            )

            text_x = x + padding

            if is_present or is_absent:

                icon_size = 25 * scale
                icon_x = text_x
                icon_y = y + (row_height - icon_size) // 2

                icon_color = "#35C982" if is_present else "#E45B65"

                draw.rounded_rectangle(
                    [
                        icon_x,
                        icon_y,
                        icon_x + icon_size,
                        icon_y + icon_size
                    ],
                    radius=5 * scale,
                    fill=icon_color
                )

                if is_present:

                    draw.line(
                        [
                            (icon_x + 5 * scale, icon_y + 13 * scale),
                            (icon_x + 10 * scale, icon_y + 18 * scale),
                            (icon_x + 20 * scale, icon_y + 7 * scale)
                        ],
                        fill="#FFFFFF",
                        width=3 * scale
                    )

                else:

                    draw.line(
                        [
                            (icon_x + 7 * scale, icon_y + 7 * scale),
                            (icon_x + 18 * scale, icon_y + 18 * scale)
                        ],
                        fill="#FFFFFF",
                        width=3 * scale
                    )

                    draw.line(
                        [
                            (icon_x + 18 * scale, icon_y + 7 * scale),
                            (icon_x + 7 * scale, icon_y + 18 * scale)
                        ],
                        fill="#FFFFFF",
                        width=3 * scale
                    )

                value = "Present" if is_present else "Absent"

                text_x += icon_size + 12 * scale

            bbox = draw.textbbox(
                (0, 0), value, font=font
            )

            text_height = bbox[3] - bbox[1]

            draw.text(
                (
                    text_x,
                    y + (row_height - text_height) // 2 - bbox[1]
                ),
                value,
                fill="#374151",
                font=font
            )

            x += col_widths[i]

    output = BytesIO()

    img.save(
        output,
        format="PNG",
        optimize=True
    )

    return output.getvalue()


def show_attendance_result(df, logs):

    image_bytes = create_attendance_image(df)

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")

    st.iframe(
        f"""
        <!DOCTYPE html>
        <html>
        <head>

            <style>

                * {{
                    box-sizing: border-box;
                }}

                body {{
                    margin: 0;
                    padding: 0;
                    font-family: Arial, sans-serif;
                    background: transparent;
                }}

                .review-header {{
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                    gap: 10px;
                    width: 100%;
                    min-height: 48px;
                }}

                .review-text {{
                    flex: 1;
                    min-width: 0;
                    font-size: 14px;
                    color: #31333F;
                    line-height: 1.5;
                }}

                .actions {{
                    display: flex;
                    align-items: center;
                    gap: 8px;
                    flex-shrink: 0;
                }}

                .action-btn {{
                    width: 35px;
                    height: 35px;
                    border: none;
                    border-radius: 9px;
                    color: white;
                    cursor: pointer;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                }}

                .download-btn {{
                    background: #D95AA8;
                }}

                .share-btn {{
                    background: #5865F2;
                }}

                .action-btn:hover {{
                    opacity: 0.88;
                }}

            </style>

        </head>

        <body>

            <div class="review-header">

                <div class="review-text">
                    Please review the attendance details carefully
                    before confirming and saving.
                </div>

                <div class="actions">

                    <button class="action-btn download-btn"
                        onclick="downloadImage()"
                        title="Download Attendance">

                        <svg width="18" height="18"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            stroke-width="2"
                            stroke-linecap="round"
                            stroke-linejoin="round">

                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                            <path d="M7 10l5 5 5-5M12 15V3"></path>

                        </svg>

                    </button>

                    <button class="action-btn share-btn"
                        onclick="shareImage()"
                        title="Share Attendance">

                        <svg width="18" height="18"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            stroke-width="2"
                            stroke-linecap="round"
                            stroke-linejoin="round">

                            <circle cx="18" cy="5" r="3"></circle>
                            <circle cx="6" cy="12" r="3"></circle>
                            <circle cx="18" cy="19" r="3"></circle>
                            <path d="M8.7 10.7l6.6-4.4M8.7 13.3l6.6 4.4"></path>

                        </svg>

                    </button>

                </div>

            </div>

            <script>

                const imageBase64 = "{image_base64}";

                async function getImageFile() {{

                    const response = await fetch(
                        "data:image/png;base64," + imageBase64
                    );

                    const blob = await response.blob();

                    return new File(
                        [blob],
                        "SnapClass_Attendance.png",
                        {{type: "image/png"}}
                    );
                }}

                async function downloadImage() {{

                    const file = await getImageFile();

                    const url = URL.createObjectURL(file);

                    const link = document.createElement("a");
                    link.href = url;
                    link.download = file.name;
                    link.click();

                    setTimeout(() => URL.revokeObjectURL(url), 1000);
                }}

                async function shareImage() {{

                    try {{

                        const file = await getImageFile();

                        if (
                            navigator.canShare &&
                            navigator.canShare({{files: [file]}})
                        ) {{

                            await navigator.share({{
                                files: [file],
                                title: "SnapClass Attendance"
                            }});

                        }} else {{

                            alert(
                                "Image sharing is not supported in this browser."
                            );

                        }}

                    }} catch (error) {{

                        if (error.name !== "AbortError") {{
                            alert("Unable to share attendance image.");
                        }}

                    }}
                }}

            </script>

        </body>
        </html>
        """,
        height=55,
    )

    st.dataframe(df, hide_index=True, width="stretch")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Discard",
            width="stretch",
            key="discard_attendance"
        ):
            st.session_state.voice_attendance_results = None
            st.session_state.attendance_images = []
            st.toast("Attendance discarded.", icon="🗑️")
            st.rerun()

    with col2:

        if st.button(
            "Confirm & Save",
            width="stretch",
            type="primary",
            key="confirm_save_attendance"
        ):

            try:
                create_attendance(logs)
                st.toast("Attendance saved successfully.", icon="✅")
                st.session_state.attendance_images = []
                st.session_state.voice_attendance_results = None
                st.rerun()

            except Exception:
                st.error("Failed to save attendance. Please try again.")

@st.dialog("Review Attendance")
def attendance_result_dialog(df, logs):
    
    st.html("""
        <style>
            [data-testid="stDialog"] h2,
            [data-testid="stDialog"] h2 * {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 25px !important;
                font-weight: 600 !important;
                color: rgb(41, 58, 139) !important;
                letter-spacing: 0.5px !important;
                line-height: 32px !important;
                margin: 0 0 0.1px 0 !important;
            }
        </style>
    """)
    
    show_attendance_result(df, logs)