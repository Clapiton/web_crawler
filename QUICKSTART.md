# Quick Start Guide

This guide will help you get the Web Crawler up and running quickly.

## Prerequisites

Make sure you have Python 3.8+ installed:
```bash
python --version
```

## Installation Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: If you encounter issues installing Selenium or webdriver-manager, you can start with a minimal installation:

```bash
pip install flask beautifulsoup4 requests pandas lxml python-dotenv
```

The crawler will work for most static websites without Selenium. For JavaScript-heavy sites, install Selenium later.

### 2. Start the Application

```bash
python app.py
```

You should see:
```
🕷️  Web Crawler Application Started
============================================================

📍 Access the application at: http://localhost:5000

🚀 Ready to crawl websites!
```

### 3. Open in Browser

Navigate to: **http://localhost:5000**

## Usage

### Method 1: Paste URLs

1. Stay on the "📝 Paste URLs" tab
2. Enter URLs, one per line (e.g., `https://example.com`)
3. Click "🚀 Start Crawling"
4. Watch the real-time progress
5. Download results as JSON or CSV

### Method 2: Upload File

1. Click the "📤 Upload File" tab
2. Create a text file with URLs (one per line):
   ```
   https://www.python.org
   https://flask.palletsprojects.com
   https://www.github.com
   ```
3. Upload the file
4. Click "📤 Upload & Crawl"

### Sample File

Use the included `sample_urls.txt` for testing:
```bash
# Just upload this file in the web interface
sample_urls.txt
```

## What Gets Extracted

For each website, the crawler finds:

- ✉️ **Email addresses** - contact@example.com, info@company.com
- 📞 **Phone numbers** - +1-234-567-8900
- 🔗 **Social media** - LinkedIn, Twitter, Facebook, Instagram profiles
- 👥 **Team members** - Founders, CEOs, staff with titles
- 📝 **About info** - Company description from About page
- 🔗 **Page links** - About, Team, Contact page URLs

## Export Formats

### JSON Format
```json
{
  "metadata": {
    "timestamp": "2026-01-28T08:00:00",
    "total_sites": 3,
    "successful": 3,
    "failed": 0
  },
  "results": [
    {
      "url": "https://example.com",
      "status": "success",
      "emails": ["contact@example.com"],
      "phones": ["+1-234-567-8900"],
      "social_media": {
        "linkedin": ["company-name"],
        "twitter": ["companyhandle"]
      },
      "team_members": ["John Doe - CEO", "Jane Smith - CTO"],
      "about_info": "We are a leading company...",
      "about_pages": ["https://example.com/about"],
      "team_pages": ["https://example.com/team"],
      "contact_pages": ["https://example.com/contact"]
    }
  ]
}
```

### CSV Format
Flattened format perfect for Excel/Google Sheets with columns:
- URL
- Status
- Emails (comma-separated)
- Phones (comma-separated)
- LinkedIn, Twitter, Facebook, Instagram
- About Info
- Team Members (pipe-separated)
- About Pages, Team Pages, Contact Pages

## Troubleshooting

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### Crawler is slow
- This is normal! The crawler is polite and waits between requests
- For 10 websites, expect 30-60 seconds

### No results found
- Some websites may not have publicly visible contact info
- Try checking the "About" or "Contact" pages manually
- The crawler works best with traditional websites

### Port 5000 already in use
Edit `app.py` and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change to 5001
```

## Tips

1. **Start small** - Test with 3-5 URLs first
2. **Use HTTPS** - If you enter `example.com`, it will auto-add `https://`
3. **Be patient** - Crawling takes time to be respectful to servers
4. **Check results** - Not all websites will have all information
5. **Export early** - Download results as soon as crawling completes

## Next Steps

- Customize extraction patterns in `crawler_engine.py`
- Add more social media platforms
- Enable Selenium for JavaScript sites
- Schedule periodic crawls
- Integrate with your CRM or database

Enjoy crawling! 🕷️
