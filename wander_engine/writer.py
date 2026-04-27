import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class Writer:
    def __init__(self):
        # Using Perplexity API (Compatible with OpenAI Client)
        self.api_key = os.getenv("PERPLEXITY_API_KEY")
        if self.api_key:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.perplexity.ai"
            )
        else:
            print("[!] Warning: PERPLEXITY_API_KEY not found in environment.")
            self.client = None

    def write_article(self, topic):
        """
        Generates a full HTML article using Perplexity (Online Research + Writing).
        """
        if not self.client:
            return "<h1>Error: No API Key</h1><p>Please set PERPLEXITY_API_KEY.</p>"

        print(f"[*] Researching & Writing with Perplexity (sonar-pro): {topic}...")

        system_prompt = """You are an expert travel writer for 'Wandercheap'.
        Goal: Write a comprehensive, SEO-optimized guide for budget travelers.
        
        Style:
        - Casual, authoritative, focused on SAVING MONEY.
        - Use REAL-TIME data for 2026 (prices, open hours).
        
        Formatting:
        - Return ONLY raw HTML (no markdown code blocks).
        - Structure: <h2>, <h3>, <p>, <ul>, <li>, <table>.
        - Insert <a href='#AFFILIATE_HOTEL'>[Hotel Name]</a> for accommodations.
        - Insert <a href='#AFFILIATE_TOUR'>[Tour Name]</a> for activities.
        """

        user_prompt = f"""
        Write a complete guide for: {topic}
        
        Sections:
        1. Introduction (Local Vibe)
        2. Where to Stay (Budget & Value options with prices)
        3. Cheap Eats (Specific restaurants/street food)
        4. Free Things to Do
        5. Digital Nomad Tips (Wifi, Cafes)
        6. Cost of Living Table (Coffee, Beer, Meal)
        7. FAQ
        
        Ensure all prices and details are accurate for 2026.
        """

        try:
            response = self.client.chat.completions.create(
                model="sonar-pro",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7
            )
            content = response.choices[0].message.content
            # Cleanup markdown formatting if present
            if content.startswith("```html"):
                content = content.replace("```html", "").replace("```", "")
            return content
        except Exception as e:
            print(f"[!] Perplexity Error: {e}")
            return f"<p>Error generating content: {e}</p>"

if __name__ == "__main__":
    # Test run
    # (Requires .env with OPENAI_API_KEY)
    w = Writer()
    # Dummy research
    print(w.write_article("Test City", "Source: Wikipedia..."))
