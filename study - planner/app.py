
import streamlit as st
import json
import os
from datetime import date

# Page configuration
st.set_page_config(
    page_title="Study Planner",
    page_icon="📚",
    layout="wide"
)

DATA_FILE = "subjects.json"

# Custom CSS
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #141e30, #243b55);
    color: white;
}

h1 {
    color: #8be9fd;
    text-align: center;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: bold;
}

.subject-card {
    background: rgba(255,255,255,0.10);
    padding: 18px;
    border-radius: 12px;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)


# Load saved subjects
def load_subjects():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []
    return []


# Save subjects
def save_subjects(subjects):
    with open(DATA_FILE, "w") as file:
        json.dump(subjects, file, indent=4)


if "subjects" not in st.session_state:
    st.session_state.subjects = load_subjects()


# Main heading
st.title("📚 My Study Planner")
st.write("### Plan your exams and prepare with confidence!")

st.divider()

# Dashboard
subjects = st.session_state.subjects

col1, col2, col3 = st.columns(3)

col1.metric("Total Subjects", len(subjects))

upcoming = [
    item for item in subjects
    if date.fromisoformat(item["exam_date"]) >= date.today()
]

col2.metric("Upcoming Exams", len(upcoming))

if upcoming:
    nearest = min(
        date.fromisoformat(item["exam_date"])
        for item in upcoming
    )
    days = (nearest - date.today()).days
else:
    days = 0

col3.metric("Nearest Exam In", f"{days} days")

st.divider()

# Add subject section
st.subheader("➕ Add New Subject")

with st.form("subject_form"):

    subject = st.text_input(
        "Subject Name",
        placeholder="Example: Mathematics"
    )

    exam_date = st.date_input(
        "Exam Date",
        min_value=date.today(),
        value=date.today()
    )

    submitted = st.form_submit_button(
        "Add Subject",
        use_container_width=True
    )

    if submitted:

        if not subject.strip():
            st.error("Please enter a subject name!")

        else:
            st.session_state.subjects.append({
                "subject": subject.strip(),
                "exam_date": exam_date.isoformat()
            })

            save_subjects(st.session_state.subjects)

            st.success("Subject added successfully!")
            st.rerun()


st.divider()

# Display subjects
st.subheader("📅 Your Exam Schedule")

if not st.session_state.subjects:

    st.info("No subjects added yet. Start planning your exams!")

else:

    sorted_subjects = sorted(
        enumerate(st.session_state.subjects),
        key=lambda x: x[1]["exam_date"]
    )

    for index, item in sorted_subjects:

        exam = date.fromisoformat(item["exam_date"])
        days_left = (exam - date.today()).days

        col1, col2 = st.columns([4, 1])

        with col1:

            st.markdown(
                f"### 📖 {item['subject']}"
            )

            st.write(f"📆 Exam Date: {exam.strftime('%d-%m-%Y')}")

            if days_left == 0:
                st.success("🎯 Exam is TODAY!")

            elif days_left == 1:
                st.warning("⏳ Only 1 day left!")

            elif days_left > 1:
                st.info(f"⏳ {days_left} days left")

            else:
                st.write("✅ Exam completed")

        with col2:

            if st.button("🗑️ Delete", key=f"delete_{index}"):

                st.session_state.subjects.pop(index)
                save_subjects(st.session_state.subjects)
                st.rerun()

        st.divider()


# Footer
st.markdown(
    "<center>Made with ❤️ for better studying</center>",
    unsafe_allow_html=True
)
