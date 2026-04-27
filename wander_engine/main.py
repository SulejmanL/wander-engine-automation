from writer import Writer
from writer import Writer
from publisher import Publisher
import sys

def main():
    print("=========================================")
    print("   WANDERCHEAP ENGINE - PYTHON EDITION   ")
    print("=========================================")
    
    # 1. Get Input
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input("Enter Topic (e.g. 'Cheap eats in Lisbon'): ")
    
    if not topic:
        print("No topic provided. Exiting.")
        return

    # 2. Write (Perplexity handles research)
    w = Writer()
    article_html = w.write_article(topic)
    print("\n--- Research & Writing Complete ---\n")
    
    if "Error" in article_html and len(article_html) < 200:
        print("Writing failed. Check API Keys.")
        return

    # 4. Publish
    pub = Publisher()
    draft_link = pub.publish_draft(topic, article_html)
    
    if draft_link:
        print(f"\n[SUCCESS] Article is ready for review: {draft_link}")
    else:
        print("\n[FAIL] Article was generated but not uploaded.")
        # Save locally as backup
        filename = f"{topic.replace(' ', '_')}.html"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(article_html)
        print(f"Saved locally to {filename}")

if __name__ == "__main__":
    main()
