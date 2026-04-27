"""Update footer widget with correct info."""
import os
import requests
import json
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

API = "https://wandercheap.com/wp-json/wp/v2"
AUTH = (os.getenv("WP_USER"), os.getenv("WP_PASSWORD"))

# First, get the full widget structure
r = requests.get(f"{API}/widgets/block-7", auth=AUTH, timeout=10)
w = r.json()
print("Full widget structure:")
print(json.dumps(w, indent=2))

# Try updating with 'instance' structure (for block widgets)
new_block_content = '<!-- wp:paragraph -->\n<p>Hrizantema 4, Belgrade, Serbia | Email: hello@wandercheap.com</p>\n<!-- /wp:paragraph -->'

# For block widgets, the content is in instance.content
payload = {
    "instance": {
        "content": new_block_content
    }
}

print("\n--- Trying instance.content update ---")
r2 = requests.put(f"{API}/widgets/block-7", json=payload, auth=AUTH, timeout=30)
print(f"Status: {r2.status_code}")
if r2.status_code == 200:
    rendered = r2.json().get("rendered", "")
    print(f"Rendered: {rendered[:300]}")
    if "Belgrade" in rendered:
        print("[+] Footer updated successfully!")
    else:
        print("[~] Update accepted but content unchanged, trying alternative...")
        
        # Try with the 'content' property directly
        payload2 = {
            "content": new_block_content
        }
        r3 = requests.put(f"{API}/widgets/block-7", json=payload2, auth=AUTH, timeout=30)
        print(f"\nDirect content: {r3.status_code}")
        
        # Try with the raw property
        payload3 = {
            "instance": {
                "raw": {
                    "content": new_block_content
                }
            }
        }
        r4 = requests.put(f"{API}/widgets/block-7", json=payload3, auth=AUTH, timeout=30)
        print(f"Instance.raw.content: {r4.status_code}")
        if r4.status_code == 200:
            print(f"Rendered: {r4.json().get('rendered', '')[:300]}")
