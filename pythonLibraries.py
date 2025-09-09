import requests
import os
import hashlib
from urllib.parse import urlparse
import uuid

def generate_filename(url, content):
    """
    Generate a safe filename:
    - Try extracting from URL
    - Fallback: use hash of content to avoid duplicates
    """
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)

    # If no filename, generate one
    if not filename:
        filename = f"image_{uuid.uuid4().hex}.jpg"

    # Check duplicates by hashing file content
    file_hash = hashlib.md5(content).hexdigest()
    name, ext = os.path.splitext(filename)
    return f"{name}_{file_hash[:8]}{ext or '.jpg'}"


def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Allow multiple URLs separated by commas
    urls = input("Please enter one or more image URLs (comma-separated): ").split(",")

    # Ensure output directory exists
    folder = "Fetched_Images"
    os.makedirs(folder, exist_ok=True)

    for url in [u.strip() for u in urls if u.strip()]:
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            # Check headers (basic safety precautions)
            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"✗ Skipped {url} (Not an image, Content-Type={content_type})")
                continue

            # Generate safe filename
            filename = generate_filename(url, response.content)
            filepath = os.path.join(folder, filename)

            # Prevent overwriting exact duplicates
            if os.path.exists(filepath):
                print(f"⚠️ Duplicate skipped: {filename}")
                continue

            # Save image
            with open(filepath, "wb") as f:
                f.write(response.content)

            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")

        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error for {url}: {e}")
        except Exception as e:
            print(f"✗ An unexpected error occurred for {url}: {e}")

    print("\nConnection strengthened. Community enriched.")


if __name__ == "__main__":
    main()
