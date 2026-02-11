#!/usr/bin/env python3
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import openai

# Load environment variables
load_dotenv()


class TravelPlanner:
    def __init__(self):
        # Set OpenAI API key
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            print("❌ OPENAI_API_KEY not found in .env file")
            exit(1)

        # Initialize OpenAI client
        self.client = openai.OpenAI(api_key=api_key)

    def create_budget_breakdown(self, destination, duration, travelers, budget, currency):
        """Generate budget breakdown using OpenAI directly"""
        prompt = f"""You are a strict budget advisor who creates realistic travel budgets.

Create a budget breakdown for {travelers} travelers visiting {destination} for {duration} days with maximum budget of {budget} {currency}.

**CRITICAL RULES:**
- REJECT non-Earth destinations (planets, moons, space, fictional places)
- Show costs in both {currency} and local destination currency
- Include accommodation, food, transportation, activities, emergency buffer
- Total MUST NOT exceed {budget} {currency}

If destination is not valid, respond with: "❌ ERROR: {destination} is not a valid Earth destination."

Provide a clear breakdown with categories and costs."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"❌ Error generating budget: {str(e)}"

    def create_itinerary(self, destination, start_date, end_date, travelers, budget, currency, budget_info,
                         preferences=""):
        """Generate complete itinerary using OpenAI directly"""
        duration = (datetime.strptime(end_date, '%Y-%m-%d') - datetime.strptime(start_date, '%Y-%m-%d')).days

        prompt = f"""You are an expert travel itinerary planner who creates detailed, realistic travel plans.

Create a COMPLETE {duration}-day itinerary for {destination} within {budget} {currency} for {travelers} travelers.

**Budget Context:**
{budget_info}

**ABSOLUTE REQUIREMENTS:**
1. REJECT non-Earth destinations immediately
2. Write ALL {duration} days with FULL details - NO skipping days
3. NEVER use placeholder text like "continue with next days"
4. Each day must have UNIQUE activities and locations
5. Show costs in BOTH local currency and {currency}
6. Include realistic travel times and durations

**ITINERARY FORMAT - CREATE ALL {duration} DAYS:**

### Day X: [Specific Theme/Area]
**🏨 Accommodation**: [Details] (Cost: [local] / [{currency}])

**🌅 Morning (8AM-12PM)**
- [Specific activity] (Duration: [time], Cost: [local] / [{currency}])
- [Specific activity] (Duration: [time], Cost: [local] / [{currency}])

**☀️ Afternoon (12-5PM)**
- Lunch at [specific place] (Cost: [local] / [{currency}])
- [Specific activity] (Duration: [time], Cost: [local] / [{currency}])

**🌙 Evening (5-10PM)**
- Dinner at [specific place] (Cost: [local] / [{currency}])
- [Evening activity] (Duration: [time], Cost: [local] / [{currency}])

**🚗 Transportation**: [Details] (Cost: [local] / [{currency}])
**💰 Daily Total**: [local] / [{currency}]

{f"**Special Preferences**: {preferences}" if preferences else ""}

