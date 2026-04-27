import os
from dotenv import load_dotenv

print("=== DEBUGGING ENVIRONMENT ===")
print(f"Current Directory: {os.getcwd()}")

env_path = os.path.join(os.getcwd(), ".env")

if os.path.exists(env_path):
    print(f"[OK] Found .env file at: {env_path}")
    
    # Read manually
    try:
        with open(env_path, "r") as f:
            content = f.read()
            print("\n--- .env Content Start ---")
            for line in content.splitlines():
                if "API_KEY" in line:
                    if "=" in line:
                        key, val = line.split("=", 1)
                        print(f"{key}= {val[:5]}... (Redacted)")
                    else:
                        print(f"Line format error: {line}")
                elif "WP_" in line:
                    print(line[:10] + "...")
            print("--- .env Content End ---\n")
    except Exception as e:
        print(f"[!] Could not read .env: {e}")

else:
    print(f"[!] ERROR: .env file NOT found in {os.getcwd()}")
    print("Files in directory:")
    for f in os.listdir(os.getcwd()):
        print(f" - {f}")

# Try loading
load_dotenv()
api_key = os.getenv("PERPLEXITY_API_KEY")

if api_key:
    print(f"\n[SUCCESS] Loaded Key: {api_key[:5]}...")
else:
    print("\n[FAIL] load_dotenv() did not find 'PERPLEXITY_API_KEY'.")

# Non-interactive exit
print("\n[DONE] Check complete.")
