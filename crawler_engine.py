import re
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import urljoin, urlparse
import time
import logging
import gzip
from io import BytesIO

# Import enhancement classes
try:
    from crawler_enhancements import (
        EnhancedContactExtractor, DataValidator, StructuredDataParser,
        LanguageDetector, IndustryDetector, CompanyInfoExtractor, QualityScorer
    )
    ENHANCEMENTS_AVAILABLE = True
except ImportError:
    ENHANCEMENTS_AVAILABLE = False
    logger.warning("crawler_enhancements module not found - advanced features disabled")


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CrawlerConfig:
    """Configuration class for crawler with all optional features"""
    
    def __init__(self):
        # Core settings
        self.use_selenium = False
        self.timeout = 10
        self.max_retries = 3
        self.retry_delay = 2  # seconds
        
        # Content extraction
        self.extract_smart_content = True
        self.max_content_length = 30000
        self.prioritize_headings = True
        self.extract_key_sections = True
        
        # Contact extraction
        self.extract_messaging_apps = True  # WhatsApp, Telegram, etc.
        self.extract_business_hours = True
        self.extract_multiple_locations = True
        self.detect_contact_forms = True
        self.extract_video_call_links = True  # Zoom, Meet, Teams
        
        # Data validation
        self.validate_emails = True  # DNS check
        self.validate_phones = True  # Format validation
        self.cross_reference_data = True  # Verify across pages
        
        # Structured data
        self.extract_schema_org = True  # JSON-LD
        self.extract_opengraph = True  # OG tags
        self.extract_twitter_cards = True  # Twitter meta
        
        # Advanced features
        self.detect_industry = True
        self.detect_language = True
        self.score_data_quality = True
        self.detect_duplicates = True
        self.extract_company_info = True
        
        # Performance
        self.enable_caching = False  # Future feature
        self.parallel_requests = False  # Future feature
    
    def get_minimal_config(self):
        """Return a minimal configuration for fast crawling"""
        config = CrawlerConfig()
        config.extract_smart_content = False
        config.extract_messaging_apps = False
        config.extract_business_hours = False
        config.extract_multiple_locations = False
        config.detect_contact_forms = False
        config.extract_video_call_links = False
        config.validate_emails = False
        config.validate_phones = False
        config.cross_reference_data = False
        config.extract_schema_org = False
        config.extract_opengraph = False
        config.extract_twitter_cards = False
        config.detect_industry = False
        config.detect_language = False
        config.score_data_quality = False
        config.detect_duplicates = False
        config.extract_company_info = False
        return config
    
    def get_lead_generation_config(self):
        """Return configuration optimized for lead generation"""
        config = CrawlerConfig()
        config.extract_messaging_apps = True
        config.extract_business_hours = True
        config.validate_emails = True
        config.validate_phones = True
        config.cross_reference_data = True
        config.extract_company_info = True
        return config
    
    def get_research_config(self):
        """Return configuration optimized for research/analysis"""
        config = CrawlerConfig()
        config.extract_smart_content = True
        config.extract_schema_org = True
        config.extract_opengraph = True
        config.detect_industry = True
        config.detect_language = True
        config.extract_company_info = True
        return config



