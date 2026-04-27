import requests
import base64
import os
import datetime
from dotenv import load_dotenv

load_dotenv()

class Publisher:
    def __init__(self):
        self.wp_url = "https://wandercheap.com/wp-json/wp/v2/posts"
        self.user = os.getenv("WP_USER")
        self.password = os.getenv("WP_PASSWORD") # Application Password
        self.affiliate_hotel = os.getenv("AFFILIATE_HOTEL", "https://booking.com/your-id")
        self.affiliate_tour = os.getenv("AFFILIATE_TOUR", "https://viator.com/your-id")

    def publish_draft(self, topic, html_content):
        """
        Uploads content as a draft to WordPress.
        """
        if not self.user or not self.password:
            print("[!] Error: WP_USER or WP_PASSWORD not set in .env")
            return None

        print(f"[*] Publishing draft for: {topic}...")
        
        # 1. Inject Real Affiliate Links
        final_content = html_content.replace("#AFFILIATE_HOTEL", self.affiliate_hotel)
        final_content = final_content.replace("#AFFILIATE_TOUR", self.affiliate_tour)
        
        # 2. Build Payload
        # Create Basic Auth Header
        token = base64.b64encode(f"{self.user}:{self.password}".encode()).decode()
        headers = {
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json"
        }
        
        data = {
            "title": topic,
            "content": final_content,
            "status": "draft",
            "categories": [], # You can map these later if needed
            "date": datetime.datetime.now().isoformat()
        }
        
        # 3. Send Request
        try:
            r = requests.post(self.wp_url, headers=headers, json=data)
            if r.status_code == 201:
                link = r.json().get("link")
                print(f"[+] Success! Draft created: {link}")
                return link
            else:
                print(f"[!] Upload Failed: {r.status_code} - {r.text}")
                return None
        except Exception as e:
            print(f"[!] Connection Error: {e}")
            return None

if __name__ == "__main__":
    # Test
    p = Publisher()
    # p.publish_draft("Test Post", "<p>Hello World</p>")
