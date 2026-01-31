"""
Advanced crawler enhancement classes
Provides additional extraction, validation, and analysis capabilities
"""

import re
import json
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)

# Optional imports with fallbacks
try:
    import dns.resolver
    DNS_AVAILABLE = True
except ImportError:
    DNS_AVAILABLE = False
    logger.warning("dnspython not installed - email validation disabled")

try:
    import phonenumbers
    PHONENUMBERS_AVAILABLE = True
except ImportError:
    PHONENUMBERS_AVAILABLE = False
    logger.warning("phonenumbers not installed - phone validation disabled")

try:
    from langdetect import detect, LangDetectException
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False
    logger.warning("langdetect not installed - language detection disabled")


class EnhancedContactExtractor:
    """Extended contact information extraction"""
    
    # Messaging app patterns
    MESSAGING_PATTERNS = {
        'whatsapp': r'(?:wa\.me|whatsapp\.com|api\.whatsapp\.com)/([0-9]+)',
        'telegram': r't\.me/([a-zA-Z0-9_]+)',
        'wechat': r'wechat[:\s]+([a-zA-Z0-9_]+)',
        'signal': r'signal[:\s]+([a-zA-Z0-9_]+)',
    }
    
    # Video call link patterns
    VIDEO_PATTERNS = {
        'zoom': r'zoom\.us/j/([0-9]+)',
        'meet': r'meet\.google\.com/([a-z-]+)',
        'teams': r'teams\.microsoft\.com/l/meetup-join/([^"\'>\s]+)',
        'webex': r'webex\.com/meet/([a-zA-Z0-9]+)',
    }
    
    # Business hours pattern
    HOURS_PATTERN = r'(?:hours?|open|opening|horaires?|öffnungszeiten)[:\s]*([0-9]{1,2}:[0-9]{2}\s*(?:am|pm)?.*?[0-9]{1,2}:[0-9]{2}\s*(?:am|pm)?)'
    
    @staticmethod
    def extract_messaging_apps(html_content, text_content=''):
        """Extract messaging app links"""
        messaging = {}
        
        search_content = html_content + ' ' + text_content
        
        for platform, pattern in EnhancedContactExtractor.MESSAGING_PATTERNS.items():
            matches = re.findall(pattern, search_content, re.IGNORECASE)
            if matches:
                cleaned = list(set([m.strip() for m in matches if m]))
                if cleaned:
                    messaging[platform] = cleaned
        
        return messaging
    
    @staticmethod
    def extract_video_call_links(html_content):
        """Extract video call meeting links"""
        video_links = {}
        
        for platform, pattern in EnhancedContactExtractor.VIDEO_PATTERNS.items():
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            if matches:
                cleaned = list(set([m.strip() for m in matches if m]))
                if cleaned:
                    video_links[platform] = cleaned
        
        return video_links
    
    @staticmethod
    def extract_business_hours(text_content):
        """Extract business hours from text"""
        matches = re.findall(EnhancedContactExtractor.HOURS_PATTERN, text_content, re.IGNORECASE)
        if matches:
            # Return first match, cleaned up
            hours = matches[0].strip()
            if len(hours) > 10 and len(hours) < 200:
                return hours
        return ''
    
    @staticmethod
    def detect_contact_forms(soup, base_url):
        """Detect contact form URLs"""
        from urllib.parse import urljoin
        
        contact_forms = []
        
        # Look for forms with contact-related attributes
        forms = soup.find_all('form')
        for form in forms:
            form_str = str(form).lower()
            if any(keyword in form_str for keyword in ['contact', 'inquiry', 'message', 'email']):
                action = form.get('action', '')
                if action:
                    full_url = urljoin(base_url, action)
                    contact_forms.append(full_url)
        
        return list(set(contact_forms))