class SitemapParser:
    """Discovers and parses website sitemaps for comprehensive URL extraction"""
    
    # Multi-language URL pattern keywords for categorization
    # Includes: English, Spanish, French, German, Italian, Portuguese, Dutch, Polish, Russian, Chinese, Japanese
    ABOUT_PATTERNS = [
        # English
        'about', 'about-us', 'who-we-are', 'company', 'our-story', 'mission', 'history',
        # Spanish
        'sobre', 'nosotros', 'quienes-somos', 'empresa', 'nuestra-historia', 'mision',
        # French
        'a-propos', 'qui-sommes-nous', 'notre-histoire', 'societe', 'entreprise',
        # German
        'uber-uns', 'unternehmen', 'geschichte', 'wir',
        # Italian
        'chi-siamo', 'azienda', 'storia',
        # Portuguese
        'sobre-nos', 'quem-somos', 'empresa', 'historia',
        # Dutch
        'over-ons', 'bedrijf',
        # Polish
        'o-nas', 'firma',
        # Russian (transliterated)
        'o-nas', 'kompaniya',
    ]
    
    TEAM_PATTERNS = [
        # English
        'team', 'staff', 'people', 'leadership', 'founders', 'our-team', 'meet-the-team', 'meet-our',
        # Spanish
        'equipo', 'personal', 'fundadores', 'nuestro-equipo',
        # French
        'equipe', 'personnel', 'fondateurs', 'notre-equipe',
        # German
        'team', 'mitarbeiter', 'grunder', 'unser-team',
        # Italian
        'squadra', 'personale', 'fondatori',
        # Portuguese
        'equipe', 'equipa', 'pessoal', 'fundadores',
        # Dutch
        'team', 'personeel', 'oprichters',
        # Polish
        'zespol', 'pracownicy',
        # Russian (transliterated)
        'komanda', 'sotrudniki',
    ]
    
    CONTACT_PATTERNS = [
        # English
        'contact', 'contact-us', 'get-in-touch', 'reach-us', 'reach-out',
        # Spanish
        'contacto', 'contactenos', 'contactanos',
        # French
        'contact', 'contactez-nous', 'nous-contacter',
        # German
        'kontakt', 'kontaktieren',
        # Italian
        'contatto', 'contattaci',
        # Portuguese
        'contato', 'contacto', 'fale-conosco',
        # Dutch
        'contact', 'contacteer-ons',
        # Polish
        'kontakt',
        # Russian (transliterated)
        'kontakt', 'svyaz',
    ]
    
    SERVICES_PATTERNS = [
        # English
        'services', 'what-we-do', 'offerings', 'treatments', 'products', 'solutions', 'service',
        # Spanish
        'servicios', 'que-hacemos', 'productos', 'soluciones',
        # French
        'services', 'nos-services', 'produits', 'solutions',
        # German
        'dienstleistungen', 'leistungen', 'produkte', 'losungen',
        # Italian
        'servizi', 'prodotti', 'soluzioni',
        # Portuguese
        'servicos', 'produtos', 'solucoes',
        # Dutch
        'diensten', 'producten', 'oplossingen',
        # Polish
        'uslugi', 'produkty', 'rozwiazania',
        # Russian (transliterated)
        'uslugi', 'produkty', 'resheniya',
    ]
    
    IMPRINT_PATTERNS = [
        # English
        'imprint', 'legal', 'legal-notice', 'legal-information', 'legal-info',
        # German (very common - legally required)
        'impressum', 'anbieterkennzeichnung', 'rechtliches',
        # French
        'mentions-legales', 'informations-legales',
        # Spanish
        'aviso-legal', 'informacion-legal',
        # Italian
        'note-legali', 'informazioni-legali',
        # Portuguese
        'aviso-legal', 'informacoes-legais',
        # Dutch
        'colofon', 'juridische-informatie',
        # Polish
        'informacje-prawne', 'nota-prawna',
    ]
    
    @staticmethod
    def discover_sitemap(base_url, session=None, timeout=10):
        """
        Discover sitemap location for a website
        Returns sitemap URL if found, None otherwise
        """
        if session is None:
            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
        
        parsed = urlparse(base_url)
        domain = f"{parsed.scheme}://{parsed.netloc}"
        
        # Common sitemap locations to try
        sitemap_locations = [
            f"{domain}/sitemap.xml",
            f"{domain}/sitemap_index.xml",
            f"{domain}/sitemap/sitemap.xml",
            f"{domain}/wp-sitemap.xml",  # WordPress
            f"{domain}/sitemap-index.xml",
        ]
        
        # Try each location
        for sitemap_url in sitemap_locations:
            try:
                response = session.get(sitemap_url, timeout=timeout)
                if response.status_code == 200 and 'xml' in response.headers.get('content-type', '').lower():
                    logger.info(f"  ✓ Sitemap found: {sitemap_url}")
                    return sitemap_url
            except:
                continue
        
        # Try robots.txt
        try:
            robots_url = f"{domain}/robots.txt"
            response = session.get(robots_url, timeout=timeout)
            if response.status_code == 200:
                for line in response.text.split('\n'):
                    if line.lower().startswith('sitemap:'):
                        sitemap_url = line.split(':', 1)[1].strip()
                        logger.info(f"  ✓ Sitemap found in robots.txt: {sitemap_url}")
                        return sitemap_url
        except:
            pass
        
        logger.info(f"  ✗ No sitemap found for {domain}")
        return None
    
    @staticmethod
    def parse_sitemap(sitemap_url, session=None, timeout=10):
        """
        Parse sitemap XML and extract all URLs
        Handles both regular sitemaps and sitemap indexes
        Returns list of URLs
        """
        if session is None:
            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
        
        all_urls = []
        
        try:
            response = session.get(sitemap_url, timeout=timeout)
            response.raise_for_status()
            
            # Handle gzip compressed sitemaps
            content = response.content
            if sitemap_url.endswith('.gz') or response.headers.get('content-encoding') == 'gzip':
                try:
                    content = gzip.decompress(content)
                except:
                    pass
            
            # Parse XML
            soup = BeautifulSoup(content, 'xml')
            
            # Check if this is a sitemap index (contains other sitemaps)
            sitemap_tags = soup.find_all('sitemap')
            if sitemap_tags:
                logger.info(f"  → Sitemap index found with {len(sitemap_tags)} sub-sitemaps")
                # This is a sitemap index, recursively fetch sub-sitemaps
                for sitemap_tag in sitemap_tags[:10]:  # Limit to 10 sub-sitemaps
                    loc = sitemap_tag.find('loc')
                    if loc:
                        sub_sitemap_url = loc.text.strip()
                        logger.info(f"    → Fetching sub-sitemap: {sub_sitemap_url}")
                        sub_urls = SitemapParser.parse_sitemap(sub_sitemap_url, session, timeout)
                        all_urls.extend(sub_urls)
            else:
                # Regular sitemap with URLs
                url_tags = soup.find_all('url')
                for url_tag in url_tags:
                    loc = url_tag.find('loc')
                    if loc:
                        url = loc.text.strip()
                        all_urls.append(url)
                
                logger.info(f"  → Extracted {len(all_urls)} URLs from sitemap")
        
        except Exception as e:
            logger.error(f"  ✗ Error parsing sitemap {sitemap_url}: {str(e)}")
        
        return all_urls
    
    @staticmethod
    def categorize_url(url):
        """
        Categorize a URL based on its path
        Returns category: 'about', 'team', 'contact', 'services', 'imprint', or None
        """
        url_lower = url.lower()
        path = urlparse(url).path.lower()
        
        # Check each category
        for pattern in SitemapParser.ABOUT_PATTERNS:
            if pattern in path or pattern in url_lower:
                return 'about'
        
        for pattern in SitemapParser.TEAM_PATTERNS:
            if pattern in path or pattern in url_lower:
                return 'team'
        
        for pattern in SitemapParser.CONTACT_PATTERNS:
            if pattern in path or pattern in url_lower:
                return 'contact'
        
        for pattern in SitemapParser.SERVICES_PATTERNS:
            if pattern in path or pattern in url_lower:
                return 'services'
        
        for pattern in SitemapParser.IMPRINT_PATTERNS:
            if pattern in path or pattern in url_lower:
                return 'imprint'
        
        return None
    
    @staticmethod
    def categorize_urls(urls):
        """
        Categorize a list of URLs
        Returns dict with categories as keys and URL lists as values
        """
        categorized = {
            'about': [],
            'team': [],
            'contact': [],
            'services': [],
            'imprint': [],
            'other': []
        }
        
        for url in urls:
            category = SitemapParser.categorize_url(url)
            if category:
                categorized[category].append(url)
            else:
                categorized['other'].append(url)
        
        return categorized
    
    @staticmethod
    def discover_and_parse(base_url, session=None, timeout=10):
        """
        Complete workflow: discover sitemap and parse URLs
        Returns categorized URLs dict or None if no sitemap found
        """
        sitemap_url = SitemapParser.discover_sitemap(base_url, session, timeout)
        
        if not sitemap_url:
            return None
        
        urls = SitemapParser.parse_sitemap(sitemap_url, session, timeout)
        
        if not urls:
            return None
        
        categorized = SitemapParser.categorize_urls(urls)
        
        # Log summary
        logger.info(f"  → Discovered {len(urls)} total URLs from sitemap")
        logger.info(f"    • About pages: {len(categorized['about'])}")
        logger.info(f"    • Team pages: {len(categorized['team'])}")
        logger.info(f"    • Contact pages: {len(categorized['contact'])}")
        logger.info(f"    • Services pages: {len(categorized['services'])}")
        logger.info(f"    • Imprint pages: {len(categorized['imprint'])}")
        
        return categorized


