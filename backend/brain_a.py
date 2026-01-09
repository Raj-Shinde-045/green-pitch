import json
import random
import os
import sys
from datetime import datetime, timedelta

# Placeholder for AI client initialization
# from openai import OpenAI
# client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def load_drills(filepath=None):
    if filepath is None:
        # Default to relative path from this script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(script_dir, "data", "drills.json")
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find drill database at {filepath}")
        return []

def generate_schedule(team_profile, duration_weeks=4):
    """
    Brain A: The Planner
    Generates a long-term schedule based on team profile and available drills.
    """
    drills = load_drills()
    if not drills:
        return "Failed to load drills."

    # In a real scenario, we send the FULL list of drills (or a filtered subset) to the LLM
    # so it can pick from them.
    # For now, we will construct the prompt as if we are sending it.
    
    # Minimize drill data for token limit efficient prompt
    drill_list_str = json.dumps([
        {"name": d["name"], "category": d["category"], "intensity": d["intensity"]} 
        for d in drills
    ])
    
    prompt = f"""
    TASK: Create a {duration_weeks}-week training schedule for a football team.
    
    TEAM PROFILE:
    - Name: {team_profile.get('name', 'Unknown')}
    - Weakness: {team_profile.get('weakness', 'General')}
    - Strength: {team_profile.get('strength', 'General')}
    - Session Length: {team_profile.get('session_time', '90 mins')}
    
    AVAILABLE DRILLS:
    {drill_list_str}
    
    CRITICAL RULES FOR BALANCING:
    1. **Warmup Phase:** Must be 'Low' or 'Medium' intensity.
    2. **Main Phase:** Can be 'High' intensity.
    3. **Cool Down/Tactical:** Must be 'Low' intensity.
    4. **Safety Check:** IF the Main Phase is 'High', the third drill MUST be 'Low'.
    5. **Total Intensity:** Logic sum (Low=1, Med=2, High=3) must be between 4 and 6 per day.
    
    OUTPUT:
    Return a JSON object where keys are "Week 1 - Day 1", etc., and values are lists of 3 drill names.
    Example:
    {{
        "Week 1 - Day 1": ["Drill A", "Drill B", "Drill C"],
        ...
    }}
    """
    
    print(f"--- Brain A Activated ---")
    print(f"Generating {duration_weeks}-week plan for {team_profile.get('name')}")
    # print(f"Prompt sent to AI (Length: {len(prompt)} chars)")

    # MOCK RESPONSE (Simulating the AI picking valid drills)
    # logic to pick a valid set for demonstration
    
    schedule = {}
    days = ["Mon", "Wed", "Fri"] # Assuming 3 training days a week
    
    for w in range(1, duration_weeks + 1):
        for d_name in days:
            day_key = f"Week {w} - {d_name}"
            
            # Simple heuristic to pick balanced drills for mock
            lows = [d["name"] for d in drills if d["intensity"] == "Low"]
            meds = [d["name"] for d in drills if d["intensity"] == "Medium"]
            highs = [d["name"] for d in drills if d["intensity"] == "High"]
            
            # Pattern: Med -> High -> Low (Score 2+3+1 = 6) - Perfect
            d1 = random.choice(meds) if meds else "Warmup"
            d2 = random.choice(highs) if highs else "Play"
            d3 = random.choice(lows) if lows else "Cool down"
            
            schedule[day_key] = [d1, d2, d3]
            
    return json.dumps(schedule, indent=2)

if __name__ == "__main__":
    # Test Data
    test_team = {
        "name": "Underdogs FC",
        "weakness": "Defense",
        "strength": "Speed",
        "session_time": "90 mins"
    }
    
    if len(sys.argv) > 1:
        try:
            weeks = int(sys.argv[1])
        except ValueError:
            weeks = 4
    else:
        weeks = 4

    plan = generate_schedule(test_team, duration_weeks=weeks)
    print("\n--- Generated Schedule ---")
    print(plan)
