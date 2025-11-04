import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import hashlib
import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder

# --- Page Config ---
st.set_page_config(
    page_title="Career Path Recommendation System Using AI",
    layout="wide"
)

# --- Styling ---
st.markdown(
    """
    <style>
    .stApp {
        background-color: #000000;
        color: #FFFFFF;
    }
    .css-ffhzg2 h1 {
        font-size: 40px !important;
        text-align: center !important;
    }
    .stRadio>div>div>label {
        font-size: 20px !important;
    }
    .stButton>button {
        font-size: 18px !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- Centered Title ---
st.title("🎯 Career Path Recommendation System Using AI")

# ==========================
# 🔐 AUTHENTICATION SECTION
# ==========================
USERS_FILE = "users.csv"

# Create users file if not exists
if not os.path.exists(USERS_FILE):
    pd.DataFrame(columns=["username", "password"]).to_csv(USERS_FILE, index=False)

# Helper: hash passwords
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Helper: load users safely
def load_users():
    df = pd.read_csv(USERS_FILE)
    df.columns = df.columns.str.strip()
    if "username" not in df.columns or "password" not in df.columns:
        df = pd.DataFrame(columns=["username", "password"])
        df.to_csv(USERS_FILE, index=False)
    return df

# Helper: save user
def save_user(username, password):
    df = load_users()
    if username in df["username"].values:
        return False
    new_user = pd.DataFrame({"username": [username], "password": [hash_password(password)]})
    df = pd.concat([df, new_user], ignore_index=True)
    df.to_csv(USERS_FILE, index=False)
    return True

# --- Session states ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

# --- Login/Signup UI ---
if not st.session_state.logged_in:
    st.subheader("🔑 Login or Create Account")
    option = st.radio("Select Action", ["Login", "Sign Up"], horizontal=True)
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if option == "Login":
        if st.button("Login"):
            df = load_users()
            if username in df["username"].values:
                stored_pass = df[df["username"] == username]["password"].values[0]
                if hash_password(password) == stored_pass:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.success(f"Welcome back, {username}!")
                    st.rerun()
                else:
                    st.error("Incorrect password.")
            else:
                st.error("Username not found.")

    elif option == "Sign Up":
        if st.button("Create Account"):
            if username.strip() == "" or password.strip() == "":
                st.warning("Please enter both username and password.")
            elif save_user(username, password):
                st.success("Account created successfully! Please login now.")
            else:
                st.error("Username already exists. Try another one.")

    st.stop()  # stop until user logs in

# ==========================
# TOP CONTROL BUTTONS
# ==========================
if st.session_state.logged_in:
    col1, col2 = st.columns([1,1])
    with col1:
        if st.button("🔒 Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.page = 0
            st.session_state.answers = {}
            st.rerun()
    with col2:
        if st.button("🔄 Retake Quiz"):
            st.session_state.page = 0
            st.session_state.answers = {}
            st.success("Quiz restarted!")

# ==========================
# 🎓 CAREER QUIZ SECTION
# ==========================
if 'answers' not in st.session_state:
    st.session_state.answers = {}
if 'page' not in st.session_state:
    st.session_state.page = 0

def get_questions():
    page = st.session_state.page
    if page == 0:
        return [{"id":"q1","question":"Which excites you the most?","options":["Building apps/websites","Working with data and patterns","Understanding AI/ML","Designing electronics/hardware"]}]
    if page == 1:
        q1 = st.session_state.answers.get("q1")
        if q1 == "Building apps/websites":
            return [{"id":"q2","question":"Which programming do you enjoy?","options":["Frontend","Backend","Full Stack"]}]
        if q1 in ["Working with data and patterns","Understanding AI/ML"]:
            return [{"id":"q2","question":"Which AI/data area interests you?","options":["Machine Learning","Deep Learning","Data Analysis","NLP"]}]
        if q1 == "Designing electronics/hardware":
            return [{"id":"q2","question":"Which hardware area interests you?","options":["Embedded Systems","IoT","Robotics"]}]
    if page == 2:
        return [{"id":"q3","question":"Preferred work style?","options":["Alone deep work","Team collaboration","Mix of both"]}]
    if page == 3:
        return [{"id":"q4","question":"Comfort with mathematics?","options":["Very comfortable","Somewhat comfortable","Not very comfortable"]}]
    if page == 4:
        q1 = st.session_state.answers.get("q1")
        if q1 in ["Working with data and patterns","Understanding AI/ML"]:
            return [{"id":"q5","question":"Preferred project type?","options":["Predictive models","Data visualization","NLP projects","CV/Computer Vision"]}]
        elif q1 == "Building apps/websites":
            return [{"id":"q5","question":"Preferred project type?","options":["Web apps","Mobile apps","Full Stack projects"]}]
        else:
            return [{"id":"q5","question":"Preferred project type?","options":["IoT devices","Embedded systems","Robotics projects"]}]
    if page == 5:
        return [{"id":"q6","question":"Learning preference?","options":["Research & theory","Hands-on practical work","Both"]}]
    if page == 6:
        return [{"id":"q7","question":"Which motivates you the most?","options":["Creating things people use","Solving challenges","Learning concepts","High salary & stability"]}]
    return []

def next_page(): 
    if st.session_state.page < 6:  
        st.session_state.page += 1
def prev_page(): 
    if st.session_state.page > 0: 
        st.session_state.page -= 1

questions = get_questions()
for q in questions:
    st.session_state.answers[q["id"]] = st.radio(q["question"], q["options"], key=q["id"])

if st.session_state.page < 6:
    col1, col2 = st.columns(2)
    with col1:
        if st.session_state.page > 0: st.button("⬅ Previous", on_click=prev_page)
    with col2:
        if questions: st.button("Next ➡", on_click=next_page)

total_pages = 7
progress_value = min((st.session_state.page + 1) / total_pages, 1.0)
st.progress(progress_value)

# ==========================
# ML MODEL INTEGRATION
# ==========================
MODEL_FILE = "career_model.pkl"
ENCODER_FILE = "career_encoder.pkl"

if not os.path.exists(MODEL_FILE) or not os.path.exists(ENCODER_FILE):
    data = [
        ["Building apps/websites","Frontend","Alone deep work","Very comfortable","Web apps","Hands-on practical work","Creating things people use","Software/Web Dev"],
        ["Working with data and patterns","Machine Learning","Team collaboration","Very comfortable","Predictive models","Research & theory","Solving challenges","AI/ML Engineer"],
        ["Understanding AI/ML","Deep Learning","Alone deep work","Very comfortable","CV/Computer Vision","Both","Learning concepts","AI/ML Engineer"],
        ["Designing electronics/hardware","Robotics","Team collaboration","Somewhat comfortable","Robotics projects","Hands-on practical work","Creating things people use","Embedded/IoT"],
        ["Working with data and patterns","Data Analysis","Team collaboration","Somewhat comfortable","Data visualization","Both","Solving challenges","Data Analyst"]
    ]
    df_ml = pd.DataFrame(data, columns=["q1","q2","q3","q4","q5","q6","q7","career"])
    encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
    X_encoded = encoder.fit_transform(df_ml[["q1","q2","q3","q4","q5","q6","q7"]])
    y = df_ml["career"]
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_encoded, y)
    joblib.dump(model, MODEL_FILE)
    joblib.dump(encoder, ENCODER_FILE)

model = joblib.load(MODEL_FILE)
encoder = joblib.load(ENCODER_FILE)

def suggest_career_ml(answers):
    user_answers = [[
        answers.get("q1",""),
        answers.get("q2",""),
        answers.get("q3",""),
        answers.get("q4",""),
        answers.get("q5",""),
        answers.get("q6",""),
        answers.get("q7","")
    ]]
    user_encoded = encoder.transform(user_answers)
    predicted_career = model.predict(user_encoded)[0]
    probs = model.predict_proba(user_encoded)[0]
    career_scores = dict(zip(model.classes_, probs))
    return predicted_career, career_scores

if st.session_state.page == total_pages - 1:
    if st.button("Get Suggested Career Path"):
        career, scores = suggest_career_ml(st.session_state.answers)
        st.success(f"✅ Suggested Career Path for {st.session_state.username}: *{career}*")

        guidance = {
            "AI/ML Engineer":["Learn Python & ML libraries","Practice ML projects","Understand Math concepts","Build GitHub portfolio"],
            "Software/Web Dev":["Learn programming & frameworks","Work on projects","Understand Databases & APIs","Portfolio projects"],
            "Data Analyst":["Learn Excel, SQL, Python/R","Visualize & analyze data","Portfolio dashboards","Kaggle projects"],
            "Embedded/IoT":["Learn C/C++ & Python","Practice IoT projects","Understand electronics","Portfolio projects"],
            "Ethical Hacker":["Learn Networking & Security","Practice Penetration Testing","Understand vulnerabilities","Certifications"],
            "Network Security":["Learn Networking protocols & firewalls","Intrusion Detection","Secure networks","Certifications & portfolio"]
        }

        st.subheader("Step-wise Guidance:")
        for i, step in enumerate(guidance.get(career, []),1): st.write(f"{i}. {step}")

        resources = {
            "AI/ML Engineer":[("Simplilearn YouTube","https://www.youtube.com/@Simplilearn"),
                              ("GeeksforGeeks ML","https://www.geeksforgeeks.org/machine-learning/"),
                              ("Coursera ML Specialization","https://www.coursera.org/specializations/machine-learning-introduction")],
            "Software/Web Dev":[("Programming Knowledge YouTube","https://www.youtube.com/@ProgrammingKnowledge"),
                                ("GeeksforGeeks Web Dev","https://www.geeksforgeeks.org/web-development/"),
                                ("Udemy Web Dev Bootcamp","https://www.udemy.com/course/the-web-developer-bootcamp/")],
            "Data Analyst":[("365 Data Science YouTube","https://www.youtube.com/@365DataScience"),
                            ("GeeksforGeeks Data Analytics","https://www.geeksforgeeks.org/data-analytics/"),
                            ("Coursera Data Analytics Specialization","https://www.coursera.org/specializations/data-analytics")],
            "Embedded/IoT":[("All About EE YouTube","https://www.youtube.com/@AllAboutEE"),
                            ("GeeksforGeeks IoT","https://www.geeksforgeeks.org/iot/"),
                            ("Udemy IoT Course","https://www.udemy.com/course/learn-iot/")],
            "Ethical Hacker":[("NetworkChuck YouTube","https://www.youtube.com/@NetworkChuck"),
                              ("GeeksforGeeks Cybersecurity","https://www.geeksforgeeks.org/cyber-security/"),
                              ("Udemy Ethical Hacking","https://www.udemy.com/course/learn-ethical-hacking-from-scratch/")],
            "Network Security":[("NetworkChuck YouTube","https://www.youtube.com/@NetworkChuck"),
                                ("GeeksforGeeks Network Security","https://www.geeksforgeeks.org/network-security/"),
                                ("Coursera Cyber Security Specialization","https://www.coursera.org/specializations/cyber-security")]
        }

        st.subheader("Recommended Resources:")
        for name, link in resources.get(career, []):
            st.markdown(f"- [{name}]({link})")

        st.subheader("Recommendation Scores:")
        careers_list = list(scores.keys())
        values = list(scores.values())
        fig, ax = plt.subplots()
        ax.bar(careers_list, values, color=['blue','green','orange','red','purple','cyan'])
        ax.set_ylabel("Probability")
        ax.set_title("Career Recommendation Probabilities")
        plt.xticks(rotation=30)
        st.pyplot(fig)
