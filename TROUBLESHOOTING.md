# Troubleshooting Guide

## UI Not Updating / Looks Different

If the web UI doesn't show the latest changes (like the AI enrichment checkbox), it's likely a **browser caching issue**.

### Solution 1: Hard Refresh (Recommended)

**Windows/Linux:**
- Chrome/Edge: Press `Ctrl + Shift + R` or `Ctrl + F5`
- Firefox: Press `Ctrl + Shift + R` or `Ctrl + F5`

**Mac:**
- Chrome/Edge: Press `Cmd + Shift + R`
- Firefox: Press `Cmd + Shift + R`
- Safari: Press `Cmd + Option + R`

### Solution 2: Clear Browser Cache

1. Open browser DevTools (F12)
2. Right-click the refresh button
3. Select "Empty Cache and Hard Reload"

### Solution 3: Disable Cache in DevTools

1. Open DevTools (F12)
2. Go to Network tab
3. Check "Disable cache"
4. Keep DevTools open while testing

### Solution 4: Restart Flask App

If the above doesn't work:

```bash
# Stop the app (Ctrl+C in the terminal)
# Then restart:
python app.py
```

### Solution 5: Incognito/Private Mode

Open the app in an incognito/private window:
- Chrome/Edge: `Ctrl + Shift + N`
- Firefox: `Ctrl + Shift + P`

Then visit: `http://localhost:5000`

## Common Issues

### Port Already in Use

**Error**: `Address already in use`

**Solution**:
```bash
# Windows - Find and kill process on port 5000
netstat -ano | findstr :5000
taskkill /PID <process_id> /F

# Then restart
python app.py
```

### Module Not Found

**Error**: `ModuleNotFoundError: No module named 'openai'`

**Solution**:
```bash
pip install -r requirements.txt
```

### OpenAI API Key Not Working

**Error**: AI enrichment not working

**Solution**:
1. Check `.env` file exists (copy from `.env.example`)
2. Verify API key is correct
3. Ensure no extra spaces in `.env` file
4. Restart Flask app after adding key

### No Results Showing

**Issue**: Crawl completes but no results display

**Solution**:
1. Check browser console (F12) for JavaScript errors
2. Verify the crawl actually completed (check terminal logs)
3. Try downloading JSON/CSV directly
4. Hard refresh the page

### Slow Crawling

**Issue**: Crawling takes too long

**Possible Causes**:
- AI enrichment enabled (adds 3-4s per site)
- Websites are slow to respond
- Network issues

**Solutions**:
- Disable AI enrichment for faster crawls
- Increase timeout in `app.py` (line 67): `crawler = WebCrawler(use_selenium=False, timeout=30)`
- Check your internet connection

## Getting Help

If none of these solutions work:

1. Check the terminal where Flask is running for error messages
2. Open browser DevTools (F12) and check the Console tab for errors
3. Verify all files are in the correct locations
4. Make sure you're using Python 3.8+

## File Structure Check

Your project should look like this:

```
crawler/
├── app.py
├── crawler_engine.py
├── data_exporter.py
├── ai_enricher.py
├── requirements.txt
├── .env (your API key)
├── .env.example
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
└── results/ (created automatically)
```

If any files are missing, the UI won't work correctly.
