from flask import Flask, request, jsonify, send_file, render_template
import os
import uuid
import threading
from datetime import datetime
from crawler_engine import WebCrawler, CrawlerConfig
from data_exporter import DataExporter
from ai_enricher import AIEnricher
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Store active crawl jobs
crawl_jobs = {}

# Ensure directories exist
os.makedirs('results', exist_ok=True)
os.makedirs('uploads', exist_ok=True)


class CrawlJob:
    """Represents a crawl job with progress tracking"""
    
    def __init__(self, job_id, urls, enable_ai=False, config=None):
        self.job_id = job_id
        self.urls = urls
        self.total = len(urls)
        self.completed = 0
        self.current_url = None
        self.status = 'pending'  # pending, running, completed, failed
        self.results = []
        self.error = None
        self.started_at = None
        self.completed_at = None
        self.export_files = {}
        self.enable_ai = enable_ai
        self.config = config if config else CrawlerConfig()  # Store crawler config
    
    def to_dict(self):
        """Convert job to dictionary for JSON response"""
        return {
            'job_id': self.job_id,
            'status': self.status,
            'total': self.total,
            'completed': self.completed,
            'current_url': self.current_url,
            'progress_percent': int((self.completed / self.total * 100)) if self.total > 0 else 0,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'error': self.error,
            'export_files': self.export_files
        }


def run_crawl_job(job_id):
    """Run a crawl job in the background"""
    job = crawl_jobs.get(job_id)
    if not job:
        return
    
    try:
        job.status = 'running'
        job.started_at = datetime.now()
        
        # Initialize crawler with config
        crawler = WebCrawler(config=job.config)
        
        # Progress callback
        def progress_callback(completed, total, current_url):
            job.completed = completed
            job.current_url = current_url
            logger.info(f"Job {job_id}: {completed}/{total} - {current_url}")
        
        # Run the crawl
        job.results = crawler.crawl_multiple(job.urls, progress_callback)
        
        # AI enrichment if enabled
        if job.enable_ai:
            logger.info(f"Job {job_id}: Starting AI enrichment...")
            enricher = AIEnricher()
            if enricher.is_enabled():
                job.results = enricher.batch_enrich(job.results)
                logger.info(f"Job {job_id}: AI enrichment completed")
            else:
                logger.warning(f"Job {job_id}: AI enrichment requested but no API key found")
        
        # Export results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        json_path = f'results/crawl_{job_id}_{timestamp}.json'
        csv_path = f'results/crawl_{job_id}_{timestamp}.csv'
        
        job.export_files = DataExporter.export_both(job.results, json_path, csv_path)
        
        # Clean up
        crawler.close()
        
        job.status = 'completed'
        job.completed_at = datetime.now()
        
        logger.info(f"Job {job_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {str(e)}")
        job.status = 'failed'
        job.error = str(e)
        job.completed_at = datetime.now()


def parse_config_from_request(config_data):
    """Parse crawler configuration from request data"""
    config = CrawlerConfig()
    
    # Use preset if specified
    if 'preset' in config_data:
        preset = config_data['preset']
        if preset == 'minimal':
            return config.get_minimal_config()
        elif preset == 'lead_generation':
            return config.get_lead_generation_config()
        elif preset == 'research':
            return config.get_research_config()
    
    # Core settings
    if 'timeout' in config_data:
        config.timeout = int(config_data['timeout'])
    if 'use_selenium' in config_data:
        config.use_selenium = bool(config_data['use_selenium'])
    
    # Contact extraction
    if 'extract_messaging_apps' in config_data:
        config.extract_messaging_apps = bool(config_data['extract_messaging_apps'])
    if 'extract_business_hours' in config_data:
        config.extract_business_hours = bool(config_data['extract_business_hours'])
    if 'detect_contact_forms' in config_data:
        config.detect_contact_forms = bool(config_data['detect_contact_forms'])
    if 'extract_video_call_links' in config_data:
        config.extract_video_call_links = bool(config_data['extract_video_call_links'])
    
    # Data validation
    if 'validate_emails' in config_data:
        config.validate_emails = bool(config_data['validate_emails'])
    if 'validate_phones' in config_data:
        config.validate_phones = bool(config_data['validate_phones'])
    
    # Structured data
    if 'extract_schema_org' in config_data:
        config.extract_schema_org = bool(config_data['extract_schema_org'])
    if 'extract_opengraph' in config_data:
        config.extract_opengraph = bool(config_data['extract_opengraph'])
    if 'extract_twitter_cards' in config_data:
        config.extract_twitter_cards = bool(config_data['extract_twitter_cards'])
    
    # Advanced features
    if 'detect_industry' in config_data:
        config.detect_industry = bool(config_data['detect_industry'])
    if 'detect_language' in config_data:
        config.detect_language = bool(config_data['detect_language'])
    if 'score_data_quality' in config_data:
        config.score_data_quality = bool(config_data['score_data_quality'])
    if 'extract_company_info' in config_data:
        config.extract_company_info = bool(config_data['extract_company_info'])
    
    return config


