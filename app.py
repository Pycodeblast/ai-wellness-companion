import streamlit as st
import json
import os
import pandas as pd

st.title("🧠 AI Wellness Companion")

# ---------------- USER FUNCTIONS ---------------- #

def load_users():
    if os.path.exists("users.json"):
        with open("users.json", "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4)

users = load_users()

# ---------------- SESSION ---------------- #

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------------- LOGIN / SIGNUP ---------------- #

menu = st.selectbox("Select Option", ["Login", "Signup"])

username = st.text_input("Username")
password = st.text_input("Password", type="password")

# SIGNUP
if menu == "Signup":
    if st.button("Create Account"):
        if username in users:
            st.warning("⚠️ User already exists!")
        else:
            users[username] = password
            save_users(users)
            st.success("✅ Account created! Please login.")

# LOGIN
if menu == "Login":
    if st.button("Login"):
        if username in users and users[username] == password:
            st.session_state.logged_in = True
            st.session_state.user = username
            st.success("✅ Login successful!")
        else:
            st.error("❌ Invalid username or password")

# ---------------- MAIN APP ---------------- #

if st.session_state.logged_in:

    st.subheader(f"Welcome {st.session_state.user} 👋")

    food = st.text_input("What did you eat today?")
    sleep = st.number_input("How many hours did you sleep?", min_value=0, max_value=24)
    mood = st.selectbox("How is your mood?", ["Good", "Okay", "Low"])
    stress = st.selectbox("Stress level?", ["Low", "Medium", "High"])

    if st.button("Analyze"):

        username = st.session_state.user

        new_entry = {
            "food": food,
            "sleep": sleep,
            "mood": mood,
            "stress": stress
        }

        # LOAD DATA
        if os.path.exists("data.json"):
            with open("data.json", "r") as f:
                data = json.load(f)

            if isinstance(data, list):
                data = {"default_user": data}
        else:
            data = {}

        # CREATE USER DATA
        if username not in data:
            data[username] = []

        data[username].append(new_entry)

        # SAVE
        with open("data.json", "w") as f:
            json.dump(data, f, indent=4)

        st.success("✅ Data saved!")

        user_data = data[username]

        # ---------------- PATTERN ---------------- #

        if len(user_data) >= 3:
            low_sleep = sum(1 for d in user_data if d["sleep"] < 6)
            high_stress = sum(1 for d in user_data if d["stress"] == "High")
            low_mood = sum(1 for d in user_data if d["mood"] == "Low")

            st.subheader("📊 Insights")

            if low_sleep >= 2:
                st.warning("⚠️ You often sleep less than 6 hours.")

            if high_stress >= 2:
                st.warning("⚠️ High stress detected.")

            if low_sleep >= 2 and low_mood >= 2:
                st.error("🚨 Low sleep is affecting your mood.")

            if high_stress >= 2 and low_mood >= 2:
                st.error("🚨 Stress is impacting your mood.")

        else:
            st.info("Add more data (at least 3 days) to see patterns.")

        # ---------------- SUMMARY ---------------- #

        st.subheader("📈 Your Summary")

        df = pd.DataFrame(user_data)

        avg_sleep = df["sleep"].mean()
        most_common_mood = df["mood"].mode()[0]
        most_common_stress = df["stress"].mode()[0]

        st.write(f"🛌 Average Sleep: {avg_sleep:.1f} hours")
        st.write(f"😊 Most Frequent Mood: {most_common_mood}")
        st.write(f"🔥 Common Stress Level: {most_common_stress}")

        # ---------------- SUGGESTIONS ---------------- #

        st.subheader("💡 Suggestions")

        if avg_sleep < 6:
            st.info("👉 Try to improve your sleep. Aim for at least 7 hours.")

        if most_common_stress == "High":
            st.info("👉 High stress detected. Try relaxation.")

        if most_common_mood == "Low":
            st.info("👉 Mood is often low. Try small enjoyable activities.")

        if avg_sleep >= 6 and most_common_stress != "High":
            st.success("✅ You are maintaining a healthy routine!")

    # LOGOUT BUTTON
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.success("Logged out successfully")