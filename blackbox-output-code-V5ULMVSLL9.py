import streamlit as st
import pandas as pd
import datetime
import time
import os
import matplotlib.pyplot as plt

# --- CONFIGURATION ---
DATA_FILE = "work_logs.csv"

st.set_page_config(page_title="Deep Work Tracker", layout="wide")

# --- CSS FOR UI ---
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
    }
    .high-leverage {
        background-color: #2ecc71;
        color: white;
    }
    .low-leverage {
        background-color: #95a5a6;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# --- DATA HANDLING ---
def load_data():
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=["Date", "Start_Time", "End_Time", "Duration_Hours", "Category", "Note"])
        df.to_csv(DATA_FILE, index=False)
        return df
    return pd.read_csv(DATA_FILE)

def save_entry(start, end, category, note):
    duration = (end - start).total_seconds() / 3600
    new_data = pd.DataFrame({
        "Date": [start.strftime("%Y-%m-%d")],
        "Start_Time": [start],
        "End_Time": [end],
        "Duration_Hours": [duration],
        "Category": [category],
        "Note": [note]
    })
    df = load_data()
    df = pd.concat([df, new_data], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)

# --- MAIN APP ---
def main():
    st.title("⏳ The 2-Hour Block AI")
    st.markdown("Track your time in **2-hour blocks**. No granularity allowed.")

    # --- SIDEBAR: CONTROLS ---
    st.sidebar.header("Controls")
    
    # Initialize Session State for Timer
    if 'timer_running' not in st.session_state:
        st.session_state['timer_running'] = False

    # --- THE TRACKER INTERFACE ---
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Start a Block")
        task_note = st.text_input("What are you working on?")
        
        category = st.radio("Select Leverage Level:", 
                            ("High-Leverage", "Low-Leverage"), 
                            horizontal=True)
        
        # Logic: Only allow 2 hour buttons, but allow custom override for flexibility
        time_block = st.select_slider(
            "Commitment Block (Hours)",
            options=[2, 4, 6, 8],
            value=2
        )

        if st.session_state['timer_running']:
            if st.button("STOP TRACKING", type="primary"):
                end_time = datetime.datetime.now()
                # Load start time from session
                start_time = st.session_state['start_time']
                
                # Save Logic
                save_entry(start_time, end_time, category, task_note)
                
                # Reset State
                st.session_state['timer_running'] = False
                st.session_state['start_time'] = None
                st.success(f"Logged {time_block} hours of {category}!")
                st.rerun()
        else:
            if st.button("START TRACKING"):
                st.session_state['timer_running'] = True
                st.session_state['start_time'] = datetime.datetime.now()
                st.warning(f"Timer started for a {time_block}h block. Do not stop until done.")
                st.rerun()

    # --- ANALYTICS DASHBOARD ---
    with col2:
        st.subheader("Today's Snapshot")
        df = load_data()
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        
        if not df.empty:
            today_data = df[df['Date'] == today]
            
            total_hours = today_data['Duration_Hours'].sum()
            high_hours = today_data[today_data['Category'] == 'High-Leverage']['Duration_Hours'].sum()
            low_hours = today_data[today_data['Category'] == 'Low-Leverage']['Duration_Hours'].sum()
            
            st.metric("Total Hours Tracked Today", f"{total_hours:.1f}h")
            
            if total_hours > 0:
                ratio = (high_hours / total_hours) * 100
                st.progress(ratio / 100)
                st.caption(f"Deep Work Ratio: {ratio:.1f}% High Leverage")
        
        # Chart
        if not df.empty:
            st.markdown("### Historical Context")
            # Group by date and category
            chart_data = df.groupby(['Date', 'Category'])['Duration_Hours'].sum().unstack().fillna(0)
            st.bar_chart(chart_data)

    # --- LOG TABLE ---
    st.markdown("---")
    st.subheader("Recent Logs")
    st.dataframe(df.tail(10), use_container_width=True)

if __name__ == "__main__":
    main()