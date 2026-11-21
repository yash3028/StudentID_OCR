
import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Student ID OCR",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #f5f7fb;
}

.main-title {
    font-size: 36px;
    font-weight: 700;
    color: #1f2937;
}

.subtitle {
    color: #6b7280;
    font-size: 16px;
}

.result-card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
    margin-bottom: 12px;
}

.field-label {
    font-size: 13px;
    color: #6b7280;
}

.field-value {
    font-size: 21px;
    font-weight: 600;
    color: #111827;
}
</style>
""", unsafe_allow_html=True)


st.markdown(
    '<div class="main-title">🎓 Student ID OCR</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Upload a student ID to automatically extract information.</div>',
    unsafe_allow_html=True
)

st.divider()

left_col, right_col = st.columns([1, 1.2])

with left_col:

    st.subheader("Upload Document")

    uploaded_file = st.file_uploader(
        "Upload student ID image",
        type=["png", "jpg", "jpeg"],
        key="student_id_upload"
    )

    if uploaded_file:
        st.image(
            uploaded_file,
            caption="Uploaded Student ID",
            use_container_width=True
        )

        extract_button = st.button(
            "Extract Details",
            type="primary",
            use_container_width=True
        )
    else:
        extract_button = False

if uploaded_file:
    current_file_id = (
        uploaded_file.name,
        uploaded_file.size
    )

    if st.session_state.get("current_file_id") != current_file_id:
        st.session_state["current_file_id"] = current_file_id
        st.session_state.pop("ocr_result", None)

if extract_button and uploaded_file:

    with st.spinner("Extracting student information..."):

        try:
            uploaded_file.seek(0)

            response = requests.post(
                f"{API_URL}/extract",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type
                    )
                },
                timeout=180
            )

            if response.status_code == 200:
                st.session_state["ocr_result"] = response.json()
                st.session_state["ocr_error"] = None

            else:
                st.session_state["ocr_result"] = None
                st.session_state["ocr_error"] = (
                    "Unable to extract information from this image. "
                    "Please try another image."
                )

        except requests.exceptions.ConnectionError:
            st.session_state["ocr_result"] = None
            st.session_state["ocr_error"] = (
                "The extraction service is currently unavailable."
            )

        except requests.exceptions.Timeout:
            st.session_state["ocr_result"] = None
            st.session_state["ocr_error"] = (
                "Processing took too long. Please try again."
            )

        except Exception:
            st.session_state["ocr_result"] = None
            st.session_state["ocr_error"] = (
                "Something went wrong while processing the image."
            )

with right_col:

    st.subheader("Extracted Information")

    result = st.session_state.get("ocr_result")
    error = st.session_state.get("ocr_error")

    if error:
        st.warning(error)

    elif result:

        fields = result.get("fields", {})

        field_labels = {
            "name": "Full Name",
            "course": "Course",
            "matriculation_number": "Matriculation Number",
            "geburtsdatum": "Date of Birth"
        }

        for key, label in field_labels.items():

            field = fields.get(key, {})

            value = field.get("value") or "Not detected"
            confidence = field.get("confidence", 0.0)

            st.markdown(
                f"""
                <div class="result-card">
                    <div class="field-label">{label}</div>
                    <div class="field-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if field.get("value"):

                confidence = float(confidence)

                st.progress(
                    min(max(confidence, 0.0), 1.0),
                    text=f"Confidence: {confidence:.1%}"
                )

            else:
                st.caption("Confidence: 0%")

    else:

        st.info(
            "Upload a student ID image and click Extract Details "
            "to see the results here."
        )