**FINAL:**
After ALL {duration} days, provide complete cost summary showing:
- Total accommodation cost
- Total food cost
- Total transportation cost
- Total activities cost
- Grand total (must be under {budget} {currency})"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"❌ Error generating itinerary: {str(e)}"

    def get_user_input(self):
        """Get travel details from user"""
        print("🌍 AI Travel Planner (Pure OpenAI)")
        print("=" * 50)

        destination = input("📍 Destination: ").strip()
        if not destination:
            print("❌ Destination is required!")
            return None

        try:
            travelers = int(input("👥 Number of travelers (default: 2): ") or "2")
            budget = float(input("💰 Budget (default: 2000): ") or "2000")
            currency = input("💱 Currency (default: USD): ").strip().upper() or "USD"

            # Date input
            start_date_str = input("📅 Start date (YYYY-MM-DD, default: tomorrow): ").strip()
            if not start_date_str:
                start_date = datetime.now() + timedelta(days=1)
            else:
                start_date = datetime.strptime(start_date_str, "%Y-%m-%d")

            duration = int(input("📆 Trip duration in days (default: 7): ") or "7")
            end_date = start_date + timedelta(days=duration)

            preferences = input("✨ Special preferences (optional): ").strip()

            return {
                "destination": destination,
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d"),
                "travelers": travelers,
                "budget": budget,
                "currency": currency,
                "preferences": preferences
            }

        except ValueError as e:
            print(f"❌ Invalid input: {e}")
            return None

    def plan_trip(self, trip_data):
        """Plan trip using pure OpenAI API"""
        print("\n🚀 Planning your trip...")

        duration = (datetime.strptime(trip_data['end_date'], '%Y-%m-%d') -
                    datetime.strptime(trip_data['start_date'], '%Y-%m-%d')).days

        try:
            # Step 1: Generate budget breakdown
            print("💰 Creating budget breakdown...")
            budget_info = self.create_budget_breakdown(
                trip_data['destination'],
                duration,
                trip_data['travelers'],
                trip_data['budget'],
                trip_data['currency']
            )

            # Check for errors
            if "❌ ERROR" in budget_info:
                print(budget_info)
                return None

            # Step 2: Generate complete itinerary
            print("🗺️  Creating detailed itinerary...")
            itinerary_text = self.create_itinerary(
                trip_data['destination'],
                trip_data['start_date'],
                trip_data['end_date'],
                trip_data['travelers'],
                trip_data['budget'],
                trip_data['currency'],
                budget_info,
                trip_data['preferences']
            )

            # Check for errors
            if "❌ ERROR" in itinerary_text:
                print(itinerary_text)
                return None

            # Combine budget and itinerary
            full_plan = f"{budget_info}\n\n{'=' * 80}\n\n{itinerary_text}"

            # Display itinerary
            self.display_itinerary(trip_data, full_plan)

            # Save itinerary
            self.save_itinerary(trip_data, full_plan)

            return full_plan

        except Exception as e:
            print(f"❌ An error occurred: {str(e)}")
            return None

    def display_itinerary(self, trip_data, itinerary_text):
        """Display the generated itinerary"""
        print("\n" + "=" * 80)
        print("🗓️  YOUR TRAVEL ITINERARY")
        print("=" * 80)

        print(f"📍 Destination: {trip_data['destination']}")
        print(f"📅 Duration: {trip_data['travelers']} travelers, {trip_data['start_date']} to {trip_data['end_date']}")
        print(f"💰 Budget: {trip_data['currency']} {trip_data['budget']:,.2f}")

        if trip_data['preferences']:
            print(f"✨ Preferences: {trip_data['preferences']}")

        print("\n" + "-" * 80)
        print(itinerary_text)
        print("-" * 80)

    def save_itinerary(self, trip_data, itinerary_text):
        """Save itinerary to file"""
        os.makedirs("output", exist_ok=True)
        filename = f"output/{trip_data['destination'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

        with open(filename, "w", encoding="utf-8") as f:
            f.write("TRAVEL ITINERARY\n")
            f.write("=" * 50 + "\n")
            f.write(f"Destination: {trip_data['destination']}\n")
            f.write(f"Travelers: {trip_data['travelers']}\n")
            f.write(f"Dates: {trip_data['start_date']} to {trip_data['end_date']}\n")
            f.write(f"Budget: {trip_data['currency']} {trip_data['budget']:,.2f}\n")
            if trip_data['preferences']:
                f.write(f"Preferences: {trip_data['preferences']}\n")
            f.write("\n" + "=" * 50 + "\n")
            f.write(itinerary_text)

        print(f"💾 Itinerary saved to: {filename}")

    def run(self):
        """Main CLI loop"""
        print("✅ Pure OpenAI Travel Planner - Ready!")

        while True:
            trip_data = self.get_user_input()
            if trip_data:
                self.plan_trip(trip_data)

            continue_planning = input("\n🔄 Plan another trip? (y/n): ").strip().lower()
            if continue_planning not in ['y', 'yes']:
                print("👋 Happy travels!")
                break


if __name__ == "__main__":
    planner = TravelPlanner()
    planner.run()