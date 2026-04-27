#!/usr/bin/env python3
"""
WanderCheap Engine — Budget Travel Article Pipeline
Usage:
    python main.py --topic "Cheap eats in Lisbon"
    python main.py --batch topics.txt --category "Food & Drink"
    python main.py --topic "Bangkok on a budget" --publish --category "Destinations"
"""

import argparse
import sys
import os
import json
import datetime

from writer import Writer
from publisher import Publisher
from image_handler import ImageHandler


def generate_and_publish(topic, writer, publisher, image_handler,
                         category="Destinations", status="draft",
                         with_images=True, existing_articles=None):
    """Full pipeline: write → image → publish for a single topic."""

    print(f"\n{'='*50}")
    print(f"  TOPIC: {topic}")
    print(f"{'='*50}\n")

    # 1. Write the article
    article = writer.write_article(
        topic,
        category=category,
        existing_articles=existing_articles
    )

    if article.get("error"):
        print(f"[FAIL] Could not generate article for: {topic}")
        return None

    print(f"[OK] Article: {article.get('seo_title', topic)}")
    print(f"     Slug: {article.get('slug')}")
    print(f"     Focus Keyword: {article.get('focus_keyword')}")
    print(f"     Tags: {', '.join(article.get('tags', []))}")

    # 2. Get featured image
    featured_image_path = None
    if with_images:
        search_query = article.get("focus_keyword", topic)
        media_id, local_path = image_handler.get_featured_image(search_query)
        if local_path:
            featured_image_path = local_path

    # 3. Publish
    result = publisher.publish_article(
        article_data=article,
        category=category,
        status=status,
        featured_image_path=featured_image_path
    )

    if result:
        print(f"[SUCCESS] {result['status'].upper()}: {result['link']}")
    else:
        # Save locally as backup
        safe_name = topic.replace(" ", "_").replace("/", "-")[:50]
        backup_file = f"backup_{safe_name}.html"
        with open(backup_file, "w", encoding="utf-8") as f:
            f.write(article.get("html", ""))
        print(f"[BACKUP] Saved locally: {backup_file}")

    return result


def main():
    parser = argparse.ArgumentParser(
        description="WanderCheap Engine — Generate & publish budget travel articles",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --topic "Southeast Asia on $30/Day"
  python main.py --batch topics.txt --category "Budget Tips" --publish
  python main.py --topic "Cheap flights 2026" --no-images
        """
    )
    parser.add_argument("--topic", "-t", type=str, help="Single article topic")
    parser.add_argument("--batch", "-b", type=str,
                        help="Path to a text file with one topic per line")
    parser.add_argument("--category", "-c", type=str, default="Destinations",
                        choices=["Destinations", "Budget Tips", "Digital Nomad",
                                 "Food & Drink", "Flights & Transport"],
                        help="Article category (default: Destinations)")
    parser.add_argument("--publish", action="store_true",
                        help="Publish immediately (default: draft)")
    parser.add_argument("--no-images", action="store_true",
                        help="Skip featured image generation")
    parser.add_argument("--list-posts", action="store_true",
                        help="List existing posts on the site")

    args = parser.parse_args()

    print("=" * 50)
    print("  WANDERCHEAP ENGINE v2.0")
    print("=" * 50)

    writer = Writer()
    publisher = Publisher()
    image_handler = ImageHandler()
    status = "publish" if args.publish else "draft"

    # List posts mode
    if args.list_posts:
        articles = publisher.get_existing_articles()
        print(f"\n[*] Found {len(articles)} articles:\n")
        for a in articles:
            print(f"  [{a['id']}] {a['title']}")
            print(f"       {a['url']}\n")
        return

    # Get existing articles for internal linking
    existing = publisher.get_existing_articles()

    # Single topic mode
    if args.topic:
        result = generate_and_publish(
            args.topic, writer, publisher, image_handler,
            category=args.category, status=status,
            with_images=not args.no_images,
            existing_articles=existing
        )
        return

    # Batch mode
    if args.batch:
        if not os.path.exists(args.batch):
            print(f"[!] File not found: {args.batch}")
            sys.exit(1)

        with open(args.batch, "r", encoding="utf-8") as f:
            topics = [line.strip() for line in f if line.strip()
                      and not line.startswith("#")]

        print(f"\n[*] Batch mode: {len(topics)} topics from {args.batch}\n")

        results = {"success": [], "failed": []}
        for i, topic in enumerate(topics, 1):
            print(f"\n[{i}/{len(topics)}] Processing...")
            result = generate_and_publish(
                topic, writer, publisher, image_handler,
                category=args.category, status=status,
                with_images=not args.no_images,
                existing_articles=existing
            )
            if result:
                results["success"].append(topic)
                # Update existing articles list for internal linking
                existing.append({
                    "title": topic,
                    "url": result["link"],
                    "id": result["id"]
                })
            else:
                results["failed"].append(topic)

        # Summary
        print(f"\n{'='*50}")
        print(f"  BATCH COMPLETE")
        print(f"{'='*50}")
        print(f"  [OK] Success: {len(results['success'])}")
        print(f"  [!!] Failed:  {len(results['failed'])}")
        if results["failed"]:
            print(f"\n  Failed topics:")
            for t in results["failed"]:
                print(f"    - {t}")
        return

    # Interactive mode (no args)
    topic = input("\nEnter topic (e.g. 'Cheap eats in Lisbon'): ").strip()
    if not topic:
        print("No topic provided. Exiting.")
        return

    generate_and_publish(
        topic, writer, publisher, image_handler,
        category=args.category, status=status,
        with_images=not args.no_images,
        existing_articles=existing
    )


if __name__ == "__main__":
    main()
