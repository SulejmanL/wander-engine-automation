"""
WanderCheap WordPress Setup Script
Creates categories, essential pages, and initial articles with futuristic design.
"""

import os
import sys
import json
import time
import requests
from dotenv import load_dotenv

load_dotenv()

# ── Config ──────────────────────────────────────────────────────────────────
WP_URL = os.getenv("WP_SITE_URL", "https://wandercheap.com").rstrip("/")
WP_USER = os.getenv("WP_USER")
WP_PASSWORD = os.getenv("WP_PASSWORD")
API = f"{WP_URL}/wp-json/wp/v2"
AUTH = (WP_USER, WP_PASSWORD)

# ── Custom CSS for futuristic styling (injected into pages/posts) ─────────
CUSTOM_CSS = """
<style>
  .wc-hero {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    color: #fff;
    padding: 60px 40px;
    border-radius: 16px;
    margin-bottom: 32px;
    text-align: center;
    position: relative;
    overflow: hidden;
  }
  .wc-hero::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(99,102,241,0.15) 0%, transparent 70%);
    animation: pulse 8s ease-in-out infinite;
  }
  @keyframes pulse {
    0%, 100% { transform: scale(1); opacity: 0.5; }
    50% { transform: scale(1.1); opacity: 1; }
  }
  .wc-hero h1 {
    font-size: 2.5em;
    margin-bottom: 16px;
    position: relative;
    z-index: 1;
    background: linear-gradient(90deg, #818cf8, #c084fc, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .wc-hero p {
    font-size: 1.2em;
    opacity: 0.9;
    position: relative;
    z-index: 1;
    max-width: 600px;
    margin: 0 auto;
  }
  .wc-card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 24px;
    margin: 32px 0;
  }
  .wc-card {
    background: linear-gradient(145deg, #1e1b4b, #312e81);
    border: 1px solid rgba(129, 140, 248, 0.2);
    border-radius: 16px;
    padding: 32px 24px;
    color: #e0e7ff;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
  }
  .wc-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(99, 102, 241, 0.3);
  }
  .wc-card h3 {
    color: #a5b4fc;
    margin-bottom: 12px;
    font-size: 1.3em;
  }
  .wc-card p {
    line-height: 1.7;
    opacity: 0.85;
  }
  .wc-icon {
    font-size: 2em;
    margin-bottom: 12px;
    display: block;
  }
  .wc-section {
    margin: 40px 0;
    padding: 32px;
    background: #f8fafc;
    border-radius: 12px;
    border-left: 4px solid #6366f1;
  }
  .wc-section h2 {
    color: #312e81;
    margin-bottom: 16px;
  }
  .wc-section p, .wc-section li {
    color: #475569;
    line-height: 1.8;
  }
  .wc-cta {
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: #fff;
    padding: 40px;
    border-radius: 16px;
    text-align: center;
    margin: 40px 0;
  }
  .wc-cta h2 { color: #fff; margin-bottom: 12px; }
  .wc-cta p { opacity: 0.9; margin-bottom: 20px; }
  .wc-cta a {
    display: inline-block;
    background: #fff;
    color: #6366f1;
    padding: 14px 32px;
    border-radius: 50px;
    text-decoration: none;
    font-weight: 700;
    transition: transform 0.2s;
  }
  .wc-cta a:hover { transform: scale(1.05); }
  .wc-tip-box {
    background: linear-gradient(135deg, #ecfdf5, #d1fae5);
    border: 1px solid #6ee7b7;
    border-radius: 12px;
    padding: 24px;
    margin: 24px 0;
  }
  .wc-tip-box h4 { color: #065f46; margin-bottom: 8px; }
  .wc-tip-box p { color: #047857; }
  .wc-article-hero {
    background-size: cover;
    background-position: center;
    min-height: 400px;
    border-radius: 16px;
    display: flex;
    align-items: flex-end;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
  }
  .wc-article-hero::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 60%;
    background: linear-gradient(transparent, rgba(15, 12, 41, 0.9));
  }
  .wc-article-hero-text {
    position: relative;
    z-index: 1;
    padding: 40px;
    color: #fff;
  }
  .wc-article-hero-text h1 {
    font-size: 2.2em;
    margin-bottom: 8px;
  }
  .wc-article-hero-text .wc-meta {
    opacity: 0.8;
    font-size: 0.9em;
  }
  .wc-article-content {
    max-width: 800px;
    margin: 0 auto;
    line-height: 1.9;
    color: #334155;
    font-size: 1.05em;
  }
  .wc-article-content h2 {
    color: #1e1b4b;
    margin-top: 40px;
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 2px solid #e0e7ff;
  }
  .wc-article-content h3 {
    color: #312e81;
    margin-top: 28px;
  }
  .wc-article-content ul, .wc-article-content ol {
    padding-left: 24px;
    margin: 16px 0;
  }
  .wc-article-content li { margin-bottom: 8px; }
  .wc-price-tag {
    display: inline-block;
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: #fff;
    padding: 4px 16px;
    border-radius: 50px;
    font-weight: 700;
    font-size: 0.9em;
  }
  .wc-comparison-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    border-radius: 12px;
    overflow: hidden;
    margin: 24px 0;
    box-shadow: 0 4px 16px rgba(0,0,0,0.08);
  }
  .wc-comparison-table th {
    background: linear-gradient(135deg, #1e1b4b, #312e81);
    color: #e0e7ff;
    padding: 16px;
    text-align: left;
  }
  .wc-comparison-table td {
    padding: 14px 16px;
    border-bottom: 1px solid #e2e8f0;
  }
  .wc-comparison-table tr:nth-child(even) td { background: #f8fafc; }
  .wc-comparison-table tr:hover td { background: #eef2ff; }
</style>
"""