class ContactExtractor:
    """Extracts contact information from web pages"""
    
    EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    PHONE_PATTERN = r'(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{2,4}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{3,4}'
    
    # More comprehensive social media patterns
    SOCIAL_PATTERNS = {
        'linkedin': r'(?:https?://)?(?:www\.)?linkedin\.com/(?:company|in)/([a-zA-Z0-9-]+)',
        'twitter': r'(?:https?://)?(?:www\.)?(?:twitter|x)\.com/([a-zA-Z0-9_]+)',
        'facebook': r'(?:https?://)?(?:www\.)?facebook\.com/([a-zA-Z0-9.]+)',
        'instagram': r'(?:https?://)?(?:www\.)?instagram\.com/([a-zA-Z0-9_.]+)',
    }
    
    # Common invalid email patterns
    INVALID_EMAIL_PATTERNS = [
        'example.com', 'domain.com', 'yoursite.com', 'test.com',
        'email.com', 'mail.com', 'yourdomain.com', 'company.com',
        '.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp',  # Image extensions
        'salonprivacy', 'privacy', 'terms',  # Common false positives
    ]
    
    @staticmethod
    def is_valid_email(email):
        """Validate email address"""
        email_lower = email.lower()
        
        # Check for invalid patterns
        if any(pattern in email_lower for pattern in ContactExtractor.INVALID_EMAIL_PATTERNS):
            return False
        
        # Must have valid TLD (at least 2 chars after last dot)
        parts = email.split('.')
        if len(parts) < 2 or len(parts[-1]) < 2:
            return False
        
        # Check for common TLDs
        valid_tlds = ['com', 'co', 'uk', 'org', 'net', 'edu', 'gov', 'io', 'ai', 'us', 'ca', 'de', 'fr', 'au']
        tld = parts[-1].lower()
        if len(tld) == 2 or tld in valid_tlds:
            return True
        
        return len(tld) <= 4  # Most TLDs are 2-4 chars
    
    @staticmethod
    def extract_emails(text, html_content=''):
        """Extract and validate email addresses from text"""
        emails = re.findall(ContactExtractor.EMAIL_PATTERN, text)
        
        # Also look for emails in mailto: links
        if html_content:
            mailto_pattern = r'mailto:([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,})'
            mailto_emails = re.findall(mailto_pattern, html_content, re.IGNORECASE)
            emails.extend(mailto_emails)
        
        # Filter and validate
        valid_emails = [e for e in emails if ContactExtractor.is_valid_email(e)]
        return list(set(valid_emails))
    
    @staticmethod
    def clean_phone(phone):
        """Clean and validate phone number"""
        # Remove all non-digit characters except + at start
        cleaned = re.sub(r'[^\d+]', '', phone)
        
        # Must have at least 7 digits (local number)
        digit_count = len(re.findall(r'\d', cleaned))
        if digit_count < 7:
            return None
        
        # Format nicely
        if cleaned.startswith('+'):
            return cleaned
        elif len(cleaned) == 10:  # US format
            return f"({cleaned[:3]}) {cleaned[3:6]}-{cleaned[6:]}"
        elif len(cleaned) == 11 and cleaned[0] == '1':  # US with country code
            return f"+1 ({cleaned[1:4]}) {cleaned[4:7]}-{cleaned[7:]}"
        else:
            return cleaned
    
    @staticmethod
    def extract_phones(text):
        """Extract and clean phone numbers from text"""
        phones = re.findall(ContactExtractor.PHONE_PATTERN, text)
        
        # Clean and validate
        cleaned_phones = []
        for phone in phones:
            cleaned = ContactExtractor.clean_phone(phone)
            if cleaned and len(cleaned) >= 10:  # Reasonable phone length
                cleaned_phones.append(cleaned)
        
        return list(set(cleaned_phones))
    
    @staticmethod
    def extract_social_media(html_content, soup=None):
        """Extract social media links from HTML"""
        social_links = {}
        
        # Extract from HTML content using regex
        for platform, pattern in ContactExtractor.SOCIAL_PATTERNS.items():
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            if matches:
                # Clean up matches
                cleaned = [m.strip('/').lower() for m in matches]
                # Remove duplicates and common false positives
                cleaned = [m for m in cleaned if m and len(m) > 2 and not m.startswith('share')]
                if cleaned:
                    social_links[platform] = list(set(cleaned))
        
        # Also look in href attributes if soup is provided
        if soup:
            for platform in ContactExtractor.SOCIAL_PATTERNS.keys():
                links = soup.find_all('a', href=re.compile(platform, re.I))
                for link in links:
                    href = link.get('href', '')
                    match = re.search(ContactExtractor.SOCIAL_PATTERNS[platform], href, re.IGNORECASE)
                    if match:
                        username = match.group(1).strip('/').lower()
                        if username and len(username) > 2:
                            if platform not in social_links:
                                social_links[platform] = []
                            if username not in social_links[platform]:
                                social_links[platform].append(username)
        
        return social_links


