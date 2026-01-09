from http.server import BaseHTTPRequestHandler
import json
import os
from groq import Groq

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def do_POST(self):
        # CORS Headers - handled by sending headers before writing body
        # BaseHTTPRequestHandler requires send_response first
        
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        body = json.loads(post_data.decode('utf-8'))
        
        drill_name = body.get('drillName')
        players = body.get('players')
        age = body.get('age')
        
        # Check for API Key
        api_key = os.environ.get("GROQ_API_KEY")
        
        if not api_key:
             explanation = self.mock_explanation(drill_name, players, age)
        else:
            try:
                explanation = self.explain_with_ai(api_key, drill_name, players, age)
            except Exception as e:
                print(f"AI Failure: {e}")
                explanation = self.mock_explanation(drill_name, players, age)

        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({'explanation': explanation}).encode('utf-8'))

    def mock_explanation(self, drill, players, age):
        return f"""
        [MOCK RESPONSE - SET GROQ_API_KEY for Real AI]
         Drill: {drill}
         1. Split: {int(players)//2} vs {int(players)//2}
         2. Setup: 30x30m grid.
         3. Explanation: Keep possession!
        """

    def explain_with_ai(self, api_key, drill, players, age):
        client = Groq(api_key=api_key)
        
        prompt = f"""
        Explain the football drill "{drill}" for {players} players ({age} level).
        
        1. STRATEGY: Best way to split {players} people?
        2. SETUP: Dimensions and Equipment?
        3. EXPLANATION: Simple rules for {age}.
        4. COACHING POINTS: What to shout?
        """

        completion = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": "You are a professional football coach assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return completion.choices[0].message.content
