"""
AI-powered data cleaning and enrichment for web crawler results
"""
import os
import json
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


class AIEnricher:
    """Uses AI to clean and enrich crawled data"""
    
    def __init__(self, api_key=None):
        """Initialize with OpenAI API key"""
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = None
        
        if self.api_key:
            try:
                # Initialize OpenAI client - use only api_key parameter
                self.client = OpenAI(api_key=self.api_key)
                logger.info("AI Enricher initialized with OpenAI")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {str(e)}")
                self.client = None
        else:
            logger.warning("No OpenAI API key found. AI features disabled.")
    
    def is_enabled(self):
        """Check if AI features are enabled"""
        return self.client is not None
    
    def enrich_result(self, result):
        """Enrich a single crawl result with AI"""
        if not self.is_enabled():
            return result
        
        try:
            # Prepare data for AI analysis
            data_summary = {
                'url': result['url'],
                'homepage_content': result.get('homepage_content', '')[:1000],
                'about_content': result.get('about_page_content', '')[:1000],
                'team_content': result.get('team_page_content', '')[:500],
                'services_content': result.get('services_page_content', '')[:1000],
                'contact_content': result.get('contact_page_content', '')[:500],
                'raw_emails': result.get('emails', []),
                'raw_phones': result.get('phones', []),
                'raw_team': result.get('team_members', []),
            }
            
            # Create AI prompt
            prompt = self._create_enrichment_prompt(data_summary)
            
            # Call OpenAI
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a data extraction and cleaning expert. Extract structured information from website content and return valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            # Parse AI response
            ai_data = json.loads(response.choices[0].message.content)
            
            # Merge AI-enriched data with original result
            result['ai_enriched'] = True
            result['business_name'] = ai_data.get('business_name', '')
            result['business_type'] = ai_data.get('business_type', '')
            result['services'] = ai_data.get('services', [])
            result['address'] = ai_data.get('address', result.get('address', ''))
            result['has_booking'] = ai_data.get('has_booking', result.get('has_booking', False))
            result['booking_methods'] = ai_data.get('booking_methods', result.get('booking_methods', []))
            result['key_people'] = ai_data.get('key_people', [])
            result['business_description'] = ai_data.get('business_description', '')
            
            logger.info(f"AI enrichment successful for {result['url']}")
            
        except Exception as e:
            logger.error(f"AI enrichment failed for {result['url']}: {str(e)}")
            result['ai_enriched'] = False
        
        return result
    
    def _create_enrichment_prompt(self, data):
        """Create prompt for AI enrichment"""
        return f"""Analyze this website data and extract structured information. Return ONLY valid JSON with no markdown formatting.

Website: {data['url']}

Homepage Content:
{data['homepage_content']}

About Content:
{data['about_content']}

Services Content:
{data['services_content']}

Team Content:
{data['team_content']}

Contact Content:
{data['contact_content']}

Raw Data:
- Emails: {data['raw_emails']}
- Phones: {data['raw_phones']}
- Team: {data['raw_team']}

Extract and return JSON with these fields:
{{
  "business_name": "Official business name",
  "business_type": "Type of business (e.g., Beauty Salon, Consulting Firm, etc.)",
  "services": ["List of main services offered"],
  "address": "Full physical address if found",
  "has_booking": true/false,
  "booking_methods": ["online", "phone", "email", etc.],
  "key_people": [
    {{"name": "Full Name", "role": "Title/Position"}}
  ],
  "business_description": "One sentence description of what the business does"
}}

Rules:
- Only include information you're confident about
- Use empty string "" for missing text fields
- Use empty array [] for missing list fields
- Use false for has_booking if unclear
- Extract actual names and roles from team content
- Identify booking capability from words like "book", "schedule", "appointment", "reserve"
"""
    
    def batch_enrich(self, results, max_items=None):
        """Enrich multiple results"""
        if not self.is_enabled():
            logger.warning("AI enrichment skipped - no API key")
            return results
        
        enriched = []
        count = 0
        
        for result in results:
            if max_items and count >= max_items:
                enriched.append(result)
                continue
            
            if result['status'] == 'success':
                enriched_result = self.enrich_result(result)
                enriched.append(enriched_result)
                count += 1
            else:
                enriched.append(result)
        
        return enriched


if __name__ == '__main__':
    # Test the AI enricher
    enricher = AIEnricher()
    
    test_result = {
        'url': 'https://example.com',
        'status': 'success',
        'homepage_content': 'Welcome to ABC Beauty Salon. We offer microblading, permanent makeup, and aesthetic training.',
        'about_page_content': 'Founded by Jane Smith in 2015, we are located at 123 Main St, New York, NY.',
        'services_page_content': 'Our services include: Microblading, Lip Blushing, Eyeliner Tattoo, Training Courses',
        'team_page_content': 'Jane Smith - Founder & Lead Artist. John Doe - Senior Technician.',
        'contact_page_content': 'Book your appointment online or call us at (555) 123-4567',
        'emails': ['info@abcbeauty.com'],
        'phones': ['(555) 123-4567'],
        'team_members': ['Jane Smith - Founder']
    }
    
    if enricher.is_enabled():
        enriched = enricher.enrich_result(test_result)
        print(json.dumps(enriched, indent=2))
    else:
        print("Set OPENAI_API_KEY environment variable to test AI enrichment")