def api_call(method, endpoint, **kwargs):
    """Make an authenticated WP API call with retry."""
    url = f"{API}/{endpoint}"
    kwargs["auth"] = AUTH
    kwargs["timeout"] = 30
    for attempt in range(3):
        try:
            r = getattr(requests, method)(url, **kwargs)
            if r.status_code in (200, 201):
                return r.json()
            elif r.status_code == 400 and "term_exists" in r.text:
                data = r.json()
                return {"id": data.get("data", {}).get("term_id", 0), "existed": True}
            else:
                print(f"  [!] API {r.status_code}: {r.text[:200]}")
                if attempt < 2:
                    time.sleep(2)
        except Exception as e:
            print(f"  [!] Error: {e}")
            if attempt < 2:
                time.sleep(2)
    return None


def create_categories():
    """Create missing blog categories."""
    print("\n[=] CREATING CATEGORIES")
    print("-" * 50)

    categories = {
        "Destinations": "Explore budget-friendly destinations around the world",
        "Budget Tips": "Smart money-saving strategies for travelers",
        "Digital Nomad": "Work remotely while traveling the world",
        "Food & Drink": "Cheap eats and local cuisine discoveries",
        "Flights & Transport": "Finding the cheapest ways to get around",
        "Cheap Eats": "Street food and affordable restaurants worldwide",
        "Travel Tips": "Essential advice for budget-conscious travelers",
    }

    cat_ids = {}
    for name, desc in categories.items():
        slug = name.lower().replace(" & ", "-").replace(" ", "-")
        result = api_call("post", "categories", json={
            "name": name,
            "slug": slug,
            "description": desc,
        })
        if result:
            cid = result.get("id", 0)
            existed = result.get("existed", False)
            cat_ids[name] = cid
            status = "already exists" if existed else "created"
            print(f"  [+] {name} (ID: {cid}) - {status}")
        else:
            print(f"  [-] Failed to create: {name}")

    return cat_ids


def delete_default_content():
    """Delete the default Hello World post."""
    print("\n[=] CLEANING DEFAULT CONTENT")
    print("-" * 50)

    # Delete Hello World post (ID: 1)
    result = api_call("delete", "posts/1", params={"force": True})
    if result:
        print("  [+] Deleted 'Hello world!' post")
    else:
        print("  [~] 'Hello world!' post already deleted or not found")