class DataValidator:
    """Validation and verification of extracted data"""
    
    @staticmethod
    def validate_email_dns(email):
        """Validate email by checking DNS MX records"""
        if not DNS_AVAILABLE:
            return {'valid': None, 'confidence': 0.5, 'reason': 'DNS validation unavailable'}
        
        try:
            domain = email.split('@')[1]
            mx_records = dns.resolver.resolve(domain, 'MX')
            if mx_records:
                return {'valid': True, 'confidence': 0.9, 'reason': 'MX records found'}
        except dns.resolver.NXDOMAIN:
            return {'valid': False, 'confidence': 0.9, 'reason': 'Domain does not exist'}
        except dns.resolver.NoAnswer:
            return {'valid': False, 'confidence': 0.7, 'reason': 'No MX records'}
        except Exception as e:
            return {'valid': None, 'confidence': 0.3, 'reason': f'DNS error: {str(e)}'}
        
        return {'valid': False, 'confidence': 0.5, 'reason': 'Unknown'}
    
    @staticmethod
    def validate_phone_format(phone, default_region='US'):
        """Validate phone number format"""
        if not PHONENUMBERS_AVAILABLE:
            return {'valid': None, 'confidence': 0.5, 'formatted': phone, 'reason': 'Phone validation unavailable'}
        
        try:
            parsed = phonenumbers.parse(phone, default_region)
            is_valid = phonenumbers.is_valid_number(parsed)
            formatted = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
            
            return {
                'valid': is_valid,
                'confidence': 0.9 if is_valid else 0.3,
                'formatted': formatted,
                'reason': 'Valid format' if is_valid else 'Invalid format'
            }
        except Exception as e:
            return {'valid': False, 'confidence': 0.2, 'formatted': phone, 'reason': str(e)}
    
    @staticmethod
    def cross_reference_contacts(all_contacts):
        """Cross-reference contact info across pages for verification"""
        # Count occurrences of each contact
        email_counts = {}
        phone_counts = {}
        
        for page_contacts in all_contacts:
            for email in page_contacts.get('emails', []):
                email_counts[email] = email_counts.get(email, 0) + 1
            for phone in page_contacts.get('phones', []):
                phone_counts[phone] = phone_counts.get(phone, 0) + 1
        
        # Higher confidence for contacts found on multiple pages
        verified_emails = {email: count for email, count in email_counts.items() if count > 1}
        verified_phones = {phone: count for phone, count in phone_counts.items() if count > 1}
        
        return {
            'verified_emails': verified_emails,
            'verified_phones': verified_phones,
            'email_confidence': {email: min(0.5 + (count * 0.2), 1.0) for email, count in email_counts.items()},
            'phone_confidence': {phone: min(0.5 + (count * 0.2), 1.0) for phone, count in phone_counts.items()}
        }


class StructuredDataParser:
    """Parse structured data formats"""
    
    @staticmethod
    def parse_json_ld(soup):
        """Extract JSON-LD schema.org data"""
        structured_data = []
        
        scripts = soup.find_all('script', type='application/ld+json')
        for script in scripts:
            try:
                data = json.loads(script.string)
                structured_data.append(data)
            except:
                continue
        
        return structured_data
    
    @staticmethod
    def parse_opengraph(soup):
        """Extract OpenGraph metadata"""
        og_data = {}
        
        og_tags = soup.find_all('meta', property=re.compile(r'^og:'))
        for tag in og_tags:
            property_name = tag.get('property', '').replace('og:', '')
            content = tag.get('content', '')
            if property_name and content:
                og_data[property_name] = content
        
        return og_data
    
    @staticmethod
    def parse_twitter_cards(soup):
        """Extract Twitter Card metadata"""
        twitter_data = {}
        
        twitter_tags = soup.find_all('meta', attrs={'name': re.compile(r'^twitter:')})
        for tag in twitter_tags:
            name = tag.get('name', '').replace('twitter:', '')
            content = tag.get('content', '')
            if name and content:
                twitter_data[name] = content
        
        return twitter_data
    
    @staticmethod
    def extract_company_from_schema(schema_data):
        """Extract company information from schema.org data"""
        company_info = {}
        
        for item in schema_data:
            if isinstance(item, dict):
                schema_type = item.get('@type', '')
                if schema_type in ['Organization', 'LocalBusiness', 'Corporation']:
                    company_info['name'] = item.get('name', '')
                    company_info['description'] = item.get('description', '')
                    company_info['founding_date'] = item.get('foundingDate', '')
                    company_info['email'] = item.get('email', '')
                    company_info['phone'] = item.get('telephone', '')
                    
                    # Address
                    address = item.get('address', {})
                    if isinstance(address, dict):
                        company_info['address'] = f"{address.get('streetAddress', '')} {address.get('addressLocality', '')} {address.get('postalCode', '')}".strip()
        
        return company_info


