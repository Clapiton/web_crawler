# Web Crawler with Configurable Enhancements

A powerful, configurable web crawler that extracts contact information, team members, and business data from websites. Features a modern web UI with user-configurable enhancement options.

> **⚠️ IMPORTANT**: All enhancement features work **WITHOUT AI** - they use pattern matching, parsing, and validation. Only the separate "Enable AI Enrichment" checkbox uses OpenAI.

---

## 🚀 Quick Start

### Installation

```bash
# Clone or download the project
cd crawler

# Install dependencies
pip install -r requirements.txt

# Run the Flask app
python app.py
```

Open browser to `http://localhost:5000`

### Basic Usage

1. **Paste URLs** or **Upload a file** (.txt or .csv with one URL per line)
2. **Configure crawler settings** (optional - click ⚙️ button)
3. **Click "Start Crawling"**
4. **Download results** as JSON or CSV

---

## ✨ Features

### Core Extraction (Always Enabled)
- ✅ **Email addresses** - All email formats
- ✅ **Phone numbers** - International formats
- ✅ **Social media** - LinkedIn, Twitter, Facebook, Instagram, YouTube
- ✅ **Team members** - Names and titles from team/about pages
- ✅ **About information** - Company descriptions
- ✅ **Page content** - Full text from key pages

### Enhanced Features (Configurable)

#### 📞 Enhanced Contact Extraction
- **Messaging Apps** - WhatsApp, Telegram, WeChat, Signal links
- **Business Hours** - Operating hours extraction
- **Contact Forms** - Detect contact form URLs
- **Video Call Links** - Zoom, Google Meet, Teams, Webex

#### ✅ Data Validation
- **Email Validation** - DNS MX record verification (requires `dnspython`)
- **Phone Validation** - Format validation (requires `phonenumbers`)

#### 📊 Structured Data Extraction
- **Schema.org** - JSON-LD structured data parsing
- **OpenGraph** - Meta tags (title, description, image)
- **Twitter Cards** - Twitter meta tags

#### 🚀 Advanced Analysis
- **Industry Detection** - 11 categories via keyword matching
- **Language Detection** - 50+ languages (requires `langdetect`)
- **Quality Scoring** - A-D grading based on data completeness
- **Company Info** - Size indicators, founding year

---

## 🎛️ Configuration Presets

### Quick Presets

| Preset | Speed | Features | Best For |
|--------|-------|----------|----------|
| **Full** (Default) | ⚡ | All 12 enhancements | Complete extraction |
| **Minimal** | ⚡⚡⚡ | Basic only | Fast crawling, large batches |
| **Lead Generation** | ⚡⚡ | Contact-focused (8 features) | Sales, outreach |
| **Research** | ⚡⚡ | Analysis-focused (7 features) | Market research |

### Custom Configuration

Click **⚙️ Crawler Settings** to toggle individual features:

**📞 Enhanced Contact** (4 options)
- Messaging Apps, Business Hours, Contact Forms, Video Links

**✅ Data Validation** (2 options)
- Email DNS, Phone Format

**📊 Structured Data** (3 options)
- Schema.org, OpenGraph, Twitter Cards

**🚀 Advanced** (4 options)
- Industry, Language, Quality Score, Company Info

---

## 🔧 How It Works (No AI!)

All enhancement features use **deterministic, rule-based methods**:

### Pattern Matching
```python
# Messaging apps - Regex patterns
'whatsapp': r'(?:wa\.me|whatsapp\.com)/([0-9]+)'
'telegram': r't\.me/([a-zA-Z0-9_]+)'

# Business hours
r'hours?[:\s]*([0-9]{1,2}:[0-9]{2}\s*(?:am|pm)?.*?)'
```

### HTML Parsing
```python
# Schema.org - JSON-LD extraction
scripts = soup.find_all('script', type='application/ld+json')

# OpenGraph - Meta tags
og_tags = soup.find_all('meta', property=re.compile(r'^og:'))
```

### Validation
```python
# Email DNS - MX record check
mx_records = dns.resolver.resolve(domain, 'MX')

# Phone - Format validation
phonenumbers.is_valid_number(parsed)
```

### Industry Detection
```python
# Keyword frequency scoring
for keyword in keywords:
    score += text.count(keyword) * 2  # Content match
    if keyword in url:
        score += 5  # URL bonus

confidence = min(score / 20.0, 1.0)
```

**11 Industries**: Technology, Healthcare, Finance, Retail, Education, Real Estate, Legal, Consulting, Manufacturing, Hospitality, Beauty

---

## 📦 Dependencies

### Required
```bash
pip install flask requests beautifulsoup4 lxml
```

### Optional (for enhanced features)
```bash
pip install dnspython      # Email DNS validation
pip install phonenumbers   # Phone format validation
pip install langdetect     # Language detection
```

### For AI Enrichment (separate feature)
```bash
pip install openai         # Only if using AI enrichment checkbox
```

---

## 📊 Output Formats

### JSON
```json
{
  "url": "https://example.com",
  "status": "success",
  "emails": ["contact@example.com"],
  "phones": ["+1-555-0123"],
  "social_media": {
    "linkedin": ["company/example"],
    "twitter": ["@example"]
  },
  "team_members": ["John Doe - CEO"],
  "detected_industry": "technology",
  "industry_confidence": 0.85,
  "detected_language": "en",
  "completeness_score": 85,
  "data_quality_grade": "A"
}
```

### CSV
Flattened format with all fields as columns.

---

## 🎨 Web UI