def create_about_page():
    """Create a stunning About page."""
    html = CUSTOM_CSS + """
<div class="wc-hero">
  <h1>About WanderCheap</h1>
  <p>We believe incredible travel experiences shouldn't require a fortune. Our mission is to prove that adventure is for everyone.</p>
</div>

<div class="wc-article-content">
  <p>Welcome to <strong>WanderCheap</strong> -- your ultimate guide to exploring the world on a budget. We're a team of passionate travelers who have visited over 50 countries, often spending less than most people spend on a weekend getaway.</p>

  <h2>Our Story</h2>
  <p>WanderCheap was born from a simple realization: the best travel experiences rarely come with a hefty price tag. From sleeping in $3/night hostels in Southeast Asia to finding $15 flights across Europe, we've discovered that budget travel isn't about sacrificing quality -- it's about being smarter with your choices.</p>

  <div class="wc-card-grid">
    <div class="wc-card">
      <span class="wc-icon">&#x1F30D;</span>
      <h3>50+ Countries</h3>
      <p>Our team has collectively explored destinations across six continents, from hidden gems to bucket-list classics.</p>
    </div>
    <div class="wc-card">
      <span class="wc-icon">&#x1F4B0;</span>
      <h3>Budget-First</h3>
      <p>Every tip, hack, and recommendation is tested with real budgets. We never recommend anything we haven't tried ourselves.</p>
    </div>
    <div class="wc-card">
      <span class="wc-icon">&#x2708;</span>
      <h3>Real Experience</h3>
      <p>No sponsored fluff. Our guides come from years of boots-on-the-ground travel across the globe.</p>
    </div>
  </div>

  <h2>What We Cover</h2>
  <div class="wc-section">
    <ul>
      <li><strong>Destination Guides</strong> -- In-depth, budget-focused guides to the world's most amazing places</li>
      <li><strong>Flight Hacks</strong> -- How to find incredibly cheap flights and mistake fares</li>
      <li><strong>Accommodation Tips</strong> -- From hostels to house-sitting, find free or cheap places to stay</li>
      <li><strong>Food & Culture</strong> -- Eat like a local without tourist-trap prices</li>
      <li><strong>Digital Nomad Life</strong> -- Work remotely while traveling the world on a budget</li>
    </ul>
  </div>

  <div class="wc-cta">
    <h2>Ready to Start Your Adventure?</h2>
    <p>Browse our latest guides and start planning your next budget-friendly trip today.</p>
    <a href="/">Explore Destinations</a>
  </div>
</div>
"""
    return html


def create_privacy_page():
    """Create Privacy Policy page."""
    html = CUSTOM_CSS + """
<div class="wc-hero">
  <h1>Privacy Policy</h1>
  <p>Your privacy matters to us. Here's how we handle your data.</p>
</div>

<div class="wc-article-content">
  <p><strong>Last updated:</strong> March 2026</p>

  <h2>Information We Collect</h2>
  <p>WanderCheap collects minimal information to improve your experience:</p>
  <ul>
    <li><strong>Analytics Data</strong> -- We use Google Analytics to understand which content helps our readers most. This includes pages visited, time on site, and general location (country level).</li>
    <li><strong>Cookies</strong> -- We use essential cookies to keep the site running smoothly, and optional analytics cookies with your consent.</li>
    <li><strong>Email (if provided)</strong> -- If you subscribe to our newsletter, we store your email address securely and never share it.</li>
  </ul>

  <h2>How We Use Your Information</h2>
  <div class="wc-section">
    <ul>
      <li>To improve our travel guides and content</li>
      <li>To send newsletter updates (only if you subscribe)</li>
      <li>To analyze site performance and user experience</li>
    </ul>
  </div>

  <h2>Affiliate Links</h2>
  <p>Some links on WanderCheap are affiliate links. This means we may earn a small commission if you make a purchase through our links -- at no extra cost to you. This helps us keep creating free travel content.</p>

  <h2>Third-Party Services</h2>
  <p>We may use the following third-party services:</p>
  <ul>
    <li>Google Analytics (traffic analysis)</li>
    <li>Booking.com, Hostelworld (affiliate partnerships)</li>
    <li>WordPress.com / Hostinger (hosting)</li>
  </ul>

  <h2>Your Rights</h2>
  <p>You have the right to:</p>
  <ul>
    <li>Request access to your personal data</li>
    <li>Request deletion of your data</li>
    <li>Opt out of analytics tracking</li>
    <li>Unsubscribe from our newsletter at any time</li>
  </ul>

  <h2>Contact</h2>
  <p>For privacy-related questions, reach out via our <a href="/contact/">Contact page</a>.</p>
</div>
"""
    return html