class PageAnalyzer:
    """Analyzes and categorizes web pages"""
    
    # Use the same multi-language patterns as SitemapParser for consistency
    ABOUT_KEYWORDS = SitemapParser.ABOUT_PATTERNS
    TEAM_KEYWORDS = SitemapParser.TEAM_PATTERNS
    CONTACT_KEYWORDS = SitemapParser.CONTACT_PATTERNS
    SERVICES_KEYWORDS = SitemapParser.SERVICES_PATTERNS
    IMPRINT_KEYWORDS = SitemapParser.IMPRINT_PATTERNS
    
    @staticmethod
    def find_page_links(soup, base_url, keywords):
        """Find links matching specific keywords"""
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href'].lower()
            text = a_tag.get_text().lower()
            
            if any(keyword in href or keyword in text for keyword in keywords):
                full_url = urljoin(base_url, a_tag['href'])
                links.append(full_url)
        
        return list(set(links))
    
    @staticmethod
    def find_about_pages(soup, base_url):
        """Find About page links"""
        return PageAnalyzer.find_page_links(soup, base_url, PageAnalyzer.ABOUT_KEYWORDS)
    
    @staticmethod
    def find_team_pages(soup, base_url):
        """Find Team page links"""
        return PageAnalyzer.find_page_links(soup, base_url, PageAnalyzer.TEAM_KEYWORDS)
    
    @staticmethod
    def find_services_pages(soup, base_url):
        """Find Services page links"""
        return PageAnalyzer.find_page_links(soup, base_url, PageAnalyzer.SERVICES_KEYWORDS)
    
    @staticmethod
    def find_contact_pages(soup, base_url):
        """Find Contact page links"""
        return PageAnalyzer.find_page_links(soup, base_url, PageAnalyzer.CONTACT_KEYWORDS)
    
    @staticmethod
    def find_imprint_pages(soup, base_url):
        """Find Imprint/Impressum page links"""
        return PageAnalyzer.find_page_links(soup, base_url, PageAnalyzer.IMPRINT_KEYWORDS)
    
    @staticmethod
    def extract_address(text):
        """Extract physical address from text"""
        # Common address patterns
        address_patterns = [
            # US/UK style: 123 Main Street, City, State ZIP
            r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Way|Place|Pl)[,.\s]+[A-Za-z\s]+[,.\s]+[A-Z]{2}\s+\d{5}',
            # UK Postcode: City, Postcode
            r'[A-Za-z\s]+[,.\s]*[A-Z]{1,2}\d{1,2}\s*\d[A-Z]{2}',
            # General: Number Street, City
            r'\d+\s+[A-Za-z\s]+[,.\s]+[A-Za-z\s]+',
        ]
        
        for pattern in address_patterns:
            matches = re.findall(pattern, text)
            if matches:
                # Return first match, cleaned up
                address = matches[0].strip()
                if len(address) > 15:  # Reasonable address length
                    return address
        
        return ''
    
    @staticmethod
    def detect_booking_capability(text, html_content):
        """Detect if website has booking/appointment functionality"""
        booking_keywords = [
            'book now', 'book appointment', 'schedule', 'reserve', 
            'make appointment', 'book online', 'booking', 'appointments',
            'schedule appointment', 'book a consultation', 'reserve now'
        ]
        
        text_lower = text.lower()
        html_lower = html_content.lower()
        
        # Check for keywords
        has_booking_text = any(keyword in text_lower for keyword in booking_keywords)
        
        # Check for booking forms or buttons
        has_booking_form = any(pattern in html_lower for pattern in [
            'type="submit"', 'class="book', 'id="book', 
            'calendly', 'acuity', 'booksy', 'square/appointments'
        ])
        
        methods = []
        if 'book online' in text_lower or 'online booking' in text_lower:
            methods.append('online')
        if 'call' in text_lower and 'book' in text_lower:
            methods.append('phone')
        if 'email' in text_lower and ('book' in text_lower or 'appointment' in text_lower):
            methods.append('email')
        
        return {
            'has_booking': has_booking_text or has_booking_form,
            'methods': methods if methods else (['online'] if has_booking_form else [])
        }


