# Sitemap-Based URL Discovery & Multi-Language Support

## 🎯 What's New

The crawler now uses **sitemap-based URL discovery** instead of just parsing homepage links! This means:

✅ **More comprehensive** - Discovers ALL pages from sitemap.xml  
✅ **More reliable** - Uses standard XML format  
✅ **Multi-language** - Supports 10+ languages automatically  
✅ **Backward compatible** - Falls back to homepage parsing if no sitemap  
✅ **Imprint/Impressum support** - Finds legal compliance pages

## 🌍 Supported Languages

The crawler now recognizes page types in **10+ languages**:

- 🇬🇧 **English** - about, team, contact, services, imprint
- 🇪🇸 **Spanish** - sobre, equipo, contacto, servicios, aviso-legal
- 🇫🇷 **French** - à-propos, équipe, contact, services, mentions-légales
- 🇩🇪 **German** - über-uns, team, kontakt, dienstleistungen, **impressum** (legally required!)
- 🇮🇹 **Italian** - chi-siamo, squadra, contatto, servizi, note-legali
- 🇵🇹 **Portuguese** - sobre-nós, equipe, contato, serviços, aviso-legal
- 🇳🇱 **Dutch** - over-ons, team, contact, diensten, colofon
- 🇵🇱 **Polish** - o-nas, zespół, kontakt, usługi, informacje-prawne
- 🇷🇺 **Russian** - о-нас, команда, контакт, услуги
- And more!

### 📜 Imprint/Impressum Pages

**Special feature for European websites:** The crawler automatically detects imprint/impressum pages, which are legally required in many European countries (especially Germany, Austria, Switzerland).

**Why this matters:**
- Imprint pages contain official legal contact information
- Often includes company registration details, addresses, and responsible persons
- Legally required for businesses in Germany (Impressumspflicht)
- Great source for verified contact details

## 🚀 How It Works

### 1. Sitemap Discovery

The crawler automatically tries to find sitemaps in these locations:

```
1. https://example.com/sitemap.xml
2. https://example.com/sitemap_index.xml
3. https://example.com/wp-sitemap.xml (WordPress)
4. https://example.com/robots.txt (Sitemap directive)
```

### 2. URL Extraction

Once a sitemap is found:
- Parses XML to extract all URLs
- Handles sitemap indexes (sitemaps containing other sitemaps)
- Supports compressed sitemaps (.gz files)
- Categorizes URLs by page type

### 3. Multi-Language Categorization

URLs are categorized based on path patterns:

**Example - Spanish Website:**
```
https://example.es/sobre-nosotros → About page ✓
https://example.es/equipo → Team page ✓
https://example.es/contacto → Contact page ✓
https://example.es/servicios → Services page ✓
```

**Example - German Website:**
```
https://example.de/uber-uns → About page ✓
https://example.de/team → Team page ✓
https://example.de/kontakt → Contact page ✓
https://example.de/dienstleistungen → Services page ✓
```

### 4. Fallback Mechanism

If no sitemap is found, the crawler automatically falls back to the original homepage link parsing method.

## 📊 Benefits

### Before (Homepage Parsing Only)
```
✗ Limited to pages linked from homepage
✗ Misses pages not in main navigation
✗ English-only keyword matching
✗ Depends on HTML structure
```

### After (Sitemap + Multi-Language)
```
✓ Discovers ALL pages in sitemap
✓ Finds pages not in navigation
✓ Supports 10+ languages
✓ Standard XML format
✓ Falls back gracefully
```

## 💡 Usage Examples

### Example 1: English Website with Sitemap

```python
from crawler_engine import WebCrawler

crawler = WebCrawler()
result = crawler.crawl_website('https://www.example.com')

print(f"About pages: {result['about_pages']}")
print(f"Team pages: {result['team_pages']}")
print(f"Contact pages: {result['contact_pages']}")
```

**Output:**
```
INFO: Crawling: https://www.example.com
INFO:   ✓ Sitemap found: https://www.example.com/sitemap.xml
INFO:   → Extracted 127 URLs from sitemap
INFO:   → Discovered 127 total URLs from sitemap
INFO:     • About pages: 1
INFO:     • Team pages: 1
INFO:     • Contact pages: 1
INFO:     • Services pages: 3
```

