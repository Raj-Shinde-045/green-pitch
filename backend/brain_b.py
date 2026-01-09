import sys
import os

# Placeholder for AI client initialization
# from openai import OpenAI
# client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def explain_drill(drill_name, num_players, age_level):
    """
    Brain B: The Instructor
    Generates specific drill set up and explanation based on constraints.
    """
    
    # Construct the prompt as specified in the architecture
    prompt = f"""
    Explain the drill "{drill_name}" for {num_players} players ({age_level} level).
    
    1. CALCULATE THE SPLIT: How to divide {num_players} players?
    2. SETUP: Grid size in meters?
    3. EXPLANATION: Simple terms for a {age_level} year old.
    4. DIAGRAM: Describe how to draw it on a whiteboard.
    """
    
    print(f"--- Brain B Activated ---")
    print(f"Input: Drill='{drill_name}', Players={num_players}, Age='{age_level}'")
    print(f"System Prompt:\n{prompt}\n")
    
    # SYSTEM NOTE: Connect to LLM here.
    # response = client.chat.completions.create(...)
    
    # Mock Response for Testing as requested
    mock_response = f"""
    [AI GENERATED RESPONSE START]
    1. CALCULATE THE SPLIT:
       - Divide into 3 groups of {int(num_players)//3}.
       - Any remaining players act as specific 'Magic Men' or neutral players.
    
    2. SETUP:
       - Use a 25x25m grid for this age group ({age_level}).
       - Place cones at corners and 2 supply stations.
       
    3. EXPLANATION:
       - "Okay guys, keep the ball moving! If you lose it, you become the chaser."
       - Focus on quick passes.
       
    4. DIAGRAM:
       - Draw a square.
       - X's on the outside, O's in the middle.
    [AI GENERATED RESPONSE END]
    """
    
    return mock_response

if __name__ == "__main__":
    # Simple CLI for testing
    if len(sys.argv) < 4:
        print("Usage: python brain_b.py <drill_name> <num_players> <age_level>")
        print('Example: python brain_b.py "Rondo 4v2" 18 "U-14"')
    else:
        drill = sys.argv[1]
        players = sys.argv[2]
        age = sys.argv[3]
        
        result = explain_drill(drill, players, age)
        print("--- Result ---")
        print(result)