class LanguageDetector:
    """Detect and handle multiple languages"""
    
    @staticmethod
    def detect_language(soup, text_content):
        """Auto-detect page language"""
        # Method 1: Check HTML lang attribute
        html_tag = soup.find('html')
        if html_tag and html_tag.get('lang'):
            lang = html_tag.get('lang').split('-')[0].lower()
            return {'language': lang, 'confidence': 0.9, 'method': 'html_attribute'}
        
        # Method 2: Check meta tags
        meta_lang = soup.find('meta', attrs={'http-equiv': 'content-language'})
        if meta_lang:
            lang = meta_lang.get('content', '').split('-')[0].lower()
            if lang:
                return {'language': lang, 'confidence': 0.8, 'method': 'meta_tag'}
        
        # Method 3: Use langdetect library
        if LANGDETECT_AVAILABLE and text_content:
            try:
                # Use first 1000 chars for detection
                sample = text_content[:1000]
                detected_lang = detect(sample)
                return {'language': detected_lang, 'confidence': 0.7, 'method': 'langdetect'}
            except LangDetectException:
                pass
        
        return {'language': 'unknown', 'confidence': 0.0, 'method': 'none'}


class IndustryDetector:
    """Detect business industry and category"""
    
    INDUSTRY_KEYWORDS = {
        'technology': ['software', 'saas', 'tech', 'digital', 'ai', 'cloud', 'app', 'platform', 'api', 'data'],
        'healthcare': ['medical', 'health', 'clinic', 'hospital', 'doctor', 'patient', 'care', 'wellness', 'therapy'],
        'finance': ['bank', 'finance', 'investment', 'insurance', 'loan', 'credit', 'wealth', 'trading'],
        'retail': ['shop', 'store', 'ecommerce', 'retail', 'shopping', 'boutique', 'marketplace'],
        'education': ['school', 'university', 'training', 'education', 'learning', 'course', 'academy', 'tutor'],
        'real_estate': ['property', 'real estate', 'housing', 'apartment', 'rental', 'lease', 'realty'],
        'legal': ['law', 'legal', 'attorney', 'lawyer', 'court', 'litigation', 'counsel'],
        'consulting': ['consulting', 'consultant', 'advisory', 'strategy', 'management'],
        'manufacturing': ['manufacturing', 'production', 'factory', 'industrial', 'machinery'],
        'hospitality': ['hotel', 'restaurant', 'hospitality', 'catering', 'accommodation', 'resort'],
        'beauty': ['salon', 'spa', 'beauty', 'cosmetic', 'makeup', 'hair', 'nail', 'aesthetic'],
    }
    
    @staticmethod
    def detect_industry(text_content, url=''):
        """Detect industry from content and URL"""
        text_lower = text_content.lower()
        url_lower = url.lower()
        
        industry_scores = {}
        
        for industry, keywords in IndustryDetector.INDUSTRY_KEYWORDS.items():
            score = 0
            for keyword in keywords:
                # Count occurrences in text
                score += text_lower.count(keyword) * 2
                # Bonus for URL match
                if keyword in url_lower:
                    score += 5
            
            if score > 0:
                industry_scores[industry] = score
        
        if not industry_scores:
            return {'industry': 'unknown', 'confidence': 0.0, 'alternatives': []}
        
        # Sort by score
        sorted_industries = sorted(industry_scores.items(), key=lambda x: x[1], reverse=True)
        top_industry = sorted_industries[0][0]
        top_score = sorted_industries[0][1]
        
        # Calculate confidence (normalize score)
        confidence = min(top_score / 20.0, 1.0)
        
        # Get alternatives
        alternatives = [{'industry': ind, 'score': score} for ind, score in sorted_industries[1:4]]
        
        return {
            'industry': top_industry,
            'confidence': confidence,
            'alternatives': alternatives
        }


