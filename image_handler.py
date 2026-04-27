import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()


class ImageHandler:
    """
    Handles image sourcing and upload for WanderCheap articles.
    Supports: Unsplash (free API) for real photos, local files.
    """

    def __init__(self):
        self.unsplash_key = os.getenv("UNSPLASH_ACCESS_KEY", "")
        self.wp_site = os.getenv("WP_SITE_URL", "https://wandercheap.com")
        self.wp_user = os.getenv("WP_USER")
        self.wp_pass = os.getenv("WP_PASSWORD")

    # ── Unsplash Free Photos ────────────────────────────────────

    def search_unsplash(self, query, count=1, orientation="landscape"):
        """Search Unsplash for free travel photos. Returns list of image URLs."""
        if not self.unsplash_key:
            print("[!] UNSPLASH_ACCESS_KEY not set — skipping image search.")
            return []

        try:
            r = requests.get(
                "https://api.unsplash.com/search/photos",
                params={
                    "query": query,
                    "per_page": count,
                    "orientation": orientation,
                    "content_filter": "high",
                },
                headers={"Authorization": f"Client-ID {self.unsplash_key}"}
            )
            if r.status_code == 200:
                results = r.json().get("results", [])
                images = []
                for img in results:
                    images.append({
                        "url": img["urls"]["regular"],
                        "download_url": img["links"]["download_location"],
                        "alt": img.get("alt_description", query),
                        "credit": f"Photo by {img['user']['name']} on Unsplash",
                        "credit_url": img["user"]["links"]["html"],
                    })
                return images
            else:
                print(f"[!] Unsplash error: {r.status_code}")
                return []
        except Exception as e:
            print(f"[!] Unsplash error: {e}")
            return []

    def download_image(self, url, save_path):
        """Download an image from a URL to a local path."""
        try:
            r = requests.get(url, stream=True, timeout=30)
            if r.status_code == 200:
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                with open(save_path, "wb") as f:
                    for chunk in r.iter_content(8192):
                        f.write(chunk)
                print(f"[+] Downloaded: {save_path}")
                return save_path
            else:
                print(f"[!] Download failed: {r.status_code}")
                return None
        except Exception as e:
            print(f"[!] Download error: {e}")
            return None

    def upload_to_wp(self, image_path, alt_text="", caption=""):
        """Upload a local image to WordPress media library. Returns media ID."""
        if not self.wp_user or not self.wp_pass:
            print("[!] WP credentials not set.")
            return None
        if not os.path.exists(image_path):
            print(f"[!] File not found: {image_path}")
            return None

        filename = os.path.basename(image_path)
        ext = os.path.splitext(filename)[1].lower()
        mime_map = {
            ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".png": "image/png", ".webp": "image/webp",
        }

        token = base64.b64encode(f"{self.wp_user}:{self.wp_pass}".encode()).decode()

        try:
            with open(image_path, "rb") as img:
                headers = {
                    "Authorization": f"Basic {token}",
                    "Content-Disposition": f"attachment; filename={filename}",
                    "Content-Type": mime_map.get(ext, "image/jpeg"),
                }
                r = requests.post(
                    f"{self.wp_site}/wp-json/wp/v2/media",
                    headers=headers,
                    data=img.read()
                )
                if r.status_code == 201:
                    media_id = r.json()["id"]
                    print(f"[+] Uploaded to WP: {filename} (ID: {media_id})")

                    # Update alt text and caption
                    if alt_text or caption:
                        update_data = {}
                        if alt_text:
                            update_data["alt_text"] = alt_text
                        if caption:
                            update_data["caption"] = caption
                        requests.post(
                            f"{self.wp_site}/wp-json/wp/v2/media/{media_id}",
                            headers={
                                "Authorization": f"Basic {token}",
                                "Content-Type": "application/json",
                            },
                            json=update_data
                        )
                    return media_id
                else:
                    print(f"[!] WP upload failed: {r.status_code} - {r.text[:200]}")
                    return None
        except Exception as e:
            print(f"[!] Upload error: {e}")
            return None

    # ── Full Pipeline ───────────────────────────────────────────

    def get_featured_image(self, topic, temp_dir="temp_images"):
        """
        Search Unsplash for a topic-related image, download it, and upload to WP.
        Returns (media_id, local_path) or (None, None).
        """
        print(f"[*] Searching for featured image: {topic}...")
        images = self.search_unsplash(f"{topic} travel", count=1)
        if not images:
            print("[!] No images found.")
            return None, None

        img = images[0]
        safe_name = topic.lower().replace(" ", "-")[:40]
        local_path = os.path.join(temp_dir, f"{safe_name}-featured.jpg")

        downloaded = self.download_image(img["url"], local_path)
        if not downloaded:
            return None, None

        media_id = self.upload_to_wp(
            downloaded,
            alt_text=img["alt"],
            caption=img["credit"]
        )

        # Trigger Unsplash download tracking (required by their API terms)
        if self.unsplash_key and img.get("download_url"):
            try:
                requests.get(
                    img["download_url"],
                    headers={"Authorization": f"Client-ID {self.unsplash_key}"}
                )
            except Exception:
                pass

        return media_id, downloaded


if __name__ == "__main__":
    handler = ImageHandler()
    images = handler.search_unsplash("budget travel Southeast Asia")
    for img in images:
        print(f"  {img['alt']}: {img['url'][:80]}...")
        print(f"  Credit: {img['credit']}")
