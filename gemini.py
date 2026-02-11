import streamlit as st
from google import genai
import datetime

# ✅ Initialize Gemini client — put your API key here
client = genai.Client(api_key="Y")

# ✅ Streamlit App Title
st.title("🧭 Dil Se Trip — AI Travel Planner")

# ✅ Form Input Section
with st.form("travel_form"):
    starting_point = st.text_input("Starting Point (City or Landmark)", placeholder="E.g., New York")
    destinations = st.text_input("Destination(s) (comma separated)", placeholder="E.g., Paris, London, Rome")
    starting_date = st.date_input("Starting Date", min_value=datetime.date.today())
    ending_date = st.date_input("Ending Date", min_value=starting_date)
    currency = st.selectbox("Currency", options=["USD", "INR", "EUR", "GBP", "JPY", "AUD", "CAD", "CNY"])
    budget = st.number_input("Budget", min_value=5000)
    trip_type = st.selectbox("Trip Type", options=["Adventure", "Leisure", "Cultural", "Romantic", "Family", "Solo", "Budget"])
    num_travelers = st.number_input("Number of Travelers", min_value=1, value=2)
    preferences = st.text_area("Preferences (optional)", placeholder="E.g., beaches, museums, street food...")
    submit_btn = st.form_submit_button("Get Travel Plan", type="primary")

# ✅ When Submit Button is Pressed
if submit_btn:
    if not all([starting_point, destinations, starting_date, ending_date, currency, budget, trip_type]):
        st.error("⚠ Please fill all the required fields!")
    else:
        with st.spinner("✨ Generating your AI-powered travel itinerary..."):
            prompt = f"""
            Create a detailed daily travel itinerary with the following details:
            - Starting Point: {starting_point}
            - Destinations: {destinations}
            - Trip Duration: {starting_date} to {ending_date}
            - Number of Travelers: {num_travelers}
            - Budget: {budget} {currency}
            - Trip Type: {trip_type}
            - Preferences: {preferences if preferences else "Not specified"}

            Please include:
            1. Transportation options between locations
            2. Recommended accommodations
            3. Key attractions for each day
            4. Estimated cost breakdown per major activity
            5. Local cuisine suggestions
            6. Any useful travel tips or local customs

            Format the response clearly with a section for each day.
            """

            try:
                response = client.models.generate_content(
                    model="gemini-2.0-flash",  # or gemini-2.5-flash if available
                    contents=prompt
                )
                st.success("✅ Your trip plan is ready!")
                st.write(response.text)
            except Exception as e:
                st.error(f"❌ An error occurred: {e}")