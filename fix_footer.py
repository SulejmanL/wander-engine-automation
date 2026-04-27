"""Fix footer and differentiate duplicate descriptions."""
import os
import requests
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path)

API = "https://wandercheap.com/wp-json/wp/v2"
AUTH = (os.getenv("WP_USER"), os.getenv("WP_PASSWORD"))

# Test auth
r0 = requests.get(f"{API}/users/me", auth=AUTH, timeout=10)
print(f"Auth: {r0.status_code} - {r0.json().get('name', '')}")

# === 1. Fix duplicate descriptions on homepage ===
print("\n[1] Fixing duplicate descriptions on homepage...")
r1 = requests.get(f"{API}/pages/1281", params={"context": "edit"}, auth=AUTH, timeout=30)
raw = r1.json().get("content", {}).get("raw", "")
print(f"    Raw length: {len(raw)}")

old_desc = "Discover incredible budget-friendly destinations around the world. Our detailed guides help you maximize every dollar of your travel budget."
count = raw.count(old_desc)
print(f"    '{old_desc[:50]}...' appears {count} times")

if count >= 2:
    # Replace only the second occurrence
    first_pos = raw.find(old_desc)
    second_pos = raw.find(old_desc, first_pos + len(old_desc))
    if second_pos > 0:
        new_desc = "Find the cheapest flights and secret booking tricks that most travelers miss. Our deal alerts and route hacks save you up to 70% on airfare."
        raw = raw[:second_pos] + raw[second_pos:].replace(old_desc, new_desc, 1)
        r2 = requests.post(f"{API}/pages/1281", json={"content": raw}, auth=AUTH, timeout=30)
        print(f"    Update: {r2.status_code}")
else:
    print("    [~] No duplicate found, checking for the description in JSON attrs...")
    # The description might be stored in JSON block attributes
    import re
    # Look for the tempHeadingDesc attribute
    matches = list(re.finditer(r'"tempHeadingDesc"\s*:\s*"([^"]*budget[^"]*)"', raw, re.IGNORECASE))
    print(f"    Found {len(matches)} tempHeadingDesc with 'budget'")
    for m in matches:
        print(f"    - pos {m.start()}: {m.group(1)[:80]}")

# === 2. Fix footer ===
# Footer in Astra is typically stored as a widget or in the Customizer, not in page content
# Let's check if there's a footer widget we can update
print("\n[2] Checking footer/widgets...")

# Check widget areas
r3 = requests.get(f"{API}/widgets", auth=AUTH, timeout=10)
if r3.status_code == 200:
    widgets = r3.json()
    print(f"    Found {len(widgets)} widgets")
    for w in widgets:
        rendered = w.get("rendered", "")
        wid = w.get("id", "")
        sidebar = w.get("sidebar", "")
        if "123 Fifth" in rendered or "example.com" in rendered or "800-123-456" in rendered:
            print(f"    [!] Placeholder found in widget: {wid} (sidebar: {sidebar})")
            print(f"        Content preview: {rendered[:200]}")
else:
    print(f"    Widgets endpoint: {r3.status_code}")
    # Try sidebars
    r4 = requests.get(f"{API.replace('/wp/v2', '')}/wp/v2/sidebars", auth=AUTH, timeout=10)
    print(f"    Sidebars endpoint: {r4.status_code}")
    if r4.status_code == 200:
        for s in r4.json():
            print(f"    Sidebar: {s.get('id')} - {s.get('name')}")

# Check if footer is a global template/pattern (FSE)
r5 = requests.get(f"{API}/template-parts", auth=AUTH, timeout=10)
print(f"\n    Template parts: {r5.status_code}")
if r5.status_code == 200:
    for tp in r5.json():
        print(f"    - {tp.get('slug')} ({tp.get('area')})")

# The footer is likely in Astra's customizer settings stored in theme_mods
# We can't easily change that via REST API -- it's in wp_options
# Let's try the standard options endpoint
r6 = requests.get(f"{API}/settings", auth=AUTH, timeout=10)
if r6.status_code == 200:
    settings = r6.json()
    for k, v in settings.items():
        if isinstance(v, str) and ("123 Fifth" in v or "example.com" in v or "800-123-456" in v):
            print(f"    [!] Found in settings: {k} = {v[:100]}")

print("\n[DONE]")
