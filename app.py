#!/usr/bin/env python3
from flask import Flask, request, jsonify
from datetime import datetime
from gpt import TravelPlanner

app = Flask(__name__)


@app.route("/", methods=["GET"])
def welcome():
    """GET - Welcome to trip planner"""
    return jsonify({
        "message": "🌍 Welcome to AI Travel Planner",
        "status": "ready",
        "usage": "Send POST request to / with travel details to get itinerary"
    })


@app.route("/", methods=["POST"])
def plan_trip():
    """POST - Give details and get result"""
    data = request.json

    # Validation
    if not data:
        return jsonify({"error": "No JSON data provided"}), 400

    destination = data.get("destination")
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    travelers = data.get("travelers", 2)
    budget = data.get("budget", 2000)
    currency = data.get("currency", "USD")
    preferences = data.get("preferences", "")

    if not destination:
        return jsonify({"error": "Destination is required"}), 400
    if not start_date or not end_date:
        return jsonify({"error": "Start and end dates are required"}), 400

    try:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        duration = (end_dt - start_dt).days
    except ValueError:
        return jsonify({"error": "Invalid date format, use YYYY-MM-DD"}), 400

    if end_dt <= start_dt:
        return jsonify({"error": "End date must be after start date"}), 400

    # Generate itinerary
    try:
        print(f"🚀 Planning {duration}-day trip to {destination} for {travelers} travelers...")

        planner = TravelPlanner()

        trip_data = {
            "destination": destination,
            "start_date": start_date,
            "end_date": end_date,
            "travelers": travelers,
            "budget": budget,
            "currency": currency,
            "preferences": preferences
        }

        itinerary = planner.plan_trip(trip_data)

        if itinerary is None:
            return jsonify({"error": "Failed to generate itinerary"}), 500

        return jsonify({
            "success": True,
            "destination": destination,
            "duration": duration,
            "travelers": travelers,
            "budget": f"{currency} {budget}",
            "itinerary": itinerary
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("🚀 Travel Planner API running on http://localhost:5000")
    print("📋 Endpoints:")
    print("   GET  / → Welcome message")
    print("   POST / → Generate itinerary")
    app.run(debug=True, port=5000, use_reloader=False)