### Example 2: Spanish Website

```python
result = crawler.crawl_website('https://www.ejemplo.es')
```

**Output:**
```
INFO: Crawling: https://www.ejemplo.es
INFO:   ✓ Sitemap found: https://www.ejemplo.es/sitemap.xml
INFO:   → Extracted 45 URLs from sitemap
INFO:   → Discovered 45 total URLs from sitemap
INFO:     • About pages: 1  (sobre-nosotros)
INFO:     • Team pages: 1   (equipo)
INFO:     • Contact pages: 1 (contacto)
INFO:     • Services pages: 2 (servicios)
```

### Example 3: No Sitemap (Fallback)

```python
result = crawler.crawl_website('https://www.small-site.com')
```

**Output:**
```
INFO: Crawling: https://www.small-site.com
INFO:   ✗ No sitemap found for https://www.small-site.com
INFO:   ✗ No sitemap found, using homepage link parsing
```

## 🔧 Technical Details

### SitemapParser Class

New class added to `crawler_engine.py`:

**Key Methods:**
- `discover_sitemap(base_url)` - Find sitemap location
- `parse_sitemap(sitemap_url)` - Parse XML and extract URLs
- `categorize_url(url)` - Determine page type from URL
- `categorize_urls(urls)` - Categorize list of URLs
- `discover_and_parse(base_url)` - Complete workflow

### Multi-Language Patterns

Keyword patterns are defined in `SitemapParser` class:

```python
ABOUT_PATTERNS = [
    # English
    'about', 'about-us', 'who-we-are', 'company', ...
    # Spanish
    'sobre', 'nosotros', 'quienes-somos', 'empresa', ...
    # French
    'a-propos', 'qui-sommes-nous', 'notre-histoire', ...
    # German
    'uber-uns', 'unternehmen', 'geschichte', ...
    # And more...
]
```

### Integration

Modified `WebCrawler.crawl_website()` method:

```python
# Try sitemap first
sitemap_urls = SitemapParser.discover_and_parse(url, self.session, self.timeout)

if sitemap_urls:
    # Use sitemap URLs
    result['about_pages'] = sitemap_urls.get('about', [])
    result['team_pages'] = sitemap_urls.get('team', [])
    # ...
else:
    # Fallback to homepage parsing
    result['about_pages'] = PageAnalyzer.find_about_pages(soup, url)
    # ...
```

## 📈 Performance Impact

### Sitemap Discovery
- **Faster** - Direct XML parsing vs. HTML parsing
- **More efficient** - One request to get all URLs
- **Less bandwidth** - No need to fetch multiple pages for discovery

### Multi-Language Support
- **No performance impact** - Just additional pattern matching
- **Same speed** - Pattern matching is very fast
- **Better accuracy** - More URLs correctly categorized

## 🎓 Best Practices

1. **Let sitemap discovery run first** - It's faster and more comprehensive
2. **Trust the fallback** - If no sitemap, homepage parsing still works
3. **Check the logs** - See which method was used for each site
4. **Use for international sites** - Multi-language support is automatic

## 🔍 Logging

New log messages help you understand what's happening:

**Sitemap found:**
```
INFO:   ✓ Sitemap found: https://example.com/sitemap.xml
INFO:   → Extracted 127 URLs from sitemap
INFO:   → Discovered 127 total URLs from sitemap
INFO:     • About pages: 1
INFO:     • Team pages: 1
INFO:     • Contact pages: 1
INFO:     • Services pages: 3
```

**No sitemap (fallback):**
```
INFO:   ✗ No sitemap found for https://example.com
INFO:   ✗ No sitemap found, using homepage link parsing
```

**Sitemap index:**
```
INFO:   → Sitemap index found with 5 sub-sitemaps
INFO:     → Fetching sub-sitemap: https://example.com/post-sitemap.xml
INFO:     → Fetching sub-sitemap: https://example.com/page-sitemap.xml
```

## 🌟 Summary

The new sitemap-based URL discovery with multi-language support makes the crawler:

- **More powerful** - Discovers more pages
- **More intelligent** - Understands multiple languages
- **More reliable** - Uses standard formats
- **More flexible** - Falls back gracefully
- **Backward compatible** - No breaking changes

Just use the crawler as before - the new features work automatically! 🎉
