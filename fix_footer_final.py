"""Replace placeholder footer widget with the correct one."""
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

API = "https://wandercheap.com/wp-json/wp/v2"
AUTH = (os.getenv("WP_USER"), os.getenv("WP_PASSWORD"))

print("Deleting old placeholder widget (block-7)...")
r_del = requests.delete(f"{API}/widgets/block-7", auth=AUTH)
print(f"Delete status: {r_del.status_code}")

print("\\nCreating new block widget in footer-widget-1...")
payload = {
    "sidebar": "footer-widget-1",
    "id_base": "block",
    "instance": {
        "raw": {
            "content": "<!-- wp:paragraph {"textAlign":"center"} -->\\n<p class=\"has-text-align-center\">Hrizantema 4, Belgrade, Serbia | Email: <a href=\"mailto:hello@wandercheap.com\">hello@wandercheap.com</a></p>\\n<!-- /wp:paragraph -->"
        }
    }
}

r_create = requests.post(f"{API}/widgets", json=payload, auth=AUTH)
print(f"Create status: {r_create.status_code}")
if r_create.status_code == 201:
    print("[+] Footer widget successfully updated!")
else:
    print(f"Error: {r_create.text}")
