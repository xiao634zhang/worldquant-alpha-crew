import sys
sys.path.insert(0, '.')

from tools.web_scraper import EastmoneyScraper
import json

scraper = EastmoneyScraper()
print("Testing Playwright crawler...")

reports = scraper.get_report_list(page=1, limit=5, use_selenium=True)
print(f"Got {len(reports)} reports")

if reports:
    print("\nFirst report:")
    print(json.dumps(reports[0], ensure_ascii=False, indent=2))
else:
    print("No reports found")

print("\nTest completed!")