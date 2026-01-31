"""
Example usage of the enhanced web crawler with various configurations
"""

from crawler_engine import WebCrawler, CrawlerConfig

# Example 1: Full-featured crawling (all enhancements enabled)
print("=" * 60)
print("Example 1: Full-Featured Crawling")
print("=" * 60)

config = CrawlerConfig()  # All features enabled by default
crawler = WebCrawler(config=config)

result = crawler.crawl_website('https://www.python.org')

print(f"\nURL: {result['url']}")
print(f"Status: {result['status']}")
print(f"Detected Language: {result.get('detected_language', 'N/A')} (confidence: {result.get('language_confidence', 0):.2f})")
print(f"Detected Industry: {result.get('detected_industry', 'N/A')} (confidence: {result.get('industry_confidence', 0):.2f})")
print(f"Company Size: {result.get('company_size', 'N/A')}")
print(f"Founding Year: {result.get('founding_year', 'N/A')}")
print(f"Business Hours: {result.get('business_hours', 'N/A')}")
print(f"Data Quality: {result.get('data_quality_grade', 'N/A')} ({result.get('completeness_score', 0)}/100)")
print(f"Emails: {len(result.get('emails', []))}")
print(f"Phones: {len(result.get('phones', []))}")
print(f"Messaging Apps: {list(result.get('messaging_apps', {}).keys())}")
print(f"Video Call Links: {list(result.get('video_call_links', {}).keys())}")
print(f"Contact Forms: {len(result.get('contact_forms', []))}")
print(f"Schema.org Data: {len(result.get('schema_org_data', []))} items")
print(f"OpenGraph Data: {len(result.get('opengraph_data', {}))} fields")

# Example 2: Minimal configuration (fast crawling)
print("\n" + "=" * 60)
print("Example 2: Minimal Configuration (Fast)")
print("=" * 60)

config = CrawlerConfig()
minimal_config = config.get_minimal_config()
crawler = WebCrawler(config=minimal_config)

result = crawler.crawl_website('https://www.python.org')

print(f"\nURL: {result['url']}")
print(f"Status: {result['status']}")
print(f"Emails: {len(result.get('emails', []))}")
print(f"Phones: {len(result.get('phones', []))}")
print("(Advanced features disabled for speed)")

# Example 3: Lead generation configuration
print("\n" + "=" * 60)
print("Example 3: Lead Generation Focus")
print("=" * 60)

config = CrawlerConfig()
lead_config = config.get_lead_generation_config()
crawler = WebCrawler(config=lead_config)

result = crawler.crawl_website('https://www.python.org')

print(f"\nURL: {result['url']}")
print(f"Status: {result['status']}")
print(f"Emails: {result.get('emails', [])}")
print(f"Phones: {result.get('phones', [])}")
print(f"Business Hours: {result.get('business_hours', 'N/A')}")
print(f"Messaging Apps: {result.get('messaging_apps', {})}")
print(f"Company Size: {result.get('company_size', 'N/A')}")

# Example 4: Research/Analysis configuration
print("\n" + "=" * 60)
print("Example 4: Research & Analysis Focus")
print("=" * 60)

config = CrawlerConfig()
research_config = config.get_research_config()
crawler = WebCrawler(config=research_config)

result = crawler.crawl_website('https://www.python.org')

print(f"\nURL: {result['url']}")
print(f"Status: {result['status']}")
print(f"Detected Language: {result.get('detected_language', 'N/A')}")
print(f"Detected Industry: {result.get('detected_industry', 'N/A')}")
print(f"Company Size: {result.get('company_size', 'N/A')}")
print(f"Founding Year: {result.get('founding_year', 'N/A')}")
print(f"Schema.org Data: {len(result.get('schema_org_data', []))} items")
print(f"OpenGraph Data: {result.get('opengraph_data', {})}")

# Example 5: Custom configuration
print("\n" + "=" * 60)
print("Example 5: Custom Configuration")
print("=" * 60)

config = CrawlerConfig()
# Enable only specific features
config.extract_messaging_apps = True
config.extract_business_hours = True
config.detect_industry = True
config.score_data_quality = True
# Disable others
config.validate_emails = False
config.validate_phones = False
config.extract_schema_org = False
config.detect_language = False

crawler = WebCrawler(config=config)

result = crawler.crawl_website('https://www.python.org')

print(f"\nURL: {result['url']}")
print(f"Status: {result['status']}")
print(f"Detected Industry: {result.get('detected_industry', 'N/A')}")
print(f"Business Hours: {result.get('business_hours', 'N/A')}")
print(f"Messaging Apps: {result.get('messaging_apps', {})}")
print(f"Data Quality: {result.get('data_quality_grade', 'N/A')}")

print("\n" + "=" * 60)
print("Examples Complete!")
print("=" * 60)
