import json
import pandas as pd
from datetime import datetime
import os


class DataExporter:
    """Handles exporting crawled data to various formats"""
    
    @staticmethod
    def export_to_json(results, filepath=None):
        """Export results to JSON format"""
        if filepath is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filepath = f'results/crawl_results_{timestamp}.json'
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Create export data with metadata
        export_data = {
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'total_sites': len(results),
                'successful': sum(1 for r in results if r['status'] == 'success'),
                'failed': sum(1 for r in results if r['status'] == 'failed')
            },
            'results': results
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    @staticmethod
    def export_to_csv(results, filepath=None):
        """Export results to CSV format"""
        if filepath is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filepath = f'results/crawl_results_{timestamp}.csv'
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Flatten the data for CSV
        flattened_data = []
        
        for result in results:
            row = {
                'URL': result['url'],
                'Status': result['status'],
                'Error': result.get('error', ''),
                'Error Type': result.get('error_type', ''),
                'Error Details': result.get('error_details', ''),
                'Emails': ', '.join(result.get('emails', [])),
                'Phones': ', '.join(result.get('phones', [])),
                'Address': result.get('address', ''),
                'LinkedIn': ', '.join(result.get('social_media', {}).get('linkedin', [])),
                'Twitter': ', '.join(result.get('social_media', {}).get('twitter', [])),
                'Facebook': ', '.join(result.get('social_media', {}).get('facebook', [])),
                'Instagram': ', '.join(result.get('social_media', {}).get('instagram', [])),
                'Has Booking': result.get('has_booking', False),
                'Booking Methods': ', '.join(result.get('booking_methods', [])),
                'About Info': result.get('about_info', ''),
                'Team Members': ' | '.join(result.get('team_members', [])),
                'About Pages': ', '.join(result.get('about_pages', [])),
                'Team Pages': ', '.join(result.get('team_pages', [])),
                'Contact Pages': ', '.join(result.get('contact_pages', [])),
                'Services Pages': ', '.join(result.get('services_pages', [])),
                # Content fields
                'Homepage Content': result.get('homepage_content', ''),
                'About Page Content': result.get('about_page_content', ''),
                'Team Page Content': result.get('team_page_content', ''),
                'Contact Page Content': result.get('contact_page_content', ''),
                'Services Page Content': result.get('services_page_content', ''),
                # AI enrichment fields
                'AI Enriched': result.get('ai_enriched', False),
                'Business Name': result.get('business_name', ''),
                'Business Type': result.get('business_type', ''),
                'Services': ', '.join(result.get('services', [])),
                'Key People': ' | '.join([f"{p.get('name', '')} - {p.get('role', '')}" for p in result.get('key_people', [])]),
                'Business Description': result.get('business_description', '')
            }
            flattened_data.append(row)
        
        # Create DataFrame and export
        df = pd.DataFrame(flattened_data)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        
        return filepath
    
    @staticmethod
    def export_both(results, json_path=None, csv_path=None):
        """Export to both JSON and CSV formats"""
        json_file = DataExporter.export_to_json(results, json_path)
        csv_file = DataExporter.export_to_csv(results, csv_path)
        
        return {
            'json': json_file,
            'csv': csv_file
        }


if __name__ == '__main__':
    # Test the exporter
    sample_results = [
        {
            'url': 'https://example.com',
            'status': 'success',
            'emails': ['contact@example.com', 'info@example.com'],
            'phones': ['+1-234-567-8900'],
            'social_media': {
                'linkedin': ['example-company'],
                'twitter': ['exampleco']
            },
            'about_info': 'We are a leading company in...',
            'team_members': ['John Doe - CEO', 'Jane Smith - CTO'],
            'about_pages': ['https://example.com/about'],
            'team_pages': ['https://example.com/team'],
            'contact_pages': ['https://example.com/contact']
        }
    ]
    
    files = DataExporter.export_both(sample_results)
    print(f"Exported to:\nJSON: {files['json']}\nCSV: {files['csv']}")
