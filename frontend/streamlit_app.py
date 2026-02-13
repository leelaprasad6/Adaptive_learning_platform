"""
Streamlit Frontend for Adaptive Quiz System
Interactive web interface for taking quizzes and viewing analytics
"""

import streamlit as st
import requests
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime
import time

# Configuration
API_URL = "http://localhost:5000/api"

st.set_page_config(
    page_title="Adaptive Quiz System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .correct-answer {
        color: #28a745;
        font-weight: bold;
    }
    .incorrect-answer {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize ALL session state variables"""
    defaults = {
        'authenticated': False,
        'user_id': None,
        'username': None,
        'quiz_session_id': None,
        'current_question': None,
        'quiz_stats': {'questions_answered': 0, 'correct_answers': 0, 'streak': 0},
        'start_time': None,
        'current_page': '🏠 Home',  # IMPORTANT: Track current page
        'cookies': {}
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value



def login_page():
    """Login/Register page"""
    st.markdown('<p class="main-header">🎓 Adaptive Quiz System</p>', unsafe_allow_html=True)
    st.markdown("### Welcome! Please login or register to continue.")
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    # ---------------- LOGIN ----------------
    with tab1:
        st.subheader("Login")
        
        login_username = st.text_input("Username", key="login_username_input")
        login_password = st.text_input("Password", type="password", key="login_password_input")
        
        if st.button("Login", key="login_button"):
            if login_username and login_password:
                try:
                    response = requests.post(
                        f"{API_URL}/auth/login",
                        json={
                            "username": login_username,
                            "password": login_password
                        },
                        timeout=5
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.authenticated = True
                        st.session_state.user_id = data["user_id"]
                        st.session_state.username = login_username
                        
                        if response.cookies:
                            st.session_state.cookies = dict(response.cookies)
                        
                        st.success(f"Welcome back, {login_username}!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Invalid credentials.")
                
                except Exception as e:
                    st.error(f"Connection error: {e}")
            else:
                st.warning("Please enter both username and password.")
    
    
    # ---------------- REGISTER ----------------
    with tab2:
        st.subheader("Register")
        
        register_username = st.text_input("Username", key="register_username_input")
        register_email = st.text_input("Email (optional)", key="register_email_input")
        register_password = st.text_input("Password", type="password", key="register_password_input")
        
        if st.button("Register", key="register_button"):
            if register_username and register_password:
                try:
                    response = requests.post(
                        f"{API_URL}/auth/register",
                        json={
                            "username": register_username,
                            "email": register_email,
                            "password": register_password
                        },
                        timeout=5
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.authenticated = True
                        st.session_state.user_id = data["user_id"]
                        st.session_state.username = register_username
                        
                        if response.cookies:
                            st.session_state.cookies = dict(response.cookies)
                        
                        st.success(f"Welcome, {register_username}!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        try:
                            error_msg = response.json().get("error", "Registration failed.")
                        except:
                            error_msg = response.text
                        st.error(error_msg)

                
                except Exception as e:
                    st.error(f"Connection error: {e}")
            else:
                st.warning("Please enter username and password.")


def sidebar():
    """Sidebar navigation - FIXED"""
    with st.sidebar:
        st.title("🎓 Quiz System")
        st.markdown(f"**User:** {st.session_state.username}")
        st.markdown("---")
        
        # Radio buttons just display current page
        selected = st.radio(
            "Navigation",
            ["🏠 Home", "📝 Take Quiz", "📊 Dashboard", "📈 Analytics"],
            index=["🏠 Home", "📝 Take Quiz", "📊 Dashboard", "📈 Analytics"].index(st.session_state.current_page)
        )
        
        # Update current page if changed
        if selected != st.session_state.current_page:
            st.session_state.current_page = selected
            st.rerun()
        
        st.markdown("---")
        if st.button("Logout"):
            st.session_state.authenticated = False
            st.session_state.user_id = None
            st.session_state.username = None
            st.session_state.current_page = '🏠 Home'
            st.rerun()


def home_page():
    """Home page - FIXED"""
    st.markdown('<p class="main-header">🎓 Adaptive Quiz System</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("### 📝 Take Quiz\nStart an adaptive quiz session")
        if st.button("Start Quiz", type="primary", key="btn_quiz", use_container_width=True):
            st.session_state.current_page = "📝 Take Quiz"
            st.rerun()
    
    with col2:
        st.info("### 📊 Dashboard\nView your progress")
        if st.button("View Dashboard", key="btn_dashboard", use_container_width=True):
            st.session_state.current_page = "📊 Dashboard"
            st.rerun()
    
    with col3:
        st.info("### 📈 Analytics\nDetailed insights")
        if st.button("View Analytics", key="btn_analytics", use_container_width=True):
            st.session_state.current_page = "📈 Analytics"
            st.rerun()
    
    st.markdown("---")
    st.markdown("""
    ### 🤖 About This System
    Uses Deep Reinforcement Learning to personalize your learning experience.
    """)


def quiz_page():
    """Quiz page - COMPLETELY FIXED"""
    st.markdown('<p class="main-header">📝 Adaptive Quiz</p>', unsafe_allow_html=True)
    
    # Check if we have an active session
    if st.session_state.quiz_session_id is None:
        # Show start screen
        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            st.info("### Ready to start?")
            st.markdown("The AI will select questions for you.")
            
            if st.button("Start Quiz Session", type="primary", use_container_width=True):
                with st.spinner("Starting session..."):
                    try:
                        response = requests.post(
                            f"{API_URL}/session/start",
                            cookies=st.session_state.cookies,
                            timeout=10
                        )
                        
                        if response.status_code == 200:
                            data = response.json()
                            st.session_state.quiz_session_id = data['session_id']
                            st.session_state.quiz_stats = {
                                'questions_answered': 0,
                                'correct_answers': 0,
                                'streak': 0
                            }
                            st.session_state.current_question = None
                            
                            # Store cookies
                            if response.cookies:
                                st.session_state.cookies.update(dict(response.cookies))
                            
                            st.success("Session started!")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(f"Failed to start: {response.text}")
                    except Exception as e:
                        st.error(f"Error: {e}")
                        st.info("Make sure backend is running on http://localhost:5000")
        return
    
    # Active session - show stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Questions", st.session_state.quiz_stats['questions_answered'])
    with col2:
        st.metric("Correct", st.session_state.quiz_stats['correct_answers'])
    with col3:
        accuracy = 0
        if st.session_state.quiz_stats['questions_answered'] > 0:
            accuracy = st.session_state.quiz_stats['correct_answers'] / st.session_state.quiz_stats['questions_answered'] * 100
        st.metric("Accuracy", f"{accuracy:.1f}%")
    with col4:
        st.metric("Streak", st.session_state.quiz_stats['streak'])
    
    st.markdown("---")
    
    # Get question if we don't have one
    if st.session_state.current_question is None:
        with st.spinner("Loading question..."):
            try:
                response = requests.post(
                    f"{API_URL}/question/next",
                    cookies=st.session_state.cookies,
                    timeout=10
                )
                if response.cookies:
                    st.session_state.cookies.update(response.cookies)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('success'):
                        st.session_state.current_question = data['question']
                        st.session_state.start_time = time.time()
                        st.rerun()
                    else:
                        st.error(f"Error: {data.get('error', 'Unknown error')}")
                else:
                    st.error(f"Failed to get question: {response.text}")
                    st.write(f"Status code: {response.status_code}")
            except Exception as e:
                st.error(f"Cannot connect to backend: {e}")
                st.info("Make sure backend is running: python backend/flask_app.py")
        return
    
    # Display question
    question = st.session_state.current_question
    
    st.markdown(f"### Question {st.session_state.quiz_stats['questions_answered'] + 1}")
    st.markdown(f"**Topic:** {question.get('topic', 'Unknown')}")
    st.markdown(f"**Difficulty:** {'⭐' * question.get('difficulty_level', 3)}")
    st.markdown("---")
    
    st.markdown(f"### {question['question_text']}")
    
    # Answer options
    answer_key = f"answer_{st.session_state.quiz_stats['questions_answered']}"
    
    answer = st.radio(
        "Select your answer:",
        options=range(len(question['options'])),
        format_func=lambda x: question['options'][x],
        key=answer_key
    )
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        if st.button("Submit Answer", type="primary", use_container_width=True):
            time_taken = int(time.time() - st.session_state.start_time)
            
            with st.spinner("Checking answer..."):
                try:
                    response = requests.post(
                        f"{API_URL}/question/submit",
                        json={'answer': answer, 'time_taken': time_taken},
                        cookies=st.session_state.cookies,
                        timeout=10
                    )
                    st.write("Status:", response.status_code)
                    st.write("Response:", response.text)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Update stats
                        st.session_state.quiz_stats['questions_answered'] += 1
                        if data['is_correct']:
                            st.session_state.quiz_stats['correct_answers'] += 1
                            st.session_state.quiz_stats['streak'] = data.get('current_streak', 0)
                            st.success("✅ Correct!")
                        else:
                            st.session_state.quiz_stats['streak'] = 0
                            correct_idx = data.get('correct_answer', 0)
                            st.error(f"❌ Incorrect. Answer: {question['options'][correct_idx]}")
                        
                        st.info(f"**Explanation:** {data.get('explanation', 'Good job!')}")
                        
                        # Clear question
                        st.session_state.current_question = None
                        time.sleep(2)
                        st.rerun()
                    else:
                        st.error("Failed to submit answer")
                except Exception as e:
                    st.error(f"Error submitting: {e}")
    
    with col2:
        if st.button("End Quiz", use_container_width=True):
            with st.spinner("Ending session..."):
                try:
                    response = requests.post(
                        f"{API_URL}/session/end",
                        cookies=st.session_state.cookies,
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.success("### 🎉 Quiz Completed!")
                        
                        # Show summary
                        summary = data.get('summary', {})
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Questions", summary.get('questions_answered', 0))
                        with col2:
                            st.metric("Correct", summary.get('correct_answers', 0))
                        with col3:
                            st.metric("Accuracy", summary.get('accuracy', '0%'))
                        
                        # Show recommendations if available
                        if data.get('recommendations'):
                            st.markdown("---")
                            st.subheader("📚 Areas to Improve")
                            
                            recs = data['recommendations']
                            
                            # Weak topics
                            if recs.get('weak_topics'):
                                st.write("**Topics needing attention:**")
                                for topic in recs['weak_topics']:
                                    col1, col2 = st.columns([3, 1])
                                    with col1:
                                        st.write(f"• {topic['topic']}")
                                    with col2:
                                        st.write(f"{topic['mastery_level']*100:.0f}% mastery")
                            
                            # Content suggestions
                            if recs.get('content_suggestions'):
                                st.markdown("---")
                                st.subheader("📖 Recommended Learning Materials")
                                for topic_name, contents in recs['content_suggestions'].items():
                                    with st.expander(f"📚 {topic_name}"):
                                        for content in contents[:3]:  # Show top 3
                                            st.write(f"**{content['title']}** ({content['type']})")
                                            st.write(f"⭐ {content['rating']}/5 | ⏱️ {content['duration_minutes']} min")
                                            if content.get('url'):
                                                st.markdown(f"[Learn More]({content['url']})")
                                            st.write("")  # Spacing
                            
                            # Study plan creation
                            if data.get('study_plan_available'):
                                st.markdown("---")
                                st.subheader("🗓️ Create Your Study Plan")
                                st.info(data.get('message', 'Create a personalized study plan'))
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    topics_per_day = st.number_input("Topics per day", 1, 5, 2, key="topics_day")
                                with col2:
                                    duration_weeks = st.number_input("Duration (weeks)", 1, 4, 2, key="duration_weeks")
                                
                                if st.button("🗓️ Create Study Plan", type="primary"):
                                    try:
                                        plan_response = requests.post(
                                            f'{API_URL}/study-plan/create',
                                            json={
                                                'topics_per_day': topics_per_day,
                                                'duration_weeks': duration_weeks
                                            },
                                            cookies=st.session_state.cookies,
                                            timeout=10
                                        )
                                        
                                        if plan_response.status_code == 200:
                                            plan_data = plan_response.json()
                                            if plan_data.get('success'):
                                                st.success("✅ Study plan created!")
                                                st.balloons()
                                            else:
                                                st.warning(plan_data.get('message', 'Could not create plan'))
                                        else:
                                            st.error("Failed to create study plan")
                                    except Exception as e:
                                        st.error(f"Error creating plan: {e}")
                        
                        # Action buttons
                        st.markdown("---")
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("Take Another Quiz", use_container_width=True):
                                st.session_state.quiz_session_id = None
                                st.session_state.current_question = None
                                st.rerun()
                        with col2:
                            if st.button("View Dashboard", use_container_width=True):
                                st.session_state.current_page = "Dashboard"
                                st.session_state.quiz_session_id = None
                                st.session_state.current_question = None
                                st.rerun()
                except Exception as e:
                    st.error(f"Error ending session: {e}")

def dashboard_page():
    """Dashboard page"""
    st.markdown('<p class="main-header">📊 Your Dashboard</p>', unsafe_allow_html=True)
    
    try:
        response = requests.get(
            f"{API_URL}/dashboard/overview",
            cookies=st.session_state.get('cookies', {}),
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            
            if not data.get('success'):
                st.error("Failed to load dashboard data")
                return
            
            metrics = data.get('metrics', {})
            sessions = data.get('recent_sessions', [])
            
            # Metrics with safe defaults
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                st.metric("Overall Mastery", f"{metrics.get('overall_mastery', 0.3):.2f}")
            with col2:
                st.metric("Avg Engagement", f"{metrics.get('avg_engagement', 0.8):.2f}")
            with col3:
                st.metric("Current Streak", metrics.get('current_streak', 0))
            with col4:
                st.metric("Best Streak", metrics.get('best_streak', 0))
            with col5:
                st.metric("Avg Accuracy", f"{metrics.get('avg_accuracy', 0.0):.1%}")
            
            st.markdown("---")
            
            # Recent sessions
            st.subheader("📝 Recent Quiz Sessions")
            if sessions:
                df = pd.DataFrame(sessions)
                st.dataframe(df, width='stretch')
            else:
                st.info("No quiz sessions yet. Start your first quiz!")
        
        elif response.status_code == 401:
            st.warning("Please login to view dashboard")
        else:
            st.error(f"Failed to load dashboard (Status: {response.status_code})")
            
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend API!")
        st.info("Please ensure backend is running: python backend/app.py")
    except Exception as e:
        st.error(f"Error loading dashboard: {e}")
        st.info("Try refreshing the page or contact support if the issue persists")


def analytics_page():
    """Advanced Analytics page with comprehensive statistics"""
    st.markdown('<p class="main-header">📈 Learning Analytics</p>', unsafe_allow_html=True)
    
    try:
        # Fetch comprehensive analytics data
        response = requests.get(
            f"{API_URL}/analytics/comprehensive",
            cookies=st.session_state.get('cookies', {}),
            timeout=5
        )
        
        if response.status_code == 200:
            analytics_data = response.json()
            
            # Tabs for different analytics sections
            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "📊 Overview", "📈 Progress", "🎯 Topics", "⏱️ Performance", "🏆 Achievements"
            ])
            
            with tab1:
                display_overview_analytics(analytics_data)
            
            with tab2:
                display_progress_analytics(analytics_data)
            
            with tab3:
                display_topic_analytics(analytics_data)
            
            with tab4:
                display_performance_analytics(analytics_data)
            
            with tab5:
                display_achievements(analytics_data)
        
        elif response.status_code == 401:
            st.warning("Please login to view analytics")
        else:
            st.error("Failed to load analytics data")
            # Show demo analytics
            st.info("Showing demo analytics...")
            display_demo_analytics()
            
    except Exception as e:
        st.error(f"Error loading analytics: {e}")
        display_demo_analytics()


def display_overview_analytics(data):
    """Display overview analytics"""
    st.subheader("📊 Your Learning Overview")
    
    metrics = data.get('overview', {})
    
    # Key metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Sessions",
            metrics.get('total_sessions', 0),
            delta=f"+{metrics.get('sessions_this_week', 0)} this week"
        )
    
    with col2:
        st.metric(
            "Questions Answered",
            metrics.get('total_questions', 0),
            delta=f"+{metrics.get('questions_this_week', 0)} this week"
        )
    
    with col3:
        accuracy = metrics.get('overall_accuracy', 0) * 100
        st.metric(
            "Overall Accuracy",
            f"{accuracy:.1f}%",
            delta=f"{metrics.get('accuracy_change', 0):.1f}%"
        )
    
    with col4:
        st.metric(
            "Current Streak",
            metrics.get('current_streak', 0),
            delta=f"Best: {metrics.get('best_streak', 0)}"
        )
    
    st.markdown("---")
    
    # Overall mastery gauge
    col1, col2 = st.columns([2, 1])
    
    with col1:
        mastery = metrics.get('overall_mastery', 0.3)
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=mastery * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Overall Mastery Level"},
            delta={'reference': metrics.get('last_mastery', 0.3) * 100},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 30], 'color': "lightgray"},
                    {'range': [30, 60], 'color': "gray"},
                    {'range': [60, 85], 'color': "lightblue"},
                    {'range': [85, 100], 'color': "lightgreen"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 85
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        st.markdown("### 🎓 Proficiency Level")
        if mastery < 0.3:
            st.info("**Beginner**\nKeep practicing!")
        elif mastery < 0.6:
            st.info("**Intermediate**\nGood progress!")
        elif mastery < 0.85:
            st.success("**Advanced**\nAlmost there!")
        else:
            st.success("**Expert**\nExcellent work!")
        
        st.markdown("### 📅 Study Time")
        total_time = metrics.get('total_time_minutes', 0)
        st.write(f"**{total_time} minutes** total")
        st.write(f"**{total_time // 60}h {total_time % 60}m** this month")


def display_progress_analytics(data):
    """Display progress over time"""
    st.subheader("📈 Your Learning Journey")
    
    progress_data = data.get('progress', {})
    sessions = progress_data.get('sessions', [])
    
    if not sessions:
        st.info("Complete some quiz sessions to see your progress!")
        return
    
    # Convert to DataFrame
    df = pd.DataFrame(sessions)
    df['date'] = pd.to_datetime(df['started_at'])
    
    # Learning curve
    st.markdown("#### Overall Mastery Over Time")
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['overall_mastery'],
        mode='lines+markers',
        name='Mastery',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=8)
    ))
    
    # Add trend line
    if len(df) > 1:
        z = np.polyfit(range(len(df)), df['overall_mastery'], 1)
        p = np.poly1d(z)
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=p(range(len(df))),
            mode='lines',
            name='Trend',
            line=dict(color='red', width=2, dash='dash')
        ))
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Mastery Level",
        hovermode='x unified',
        height=400
    )
    st.plotly_chart(fig, width='stretch')
    
    # Accuracy over time
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Accuracy Trend")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['accuracy'],
            mode='lines+markers',
            fill='tozeroy',
            name='Accuracy',
            line=dict(color='#2ca02c')
        ))
        fig.update_layout(
            yaxis_title="Accuracy (%)",
            yaxis=dict(range=[0, 1]),
            height=300
        )
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        st.markdown("#### Engagement Levels")
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['engagement'],
            mode='lines+markers',
            fill='tozeroy',
            name='Engagement',
            line=dict(color='#ff7f0e')
        ))
        fig.update_layout(
            yaxis_title="Engagement",
            yaxis=dict(range=[0, 1]),
            height=300
        )
        st.plotly_chart(fig, width='stretch')
    
    # Session statistics
    st.markdown("#### Session Statistics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_questions = df['questions_answered'].mean()
        st.metric("Avg Questions/Session", f"{avg_questions:.1f}")
    
    with col2:
        avg_time = df['total_time_seconds'].mean() / 60
        st.metric("Avg Session Time", f"{avg_time:.1f} min")
    
    with col3:
        avg_learning = df['learning_gain'].mean()
        st.metric("Avg Learning Gain", f"{avg_learning:.3f}")


def display_quiz_results(summary, recommendations):
    st.success("🎉 Quiz Completed!")
    
    # Basic summary
    st.metric("Questions", summary['questions_answered'])
    st.metric("Accuracy", summary['accuracy'])
    
    # Recommendations section
    if recommendations:
        st.markdown("---")
        st.subheader("📚 Personalized Learning Recommendations")
        
        # Weak topics
        if recommendations.get('weak_topics'):
            st.write("**Topics to Focus On:**")
            for topic in recommendations['weak_topics']:
                st.write(f"• {topic['topic']} - {topic['mastery_level']*100:.0f}% mastery")
        
        # Content suggestions
        if recommendations.get('content_suggestions'):
            st.write("**Recommended Learning Materials:**")
            for topic, contents in recommendations['content_suggestions'].items():
                with st.expander(f"📖 {topic}"):
                    for content in contents:
                        st.write(f"**{content['title']}** ({content['type']})")
                        st.write(f"⭐ {content['rating']}/5 | ⏱️ {content['duration_minutes']} min")
                        if content['url']:
                            st.markdown(f"[Learn More]({content['url']})")
        
        # Study plan
        if recommendations.get('study_plan'):
            plan = recommendations['study_plan']
            st.write("**Your Personalized Study Plan:**")
            st.write(f"📅 {plan['plan_summary']['duration_days']} days")
            st.write(f"⏰ {plan['total_hours']} hours total")
            
            # Show schedule
            for day in plan['weekly_schedule'][:7]:  # First week
                st.write(f"**{day['day_of_week']}:** {', '.join([t['topic'] for t in day['topics']])}")

def display_topic_analytics(data):
    """Display topic-wise analytics"""
    st.subheader("🎯 Topic Mastery Breakdown")
    
    topic_data = data.get('topics', {})
    
    if not topic_data:
        st.info("Start answering questions to see topic breakdown!")
        return
    
    # Topic mastery radar chart
    st.markdown("#### Your Knowledge Map")
    
    topics = list(topic_data.keys())
    mastery_values = [topic_data[t]['mastery'] for t in topics]
    questions_attempted = [topic_data[t]['questions_attempted'] for t in topics]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=mastery_values,
        theta=topics,
        fill='toself',
        name='Current Mastery',
        line=dict(color='#1f77b4', width=2)
    ))
    
    # Add target line at 85%
    fig.add_trace(go.Scatterpolar(
        r=[0.85] * len(topics),
        theta=topics,
        mode='lines',
        name='Target (85%)',
        line=dict(color='red', width=2, dash='dash')
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        ),
        showlegend=True,
        height=500
    )
    
    st.plotly_chart(fig, width='stretch')
    
    # Topic details table
    st.markdown("#### Detailed Topic Statistics")
    
    topic_df = pd.DataFrame([
        {
            'Topic': topic,
            'Mastery': f"{data['mastery']*100:.1f}%",
            'Questions': data['questions_attempted'],
            'Accuracy': f"{data['accuracy']*100:.1f}%",
            'Status': '✅ Mastered' if data['mastery'] >= 0.85 else 
                     '🔄 In Progress' if data['mastery'] >= 0.6 else 
                     '📚 Learning'
        }
        for topic, data in topic_data.items()
    ])
    
    st.dataframe(topic_df, width='stretch', hide_index=True)
    
    # Weakest topics
    st.markdown("#### 🎯 Focus Areas")
    sorted_topics = sorted(topic_data.items(), key=lambda x: x[1]['mastery'])
    weak_topics = sorted_topics[:3]
    
    for topic, data in weak_topics:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.write(f"**{topic}**")
        with col2:
            st.progress(data['mastery'])
        with col3:
            st.write(f"{data['mastery']*100:.0f}%")

def quiz_completion_flow():
    # End session
    response = requests.post(f'{API_URL}/session/end')
    data = response.json()
    
    # Show summary
    st.success("Quiz Completed!")
    st.metric("Accuracy", data['summary']['accuracy'])
    
    # Show recommendations
    if data.get('study_plan_available'):
        st.subheader("📚 Areas to Improve")
        
        for topic in data['recommendations']['weak_topics']:
            st.write(f"• {topic['topic']} - {topic['mastery_level']*100:.0f}% mastery")
        
        # Show content suggestions
        st.subheader("📖 Recommended Learning Materials")
        for topic, contents in data['recommendations']['content_suggestions'].items():
            with st.expander(f"Learn: {topic}"):
                for content in contents[:3]:
                    st.write(f"**{content['title']}** ({content['type']})")
                    st.write(f"⭐ {content['rating']}/5 | ⏱️ {content['duration_minutes']} min")
        
        # EXPLICIT study plan creation
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            topics_per_day = st.number_input("Topics per day", 1, 5, 2)
        with col2:
            duration_weeks = st.number_input("Plan duration (weeks)", 1, 4, 2)
        
        if st.button("🗓️ Create Study Plan", type="primary"):
            plan_response = requests.post(
                f'{API_URL}/study-plan/create',
                json={
                    'topics_per_day': topics_per_day,
                    'duration_weeks': duration_weeks
                }
            )
            
            if plan_response.json()['success']:
                st.success("Study plan created!")
                st.rerun()

def display_study_plan():
    # Get current plan
    response = requests.get(f'{API_URL}/study-plan/current')
    data = response.json()
    
    if not data['has_plan']:
        st.info("No active study plan. Complete a quiz to create one!")
        return
    
    plan = data['plan']
    
    st.subheader(f"📅 Your Study Plan")
    st.progress(plan['progress'])
    st.write(f"Progress: {plan['progress']*100:.0f}%")
    
    # Show schedule
    for day in plan['schedule']:
        with st.expander(f"Day {day['day']} - {day['day_of_week']}"):
            for topic in day['topics']:
                st.write(f"**{topic['topic']}**")
                st.write(f"Estimated time: {topic['estimated_time']} min")
                
                for content in topic['recommended_content']:
                    st.write(f"• {content['title']}")
    
    # Update progress
    new_progress = st.slider("Update Progress", 0.0, 1.0, plan['progress'])
    
    if st.button("Save Progress"):
        requests.post(
            f'{API_URL}/study-plan/progress',
            json={'plan_id': plan['plan_id'], 'progress': new_progress}
        )
        st.success("Progress saved!")
        st.rerun()

def display_performance_analytics(data):
    """Display performance metrics"""
    st.subheader("⏱️ Performance Analysis")
    
    performance = data.get('performance', {})
    
    # Time analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ⏰ Response Times")
        time_data = performance.get('time_distribution', {})
        
        fig = go.Figure()
        fig.add_trace(go.Box(
            y=time_data.get('times', [30, 45, 60, 50, 70]),
            name='Response Time',
            marker_color='#1f77b4'
        ))
        fig.update_layout(
            yaxis_title="Seconds",
            height=300
        )
        st.plotly_chart(fig, width='stretch')
        
        avg_time = time_data.get('average', 50)
        st.write(f"**Average:** {avg_time:.1f}s")
        st.write(f"**Fastest:** {time_data.get('fastest', 20):.1f}s")
        st.write(f"**Slowest:** {time_data.get('slowest', 120):.1f}s")
    
    with col2:
        st.markdown("#### 📊 Difficulty Performance")
        difficulty_data = performance.get('by_difficulty', {})
        
        difficulties = ['Beginner', 'Elementary', 'Intermediate', 'Advanced', 'Expert']
        accuracies = [
            difficulty_data.get('1', {}).get('accuracy', 0.8),
            difficulty_data.get('2', {}).get('accuracy', 0.75),
            difficulty_data.get('3', {}).get('accuracy', 0.65),
            difficulty_data.get('4', {}).get('accuracy', 0.55),
            difficulty_data.get('5', {}).get('accuracy', 0.45)
        ]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=difficulties,
            y=[a*100 for a in accuracies],
            marker_color=['#2ca02c', '#98df8a', '#ffbb78', '#ff7f0e', '#d62728']
        ))
        fig.update_layout(
            yaxis_title="Accuracy (%)",
            height=300
        )
        st.plotly_chart(fig, width='stretch')
    
    # Learning efficiency
    st.markdown("#### 📈 Learning Efficiency")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        questions_per_session = performance.get('questions_per_session', 20)
        st.metric("Questions per Session", f"{questions_per_session:.1f}")
    
    with col2:
        learning_rate = performance.get('learning_rate', 0.05)
        st.metric("Learning Rate", f"{learning_rate:.3f}", 
                 help="Average mastery gain per question")
    
    with col3:
        efficiency_score = performance.get('efficiency_score', 0.75)
        st.metric("Efficiency Score", f"{efficiency_score*100:.0f}%",
                 help="Questions answered correctly on first try")


def display_achievements(data):
    """Display achievements and milestones"""
    st.subheader("🏆 Achievements & Milestones")
    
    achievements = data.get('achievements', {})
    
    # Earned achievements
    st.markdown("#### 🎖️ Your Achievements")
    
    earned = achievements.get('earned', [])
    
    if earned:
        cols = st.columns(3)
        for idx, achievement in enumerate(earned):
            with cols[idx % 3]:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                            padding: 20px; border-radius: 10px; text-align: center; color: white; margin: 10px 0;">
                    <h2>{achievement['icon']}</h2>
                    <h4>{achievement['title']}</h4>
                    <p>{achievement['description']}</p>
                    <small>Earned: {achievement['date']}</small>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("Complete more quizzes to earn achievements!")
    
    # Progress to next achievements
    st.markdown("#### 🎯 Next Achievements")
    
    upcoming = achievements.get('upcoming', [])
    
    for achievement in upcoming[:5]:
        col1, col2, col3 = st.columns([1, 3, 1])
        
        with col1:
            st.markdown(f"<h1 style='text-align: center;'>{achievement['icon']}</h1>", 
                       unsafe_allow_html=True)
        
        with col2:
            st.write(f"**{achievement['title']}**")
            st.write(achievement['description'])
            progress = achievement['progress']
            st.progress(progress)
        
        with col3:
            st.write(f"{progress*100:.0f}%")
    
    # Milestones
    st.markdown("#### 📍 Milestones")
    
    milestones = achievements.get('milestones', {})
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🔥 Day Streak", milestones.get('day_streak', 0))
    
    with col2:
        st.metric("✅ Correct Answers", milestones.get('correct_answers', 0))
    
    with col3:
        st.metric("📚 Topics Mastered", milestones.get('topics_mastered', 0))
    
    with col4:
        st.metric("⭐ Total Points", milestones.get('total_points', 0))


def display_demo_analytics():
    """Display demo analytics when backend is unavailable"""
    st.info("💡 Demo Mode - Showing sample analytics")
    
    demo_data = {
        'overview': {
            'total_sessions': 15,
            'sessions_this_week': 3,
            'total_questions': 285,
            'questions_this_week': 45,
            'overall_accuracy': 0.75,
            'accuracy_change': 0.05,
            'current_streak': 12,
            'best_streak': 18,
            'overall_mastery': 0.68,
            'last_mastery': 0.65,
            'total_time_minutes': 420
        },
        'progress': {
            'sessions': [
                {'started_at': '2025-01-01', 'overall_mastery': 0.4, 'accuracy': 0.65, 
                 'engagement': 0.8, 'questions_answered': 20, 'total_time_seconds': 1200,
                 'learning_gain': 0.05},
                {'started_at': '2025-01-03', 'overall_mastery': 0.48, 'accuracy': 0.70,
                 'engagement': 0.82, 'questions_answered': 22, 'total_time_seconds': 1300,
                 'learning_gain': 0.08},
                {'started_at': '2025-01-05', 'overall_mastery': 0.55, 'accuracy': 0.72,
                 'engagement': 0.85, 'questions_answered': 25, 'total_time_seconds': 1400,
                 'learning_gain': 0.07},
                {'started_at': '2025-01-07', 'overall_mastery': 0.62, 'accuracy': 0.75,
                 'engagement': 0.83, 'questions_answered': 23, 'total_time_seconds': 1350,
                 'learning_gain': 0.07},
                {'started_at': '2025-01-09', 'overall_mastery': 0.68, 'accuracy': 0.78,
                 'engagement': 0.87, 'questions_answered': 24, 'total_time_seconds': 1380,
                 'learning_gain': 0.06}
            ]
        },
        'topics': {
            'Variables': {'mastery': 0.85, 'questions_attempted': 25, 'accuracy': 0.88},
            'Operators': {'mastery': 0.78, 'questions_attempted': 22, 'accuracy': 0.82},
            'Control Flow': {'mastery': 0.72, 'questions_attempted': 20, 'accuracy': 0.75},
            'Loops': {'mastery': 0.65, 'questions_attempted': 18, 'accuracy': 0.72},
            'Functions': {'mastery': 0.60, 'questions_attempted': 15, 'accuracy': 0.67},
            'Lists': {'mastery': 0.55, 'questions_attempted': 12, 'accuracy': 0.58},
            'Strings': {'mastery': 0.50, 'questions_attempted': 10, 'accuracy': 0.60}
        },
        'performance': {
            'time_distribution': {
                'times': [30, 45, 60, 50, 70, 40, 55, 65, 48, 52],
                'average': 51.5,
                'fastest': 30,
                'slowest': 70
            },
            'by_difficulty': {
                '1': {'accuracy': 0.85},
                '2': {'accuracy': 0.78},
                '3': {'accuracy': 0.68},
                '4': {'accuracy': 0.58},
                '5': {'accuracy': 0.45}
            },
            'questions_per_session': 21.5,
            'learning_rate': 0.048,
            'efficiency_score': 0.72
        },
        'achievements': {
            'earned': [
                {'icon': '🎯', 'title': 'First Steps', 'description': 'Completed first quiz', 
                 'date': '2025-01-01'},
                {'icon': '🔥', 'title': 'On Fire', 'description': '10 day streak', 
                 'date': '2025-01-08'}
            ],
            'upcoming': [
                {'icon': '⭐', 'title': 'Rising Star', 'description': 'Reach 70% overall mastery', 
                 'progress': 0.97},
                {'icon': '📚', 'title': 'Bookworm', 'description': 'Answer 500 questions', 
                 'progress': 0.57}
            ],
            'milestones': {
                'day_streak': 12,
                'correct_answers': 214,
                'topics_mastered': 2,
                'total_points': 1580
            }
        }
    }
    
    # Display tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", "📈 Progress", "🎯 Topics", "⏱️ Performance", "🏆 Achievements"
    ])
    
    with tab1:
        display_overview_analytics(demo_data)
    
    with tab2:
        display_progress_analytics(demo_data)
    
    with tab3:
        display_topic_analytics(demo_data)
    
    with tab4:
        display_performance_analytics(demo_data)
    
    with tab5:
        display_achievements(demo_data)


def main():
    """Main application - FIXED"""
    init_session_state()
    
    if not st.session_state.authenticated:
        login_page()
    else:
        # Show sidebar (updates current_page if changed)
        sidebar()
        
        # Route to correct page based on current_page
        page = st.session_state.current_page
        
        if "🏠 Home" in page:
            home_page()
        elif "📝 Take Quiz" in page:
            quiz_page()
        elif "📊 Dashboard" in page:
            dashboard_page()
        elif "📈 Analytics" in page:
            analytics_page()


if __name__ == '__main__':
    import numpy as np
    main()