class TeamExtractor:
    """Extracts team/staff/founder information"""
    
    TITLE_KEYWORDS = [
        'founder', 'co-founder', 'ceo', 'cto', 'cfo', 'coo',
        'president', 'vice president', 'vp',
        'director', 'managing director',
        'manager', 'general manager',
        'head of', 'chief', 'owner', 'partner',
        'lead', 'principal', 'senior'
    ]
    
    @staticmethod
    def clean_team_member(text):
        """Clean and validate team member text"""
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Must be reasonable length
        if len(text) < 5 or len(text) > 150:
            return None
        
        # Should contain at least one title keyword
        if not any(keyword in text.lower() for keyword in TeamExtractor.TITLE_KEYWORDS):
            return None
        
        # Remove common prefixes
        prefixes = ['meet ', 'about ', 'welcome to ']
        for prefix in prefixes:
            if text.lower().startswith(prefix):
                text = text[len(prefix):]
        
        return text.strip()
    
    @staticmethod
    def extract_team_members(soup):
        """Extract team member information from a page"""
        team_members = set()
        
        # Strategy 1: Look for team/staff sections
        team_sections = soup.find_all(['div', 'section', 'article'], 
                                     class_=re.compile(r'team|staff|people|member|founder|leadership', re.I))
        
        for section in team_sections:
            # Look for name/title pairs in headings
            for heading in section.find_all(['h1', 'h2', 'h3', 'h4', 'h5']):
                text = heading.get_text(strip=True)
                cleaned = TeamExtractor.clean_team_member(text)
                if cleaned:
                    team_members.add(cleaned)
            
            # Look for structured member cards
            member_cards = section.find_all(['div', 'article'], 
                                           class_=re.compile(r'member|person|profile|card', re.I))
            for card in member_cards:
                # Try to find name and title separately
                name_elem = card.find(class_=re.compile(r'name', re.I))
                title_elem = card.find(class_=re.compile(r'title|role|position', re.I))
                
                if name_elem and title_elem:
                    name = name_elem.get_text(strip=True)
                    title = title_elem.get_text(strip=True)
                    if name and title:
                        member_text = f"{name} - {title}"
                        cleaned = TeamExtractor.clean_team_member(member_text)
                        if cleaned:
                            team_members.add(cleaned)
        
        # Strategy 2: Look for text containing title keywords
        for keyword in TeamExtractor.TITLE_KEYWORDS:
            # Find elements containing the keyword
            pattern = re.compile(rf'\b{re.escape(keyword)}\b', re.I)
            for elem in soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'span', 'div']):
                text = elem.get_text(strip=True)
                if pattern.search(text):
                    cleaned = TeamExtractor.clean_team_member(text)
                    if cleaned:
                        team_members.add(cleaned)
        
        # Strategy 3: Look for "About" sections mentioning founders/owners
        about_sections = soup.find_all(['div', 'section'], class_=re.compile(r'about|bio', re.I))
        for section in about_sections:
            text = section.get_text(strip=True)
            # Look for sentences with title keywords
            sentences = re.split(r'[.!?]', text)
            for sentence in sentences:
                if any(keyword in sentence.lower() for keyword in ['founder', 'owner', 'ceo', 'started by']):
                    cleaned = TeamExtractor.clean_team_member(sentence)
                    if cleaned:
                        team_members.add(cleaned)
        
        # Convert to list and limit
        result = sorted(list(team_members))[:15]  # Top 15 most relevant
        return result


