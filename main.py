#!/usr/bin/env python3
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM

# Load environment variables
load_dotenv()


class TravelPlanner:
    def __init__(self):
        # Set OpenAI API key
        os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

        if not os.getenv("OPENAI_API_KEY"):
            print("❌ OPENAI_API_KEY not found in .env file")
            exit(1)

        # Create LLM instance
        self.llm = LLM(
            model="openai/gpt-4",
            api_key=os.getenv("OPENAI_API_KEY"),
            temperature=0.7
        )

    def create_agents(self):
        """Create travel planning agents"""
        budget_advisor = Agent(
            role='Budget Advisor',
            goal='Create strict budget plans that DO NOT exceed the given limit',
            backstory='You are a strict budget expert who never exceeds budget limits.',
            tools=[],
            llm=self.llm,
            verbose=False,
            max_iter=1
        )

        itinerary_planner = Agent(
            role='Itinerary Planner',
            goal='Create complete day-by-day itineraries within budget',
            backstory='You create efficient travel plans with accurate cost estimates and realistic timelines.',
            tools=[],
            llm=self.llm,
            verbose=False,
            max_iter=1
        )

        return budget_advisor, itinerary_planner

    def create_tasks(self, budget_advisor, itinerary_planner, destination, start_date, end_date, travelers, budget,
                     currency):
        """Create tasks for the agents"""
        duration = (datetime.strptime(end_date, '%Y-%m-%d') - datetime.strptime(start_date, '%Y-%m-%d')).days

        # Budget task
        budget_task = Task(
            description=f'''
            Create a realistic budget breakdown for {travelers} travelers visiting {destination} for {duration} days with maximum budget of {budget} {currency}.

            **CRITICAL RULES:**
            - REJECT non-Earth destinations (planets, moons, space, fictional places)
            - Show costs in both {currency} and local destination currency
            - Include accommodation, food, transportation, activities, emergency buffer
            - Total MUST NOT exceed {budget} {currency}

            If destination is not valid, respond with: "❌ ERROR: {destination} is not a valid Earth destination."
            ''',
            agent=budget_advisor,
            expected_output=f"Budget breakdown for {duration} days in {destination}",
            context=[]
        )

        # Itinerary task
        itinerary_task = Task(
            description=f'''
            Create a COMPLETE {duration}-day itinerary for {destination} within {budget} {currency} for {travelers} travelers.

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

            **FINAL:**
            After ALL {duration} days, provide complete cost summary.
            Ensure total cost stays under {budget} {currency}.
            ''',
            agent=itinerary_planner,
            expected_output=f"Complete {duration}-day itinerary with all days fully detailed",
            context=[budget_task]
        )

        return budget_task, itinerary_task

    def get_user_input(self):
        """Get travel details from user"""
        print("🌍 AI Travel Planner (Standalone)")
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
        """Plan trip using CrewAI directly"""
        print("\n🚀 Planning your trip...")

        try:
            # Create agents and tasks
            budget_advisor, itinerary_planner = self.create_agents()
            budget_task, itinerary_task = self.create_tasks(
                budget_advisor, itinerary_planner,
                trip_data['destination'],
                trip_data['start_date'],
                trip_data['end_date'],
                trip_data['travelers'],
                trip_data['budget'],
                trip_data['currency']
            )

            # Create and run crew
            crew = Crew(
                agents=[budget_advisor, itinerary_planner],
                tasks=[budget_task, itinerary_task],
                process=Process.sequential,
                verbose=False
            )

            print("⏳ AI agents are planning your trip...")
            result = crew.kickoff()

            # Extract itinerary text
            try:
                itinerary_text = result.raw
            except AttributeError:
                try:
                    itinerary_text = result.output
                except AttributeError:
                    itinerary_text = str(result)

            self.display_itinerary(trip_data, itinerary_text)
            self.save_itinerary(trip_data, itinerary_text)

        except Exception as e:
            print(f"❌ An error occurred: {str(e)}")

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
        print("✅ Standalone Travel Planner - Ready!")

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