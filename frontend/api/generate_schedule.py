from http.server import BaseHTTPRequestHandler
import json
import os
import random
from groq import Groq
from _drills import DRILLS_DATA

# Initialize Groq Client
# Ensure GROQ_API_KEY is set in Vercel Environment Variables
# For local dev, we might need to set it or read from a local .env if supported, 
# but BaseHTTPRequestHandler doesn't auto-read .env.

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def do_POST(self):
        # CORS Headers
        self.send_response(200) # Only send response code once, but we need to handle headers carefully
        # Actually in BaseHTTPRequestHandler, send_response sends the line.
        # We need to construct it differently or standard way.
        pass # Replaced below logic fully
        
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        body = json.loads(post_data.decode('utf-8'))
        
        team_name = body.get('name', 'Unknown')
        weakness = body.get('weakness', 'General')
        duration_weeks = body.get('durationWeeks', 4)
        
        # --- Logic from Brain A ---
        api_key = os.environ.get("GROQ_API_KEY")
        
        if not api_key:
             schedule = self.mock_schedule(duration_weeks)
        else:
            try:
                schedule = self.generate_with_ai(api_key, team_name, weakness, duration_weeks)
            except Exception as e:
                print(f"AI Failure: {e}")
                schedule = self.mock_schedule(duration_weeks)

        # Send Response
        # self.send_response(200) # ALREADY SENT above if we did... wait.
        # Let's fix the structure. do_POST needs to send 200.
        
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({'schedule': schedule}).encode('utf-8'))

    def mock_schedule(self, weeks):
        # Original Mock Logic
        schedule = {}
        days = ["Mon", "Wed", "Fri"]
        drills = DRILLS_DATA
        
        for w in range(1, weeks + 1):
            for d_name in days:
                day_key = f"Week {w} - {d_name}"
                lows = [d["name"] for d in drills if d["intensity"] == "Low"]
                meds = [d["name"] for d in drills if d["intensity"] == "Medium"]
                highs = [d["name"] for d in drills if d["intensity"] == "High"]
                
                d1 = random.choice(meds) if meds else "Warmup"
                d2 = random.choice(highs) if highs else "Play"
                d3 = random.choice(lows) if lows else "Cool down"
                schedule[day_key] = [d1, d2, d3]
        return schedule

    def generate_with_ai(self, api_key, team_name, weakness, weeks):
        client = Groq(api_key=api_key)
        
        # Prepare Drill List (Simplified for Token Limit)
        drill_list_str = json.dumps([
            {"name": d["name"], "intensity": d["intensity"]} 
            for d in DRILLS_DATA
        ])

        prompt = f"""
        TASK: Create a {weeks}-week training schedule for a football team.
        
        TEAM PROFILE:
        - Name: {team_name}
        - Weakness: {weakness}
        
        AVAILABLE DRILLS:
        {drill_list_str}
        
        CRITICAL RULES FOR BALANCING:
        1. **Warmup Phase:** Must be 'Low' or 'Medium' intensity.
        2. **Main Phase:** Can be 'High' intensity.
        3. **Cool Down:** Must be 'Low' intensity.
        4. **Safety:** Max 1 High intensity drill per day.

        OUTPUT FORMAT:
        Return ONLY valid JSON. Keys are "Week X - Day Y", values are lists of 3 drill names strings.
        Example: {{"Week 1 - Mon": ["Drill A", "Drill B", "Drill C"]}}
        """

        completion = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": "You are an expert football conditioning architect. Output strictly JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        
        content = completion.choices[0].message.content
        return json.loads(content)
