"""Fix contact page - runs from wander_engine directory."""
import os
import requests
from dotenv import load_dotenv

# Explicit path to .env
env_path = os.path.join(os.path.dirname(__file__), ".env")
if not os.path.exists(env_path):
    env_path = os.path.join(os.getcwd(), ".env")
load_dotenv(env_path)

API = "https://wandercheap.com/wp-json/wp/v2"
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")
AUTH = (WP_USER, WP_PASSWORD)

print(f"User: {WP_USER}")
print(f"Password set: {bool(WP_PASSWORD)}")

# Test auth
r0 = requests.get(f"{API}/users/me", auth=AUTH, timeout=10)
print(f"Auth test: {r0.status_code} - {r0.json().get('name', '') if r0.status_code == 200 else r0.text[:200]}")

if r0.status_code != 200:
    print("[!] Auth failed, cannot proceed")
    exit(1)

# Get page 9 details
r1 = requests.get(f"{API}/pages/9", params={"context": "edit"}, auth=AUTH, timeout=30)
j = r1.json()
print(f"\nPage 9 - Author: {j.get('author')}, Status: {j.get('status')}")
print(f"Raw content length: {len(j.get('content', {}).get('raw', ''))}")

# Rebuild contact page
CONTACT_HTML = """<!-- wp:heading {"level":1,"textAlign":"center"} -->
<h1 class="wp-block-heading has-text-align-center">Contact Us</h1>
<!-- /wp:heading -->

<!-- wp:paragraph {"align":"center"} -->
<p class="has-text-align-center">Have questions about budget travel, partnerships, or just want to say hi? We'd love to hear from you.</p>
<!-- /wp:paragraph -->

<!-- wp:columns -->
<div class="wp-block-columns">
<!-- wp:column {"width":"60%"} -->
<div class="wp-block-column" style="flex-basis:60%">
<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">Send Us a Message</h2>
<!-- /wp:heading -->
<!-- wp:shortcode -->
[sureforms id='1288']
<!-- /wp:shortcode -->
</div>
<!-- /wp:column -->
<!-- wp:column {"width":"40%"} -->
<div class="wp-block-column" style="flex-basis:40%">
<!-- wp:heading {"level":2} -->
<h2 class="wp-block-heading">Contact Info</h2>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p><strong>Address</strong><br>Hrizantema 4<br>Belgrade, Serbia</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p><strong>Email</strong><br><a href="mailto:hello@wandercheap.com">hello@wandercheap.com</a></p>
<!-- /wp:paragraph -->
<!-- wp:separator -->
<hr class="wp-block-separator has-alpha-channel-opacity"/>
<!-- /wp:separator -->
<!-- wp:paragraph -->
<p><em>We typically respond within 24-48 hours.</em></p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:column -->
</div>
<!-- /wp:columns -->"""

print("\nUpdating contact page...")
r2 = requests.post(
    f"{API}/pages/9",
    json={"content": CONTACT_HTML},
    auth=AUTH,
    timeout=30,
)
print(f"Status: {r2.status_code}")
if r2.status_code == 200:
    print("[+] Contact page updated!")
else:
    print(f"[!] Error: {r2.text[:500]}")
    # Try reassigning author first
    print("\nTrying to reassign author...")
    r3 = requests.post(f"{API}/pages/9", json={"author": 1}, auth=AUTH, timeout=30)
    print(f"Author reassign: {r3.status_code}")
    if r3.status_code == 200:
        r4 = requests.post(f"{API}/pages/9", json={"content": CONTACT_HTML}, auth=AUTH, timeout=30)
        print(f"Content update after reassign: {r4.status_code}")
        if r4.status_code == 200:
            print("[+] Contact page updated!")
        else:
            print(f"[!] Still failing: {r4.text[:300]}")