@app.route('/')
def index():
    """Serve the main web interface"""
    return render_template('index.html')


@app.route('/api/crawl/urls', methods=['POST'])
def crawl_urls():
    """Start a crawl job from a list of URLs"""
    try:
        data = request.get_json()
        urls = data.get('urls', [])
        
        if not urls:
            return jsonify({'error': 'No URLs provided'}), 400
        
        # Validate URLs
        if not isinstance(urls, list):
            return jsonify({'error': 'URLs must be a list'}), 400
        
        # Clean and validate URLs
        cleaned_urls = []
        for url in urls:
            url = url.strip()
            if url:
                # Add http:// if no protocol specified
                if not url.startswith(('http://', 'https://')):
                    url = 'https://' + url
                cleaned_urls.append(url)
        
        if not cleaned_urls:
            return jsonify({'error': 'No valid URLs provided'}), 400
        
        # Create job
        job_id = str(uuid.uuid4())
        enable_ai = data.get('enable_ai', False)
        
        # Parse crawler configuration from request
        config = parse_config_from_request(data.get('config', {}))
        
        job = CrawlJob(job_id, cleaned_urls, enable_ai=enable_ai, config=config)
        crawl_jobs[job_id] = job
        
        # Start crawl in background thread
        thread = threading.Thread(target=run_crawl_job, args=(job_id,))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'job_id': job_id,
            'message': f'Crawl job started for {len(cleaned_urls)} URLs',
            'job': job.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error starting crawl: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/crawl/upload', methods=['POST'])