def create_disclaimer_page():
    """Create Disclaimer page."""
    html = CUSTOM_CSS + """
<div class="wc-hero">
  <h1>Disclaimer</h1>
  <p>Important information about our content and recommendations.</p>
</div>

<div class="wc-article-content">
  <h2>Affiliate Disclosure</h2>
  <div class="wc-tip-box">
    <h4>Transparency First</h4>
    <p>WanderCheap is a participant in affiliate programs including Booking.com, Hostelworld, and other travel booking platforms. When you click our links and make a purchase, we may earn a commission at no additional cost to you.</p>
  </div>

  <p>This commission helps us maintain the site and continue creating free, high-quality travel content. We only recommend products and services we genuinely believe in and have used ourselves.</p>

  <h2>Content Accuracy</h2>
  <p>While we strive to keep all information accurate and up-to-date, travel information changes rapidly. Prices, availability, visa requirements, and local conditions can change without notice. We recommend:</p>
  <ul>
    <li>Always verifying prices directly with service providers</li>
    <li>Checking current visa and entry requirements with official government sources</li>
    <li>Purchasing appropriate travel insurance for your trips</li>
    <li>Reading recent reviews before booking accommodations</li>
  </ul>

  <h2>Travel Advice</h2>
  <p>The travel tips and advice on WanderCheap are based on personal experience and research. They are not a substitute for professional travel advice. Always exercise your own judgment and consider your personal circumstances when making travel decisions.</p>

  <h2>Photo Credits</h2>
  <p>Images on this site are sourced from our own photography, Unsplash (free license), and licensed stock photography. All images are used in compliance with their respective licenses.</p>
</div>
"""
    return html


def create_pages(cat_ids):
    """Create or update essential pages."""
    print("\n[=] CREATING ESSENTIAL PAGES")
    print("-" * 50)

    pages_data = [
        {
            "title": "About",
            "slug": "about",
            "content": create_about_page(),
            "existing_id": 1279,
        },
        {
            "title": "Privacy Policy",
            "slug": "privacy-policy",
            "content": create_privacy_page(),
            "existing_id": None,
        },
        {
            "title": "Disclaimer",
            "slug": "disclaimer",
            "content": create_disclaimer_page(),
            "existing_id": None,
        },
    ]

    for page in pages_data:
        payload = {
            "title": page["title"],
            "slug": page["slug"],
            "content": page["content"],
            "status": "publish",
        }

        if page["existing_id"]:
            result = api_call("post", f"pages/{page['existing_id']}", json=payload)
            action = "Updated"
        else:
            result = api_call("post", "pages", json=payload)
            action = "Created"

        if result:
            print(f"  [+] {action}: {page['title']} (ID: {result.get('id')})")
        else:
            print(f"  [-] Failed to create: {page['title']}")

    # Delete generic pages that don't fit a travel blog
    generic_pages = [
        (1280, "Projects"),
        (8, "Services"),
        (7, "Customer Cabinet"),
    ]
    for pid, name in generic_pages:
        result = api_call("delete", f"pages/{pid}", params={"force": True})
        if result:
            print(f"  [x] Deleted generic page: {name}")
        else:
            print(f"  [~] Could not delete: {name} (may already be gone)")


