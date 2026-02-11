from flask import Flask, request, jsonify
import os
import datetime
import requests
import json
import time
import re

# ============================================
# 🔧 Configuration
# ============================================
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3:8b")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://89.116.20.129:11434")

app = Flask(__name__)


# ============================================
# 🏠 Home route
# ============================================
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "🧭 Ollama AI Travel Planner API is running!",
        "model": OLLAMA_MODEL,
        "server": OLLAMA_URL
    }), 200


# ============================================
# ✈ Generate Itinerary Endpoint
# ============================================
@app.route("/plan", methods=["POST"])
def generate_itinerary():
    try:
        data = request.get_json()

        # ✅ Extract Input Fields
        starting_point = data.get("starting_point")
        destinations = data.get("destinations")
        starting_date = data.get("starting_date")
        ending_date = data.get("ending_date")
        num_travelers = int(data.get("num_travelers", 1))
        budget = int(data.get("budget", 5000))
        currency = data.get("currency", "USD").upper()
        trip_type = data.get("trip_type", "Leisure").capitalize()
        preferences = data.get("preferences", "")

        # ✅ Basic Validation
        if not all([starting_point, destinations, starting_date, ending_date]):
            return jsonify({"error": "Missing required fields!"}), 400

        # ✅ Validate Dates
        try:
            start_date_obj = datetime.datetime.strptime(starting_date, "%Y-%m-%d").date()
            end_date_obj = datetime.datetime.strptime(ending_date, "%Y-%m-%d").date()
            if end_date_obj < start_date_obj:
                return jsonify({"error": "Ending date cannot be before starting date."}), 400
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400

        # ✅ Calculate Trip Duration
        trip_duration = (end_date_obj - start_date_obj).days + 1

        # ✅ Supported Currencies & Trip Types
        currencies = ["USD", "INR", "EUR", "GBP", "JPY", "AUD", "CAD", "CNY"]
        if currency not in currencies:
            currency = "USD"

        trip_types = ["Adventure", "Leisure", "Cultural", "Romantic", "Family", "Solo", "Budget"]
        if trip_type not in trip_types:
            trip_type = "Leisure"

        # ✅ Enhanced Prompt for Better JSON Output
        prompt = f"""
        You are a professional travel planner AI. Create a detailed {trip_duration}-day itinerary from {starting_point} to {destinations}.

        IMPORTANT: You MUST return ONLY valid JSON format - no explanations, no markdown, no extra text outside the JSON.

        Trip Details:
        - Starting Point: {starting_point}
        - Destination(s): {destinations}
        - Dates: {starting_date} to {ending_date} ({trip_duration} days)
        - Travelers: {num_travelers}
        - Budget: {budget} {currency}
        - Trip Type: {trip_type}
        - Preferences: {preferences if preferences else "Not specified"}

        Return JSON in this exact structure:
        {{
          "trip_title": "Creative trip title here",
          "trip_duration_days": {trip_duration},
          "days": [
            {{
              "day": 1,
              "date": "{starting_date}",
              "title": "Day activity title",
              "morning": "Morning activities description",
              "afternoon": "Afternoon activities description",
              "evening": "Evening activities description",
              "recommended_meals": "Local cuisine recommendations",
              "estimated_cost": 150,
              "tips": "Helpful travel tips"
            }}
          ],
          "budget_summary": {{
            "transportation": "500",
            "accommodation": "1500",
            "food_and_drinks": "800",
            "activities": "700",
            "miscellaneous": "300",
            "total": "3800"
          }}
        }}

        Ensure:
        - All cost values are in {currency}
        - Create exactly {trip_duration} days in the days array
        - Dates should progress from {starting_date} to {ending_date}
        - Total budget should be around {budget} {currency}
        - Make activities realistic and enjoyable for {trip_type} travel
        """

        # ✅ Send request to Ollama
        start_time = time.time()
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3  # Lower temperature for more consistent JSON
                }
            },
            timeout=600
        )

        # ✅ Parse response
        if response.status_code == 200:
            response_data = response.json()
            raw_output = response_data.get("response", "")

            # ✅ Clean and extract JSON
            clean_json_str = raw_output.strip()

            # Remove any markdown code blocks if present
            clean_json_str = re.sub(r'```json\s*', '', clean_json_str)
            clean_json_str = re.sub(r'\s*```', '', clean_json_str)

            # Try to find JSON within the response
            json_match = re.search(r'\{.*\}', clean_json_str, re.DOTALL)
            if json_match:
                clean_json_str = json_match.group()

            try:
                itinerary_json = json.loads(clean_json_str)

                # Validate required structure
                if not all(key in itinerary_json for key in ["trip_title", "days", "budget_summary"]):
                    raise ValueError("Missing required fields in AI response")

            except (json.JSONDecodeError, ValueError) as e:
                # Fallback itinerary if JSON parsing fails
                itinerary_json = create_fallback_itinerary(
                    starting_point, destinations, starting_date,
                    trip_duration, currency, budget
                )
        else:
            # Fallback if Ollama request fails
            itinerary_json = create_fallback_itinerary(
                starting_point, destinations, starting_date,
                trip_duration, currency, budget
            )

        # ✅ Final API Response
        end_time = time.time()
        run_time = round(end_time - start_time, 2)

        return jsonify({
            "success": True,
            "model": OLLAMA_MODEL,
            "trip_duration_days": trip_duration,
            "run_time_seconds": run_time,
            "itinerary": itinerary_json
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


def create_fallback_itinerary(starting_point, destinations, start_date, duration, currency, budget):
    """Create a basic fallback itinerary when AI fails"""
    days = []
    current_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")

    for day in range(1, duration + 1):
        days.append({
            "day": day,
            "date": current_date.strftime("%Y-%m-%d"),
            "title": f"Day {day} in {destinations}",
            "morning": f"Explore {destinations} attractions",
            "afternoon": f"Visit local sites and landmarks",
            "evening": f"Enjoy local cuisine and culture",
            "recommended_meals": "Local specialties",
            "estimated_cost": budget // duration,
            "tips": "Check local guidelines and weather"
        })
        current_date += datetime.timedelta(days=1)

    return {
        "trip_title": f"{starting_point} to {destinations} Trip",
        "trip_duration_days": duration,
        "days": days,
        "budget_summary": {
            "transportation": str(budget // 4),
            "accommodation": str(budget // 2),
            "food_and_drinks": str(budget // 5),
            "activities": str(budget // 6),
            "miscellaneous": str(budget // 10),
            "total": str(budget)
        }
    }


# ============================================
# 🚀 Run Flask Server
# ============================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)