def crawl_upload():
    """Start a crawl job from an uploaded file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        filename = f"{uuid.uuid4()}_{file.filename}"
        filepath = os.path.join('uploads', filename)
        file.save(filepath)
        
        # Read URLs from file
        urls = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Handle CSV format (take first column)
                        if ',' in line:
                            line = line.split(',')[0].strip()
                        urls.append(line)
        except Exception as e:
            return jsonify({'error': f'Error reading file: {str(e)}'}), 400
        finally:
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
        
        if not urls:
            return jsonify({'error': 'No URLs found in file'}), 400
        
        # Clean and validate URLs
        cleaned_urls = []
        for url in urls:
            url = url.strip()
            if url:
                if not url.startswith(('http://', 'https://')):
                    url = 'https://' + url
                cleaned_urls.append(url)
        
        # Create job
        job_id = str(uuid.uuid4())
        enable_ai = request.form.get('enable_ai', 'false').lower() == 'true'
        
        # Parse crawler configuration from form
        config_data = {}
        try:
            import json
            config_json = request.form.get('config', '{}')
            config_data = json.loads(config_json)
        except:
            pass
        config = parse_config_from_request(config_data)
        
        job = CrawlJob(job_id, cleaned_urls, enable_ai=enable_ai, config=config)
        crawl_jobs[job_id] = job
        
        # Start crawl in background thread
        thread = threading.Thread(target=run_crawl_job, args=(job_id,))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'job_id': job_id,
            'message': f'Crawl job started for {len(cleaned_urls)} URLs from file',
            'job': job.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error processing upload: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/crawl/status/<job_id>', methods=['GET'])
def get_status(job_id):
    """Get the status of a crawl job"""
    job = crawl_jobs.get(job_id)
    
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    
    response = job.to_dict()
    
    # Include results if completed
    if job.status == 'completed':
        response['results'] = job.results
    
    return jsonify(response)


@app.route('/api/results/<job_id>/json', methods=['GET'])
def download_json(job_id):
    """Download JSON results"""
    job = crawl_jobs.get(job_id)
    
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    
    if job.status != 'completed':
        return jsonify({'error': 'Job not completed yet'}), 400
    
    json_file = job.export_files.get('json')
    
    if not json_file or not os.path.exists(json_file):
        return jsonify({'error': 'JSON file not found'}), 404
    
    return send_file(json_file, as_attachment=True, download_name=f'crawl_results_{job_id}.json')


@app.route('/api/results/<job_id>/csv')
def download_csv(job_id):
    """Download results as CSV"""
    job = crawl_jobs.get(job_id) # Changed 'jobs' to 'crawl_jobs' to match existing context
    
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    
    if job.status != 'completed':
        return jsonify({'error': 'Job not completed yet'}), 400
    
    # Create CSV
    output = io.StringIO()
    
    if not job.results:
        return jsonify({'error': 'No results available'}), 404
    
    # Define all possible fields including enhancements
    fieldnames = [
        'url', 'status', 'error',
        # Core fields
        'emails', 'phones', 'about_info', 'address',
        # Social media
        'linkedin', 'twitter', 'facebook', 'instagram', 'youtube',
        # Team
        'team_members',
        # Enhanced contact
        'whatsapp', 'telegram', 'wechat', 'signal',
        'business_hours', 'contact_forms', 
        'zoom_links', 'meet_links', 'teams_links', 'webex_links',
        # Structured data
        'schema_org_count', 'opengraph_title', 'opengraph_description',
        'twitter_card_type', 'twitter_site',
        # Analysis
        'detected_industry', 'industry_confidence',
        'detected_language', 'language_confidence',
        'company_size', 'founding_year',
        'completeness_score', 'data_quality_grade',
        # AI enrichment (if enabled)
        'business_name', 'business_type', 'services', 'key_people'
    ]
    
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
    writer.writeheader()
    
    for result in job.results:
        # Flatten the result for CSV
        row = {
            'url': result.get('url', ''),
            'status': result.get('status', ''),
            'error': result.get('error', ''),
            'emails': '; '.join(result.get('emails', [])),
            'phones': '; '.join(result.get('phones', [])),
            'about_info': result.get('about_info', ''),
            'address': result.get('address', ''),
            'team_members': '; '.join(result.get('team_members', [])),
            'business_hours': result.get('business_hours', ''),
            'contact_forms': '; '.join(result.get('contact_forms', [])),
            
            # Social media
            'linkedin': '; '.join(result.get('social_media', {}).get('linkedin', [])),
            'twitter': '; '.join(result.get('social_media', {}).get('twitter', [])),
            'facebook': '; '.join(result.get('social_media', {}).get('facebook', [])),
            'instagram': '; '.join(result.get('social_media', {}).get('instagram', [])),
            'youtube': '; '.join(result.get('social_media', {}).get('youtube', [])),
            
            # Messaging apps
            'whatsapp': '; '.join(result.get('messaging_apps', {}).get('whatsapp', [])),
            'telegram': '; '.join(result.get('messaging_apps', {}).get('telegram', [])),
            'wechat': '; '.join(result.get('messaging_apps', {}).get('wechat', [])),
            'signal': '; '.join(result.get('messaging_apps', {}).get('signal', [])),
            
            # Video call links
            'zoom_links': '; '.join(result.get('video_call_links', {}).get('zoom', [])),
            'meet_links': '; '.join(result.get('video_call_links', {}).get('meet', [])),
            'teams_links': '; '.join(result.get('video_call_links', {}).get('teams', [])),
            'webex_links': '; '.join(result.get('video_call_links', {}).get('webex', [])),
            
            # Structured data
            'schema_org_count': len(result.get('schema_org_data', [])),
            'opengraph_title': result.get('opengraph_data', {}).get('title', ''),
            'opengraph_description': result.get('opengraph_data', {}).get('description', ''),
            'twitter_card_type': result.get('twitter_card_data', {}).get('card', ''),
            'twitter_site': result.get('twitter_card_data', {}).get('site', ''),
            
            # Analysis
            'detected_industry': result.get('detected_industry', ''),
            'industry_confidence': result.get('industry_confidence', ''),
            'detected_language': result.get('detected_language', ''),
            'language_confidence': result.get('language_confidence', ''),
            'company_size': result.get('company_size', ''),
            'founding_year': result.get('founding_year', ''),
            'completeness_score': result.get('completeness_score', ''),
            'data_quality_grade': result.get('data_quality_grade', ''),
            
            # AI enrichment
            'business_name': result.get('business_name', ''),
            'business_type': result.get('business_type', ''),
            'services': result.get('services', ''),
            'key_people': '; '.join(result.get('key_people', []))
        }
        
        writer.writerow(row)
    
    # Create response
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename=crawl_{job_id}.csv'}
    )


@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """List all crawl jobs"""
    jobs_list = [job.to_dict() for job in crawl_jobs.values()]
    return jsonify({'jobs': jobs_list})


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🕷️  Web Crawler Application Started")
    print("="*60)
    print("\n📍 Access the application at: http://localhost:5000")
    print("\n🚀 Ready to crawl websites!\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
