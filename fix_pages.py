"""
Fix WanderCheap homepage and contact page:
Replace all Latin text with English, update contact details.
"""
import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

WP_URL = os.getenv("WP_SITE_URL", "https://wandercheap.com").rstrip("/")
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")
API = f"{WP_URL}/wp-json/wp/v2"
AUTH = (WP_USER, WP_PASSWORD)


def get_page_raw(page_id):
    r = requests.get(f"{API}/pages/{page_id}", params={"context": "edit"}, auth=AUTH, timeout=30)
    if r.status_code == 200:
        return r.json().get("content", {}).get("raw", "")
    return ""


def update_page(page_id, content):
    r = requests.post(f"{API}/pages/{page_id}", json={"content": content}, auth=AUTH, timeout=30)
    return r.status_code == 200


def fix_homepage():
    print("\n[=] FIXING HOMEPAGE (ID: 1281)")
    print("-" * 50)
    raw = get_page_raw(1281)
    if not raw:
        print("  [!] Could not get content")
        return

    # Exact replacements based on extracted text
    replacements = [
        # Testimonial quote (with u0022)
        (
            'u0022Fuerat aestu carentem habentia spectent tonitrua mutastis locavit liberioris.u0022',
            'u0022This site changed how I travel. I saved over $2,000 on my first trip using their budget tips!u0022'
        ),
        # Section: Upcoming Events -> Featured Guides
        ('Upcoming Events', 'Featured Guides'),
        # Section: Everest Camp Trek -> Budget Destinations
        ('Everest Camp Trek', 'Budget Destinations'),
        # Feature description 1
        (
            'Fuerat aestu carentem habentia spectent tonitrua mutastis locavit liberioris inistra possedit.',
            'Discover incredible budget-friendly destinations around the world. Our detailed guides help you maximize every dollar of your travel budget.'
        ),
        # Section: Walking Holidays -> Cheap Flight Deals
        ('Walking Holidays', 'Cheap Flight Deals'),
        # Feature description 2 (same latin text, already replaced above, but let's double check)
        # Explore the World section
        ('Explore The World', 'Explore the World on a Budget'),
        # About paragraph
        (
            'Diremit mundi mare undae nunc mixtam tanto sibi. Nubes unda concordi. Fert his. Recessit mentes praecipites locum caligine sui egens erat. Silvas caeli regna nunc mixtam tanto.',
            'We help thousands of travelers explore the world without emptying their wallets. From $30/day backpacking in Southeast Asia to hidden gems across Europe, our expert guides cover everything you need to travel smart and save big.'
        ),
        # Upcoming Tours section
        ('Upcoming Tours &amp; Destination', 'Popular Destinations &amp; Guides'),
        # Long Latin paragraph
        (
            'Fuerat aestu carentem habentia spectent tonitrua mutastis locavit liberioris. Sinistra possedit litora ut nabataeaque. Setucant coepyterunt perveniunt animal! Concordi aurea nabataeaque seductaque constaque cepit sublime flexi nullus.',
            'Whether you dream of island-hopping through Southeast Asia, exploring ancient European cities, or chasing Northern Lights on a budget -- we have got you covered. Our guides are written by real travelers who have been there, done that, and kept the receipts to prove you can do it for less.'
        ),
        # Testimonial author names
        ('Adam Sendler', 'Sarah M., Backpacker'),
        ('Josh Starter', 'Mark T., Digital Nomad'),
        ('Mila Jenar', 'Ana K., Solo Traveler'),
    ]

    changes = 0
    for old, new in replacements:
        if old in raw:
            raw = raw.replace(old, new)
            changes += 1
            print(f"  [+] Replaced: {old[:50]}...")

    if changes > 0:
        if update_page(1281, raw):
            print(f"\n  [OK] Homepage updated ({changes} replacements)")
        else:
            print("  [!] Failed to update")
    else:
        print("  [~] No changes needed")


def fix_contact_page():
    print("\n[=] FIXING CONTACT PAGE (ID: 9)")
    print("-" * 50)
    raw = get_page_raw(9)
    if not raw:
        print("  [!] Could not get content")
        return

    replacements = [
        # Address
        ('123 Fifth Avenue, NY 10160, New York, USA', 'Hrizantema 4, Belgrade, Serbia'),
        ('123 Fifth Avenue', 'Hrizantema 4'),
        ('NY 10160, New York, USA', 'Belgrade, Serbia'),
        ('New York, USA', 'Belgrade, Serbia'),
        ('New York', 'Belgrade'),
        # Phone (if present)
        ('+1 212 736 2727', '+381 64 000 0000'),
        # Email
        ('contact@starter.starter', 'hello@wandercheap.com'),
        ('hello@starter.starter', 'hello@wandercheap.com'),
        ('info@starter.starter', 'hello@wandercheap.com'),
        ('email@starter.starter', 'hello@wandercheap.com'),
        # Any Latin text
        (
            'Fuerat aestu carentem habentia spectent tonitrua mutastis locavit liberioris inistra possedit.',
            'Have questions about budget travel, partnerships, or just want to say hi? We would love to hear from you!'
        ),
    ]

    changes = 0
    for old, new in replacements:
        if old in raw:
            raw = raw.replace(old, new)
            changes += 1
            print(f"  [+] Replaced: {old[:50]}...")

    if changes > 0:
        if update_page(9, raw):
            print(f"\n  [OK] Contact page updated ({changes} replacements)")
        else:
            print("  [!] Failed to update")
    else:
        print("  [~] No changes needed")


if __name__ == "__main__":
    print("=" * 60)
    print("  WanderCheap Page Fixer")
    print("=" * 60)
    fix_homepage()
    fix_contact_page()
    print("\n" + "=" * 60)
    print("  DONE!")
    print("=" * 60)