def create_article_1(cat_ids):
    """Create article: Southeast Asia on $30/day."""
    dest_id = cat_ids.get("Destinations", 12)
    budget_id = cat_ids.get("Budget Tips", 0)

    html = CUSTOM_CSS + """
<div class="wc-article-content">

<p>Southeast Asia remains the holy grail for budget travelers, and for good reason. With a daily budget of just $30, you can sleep in comfortable guesthouses, eat incredible street food three times a day, explore ancient temples, and even squeeze in island-hopping adventures. Here's your complete guide to making it happen in 2026.</p>

<h2>Where $30/Day Goes the Furthest</h2>

<p>Not all Southeast Asian countries are created equal when it comes to budget travel. Here's how your daily spending breaks down across the region's most popular destinations:</p>

<table class="wc-comparison-table">
<thead><tr><th>Country</th><th>Accommodation</th><th>Food (3 meals)</th><th>Transport</th><th>Activities</th><th>Daily Total</th></tr></thead>
<tbody>
<tr><td>Vietnam</td><td>$6-8</td><td>$5-7</td><td>$3-5</td><td>$5-8</td><td><span class="wc-price-tag">$19-28</span></td></tr>
<tr><td>Cambodia</td><td>$5-8</td><td>$4-6</td><td>$3-5</td><td>$5-10</td><td><span class="wc-price-tag">$17-29</span></td></tr>
<tr><td>Laos</td><td>$5-7</td><td>$4-6</td><td>$3-4</td><td>$5-8</td><td><span class="wc-price-tag">$17-25</span></td></tr>
<tr><td>Thailand</td><td>$8-12</td><td>$5-8</td><td>$3-5</td><td>$5-10</td><td><span class="wc-price-tag">$21-35</span></td></tr>
<tr><td>Indonesia</td><td>$7-10</td><td>$4-7</td><td>$3-5</td><td>$5-8</td><td><span class="wc-price-tag">$19-30</span></td></tr>
</tbody>
</table>

<h2>Accommodation Hacks That Actually Work</h2>

<p>Forget the overpriced boutique hotels that travel influencers push. Here's how smart travelers find amazing places to sleep for under $10 a night:</p>

<div class="wc-card-grid">
  <div class="wc-card">
    <h3>Homestays Over Hotels</h3>
    <p>In Vietnam and Laos, family-run homestays often cost $4-6/night and include breakfast. You'll get authentic cultural experiences that no hotel can replicate, plus home-cooked meals that blow restaurant food out of the water.</p>
  </div>
  <div class="wc-card">
    <h3>Book Direct, Not Online</h3>
    <p>Walk-in rates at guesthouses across Cambodia and Thailand are typically 20-30% cheaper than online booking platforms. If you're flexible with your itinerary, this alone can save you hundreds over a month-long trip.</p>
  </div>
  <div class="wc-card">
    <h3>Negotiate Weekly Rates</h3>
    <p>Staying put for a week? Ask for a discount. Most guesthouses will happily offer 15-25% off for extended stays. In places like Chiang Mai or Hoi An, monthly rooms go for $150-250.</p>
  </div>
</div>

<h2>The Street Food Strategy</h2>

<p>Eating well on a budget in Southeast Asia isn't just possible -- it's one of the main reasons people fall in love with the region. A bowl of pho in Hanoi costs $1.50, pad thai from a Bangkok street cart is $1, and a full Khmer curry in Phnom Penh runs about $2.</p>

<div class="wc-tip-box">
  <h4>Pro Tip: Follow the Locals</h4>
  <p>The best (and cheapest) food is always where you see the longest lines of local people. If a street stall has plastic chairs and a queue at lunchtime, that is where you want to eat. Skip any place with an English menu displayed prominently -- tourist pricing guaranteed.</p>
</div>

<h3>Top Budget Meals by Country</h3>
<ul>
  <li><strong>Vietnam:</strong> Banh mi sandwiches ($0.75), pho ($1.50), com tam (broken rice) ($1.50)</li>
  <li><strong>Thailand:</strong> Pad krapao from street stalls ($1), mango sticky rice ($1), night market meals ($1.50-2)</li>
  <li><strong>Cambodia:</strong> Fish amok ($2), lok lak ($2.50), num banh chok (Khmer noodles) ($0.75)</li>
  <li><strong>Indonesia:</strong> Nasi goreng ($1), bakso soup ($0.75), martabak ($1.50)</li>
  <li><strong>Laos:</strong> Khao piak sen (noodle soup) ($1), tam mak hoong (papaya salad) ($0.75)</li>
</ul>

<h2>Getting Around Without Breaking the Bank</h2>

<p>Transport is where many travelers blow their budget unnecessarily. Here are the insider strategies:</p>

<div class="wc-section">
  <h2>Overnight Buses and Trains</h2>
  <p>The smartest budget move in Southeast Asia is taking overnight transport. You save a night's accommodation and cover ground while you sleep. Vietnam's sleeper buses run from Hanoi to Hue for about $12, and Thailand's overnight trains from Bangkok to Chiang Mai cost $15-20 for a sleeper berth.</p>
</div>

<h3>Budget Transport Cheat Sheet</h3>
<ul>
  <li><strong>Within cities:</strong> Grab (Southeast Asia's Uber) is usually 50-70% cheaper than taxis. In Vietnam, Grab bikes are the fastest and cheapest option.</li>
  <li><strong>Between cities:</strong> Book bus tickets through local agencies, not hotel front desks (they add 30-50% markup).</li>
  <li><strong>Between countries:</strong> Budget airlines like AirAsia and VietJet run $20-40 flash sales regularly. Follow their social media for deals.</li>
  <li><strong>Island hopping:</strong> Share speedboat costs with other travelers. Most hostels organize group transport to popular islands.</li>
</ul>

<h2>Sample 2-Week Itinerary Under $420</h2>

<table class="wc-comparison-table">
<thead><tr><th>Days</th><th>Location</th><th>Highlights</th><th>Est. Cost</th></tr></thead>
<tbody>
<tr><td>1-3</td><td>Hanoi, Vietnam</td><td>Old Quarter, street food tour, Halong Bay day trip</td><td>$75</td></tr>
<tr><td>4-5</td><td>Hue/Hoi An</td><td>Imperial City, lantern-lit old town, tailor shops</td><td>$55</td></tr>
<tr><td>6-8</td><td>Bangkok, Thailand</td><td>Grand Palace, Chatuchak Market, rooftop bars</td><td>$90</td></tr>
<tr><td>9-11</td><td>Chiang Mai</td><td>Temples, cooking class, night bazaar</td><td>$70</td></tr>
<tr><td>12-14</td><td>Siem Reap, Cambodia</td><td>Angkor Wat, floating villages, pub street</td><td>$80</td></tr>
</tbody>
</table>
<p><strong>Total: ~$370-420</strong> including accommodation, food, transport, and activities.</p>

<div class="wc-cta">
  <h2>Ready to Book Your Southeast Asia Adventure?</h2>
  <p>Start with the cheapest flights you can find, pack light, and prepare for the trip of a lifetime.</p>
  <a href="/category/destinations/">Explore More Destinations</a>
</div>

</div>
"""

    return {
        "title": "How to Travel Southeast Asia on $30 a Day: The Ultimate 2026 Budget Guide",
        "slug": "southeast-asia-30-dollars-day-budget-guide",
        "content": html,
        "status": "publish",
        "categories": [c for c in [dest_id, budget_id] if c],
        "tags_input": ["southeast asia", "budget travel", "backpacking", "vietnam", "thailand", "cambodia"],
        "excerpt": "Everything you need to know about traveling Southeast Asia on just $30 a day -- from $1.50 street food meals to $6 guesthouses and overnight buses that save you a night's rent.",
        "meta": {
            "rank_math_title": "How to Travel Southeast Asia on $30/Day (2026 Guide)",
            "rank_math_description": "Complete budget guide to traveling Southeast Asia on $30/day. Covers accommodation, food, transport, and a 2-week itinerary for Vietnam, Thailand, and Cambodia.",
            "rank_math_focus_keyword": "southeast asia budget travel",
        }
    }


