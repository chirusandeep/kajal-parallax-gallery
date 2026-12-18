#!/usr/bin/env python3
"""
Kajal Aggarwal Gallery Sync Script
Crawls kajalaggarwalfan.in/Gallery and updates the website
Run this every 24 hours via cron or launchd
"""

import requests
import json
import re
from html.parser import HTMLParser
from datetime import datetime
import os

class ImageExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            attrs_dict = dict(attrs)
            src = attrs_dict.get('src', '') or attrs_dict.get('data-src', '') or attrs_dict.get('data-lazy-src', '')
            if src:
                self.images.append({
                    'src': src,
                    'alt': attrs_dict.get('alt', ''),
                })

def crawl_gallery():
    """Crawl the gallery via AJAX endpoint"""
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'X-Requested-With': 'XMLHttpRequest',
    })

    ajax_url = 'https://kajalaggarwalfan.in/Home/getmore'
    all_images = []
    last_count = 24
    max_batches = 50

    print(f"[{datetime.now()}] Starting gallery sync...")

    for batch in range(max_batches):
        try:
            resp = None
            for attempt in range(2):  # retry once: datacenter IPs get flaky first hits
                resp = session.post(ajax_url, data={'last_count': str(last_count)}, timeout=20)
                resp.raise_for_status()
                break

            parser = ImageExtractor()
            parser.feed(resp.text)

            if not parser.images:
                break

            new_images = []
            for img in parser.images:
                src = img['src']
                # Clean escaped quotes and slashes (e.g. '\"https:\/\/...\"')
                src = src.replace('\\"', '').replace('\\/', '/').strip()
                if src.startswith('//'):
                    src = 'https:' + src
                elif src.startswith('/'):
                    src = 'https://kajalaggarwalfan.in' + src

                if not any(x in src.lower() for x in ['.jpg', '.jpeg', '.png', '.webp', '.gif']):
                    continue

                new_images.append({
                    'src': src,
                    'alt': img['alt'],
                })

            if not new_images:
                break

            all_images.extend(new_images)
            last_count += len(new_images)

        except Exception as e:
            print(f"Error in batch {batch + 1}: {e}")
            break

    # Remove duplicates
    seen = set()
    unique_images = []
    for img in all_images:
        if img['src'] not in seen:
            seen.add(img['src'])
            unique_images.append(img)

    # Fallback: some networks get an empty AJAX response; scrape the public
    # gallery page instead so the sync still refreshes the image list.
    if not unique_images:
        print("AJAX crawl empty; falling back to /Gallery page")
        try:
            resp = session.get('https://kajalaggarwalfan.in/Gallery', timeout=20)
            resp.raise_for_status()
            parser = ImageExtractor()
            parser.feed(resp.text)
            fallback_seen = set()
            for img in parser.images:
                src = img['src'].replace('\\"', '').replace('\\/', '/').strip()
                if src.startswith('//'):
                    src = 'https:' + src
                elif src.startswith('/'):
                    src = 'https://kajalaggarwalfan.in' + src
                if not any(x in src.lower() for x in ['.jpg', '.jpeg', '.png', '.webp', '.gif']):
                    continue
                if src not in fallback_seen:
                    fallback_seen.add(src)
                    unique_images.append({'src': src, 'alt': img['alt']})
        except Exception as e:
            print(f"Gallery fallback failed: {e}")

    print(f"Found {len(unique_images)} unique images")
    return unique_images

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def update_website(images):
    """Update the website HTML with new images"""
    website_path = os.path.join(BASE_DIR, 'index.html')

    # Read current HTML
    with open(website_path, 'r') as f:
        html_content = f.read()

    # Generate new JavaScript array
    js_array = "const allGalleryImages = [\n"
    for img in images:
        url = img['src']
        js_array += f"  '{url}',\n"
    js_array += "];"

    # Replace the array in HTML
    pattern = r'const allGalleryImages = \[[\s\S]*?\];'
    replacement = js_array

    new_html = re.sub(pattern, replacement, html_content, flags=re.DOTALL)

    # Write updated HTML
    with open(website_path, 'w') as f:
        f.write(new_html)

    print(f"Website updated with {len(images)} images")

def main():
    """Main sync function"""
    try:
        # Crawl gallery
        images = crawl_gallery()

        if len(images) == 0:
            print("No images found, skipping update")
            return

        # Update website
        update_website(images)

        # Save backup
        backup_path = os.path.join(BASE_DIR, f'backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
        with open(backup_path, 'w') as f:
            json.dump({
                'sync_date': datetime.now().isoformat(),
                'total_images': len(images),
                'images': images
            }, f, indent=2)

        print(f"Backup saved to: {backup_path}")
        print("Sync complete!")

    except Exception as e:
        print(f"Sync failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()