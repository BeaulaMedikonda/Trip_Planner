import os
import datetime
import requests
import json
from colorama import Fore, Style, init
import time

init(autoreset=True)
# ============================================
# 🔧 Configuration
# ============================================
OLLAMA_MODEL = os.environ.get('OLLAMA_MODEL', 'llama3:8b')
OLLAMA_URL = os.environ.get('OLLAMA_URL', 'http://89.116.20.129:11434')

print(Fore.CYAN + "🧭 ITINERARY— AI Travel Planner (Ollama Edition)")
print("="*60)

# ✅ Collect user inputs
starting_point = input("Starting Point (City or Landmark): ").strip()
destinations = input("Destination(s) (comma separated): ").strip()

# ✅ Date input
while True:
    try:
        start_str = input("Starting Date (YYYY-MM-DD): ")
        end_str = input("Ending Date (YYYY-MM-DD): ")
        starting_date = datetime.datetime.strptime(start_str, "%Y-%m-%d").date()
        ending_date = datetime.datetime.strptime(end_str, "%Y-%m-%d").date()
        if ending_date < starting_date:
            print(Fore.YELLOW + "⚠ Ending date cannot be before starting date. Try again.")
            continue
        break
    except ValueError:
        print(Fore.YELLOW + "⚠ Please enter valid dates in YYYY-MM-DD format.")

trip_duration = (ending_date - starting_date).days + 1
print(Fore.GREEN + f"✅ Trip Duration: {trip_duration} days")

# ✅ Currency and trip details
currencies = ["USD", "INR", "EUR", "GBP", "JPY", "AUD", "CAD", "CNY"]
print("\nAvailable Currencies:", ", ".join(currencies))
currency = input("Choose Currency: ").strip().upper()
if currency not in currencies:
    print(Fore.YELLOW + "⚠ Invalid currency. Defaulting to USD.")
    currency = "USD"

# ✅ Budget
while True:
    try:
        budget = int(input("Enter your total Budget: "))
        if budget < 5000:
            print(Fore.YELLOW + "⚠ Minimum budget is 5000. Try again.")
            continue
        break
    except ValueError:
        print(Fore.YELLOW + "⚠ Please enter a valid number for budget.")

# ✅ Trip type
trip_types = ["Adventure", "Leisure", "Cultural", "Romantic", "Family", "Solo", "Budget"]
print("\nTrip Types:", ", ".join(trip_types))
trip_type = input("Choose Trip Type: ").strip().capitalize()
if trip_type not in trip_types:
    print(Fore.YELLOW + "⚠ Invalid choice. Defaulting to 'Leisure'.")
    trip_type = "Leisure"

# ✅ Travelers
while True:
    try:
        num_travelers = int(input("Number of Travelers: "))
        if num_travelers < 1:
            print(Fore.YELLOW + "⚠ At least one traveler is required.")
            continue
        break
    except ValueError:
        print(Fore.YELLOW + "⚠ Please enter a valid number.")

# ✅ Preferences (optional)
preferences = input("Any preferences? (e.g., beaches, museums, street food...) : ").strip()


# ============================================
# 🧩 Generate the AI Itinerary using Ollama
# ============================================
prompt = f"""
You are a professional travel planner AI. Create a *comprehensive day-by-day itinerary* for the trip below.

Trip Details:
- Starting Point: {starting_point}
- Destination(s): {destinations}
- Travel Dates: {starting_date} to {ending_date}
- Number of Travelers: {num_travelers}
- Budget: {budget} {currency}
- Trip Type: {trip_type}
- Preferences: {preferences if preferences else "Not specified"}

🧭 *Requirements:*
1. The itinerary *must include every single day* from the start date to the end date — no grouping like "Day 1–2".  
2. Each day should have this structure:
   - *Day X (YYYY-MM-DD):* [Short Title or Theme]
   - *Morning:* [Activity, travel, sightseeing...]
   - *Afternoon:* [Activity, lunch, markets...]
   - *Evening:* [Leisure, cultural shows, dinner...]
   - *Recommended Meals:* [Local or preferred cuisine options, e.g. vegan dishes if applicable]
   - *Estimated Cost (in {currency}):* [Breakdown for that day]
   - *Tips:* [Local customs, travel advice, hidden gems]

3. Include:
   - Transportation details between locations  
   - Accommodation suggestions  
   - Estimated total cost per day  
   - Food & activity recommendations  
   - Safety or cultural tips  
   - Hidden gems or offbeat attractions occasionally  

4. At the end, include a *Budget Summary*:
   - Transportation  
   - Accommodation  
   - Food & Drinks  
   - Activities  
   - Miscellaneous  
   - Total estimated cost in {currency}

Format it cleanly and in readable markdown (no extra slashes or escape characters).
"""

try:
    print(Fore.CYAN + "\n✨ Generating your AI-powered travel itinerary... Please wait...\n")
    start_time = time.time()

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": OLLAMA_MODEL, "prompt": prompt},
        stream=True,
        timeout=600
    )

    final_output = ""
    for line in response.iter_lines():
        if line:
            data = line.decode("utf-8")
            if '"response":"' in data:
                try:
                    text = json.loads(data)["response"]
                except Exception:
                    text = data.split('"response":"')[-1].split('"')[0]
                # Clean escape characters
                text = text.replace("\\n", "\n").replace("\\", "")
                print(text, end="", flush=True)
                final_output += text

    # Save output
    with open("itinerary.txt", "w", encoding="utf-8") as f:
        f.write(final_output)

    end_time = time.time()
    run_time = round(end_time - start_time, 2)
    print(Fore.GREEN + f"\n\n✅ Itinerary saved to 'itinerary.txt'")
    print(Fore.GREEN + f"✅ Run time: {run_time} seconds")

except Exception as e:
    print(Fore.RED + f"\n❌ An error occurred: {e}")