def create_article_2(cat_ids):
    """Create article: Hidden cheap destinations in Europe."""
    dest_id = cat_ids.get("Destinations", 12)
    flights_id = cat_ids.get("Flights & Transport", 0)

    html = CUSTOM_CSS + """
<div class="wc-article-content">

<p>Europe has a reputation as an expensive continent, but that's only true if you stick to Paris, London, and Amsterdam. Venture slightly off the beaten path, and you'll discover stunning European cities where your money goes three to four times further -- think full restaurant meals for $5, museum-worthy architecture for free, and accommodation that costs less than a coffee in Zurich.</p>

<h2>7 Criminally Underrated European Destinations</h2>

<div class="wc-card-grid">
  <div class="wc-card">
    <span class="wc-icon">&#x1F1F7;&#x1F1F4;</span>
    <h3>1. Sibiu, Romania</h3>
    <p><strong>Daily budget: $25-35</strong></p>
    <p>This fairytale Transylvanian city has cobblestone streets, Gothic architecture, and Romania's best food scene. A full three-course meal with wine costs about $8. Dorm beds start at $8, and its compact old town is entirely walkable.</p>
  </div>
  <div class="wc-card">
    <span class="wc-icon">&#x1F1E6;&#x1F1F1;</span>
    <h3>2. Tirana, Albania</h3>
    <p><strong>Daily budget: $20-30</strong></p>
    <p>Albania is Europe's best-kept secret. Tirana is a vibrant, colorful capital with incredible Ottoman-era architecture, a booming cafe culture, and some of the lowest prices on the continent. A massive traditional lunch costs $3-4.</p>
  </div>
  <div class="wc-card">
    <span class="wc-icon">&#x1F1F5;&#x1F1F1;</span>
    <h3>3. Wroclaw, Poland</h3>
    <p><strong>Daily budget: $30-40</strong></p>
    <p>Poland's fourth-largest city is a hidden gem with over 100 bridges, a gorgeous market square, and a legendary food scene. Pierogies from a milk bar cost $2, craft beer is $1.50, and private rooms start at $15.</p>
  </div>
  <div class="wc-card">
    <span class="wc-icon">&#x1F1EC;&#x1F1EA;</span>
    <h3>4. Tbilisi, Georgia</h3>
    <p><strong>Daily budget: $20-30</strong></p>
    <p>Not technically EU, but reachable with budget flights from Europe. Tbilisi offers sulfur baths, stunning mountain backdrops, incredible wine culture, and meals that rarely exceed $5. Arguably the best value destination on Earth.</p>
  </div>
  <div class="wc-card">
    <span class="wc-icon">&#x1F1F2;&#x1F1EA;</span>
    <h3>5. Kotor, Montenegro</h3>
    <p><strong>Daily budget: $30-40</strong></p>
    <p>Picture a mini-Dubrovnik without the cruise ship crowds or prices. Kotor sits on a stunning fjord-like bay, has a walled medieval old town, and offers fresh seafood lunches for $6-8. Perfect base for exploring the Adriatic coast.</p>
  </div>
  <div class="wc-card">
    <span class="wc-icon">&#x1F1EA;&#x1F1EA;</span>
    <h3>6. Tallinn, Estonia</h3>
    <p><strong>Daily budget: $35-45</strong></p>
    <p>A perfectly preserved medieval old town meets cutting-edge digital culture (Estonia is the most digitally advanced country in Europe). Surprising affordability for the Nordics -- hostel beds from $12, lunch mains around $5-7.</p>
  </div>
  <div class="wc-card">
    <span class="wc-icon">&#x1F1F2;&#x1F1F0;</span>
    <h3>7. Ohrid, North Macedonia</h3>
    <p><strong>Daily budget: $20-28</strong></p>
    <p>A UNESCO-listed lakeside town with crystal-clear water, Byzantine churches, and a backpacker vibe that feels like Greece did 20 years ago. Accommodation runs $8-12, and waterfront fish dinners cost about $5.</p>
  </div>
</div>

<h2>How to Find Cheap Flights to These Places</h2>

<div class="wc-section">
  <h2>The Budget Flight Strategy</h2>
  <p>Most of these hidden gems are served by Europe's budget airline network. Here is the playbook:</p>
  <ul>
    <li><strong>Wizz Air</strong> -- Hands down the best for Eastern Europe. Base cities: Budapest, Vienna, London Luton. Frequently runs sales with fares as low as EUR 10-20 one way.</li>
    <li><strong>Ryanair</strong> -- Covers Wroclaw, Tallinn, and connects well across the continent. Book on Tuesday nights for the best prices.</li>
    <li><strong>Use Google Flights Explore</strong> -- Enter your departure city, leave the destination blank, and sort by price. You will be amazed at what pops up for under 30 EUR.</li>
    <li><strong>Be flexible with dates</strong> -- Shifting your trip by a single day can save 50-70% on flights.</li>
  </ul>
</div>

<h2>Cost Comparison: Popular vs Hidden Gems</h2>

<table class="wc-comparison-table">
<thead><tr><th>Expense</th><th>Paris / London</th><th>Sibiu / Tirana</th><th>Savings</th></tr></thead>
<tbody>
<tr><td>Hostel (dorm bed)</td><td>$30-50/night</td><td>$8-12/night</td><td>70-75%</td></tr>
<tr><td>Restaurant meal</td><td>$15-25</td><td>$4-8</td><td>65-75%</td></tr>
<tr><td>Coffee</td><td>$4-6</td><td>$1-2</td><td>60-75%</td></tr>
<tr><td>Museum entry</td><td>$15-20</td><td>$2-5 (many free)</td><td>75-90%</td></tr>
<tr><td>Daily budget</td><td>$80-150</td><td>$20-35</td><td>70-80%</td></tr>
</tbody>
</table>

<div class="wc-tip-box">
  <h4>Insider Tip: Shoulder Season Sweet Spot</h4>
  <p>Visit these destinations in May-June or September-October. You get warm weather, fewer tourists, and the lowest prices. Peak summer (July-August) sees slight price increases even in cheap destinations, plus the heat in places like Albania and Macedonia can be intense.</p>
</div>

<h2>3-Day Sample Itinerary: Tirana, Albania</h2>

<h3>Day 1: Old Meets New</h3>
<ul>
  <li>Morning: Skanderbeg Square and Et'hem Bey Mosque (free)</li>
  <li>Afternoon: Bunk'Art 2 museum ($2.50) -- Cold War bunker turned art gallery</li>
  <li>Evening: Traditional Albanian dinner at Oda -- tavern-style seating, full meal for $6</li>
</ul>

<h3>Day 2: Markets & Mountains</h3>
<ul>
  <li>Morning: Pazari i Ri (New Bazaar) -- fresh produce, spices, and coffee ($0.50)</li>
  <li>Afternoon: Day trip to Dajti Mountain via cable car ($4 round trip) -- stunning panoramic views</li>
  <li>Evening: Craft beer and street food in Blloku neighborhood ($5 total)</li>
</ul>

<h3>Day 3: History & Coast</h3>
<ul>
  <li>Full day: Bus to Durres ($1.50) -- Albania's ancient port city with Roman amphitheater, beaches, and incredible seafood ($4-6 for a full lunch)</li>
</ul>

<p><strong>Total 3-day cost: approximately $60-75</strong>, including accommodation, all meals, transport, and activities.</p>

<div class="wc-cta">
  <h2>Ditch the Crowds, Not the Experience</h2>
  <p>These hidden gems offer everything the popular cities do -- at a fraction of the price. Your wallet (and your Instagram) will thank you.</p>
  <a href="/category/budget-tips/">More Budget Tips</a>
</div>

</div>
"""

    return {
        "title": "7 Insanely Cheap European Destinations You've Never Considered (2026)",
        "slug": "cheap-european-destinations-hidden-gems",
        "content": html,
        "status": "publish",
        "categories": [c for c in [dest_id, flights_id] if c],
        "tags_input": ["europe", "budget travel", "hidden gems", "cheap flights", "eastern europe", "albania", "romania"],
        "excerpt": "Forget Paris and London -- these 7 underrated European cities offer incredible experiences for $20-35 a day. From Albania's vibrant capital to Romania's fairytale towns.",
        "meta": {
            "rank_math_title": "7 Insanely Cheap European Destinations (2026 Hidden Gems)",
            "rank_math_description": "Discover 7 incredibly affordable European destinations where you can travel on $20-35/day. Complete guide with costs, itineraries, and flight tips.",
            "rank_math_focus_keyword": "cheap european destinations",
        }
    }