class CompanyInfoExtractor:
    """Extract company-specific information"""
    
    SIZE_INDICATORS = {
        'startup': ['startup', 'early stage', 'seed', 'pre-seed'],
        'small': ['small business', '1-10 employees', 'boutique', 'independent'],
        'medium': ['growing', '10-50 employees', '50-200', 'mid-size'],
        'large': ['enterprise', '200+', 'fortune', 'global', 'multinational', '500+'],
    }
    
    @staticmethod
    def extract_company_size(text_content):
        """Extract company size indicators"""
        text_lower = text_content.lower()
        
        for size, indicators in CompanyInfoExtractor.SIZE_INDICATORS.items():
            for indicator in indicators:
                if indicator in text_lower:
                    return {'size': size, 'indicator': indicator, 'confidence': 0.7}
        
        # Look for employee count patterns
        employee_pattern = r'(\d+)\+?\s*employees?'
        matches = re.findall(employee_pattern, text_lower)
        if matches:
            count = int(matches[0])
            if count < 10:
                size = 'small'
            elif count < 50:
                size = 'medium'
            else:
                size = 'large'
            return {'size': size, 'indicator': f'{count} employees', 'confidence': 0.9}
        
        return {'size': 'unknown', 'indicator': '', 'confidence': 0.0}
    
    @staticmethod
    def extract_founding_year(text_content):
        """Extract company founding year"""
        # Look for patterns like "founded in 2020", "since 2015", "established 2010"
        patterns = [
            r'founded\s+in\s+(\d{4})',
            r'since\s+(\d{4})',
            r'established\s+(\d{4})',
            r'est\.?\s+(\d{4})',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text_content, re.IGNORECASE)
            if matches:
                year = int(matches[0])
                # Sanity check (between 1800 and current year + 1)
                if 1800 <= year <= 2027:
                    return {'year': year, 'confidence': 0.8}
        
        return {'year': None, 'confidence': 0.0}


class QualityScorer:
    """Score data quality and completeness"""
    
    REQUIRED_FIELDS = ['emails', 'phones', 'about_info', 'homepage_content']
    OPTIONAL_FIELDS = ['social_media', 'team_members', 'address', 'services_pages']
    BONUS_FIELDS = ['imprint_pages', 'business_hours', 'messaging_apps']
    
    @staticmethod
    def score_completeness(result):
        """Calculate data completeness score"""
        score = 0
        max_score = 100
        missing_fields = []
        
        # Required fields: 15 points each (60 total)
        for field in QualityScorer.REQUIRED_FIELDS:
            value = result.get(field, None)
            if value and (isinstance(value, list) and len(value) > 0 or isinstance(value, str) and len(value) > 0):
                score += 15
            else:
                missing_fields.append(field)
        
        # Optional fields: 5 points each (20 total)
        for field in QualityScorer.OPTIONAL_FIELDS:
            value = result.get(field, None)
            if value and (isinstance(value, list) and len(value) > 0 or isinstance(value, str) and len(value) > 0 or isinstance(value, dict) and len(value) > 0):
                score += 5
        
        # Bonus fields: 5 points each (20 total)
        for field in QualityScorer.BONUS_FIELDS:
            value = result.get(field, None)
            if value and (isinstance(value, list) and len(value) > 0 or isinstance(value, str) and len(value) > 0 or isinstance(value, dict) and len(value) > 0):
                score += 5
        
        return {
            'score': min(score, max_score),
            'percentage': min(score / max_score * 100, 100),
            'missing_fields': missing_fields,
            'grade': 'A' if score >= 80 else 'B' if score >= 60 else 'C' if score >= 40 else 'D'
        }
