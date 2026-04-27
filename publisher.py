import requests
import base64
import os
import json
import datetime
from dotenv import load_dotenv

load_dotenv()


class Publisher:
    def __init__(self):
        self.site_url = os.getenv("WP_SITE_URL", "https://wandercheap.com")
        self.api_base = f"{self.site_url}/wp-json/wp/v2"
        self.user = os.getenv("WP_USER")
        self.password = os.getenv("WP_PASSWORD")
        self.affiliate_hotel = os.getenv("AFFILIATE_HOTEL", "https://booking.com/your-id")
        self.affiliate_tour = os.getenv("AFFILIATE_TOUR", "https://viator.com/your-id")

        # Cache for categories/tags
        self._categories = None
        self._tags = None

    @property
    def auth_headers(self):
        token = base64.b64encode(f"{self.user}:{self.password}".encode()).decode()
        return {
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json"
        }

    def _upload_headers(self):
        token = base64.b64encode(f"{self.user}:{self.password}".encode()).decode()
        return {
            "Authorization": f"Basic {token}",
        }

    # ── Categories ──────────────────────────────────────────────

    CATEGORY_MAP = {
        "Destinations": "destinations",
        "Budget Tips": "budget-tips",
        "Digital Nomad": "digital-nomad",
        "Food & Drink": "food-and-drink",
        "Flights & Transport": "flights-and-transport",
    }

    def get_or_create_category(self, name):
        """Get category ID by name, create if it doesn't exist."""
        slug = self.CATEGORY_MAP.get(name, name.lower().replace(" ", "-"))

        # Check existing
        try:
            r = requests.get(
                f"{self.api_base}/categories",
                params={"slug": slug},
                headers=self.auth_headers
            )
            if r.status_code == 200 and r.json():
                cat_id = r.json()[0]["id"]
                print(f"[+] Category found: {name} (ID: {cat_id})")
                return cat_id
        except Exception:
            pass

        # Create new
        try:
            r = requests.post(
                f"{self.api_base}/categories",
                headers=self.auth_headers,
                json={"name": name, "slug": slug}
            )
            if r.status_code == 201:
                cat_id = r.json()["id"]
                print(f"[+] Category created: {name} (ID: {cat_id})")
                return cat_id
        except Exception as e:
            print(f"[!] Failed to create category '{name}': {e}")

        return None

    # ── Tags ────────────────────────────────────────────────────

    def get_or_create_tags(self, tag_names):
        """Get or create multiple tags, return list of IDs."""
        tag_ids = []
        for name in tag_names:
            slug = name.lower().replace(" ", "-").replace("&", "and")
            try:
                r = requests.get(
                    f"{self.api_base}/tags",
                    params={"slug": slug},
                    headers=self.auth_headers
                )
                if r.status_code == 200 and r.json():
                    tag_ids.append(r.json()[0]["id"])
                    continue

                r = requests.post(
                    f"{self.api_base}/tags",
                    headers=self.auth_headers,
                    json={"name": name, "slug": slug}
                )
                if r.status_code == 201:
                    tag_ids.append(r.json()["id"])
            except Exception as e:
                print(f"[!] Tag error for '{name}': {e}")
        return tag_ids

    # ── Media Upload ────────────────────────────────────────────

    def upload_image(self, image_path, alt_text=""):
        """Upload an image to WP media library. Returns media ID or None."""
        if not os.path.exists(image_path):
            print(f"[!] Image not found: {image_path}")
            return None

        filename = os.path.basename(image_path)
        mime_types = {
            ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".png": "image/png", ".webp": "image/webp",
            ".gif": "image/gif"
        }
        ext = os.path.splitext(filename)[1].lower()
        mime = mime_types.get(ext, "image/jpeg")

        try:
            with open(image_path, "rb") as img:
                headers = self._upload_headers()
                headers["Content-Disposition"] = f"attachment; filename={filename}"
                headers["Content-Type"] = mime

                r = requests.post(
                    f"{self.api_base}/media",
                    headers=headers,
                    data=img.read()
                )

                if r.status_code == 201:
                    media_id = r.json()["id"]
                    print(f"[+] Image uploaded: {filename} (ID: {media_id})")

                    # Set alt text
                    if alt_text:
                        requests.post(
                            f"{self.api_base}/media/{media_id}",
                            headers=self.auth_headers,
                            json={"alt_text": alt_text}
                        )
                    return media_id
                else:
                    print(f"[!] Image upload failed: {r.status_code} - {r.text[:200]}")
                    return None
        except Exception as e:
            print(f"[!] Image upload error: {e}")
            return None

    # ── Publish Article ─────────────────────────────────────────

    def publish_article(self, article_data, category="Destinations",
                        status="draft", featured_image_path=None,
                        schedule_date=None):
        """
        Publish a full article with SEO metadata, categories, tags, and featured image.

        article_data: dict from Writer.write_article() with keys:
            html, seo_title, meta_description, slug, focus_keyword, excerpt, tags
        """
        if not self.user or not self.password:
            print("[!] Error: WP_USER or WP_PASSWORD not set in .env")
            return None

        title = article_data.get("seo_title", "Untitled")
        print(f"[*] Publishing: {title}...")

        # 1. Process affiliate links
        html = article_data.get("html", "")
        html = html.replace("#AFFILIATE_HOTEL", self.affiliate_hotel)
        html = html.replace("#AFFILIATE_TOUR", self.affiliate_tour)

        # 2. Upload featured image
        featured_media_id = None
        if featured_image_path:
            featured_media_id = self.upload_image(
                featured_image_path,
                alt_text=article_data.get("focus_keyword", title)
            )

        # 3. Get/create category
        category_ids = []
        cat_id = self.get_or_create_category(category)
        if cat_id:
            category_ids.append(cat_id)

        # 4. Get/create tags
        tag_ids = self.get_or_create_tags(article_data.get("tags", []))

        # 5. Build post payload
        post_data = {
            "title": title,
            "content": html,
            "status": status,
            "slug": article_data.get("slug", ""),
            "excerpt": article_data.get("excerpt", ""),
            "categories": category_ids,
            "tags": tag_ids,
            "date": (schedule_date or datetime.datetime.now()).isoformat(),
        }

        if featured_media_id:
            post_data["featured_media"] = featured_media_id

        # 6. Add Rank Math SEO metadata
        meta = {}
        if article_data.get("focus_keyword"):
            meta["rank_math_focus_keyword"] = article_data["focus_keyword"]
        if article_data.get("meta_description"):
            meta["rank_math_description"] = article_data["meta_description"]
        if article_data.get("seo_title"):
            meta["rank_math_title"] = article_data["seo_title"]

        if meta:
            post_data["meta"] = meta

        # 7. Send to WordPress
        try:
            r = requests.post(
                f"{self.api_base}/posts",
                headers=self.auth_headers,
                json=post_data
            )
            if r.status_code == 201:
                resp = r.json()
                link = resp.get("link", "")
                post_id = resp.get("id", "")
                print(f"[+] Success! Post ID: {post_id} | Status: {status}")
                print(f"    Link: {link}")
                return {"link": link, "id": post_id, "status": status}
            else:
                print(f"[!] Upload Failed: {r.status_code}")
                try:
                    error_detail = r.json().get("message", r.text[:300])
                    print(f"    Detail: {error_detail}")
                except Exception:
                    print(f"    Response: {r.text[:300]}")
                return None
        except Exception as e:
            print(f"[!] Connection Error: {e}")
            return None

    # ── List Existing Posts ──────────────────────────────────────

    def get_existing_articles(self, count=20):
        """Fetch existing posts for internal linking."""
        try:
            r = requests.get(
                f"{self.api_base}/posts",
                params={"per_page": count, "status": "publish,draft"},
                headers=self.auth_headers
            )
            if r.status_code == 200:
                return [
                    {"title": p["title"]["rendered"], "url": p["link"], "id": p["id"]}
                    for p in r.json()
                ]
        except Exception as e:
            print(f"[!] Error fetching posts: {e}")
        return []

    # ── Legacy Compatibility ─────────────────────────────────────

    def publish_draft(self, topic, html_content):
        """Legacy method for backward compatibility."""
        return self.publish_article(
            article_data={
                "html": html_content,
                "seo_title": topic,
                "meta_description": "",
                "slug": "",
                "focus_keyword": "",
                "excerpt": "",
                "tags": []
            },
            status="draft"
        )


if __name__ == "__main__":
    p = Publisher()
    articles = p.get_existing_articles()
    print(f"Found {len(articles)} existing articles:")
    for a in articles:
        print(f"  - {a['title']} ({a['url']})")
