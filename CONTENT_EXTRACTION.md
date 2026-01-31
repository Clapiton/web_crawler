# Full Page Content Extraction - Feature Update

## What's New

The crawler now extracts **full page content** from all discovered pages, not just URLs and metadata!

## New Features

### 1. **Homepage Content Extraction** 🏠
- Extracts up to 3000 characters of clean, readable content from the homepage
- Removes navigation, headers, footers, scripts, and styles
- Focuses on main content area

### 2. **About Page Content** 📄
- Discovers About page URLs from homepage
- Crawls the About page
- Extracts full page content (up to 3000 characters)
- Also maintains the summary field for backward compatibility

### 3. **Team Page Content** 👥
- Discovers Team page URLs from homepage
- Crawls the Team page
- Extracts full page content (up to 3000 characters)
- Also extracts structured team member information

### 4. **Contact Page Content** 📞
- Discovers Contact page URLs from homepage
- Crawls the Contact page
- Extracts full page content (up to 2000 characters)
- Also extracts contact details (emails, phones)

## How It Works

### Crawling Strategy

```
1. Homepage
   ├─ Extract homepage content
   ├─ Find contact info (emails, phones, social)
   └─ Discover page URLs (About, Team, Contact)

2. About Page (if found)
   ├─ Extract full page content
   ├─ Extract summary
   └─ Find additional emails

3. Team Page (if found)
   ├─ Extract full page content
   └─ Extract team members

4. Contact Page (if found)
   ├─ Extract full page content
   └─ Find additional contact info
```

### Content Extraction Intelligence

The `ContentExtractor` class uses multiple strategies:

1. **Semantic HTML5 tags** - Looks for `<main>` and `<article>` tags
2. **Common class names** - Searches for `.content`, `.main`, `.body`, etc.
3. **Fallback** - Uses entire `<body>` if nothing found
4. **Cleanup** - Removes scripts, styles, navigation, headers, footers
5. **Smart truncation** - Cuts at sentence boundaries, not mid-word

## New Data Fields

### JSON Export
```json
{
  "url": "https://example.com",
  "status": "success",
  "emails": ["contact@example.com"],
  "phones": ["(123) 456-7890"],
  "social_media": {...},
  "about_info": "Short summary...",
  "team_members": ["John Doe - CEO"],
  
  // NEW FIELDS
  "homepage_content": "Full homepage text content...",
  "about_page_content": "Full about page text content...",
  "team_page_content": "Full team page text content...",
  "contact_page_content": "Full contact page text content...",
  
  "about_pages": ["https://example.com/about"],
  "team_pages": ["https://example.com/team"],
  "contact_pages": ["https://example.com/contact"]
}
```

### CSV Export

New columns added:
- **Homepage Content** - Full homepage text
- **About Page Content** - Full about page text
- **Team Page Content** - Full team page text
- **Contact Page Content** - Full contact page text

## Benefits

### Before (URL-only approach)
```
About Pages: https://example.com/about
```
You had to manually visit the URL to see the content.

### After (Full content extraction)
```
About Pages: https://example.com/about
About Page Content: "We are a leading company in aesthetic training...
Our founder, Jane Smith, started this business in 2015 with a vision
to provide the highest quality training in permanent makeup..."
```
You get the actual content immediately!

## Usage

No changes needed to your workflow! Just run the crawler as before:

```bash
python app.py
```

The new content fields will automatically appear in:
- JSON downloads
- CSV downloads
- API responses

## Content Length Limits

To keep data manageable:
- **Homepage**: 3000 characters
- **About Page**: 3000 characters
- **Team Page**: 3000 characters
- **Contact Page**: 2000 characters

All truncations happen at sentence boundaries for readability.

## Logging

You'll now see more detailed logging:

```
INFO: Crawling: https://example.com
INFO:   → Crawling About page: https://example.com/about
INFO:   → Crawling Team page: https://example.com/team
INFO:   → Crawling Contact page: https://example.com/contact
INFO: Successfully crawled: https://example.com
```

## Example Use Cases

### 1. **Research & Analysis**
Extract full company descriptions without visiting each site

### 2. **Lead Generation**
Get complete team information in one go

### 3. **Content Aggregation**
Collect about pages for competitive analysis

### 4. **Data Mining**
Have full text content for NLP/AI processing

## Performance

- Crawling is now more thorough (4 pages per website instead of 1)
- Expect ~4x longer crawl times
- Still polite with 1-second delays between requests
- For 10 websites: ~2-3 minutes instead of 30-60 seconds

## Next Steps

1. **Test it out** - Crawl some websites and check the new content fields
2. **Analyze the data** - Use the full content for better insights
3. **Customize** - Adjust content length limits in `crawler_engine.py` if needed

Enjoy the enhanced crawler! 🎉