class ContentExtractor:
    """Extracts full page content intelligently"""
    
    @staticmethod
    def extract_page_content(soup, max_length=2000):
        """Extract clean, readable content from a page"""
        
        # Try to find main content area first
        main_content = None
        
        # Strategy 1: Look for semantic HTML5 tags
        for tag in ['main', 'article']:
            main_content = soup.find(tag)
            if main_content:
                break
        
        # Strategy 2: Look for common content class names
        if not main_content:
            content_patterns = [
                r'content', r'main', r'body', r'article', 
                r'post', r'entry', r'page-content'
            ]
            for pattern in content_patterns:
                main_content = soup.find(['div', 'section'], class_=re.compile(pattern, re.I))
                if main_content:
                    break
        
        # Strategy 3: Use the whole body if nothing found
        if not main_content:
            main_content = soup.find('body') or soup
        
        # Extract text content
        # Remove script, style, and nav elements
        for element in main_content.find_all(['script', 'style', 'nav', 'footer', 'header']):
            element.decompose()
        
        # Get all text
        text = main_content.get_text(separator=' ', strip=True)
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        # Truncate if too long, but at sentence boundary
        if len(text) > max_length:
            truncated = text[:max_length]
            # Find last sentence end
            last_period = max(truncated.rfind('.'), truncated.rfind('!'), truncated.rfind('?'))
            if last_period > max_length * 0.5:  # At least 50% of max length
                text = truncated[:last_period + 1]
            else:
                text = truncated + '...'
        
        return text
    
    @staticmethod
    def extract_structured_content(soup):
        """Extract content in a structured format with headings and paragraphs"""
        content_blocks = []
        
        # Find main content area
        main_content = soup.find('main') or soup.find('article') or soup.find('div', class_=re.compile(r'content|main', re.I)) or soup
        
        # Remove unwanted elements
        for element in main_content.find_all(['script', 'style', 'nav', 'footer', 'header']):
            element.decompose()
        
        # Extract headings and paragraphs
        for elem in main_content.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p']):
            text = elem.get_text(strip=True)
            if len(text) > 20:  # Meaningful content
                block = {
                    'type': elem.name,
                    'text': text
                }
                content_blocks.append(block)
        
        return content_blocks[:50]  # Limit to 50 blocks


