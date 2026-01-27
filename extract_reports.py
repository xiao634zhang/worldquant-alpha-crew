import sys
sys.path.insert(0, '.')
from tools.web_scraper import EastmoneyScraper
import json

scraper = EastmoneyScraper()
html = open('eastmoney_html.html', 'r', encoding='utf-8').read()
reports = scraper._extract_initdata_from_html(html, limit=100)

with open('test_reports.json', 'w', encoding='utf-8') as f:
    json.dump(reports, f, ensure_ascii=False, indent=2)

print(f'Saved {len(reports)} reports to test_reports.json')