### Modern Interface
- **Glassmorphism design** - Beautiful gradient background
- **Dual input modes** - Paste URLs or upload file
- **Real-time progress** - Live updates with current URL
- **Collapsible config** - Clean, organized settings panel
- **Responsive layout** - Works on desktop and mobile

### Configuration UI
- **Preset dropdown** - One-click configuration
- **Individual toggles** - Fine-grained control
- **Visual feedback** - Hover effects and animations
- **Persistent settings** - Maintains state across tabs

---

## 🔍 Technical Details

### Architecture
```
Flask Backend (app.py)
    ├─ Job Management (threading)
    ├─ API Endpoints (/api/crawl/*)
    └─ Crawler Engine (crawler_engine.py)
        ├─ Core Extraction (ContactExtractor, PageAnalyzer)
        └─ Enhancements (crawler_enhancements.py)
            ├─ EnhancedContactExtractor
            ├─ DataValidator
            ├─ StructuredDataParser
            ├─ LanguageDetector
            ├─ IndustryDetector
            ├─ CompanyInfoExtractor
            └─ QualityScorer
```

### Configuration Flow
```
UI Checkboxes → getConfig() → JSON → Backend
    ↓
parse_config_from_request()
    ↓
CrawlerConfig object
    ↓
WebCrawler(config=config)
    ↓
Enhanced results
```

---

## 📁 Project Structure

```
crawler/
├── app.py                      # Flask application
├── crawler_engine.py           # Core crawler logic
├── crawler_enhancements.py     # Enhancement classes
├── ai_enricher.py             # AI enrichment (optional)
├── requirements.txt           # Dependencies
├── templates/
│   └── index.html            # Web UI
├── static/
│   ├── css/
│   │   ├── style.css        # Main styles
│   │   └── config.css       # Config UI styles
│   └── js/
│       └── app.js           # Frontend logic
└── results/                  # Output directory
```

---

## 🎯 Use Cases

### Sales & Lead Generation
**Preset**: Lead Generation
- Extract all contact methods
- Validate emails/phones
- Get messaging apps
- Find business hours

### Market Research
**Preset**: Research
- Detect industry
- Identify language
- Extract company info
- Analyze structured data

### Quick Scanning
**Preset**: Minimal
- Basic emails/phones only
- Maximum speed
- Large batch processing

### Complete Analysis
**Preset**: Full
- All available data
- Maximum information
- Quality scoring

---

## 🚨 Important Notes

### What Uses AI vs What Doesn't

**❌ NO AI Required** (All enhancement features):
- Pattern matching (regex)
- HTML/JSON parsing
- DNS lookups
- Statistical analysis
- Keyword frequency

**✅ AI Required** (Only "Enable AI Enrichment" checkbox):
- Business name extraction
- Business type identification
- Services offered
- Key people names

### Performance

- **Minimal preset**: ~1-2 seconds per URL
- **Full preset**: ~3-5 seconds per URL
- **With AI enrichment**: +2-3 seconds per URL

### Rate Limiting

Built-in delays to respect websites:
- 1 second between requests
- Configurable timeout (default 10s)
- Respects robots.txt (optional)

---

## 🛠️ Customization

### Add New Industry

Edit `crawler_enhancements.py`:
```python
INDUSTRY_KEYWORDS = {
    # ... existing industries ...
    'automotive': ['car', 'auto', 'vehicle', 'dealer', 'garage'],
}
```

### Add New Messaging App

Edit `crawler_enhancements.py`:
```python
MESSAGING_PATTERNS = {
    # ... existing patterns ...
    'viber': r'viber://([a-zA-Z0-9_]+)',
}
```

### Adjust Scoring

Edit `crawler_enhancements.py`:
```python
# Change confidence calculation
confidence = min(top_score / 30.0, 1.0)  # More strict
```

---

## 📝 Examples

### Python API Usage

```python
from crawler_engine import WebCrawler, CrawlerConfig

# Create config
config = CrawlerConfig()
config.detect_industry = True
config.validate_emails = True

# Or use preset
config = CrawlerConfig.get_lead_generation_config()

# Create crawler
crawler = WebCrawler(config=config)

# Crawl
result = crawler.crawl_website('https://example.com')

print(f"Industry: {result['detected_industry']}")
print(f"Emails: {result['emails']}")
```

### Command Line

```bash
# Run with default settings
python app.py

# Set custom port
python app.py --port 8080
```

---

## 🐛 Troubleshooting

### "DNS validation unavailable"
```bash
pip install dnspython
```

### "Phone validation unavailable"
```bash
pip install phonenumbers
```

### "Language detection unavailable"
```bash
pip install langdetect
```

### Slow crawling
- Use **Minimal** preset
- Reduce timeout in config
- Disable unnecessary features

### Low confidence scores
- Normal for keyword-based detection
- Check alternatives in results
- Customize keywords for your domain

---

## 📄 License

MIT License - Feel free to use and modify!

---

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional industries
- More messaging platforms
- Better confidence algorithms
- UI enhancements
- Performance optimizations

---

## 📚 Additional Documentation

- **ENHANCED_FEATURES.md** - Detailed feature descriptions
- **config_ui_guide.md** - UI configuration guide
- **features_no_ai.md** - Technical implementation details
- **industry_detection_explained.md** - Industry detection algorithm

---

## 💡 Tips

1. **Start with Full preset** to see all available data
2. **Use presets** for common use cases
3. **Validate data** when quality matters
4. **Check confidence scores** for reliability
5. **Customize keywords** for your industry
6. **Batch process** with Minimal preset for speed

---

**Built with ❤️ using Flask, BeautifulSoup, and pattern matching (no AI required!)** 🚀