class WebCrawler:
    """Main web crawler orchestrator"""
    
    def __init__(self, use_selenium=False, timeout=10, config=None):
        # Accept config or create default
        if config is None:
            config = CrawlerConfig()
            config.use_selenium = use_selenium
            config.timeout = timeout
        
        self.config = config
        self.use_selenium = config.use_selenium
        self.timeout = config.timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.driver = None
        
    def _init_selenium(self):
        """Initialize Selenium WebDriver"""
        if not self.driver:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
    
    def fetch_page(self, url):
        """Fetch a web page using requests or Selenium"""
        try:
            if self.use_selenium:
                self._init_selenium()
                self.driver.get(url)
                time.sleep(2)  # Wait for JavaScript to load
                html = self.driver.page_source
            else:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                html = response.text
            
            return html
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return None
    
    def crawl_website(self, url):
        """Crawl a website and extract all relevant information"""
        logger.info(f"Crawling: {url}")
        
        result = {
            'url': url,
            'status': 'success',
            'emails': [],
            'phones': [],
            'social_media': {},
            'about_info': '',
            'team_members': [],
            'about_pages': [],
            'team_pages': [],
            'contact_pages': [],
            'services_pages': [],
            'imprint_pages': [],
            # New: Full page content
            'homepage_content': '',
            'about_page_content': '',
            'team_page_content': '',
            'contact_page_content': '',
            'services_page_content': '',
            'imprint_page_content': '',
            # New: Enhanced data
            'address': '',
            'has_booking': False,
            'booking_methods': [],
            # Enhanced contact extraction
            'messaging_apps': {},
            'business_hours': '',
            'contact_forms': [],
            'video_call_links': {},
            # Structured data
            'schema_org_data': [],
            'opengraph_data': {},
            'twitter_card_data': {},
            # Industry & language
            'detected_industry': '',
            'industry_confidence': 0.0,
            'detected_language': '',
            'language_confidence': 0.0,
            # Company info
            'company_size': '',
            'founding_year': None,
            # Quality metrics
            'completeness_score': 0,
            'data_quality_grade': '',
            'missing_fields': [],
            # Enhanced error tracking
            'error': None,
            'error_type': None,
            'error_details': ''
        }
        
        try:
            # Fetch main page
            html = self.fetch_page(url)
            if not html:
                result['status'] = 'failed'
                result['error'] = 'Failed to fetch homepage'
                result['error_type'] = 'fetch_error'
                result['error_details'] = 'Could not retrieve homepage HTML. Possible reasons: timeout, DNS error, connection refused, or invalid URL.'
                return result
            
            soup = BeautifulSoup(html, 'lxml')
            
            # Extract homepage content
            result['homepage_content'] = ContentExtractor.extract_page_content(soup, max_length=30000)
            
            # Extract contact information from main page
            text_content = soup.get_text()
            result['emails'] = ContactExtractor.extract_emails(text_content, html)
            result['phones'] = ContactExtractor.extract_phones(text_content)
            result['social_media'] = ContactExtractor.extract_social_media(html, soup)
            
            # Enhanced contact extraction (if enabled)
            if ENHANCEMENTS_AVAILABLE and self.config.extract_messaging_apps:
                result['messaging_apps'] = EnhancedContactExtractor.extract_messaging_apps(html, text_content)
            
            if ENHANCEMENTS_AVAILABLE and self.config.extract_business_hours:
                result['business_hours'] = EnhancedContactExtractor.extract_business_hours(text_content)
            
            if ENHANCEMENTS_AVAILABLE and self.config.detect_contact_forms:
                result['contact_forms'] = EnhancedContactExtractor.detect_contact_forms(soup, url)
            
            if ENHANCEMENTS_AVAILABLE and self.config.extract_video_call_links:
                result['video_call_links'] = EnhancedContactExtractor.extract_video_call_links(html)
            
            # Structured data extraction (if enabled)
            if ENHANCEMENTS_AVAILABLE and self.config.extract_schema_org:
                result['schema_org_data'] = StructuredDataParser.parse_json_ld(soup)
            
            if ENHANCEMENTS_AVAILABLE and self.config.extract_opengraph:
                result['opengraph_data'] = StructuredDataParser.parse_opengraph(soup)
            
            if ENHANCEMENTS_AVAILABLE and self.config.extract_twitter_cards:
                result['twitter_card_data'] = StructuredDataParser.parse_twitter_cards(soup)
            
            # Language detection (if enabled)
            if ENHANCEMENTS_AVAILABLE and self.config.detect_language:
                lang_info = LanguageDetector.detect_language(soup, text_content)
                result['detected_language'] = lang_info.get('language', '')
                result['language_confidence'] = lang_info.get('confidence', 0.0)
            
            # Industry detection (if enabled)
            if ENHANCEMENTS_AVAILABLE and self.config.detect_industry:
                industry_info = IndustryDetector.detect_industry(text_content, url)
                result['detected_industry'] = industry_info.get('industry', '')
                result['industry_confidence'] = industry_info.get('confidence', 0.0)
            
            # Company info extraction (if enabled)
            if ENHANCEMENTS_AVAILABLE and self.config.extract_company_info:
                size_info = CompanyInfoExtractor.extract_company_size(text_content)
                result['company_size'] = size_info.get('size', '')
                
                year_info = CompanyInfoExtractor.extract_founding_year(text_content)
                result['founding_year'] = year_info.get('year', None)
            
            # Try sitemap-based URL discovery first
            sitemap_urls = SitemapParser.discover_and_parse(url, self.session, self.timeout)
            
            if sitemap_urls:
                # Use sitemap URLs
                result['about_pages'] = sitemap_urls.get('about', [])
                result['team_pages'] = sitemap_urls.get('team', [])
                result['contact_pages'] = sitemap_urls.get('contact', [])
                result['services_pages'] = sitemap_urls.get('services', [])
                result['imprint_pages'] = sitemap_urls.get('imprint', [])
            else:
                # Fallback to homepage link parsing
                logger.info(f"  ✗ No sitemap found, using homepage link parsing")
                result['about_pages'] = PageAnalyzer.find_about_pages(soup, url)
                result['team_pages'] = PageAnalyzer.find_team_pages(soup, url)
                result['contact_pages'] = PageAnalyzer.find_contact_pages(soup, url)
                result['services_pages'] = PageAnalyzer.find_services_pages(soup, url)
                result['imprint_pages'] = PageAnalyzer.find_imprint_pages(soup, url)
            
            # Extract address from homepage
            result['address'] = PageAnalyzer.extract_address(text_content)
            
            # Detect booking capability
            booking_info = PageAnalyzer.detect_booking_capability(text_content, html)
            result['has_booking'] = booking_info['has_booking']
            result['booking_methods'] = booking_info['methods']
            
            # Crawl About page if found
            if result['about_pages']:
                about_url = result['about_pages'][0]
                logger.info(f"  → Crawling About page: {about_url}")
                about_html = self.fetch_page(about_url)
                if about_html:
                    about_soup = BeautifulSoup(about_html, 'lxml')
                    
                    # Extract full about page content
                    result['about_page_content'] = ContentExtractor.extract_page_content(about_soup, max_length=3000)
                    
                    # Extract about info summary (for backward compatibility)
                    about_text = ''
                    main_content = about_soup.find(['main', 'article']) or about_soup.find('div', class_=re.compile(r'content|main|about', re.I))
                    if main_content:
                        paragraphs = main_content.find_all('p')
                    else:
                        paragraphs = about_soup.find_all('p')
                    
                    meaningful_paragraphs = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 50]
                    
                    if meaningful_paragraphs:
                        about_text = ' '.join(meaningful_paragraphs[:3])
                        if len(about_text) > 500:
                            truncated = about_text[:500]
                            last_period = max(truncated.rfind('.'), truncated.rfind('!'), truncated.rfind('?'))
                            if last_period > 200:
                                about_text = truncated[:last_period + 1]
                            else:
                                about_text = truncated + '...'
                    
                    result['about_info'] = about_text
                    
                    # Extract emails from about page
                    about_text_full = about_soup.get_text()
                    about_html_full = str(about_soup)
                    new_emails = ContactExtractor.extract_emails(about_text_full, about_html_full)
                    result['emails'].extend(new_emails)
                    result['emails'] = list(set(result['emails']))
            
            # Crawl Team page if found
            if result['team_pages']:
                team_url = result['team_pages'][0]
                logger.info(f"  → Crawling Team page: {team_url}")
                team_html = self.fetch_page(team_url)
                if team_html:
                    team_soup = BeautifulSoup(team_html, 'lxml')
                    
                    # Extract full team page content
                    result['team_page_content'] = ContentExtractor.extract_page_content(team_soup, max_length=3000)
                    
                    # Extract team members
                    result['team_members'] = TeamExtractor.extract_team_members(team_soup)
            
            # If no team members found on team page, try main page
            if not result['team_members']:
                result['team_members'] = TeamExtractor.extract_team_members(soup)
            
            # Crawl Contact page for additional contact info
            if result['contact_pages']:
                contact_url = result['contact_pages'][0]
                logger.info(f"  → Crawling Contact page: {contact_url}")
                contact_html = self.fetch_page(contact_url)
                if contact_html:
                    contact_soup = BeautifulSoup(contact_html, 'lxml')
                    
                    # Extract full contact page content
                    result['contact_page_content'] = ContentExtractor.extract_page_content(contact_soup, max_length=2000)
                    
                    # Extract contact information
                    contact_text = contact_soup.get_text()
                    contact_html_str = str(contact_soup)
                    new_emails = ContactExtractor.extract_emails(contact_text, contact_html_str)
                    new_phones = ContactExtractor.extract_phones(contact_text)
                    result['emails'].extend(new_emails)
                    result['phones'].extend(new_phones)
                    result['emails'] = list(set(result['emails']))
                    result['phones'] = list(set(result['phones']))
                    
                    # Extract address if not found yet
                    if not result['address']:
                        result['address'] = PageAnalyzer.extract_address(contact_text)
            
            # Crawl Services page if found
            if result['services_pages']:
                services_url = result['services_pages'][0]
                logger.info(f"  → Crawling Services page: {services_url}")
                services_html = self.fetch_page(services_url)
                if services_html:
                    services_soup = BeautifulSoup(services_html, 'lxml')
                    
                    # Extract full services page content
                    result['services_page_content'] = ContentExtractor.extract_page_content(services_soup, max_length=3000)
            
            # Crawl Imprint page if found
            if result['imprint_pages']:
                imprint_url = result['imprint_pages'][0]
                logger.info(f"  → Crawling Imprint page: {imprint_url}")
                imprint_html = self.fetch_page(imprint_url)
                if imprint_html:
                    imprint_soup = BeautifulSoup(imprint_html, 'lxml')
                    
                    # Extract full imprint page content
                    result['imprint_page_content'] = ContentExtractor.extract_page_content(imprint_soup, max_length=3000)
                    
                    # Extract additional contact info from imprint (often contains legal contact details)
                    imprint_text = imprint_soup.get_text()
                    imprint_html_str = str(imprint_soup)
                    new_emails = ContactExtractor.extract_emails(imprint_text, imprint_html_str)
                    new_phones = ContactExtractor.extract_phones(imprint_text)
                    result['emails'].extend(new_emails)
                    result['phones'].extend(new_phones)
                    result['emails'] = list(set(result['emails']))
                    result['phones'] = list(set(result['phones']))
                    
                    # Extract address from imprint if not found yet (imprints often have legal address)
                    if not result['address']:
                        result['address'] = PageAnalyzer.extract_address(imprint_text)
            
            # Calculate quality score (if enabled)
            if ENHANCEMENTS_AVAILABLE and self.config.score_data_quality:
                quality_info = QualityScorer.score_completeness(result)
                result['completeness_score'] = quality_info.get('score', 0)
                result['data_quality_grade'] = quality_info.get('grade', '')
                result['missing_fields'] = quality_info.get('missing_fields', [])
                logger.info(f"  → Data Quality: {quality_info.get('grade', 'N/A')} ({quality_info.get('score', 0)}/100)")
            
            logger.info(f"Successfully crawled: {url}")
            
        except requests.exceptions.Timeout as e:
            logger.error(f"Timeout error crawling {url}: {str(e)}")
            result['status'] = 'failed'
            result['error'] = 'Request timeout'
            result['error_type'] = 'timeout'
            result['error_details'] = f'The website took too long to respond (>{self.timeout}s). The server may be slow or overloaded.'
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error crawling {url}: {str(e)}")
            result['status'] = 'failed'
            result['error'] = 'Connection error'
            result['error_type'] = 'connection_error'
            result['error_details'] = 'Could not connect to the website. Possible reasons: website is down, DNS resolution failed, or network issues.'
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error crawling {url}: {str(e)}")
            result['status'] = 'failed'
            result['error'] = f'HTTP {e.response.status_code} error'
            result['error_type'] = 'http_error'
            result['error_details'] = f'Server returned HTTP {e.response.status_code}. Common codes: 404 (Not Found), 403 (Forbidden), 500 (Server Error).'
        except Exception as e:
            logger.error(f"Error crawling {url}: {str(e)}")
            result['status'] = 'failed'
            result['error'] = str(e)
            result['error_type'] = 'unknown_error'
            result['error_details'] = f'Unexpected error: {type(e).__name__}. {str(e)}'
        
        return result
    
    def crawl_multiple(self, urls, progress_callback=None):
        """Crawl multiple websites"""
        results = []
        total = len(urls)
        
        for idx, url in enumerate(urls):
            result = self.crawl_website(url)
            results.append(result)
            
            if progress_callback:
                progress_callback(idx + 1, total, url)
            
            # Be polite - add delay between requests
            time.sleep(1)
        
        return results
    
    def close(self):
        """Clean up resources"""
        if self.driver:
            self.driver.quit()
            self.driver = None


if __name__ == '__main__':
    # Test the crawler
    crawler = WebCrawler(use_selenium=False)
    
    test_urls = [
        'https://www.example.com',
    ]
    
    results = crawler.crawl_multiple(test_urls)
    
    for result in results:
        print(f"\n{'='*50}")
        print(f"URL: {result['url']}")
        print(f"Status: {result['status']}")
        print(f"Emails: {result['emails']}")
        print(f"Phones: {result['phones']}")
        print(f"Social Media: {result['social_media']}")
        print(f"Team Members: {result['team_members']}")
        print(f"About: {result['about_info'][:100]}...")
    
    crawler.close()
