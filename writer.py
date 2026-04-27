import os
import json
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class Writer:
    def __init__(self):
        self.api_key = os.getenv("PERPLEXITY_API_KEY")
        if self.api_key:
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.perplexity.ai"
            )
        else:
            print("[!] Warning: PERPLEXITY_API_KEY not found in environment.")
            self.client = None

    def write_article(self, topic, category="Destinations", existing_articles=None):
        """
        Generates a full HTML article + SEO metadata using Perplexity sonar-pro.
        Returns a dict with: html, seo_title, meta_description, slug, focus_keyword,
                             excerpt, tags, image_prompts
        """
        if not self.client:
            return {
                "html": "<h1>Error: No API Key</h1><p>Please set PERPLEXITY_API_KEY.</p>",
                "error": True
            }

        print(f"[*] Researching & Writing: {topic}...")

        internal_links_block = ""
        if existing_articles:
            links = "\n".join(
                [f"- \"{a['title']}\": {a['url']}" for a in existing_articles[:10]]
            )
            internal_links_block = f"""
        INTERNAL LINKS (link to these naturally within the article where relevant):
        {links}
        """

        system_prompt = f"""You are the lead writer for 'WanderCheap' — a travel blog that helps
people explore the world on a shoestring budget. Your writing voice is:
- Warm, witty, and conversational — like a well-traveled friend giving advice over coffee
- Authoritative with SPECIFIC numbers (prices, distances, hours)
- Focused on SAVING MONEY without sacrificing experience
- Rich with personal-feeling insider tips and local secrets

You write in a way that makes readers FEEL the destination — sights, sounds, smells, flavors.

CRITICAL RULES:
1. Return ONLY a valid JSON object (no markdown fences, no extra text).
2. The JSON must have these exact keys:
   - "html": The full article as raw HTML (no markdown)
   - "seo_title": SEO-optimized title (50-60 chars, includes focus keyword)
   - "meta_description": Compelling meta description (150-160 chars)
   - "slug": URL-friendly slug (lowercase, hyphens)
   - "focus_keyword": Primary SEO keyword for this article
   - "excerpt": 2-3 sentence teaser for the article
   - "tags": Array of 5-8 relevant tags
   - "image_prompts": Array of 3-5 objects with "section" and "prompt" keys describing
     photorealistic travel images to generate for each major section

HTML FORMATTING RULES:
- Use <h2> for major sections, <h3> for subsections
- Use <p>, <ul>, <li>, <ol>, <table>, <thead>, <tbody>, <tr>, <th>, <td>
- Use <blockquote> for pro tips and insider advice
- Insert <a href='#AFFILIATE_HOTEL'>[Hotel/Hostel Name]</a> for accommodation links
- Insert <a href='#AFFILIATE_TOUR'>[Tour/Activity Name]</a> for tour/activity links
- Add a <!-- FEATURED_IMAGE --> comment at the very top of the HTML
- Add <!-- IMAGE_BREAK --> comments between major sections where images should go
- End with an FAQ section using proper <h3> questions and <p> answers
{internal_links_block}"""

        user_prompt = f"""Write a comprehensive budget travel guide about: {topic}
Category: {category}

Include these sections (adapt based on topic):
1. **Hook Introduction** — Start with a vivid scene or surprising fact. Set the mood.
2. **Why This Destination/Topic Matters for Budget Travelers** — Context and overview
3. **Where to Stay** — Budget hostels, guesthouses, alternative options with REAL price ranges
4. **Cheap Eats & Street Food** — Specific dishes, neighborhoods, price expectations
5. **Free & Cheap Things to Do** — Detailed activities with tips to save
6. **Getting Around on a Budget** — Transport options and costs
7. **Digital Nomad Corner** — Wifi speeds, coworking spaces, cafe recommendations
8. **Budget Breakdown Table** — Daily cost table (accommodation, food, transport, activities)
9. **Money-Saving Pro Tips** — 5-7 specific, actionable tips
10. **FAQ** — 5-6 common questions with detailed answers

Make all prices and info accurate for 2025-2026.
Article should be 1500-2500 words, engaging, and packed with value.
"""

        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                response = self.client.chat.completions.create(
                    model="sonar-pro",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.7,
                    max_tokens=4096
                )
                content = response.choices[0].message.content

                # Clean up potential markdown fencing
                content = content.strip()
                if content.startswith("```json"):
                    content = content[7:]
                if content.startswith("```"):
                    content = content[3:]
                if content.endswith("```"):
                    content = content[:-3]
                content = content.strip()

                # Parse JSON
                result = json.loads(content)

                # Validate required keys
                required = ["html", "seo_title", "meta_description", "slug",
                            "focus_keyword", "excerpt", "tags"]
                for key in required:
                    if key not in result:
                        result[key] = ""

                if "image_prompts" not in result:
                    result["image_prompts"] = []

                result["error"] = False
                print(f"[+] Article generated: {result.get('seo_title', topic)}")
                return result

            except json.JSONDecodeError as e:
                print(f"[!] JSON parse error (attempt {attempt + 1}): {e}")
                if attempt < max_retries:
                    print("[*] Retrying...")
                    continue
                # Fallback: treat content as raw HTML
                return {
                    "html": content if content else f"<p>Error generating content</p>",
                    "seo_title": topic,
                    "meta_description": f"Budget travel guide: {topic}",
                    "slug": re.sub(r'[^a-z0-9]+', '-', topic.lower()).strip('-'),
                    "focus_keyword": topic.lower(),
                    "excerpt": f"Your complete budget guide to {topic}.",
                    "tags": ["budget travel", "travel guide"],
                    "image_prompts": [],
                    "error": False
                }
            except Exception as e:
                print(f"[!] Perplexity Error: {e}")
                return {
                    "html": f"<p>Error generating content: {e}</p>",
                    "error": True
                }


if __name__ == "__main__":
    w = Writer()
    result = w.write_article("Cheap eats in Lisbon")
    if not result.get("error"):
        print(f"\nTitle: {result['seo_title']}")
        print(f"Slug: {result['slug']}")
        print(f"Focus: {result['focus_keyword']}")
        print(f"Tags: {', '.join(result['tags'])}")
        print(f"\nHTML Preview (first 500 chars):\n{result['html'][:500]}")
    else:
        print("Failed to generate article.")
