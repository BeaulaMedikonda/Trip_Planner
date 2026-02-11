"""
ui.py - Streamlit UI for AI Travel Planner
Contains all the user interface and interaction logic.

Run with: streamlit run ui.py
"""

from datetime import datetime, timedelta
import streamlit as st
from main import TravelPlanner


def initialize_session_state():
    """Initialize session state variables"""
    if 'planner' not in st.session_state:
        st.session_state.planner = TravelPlanner()
    if 'results' not in st.session_state:
        st.session_state.results = None
    if 'last_query' not in st.session_state:
        st.session_state.last_query = None


def apply_custom_css():
    """Apply custom CSS styling"""
    custom_css = """
    <style>
        .stButton>button {
            width: 100%;
        }
        .success-message {
            padding: 1rem;
            border-radius: 0.5rem;
            background-color: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
            margin: 1rem 0;
        }
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


def render_sidebar():
    """
    Render the sidebar with input forms

    Returns:
        tuple: (destination_city, interests, dates, plan_button)
    """
    with st.sidebar:
        st.markdown("# Travel Planner 🗺️")
        st.markdown("""
        ### *User Guide*
        1. Pick your dream destination
        2. Jot down what you love
        3. Select your travel dates
        4. Click 'Plan My Trip'
        5. Bon voyage! ✈️
        """)
        st.caption("Powered by AI")
        st.divider()

        destination_city = st.text_input(
            "🌍 Destination",
            placeholder="e.g., Paris, Tokyo, Bali"
        )

        interests = st.text_area(
            "❤️ Your Interests",
            placeholder="e.g., history, food, nature, adventure, culture",
            height=100
        )

        today = datetime.now()
        one_year_from_now = today + timedelta(days=365)
        seven_days_from_now = today + timedelta(days=7)

        dates = st.date_input(
            "📅 Travel Dates",
            (today, seven_days_from_now),
            today,
            one_year_from_now,
            format="DD/MM/YYYY",
        )

        plan_button = st.button("🚀 Plan My Trip", type="primary", use_container_width=True)

        return destination_city, interests, dates, plan_button


def render_welcome_screen():
    """Render the welcome screen with example"""
    st.info("👈 Fill in your travel details in the sidebar to get started!")

    # Show example
    with st.expander("✨ See Example"):
        st.markdown("""
        **Destination:** Barcelona

        **Interests:** Architecture, food, beaches, history

        **Dates:** Next week for 5 days

        Click 'Plan My Trip' and get a complete itinerary with:
        - Day-by-day schedule
        - Top attractions
        - Restaurant recommendations
        - Local tips and insights
        """)


def render_results(destination, date_range, duration, results):
    """
    Render the travel plan results

    Args:
        destination (str): Destination city
        date_range (str): Travel date range
        duration (int): Number of days
        results (dict): Dictionary containing plan results
    """
    st.success(f"🎉 Your {duration}-day trip to {destination} is ready!")

    # Tabs for different sections
    tab1, tab2, tab3 = st.tabs(["📋 Itinerary", "🎯 Attractions", "🍽️ Food Guide"])

    with tab1:
        st.markdown(results['itinerary'])

    with tab2:
        st.markdown(results['attractions'])

    with tab3:
        st.markdown(results['food_guide'])


def render_download_button(destination, date_range, duration, interests, results):
    """
    Render download button for the complete travel plan

    Args:
        destination (str): Destination city
        date_range (str): Travel date range
        duration (int): Number of days
        interests (str): Traveler interests
        results (dict): Dictionary containing plan results
    """
    planner = st.session_state.planner
    all_content = planner.format_download_content(
        destination, date_range, duration, interests, results
    )

    st.download_button(
        label="📥 Download Complete Travel Plan",
        data=all_content,
        file_name=f"{destination.replace(' ', '_')}_travel_plan.md",
        mime="text/markdown",
        use_container_width=True
    )


def process_travel_plan(destination, date_range, duration, interests):
    """
    Process the travel plan request

    Args:
        destination (str): Destination city
        date_range (str): Travel date range
        duration (int): Number of days
        interests (str): Traveler interests

    Returns:
        dict: Results dictionary or None if error
    """
    progress_bar = st.progress(0)
    status_text = st.empty()

    def progress_callback(progress, message):
        progress_bar.progress(progress)
        status_text.text(message)

    try:
        planner = st.session_state.planner
        results = planner.create_complete_plan(
            destination,
            date_range,
            duration,
            interests,
            progress_callback
        )
        return results

    except Exception as e:
        st.error(f"❌ An error occurred: {str(e)}")
        st.info("Please check your API keys and Ollama server connection.")
        return None


def main():
    """Main application entry point"""
    # Page configuration
    st.set_page_config(
        page_title="AI Travel Planner",
        page_icon="🗺️",
        layout="wide"
    )

    # Initialize session state
    initialize_session_state()

    # Apply custom CSS
    apply_custom_css()

    # Main title
    st.title("Leave It to AI: Plan Your Perfect Vacation Hassle-Free")

    # Render sidebar and get inputs
    destination_city, interests, dates, plan_button = render_sidebar()

    # Check if all inputs are provided
    if len(dates) == 2 and destination_city and interests:
        start_date, end_date = dates
        travel_date = f"{start_date.strftime('%B %d, %Y')} to {end_date.strftime('%B %d, %Y')}"
        duration = (end_date - start_date).days

        # Validate duration
        if duration < 1:
            st.warning("⚠️ Please select at least 1 day for your trip.")
            return

        # Create a query key for caching
        current_query = f"{destination_city}_{start_date}_{end_date}_{interests}"

        # Process travel plan on button click
        if plan_button:
            results = process_travel_plan(destination_city, travel_date, duration, interests)
            if results:
                st.session_state.results = results
                st.session_state.last_query = current_query

        # Display results if available
        if st.session_state.results and st.session_state.last_query == current_query:
            render_results(destination_city, travel_date, duration, st.session_state.results)
            render_download_button(
                destination_city,
                travel_date,
                duration,
                interests,
                st.session_state.results
            )
    else:
        # Show welcome screen
        render_welcome_screen()


if __name__ == "__main__":
    main()