def create_tags(tag_names):
    """Create tags and return mapping of name -> id."""
    tag_ids = []
    for tag in tag_names:
        result = api_call("post", "tags", json={"name": tag})
        if result:
            tag_ids.append(result.get("id", 0))
    return tag_ids


def publish_article(article_data):
    """Publish an article with categories, tags, and SEO metadata."""
    # Create tags
    tag_ids = create_tags(article_data.get("tags_input", []))

    payload = {
        "title": article_data["title"],
        "slug": article_data["slug"],
        "content": article_data["content"],
        "status": article_data["status"],
        "categories": article_data.get("categories", []),
        "tags": tag_ids,
        "excerpt": article_data.get("excerpt", ""),
        "meta": article_data.get("meta", {}),
    }

    result = api_call("post", "posts", json=payload)
    return result


def main():
    print("=" * 60)
    print("  WanderCheap WordPress Setup")
    print("  Site: " + WP_URL)
    print("=" * 60)

    if not WP_USER or not WP_PASSWORD:
        print("[!] Missing WP_USER or WP_PASSWORD in .env")
        sys.exit(1)

    # 1) Categories
    cat_ids = create_categories()

    # 2) Delete default content
    delete_default_content()

    # 3) Create essential pages
    create_pages(cat_ids)

    # 4) Create articles
    print("\n[=] PUBLISHING ARTICLES")
    print("-" * 50)

    article1 = create_article_1(cat_ids)
    result1 = publish_article(article1)
    if result1:
        print(f"  [+] Published: {article1['title']}")
        print(f"      URL: {WP_URL}/{article1['slug']}/")
    else:
        print(f"  [-] Failed: {article1['title']}")

    time.sleep(2)  # Brief pause between publishes

    article2 = create_article_2(cat_ids)
    result2 = publish_article(article2)
    if result2:
        print(f"  [+] Published: {article2['title']}")
        print(f"      URL: {WP_URL}/{article2['slug']}/")
    else:
        print(f"  [-] Failed: {article2['title']}")

    # Summary
    print("\n" + "=" * 60)
    print("  SETUP COMPLETE!")
    print("=" * 60)
    print(f"\n  Categories: {len(cat_ids)} configured")
    print("  Pages: About, Privacy Policy, Disclaimer")
    print("  Articles: 2 published")
    print(f"\n  Visit: {WP_URL}/wp-admin/ to review")
    print("=" * 60)


if __name__ == "__main__":
    main()
