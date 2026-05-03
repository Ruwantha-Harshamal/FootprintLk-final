"""
Flask Web Application - Privacy Risk Analyzer
Modern Cybersecurity Dashboard
"""
import sys
from pathlib import Path

if sys.platform == "win32":
    import io
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import json
import threading
import time
from datetime import datetime
import os

from src.database.json_db import JSONDatabase
from src.search.personal_search import PersonalDataSearcher
from src.search.bulk_processor import BulkProcessor

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
app.config['SECRET_KEY'] = 'privacy-risk-analyzer-2025'
app.config['UPLOAD_FOLDER'] = 'data/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Create upload folder
Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)

# Global database instance - use root data directory
root_dir = Path(__file__).parent.parent
db = JSONDatabase(data_dir=root_dir / 'data' / 'raw')
try:
    breaches_loaded = db.load_all_breaches()
    db.build_search_index()
    print(f"✅ Database initialized: {breaches_loaded} breaches loaded")
except Exception as e:
    print(f"⚠️ Database initialization warning: {e}")
    print(f"   Database will be empty until crawler runs")

# Crawler status
crawler_status = {
    'running': False,
    'progress': 0,
    'status_message': 'Ready',
    'last_run': None,
    'breaches_collected': 0
}


@app.route('/')
def index():
    """Main dashboard"""
    stats = db.get_statistics()
    return render_template('index.html', stats=stats)


@app.route('/search')
def search_page():
    """Search page"""
    return render_template('search.html')


@app.route('/api/search', methods=['POST'])
def api_search():
    """API: Search for personal data"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        email = data.get('email', '').strip()
        username = data.get('username', '').strip()
        phone = data.get('phone', '').strip()
        
        if not email and not username and not phone:
            return jsonify({'error': 'Please provide at least one identifier'}), 400
        
        searcher = PersonalDataSearcher(db)
        results = searcher.search_person(
            email=email if email else None,
            username=username if username else None,
            phone=phone if phone else None
        )
        
        # Convert sets to lists for JSON serialization
        if 'exposed_data_types' in results and isinstance(results['exposed_data_types'], set):
            results['exposed_data_types'] = list(results['exposed_data_types'])
        
        # Add recommendations
        try:
            results['recommendations'] = searcher.generate_recommendations(results)
        except Exception as e:
            print(f"Error generating recommendations: {e}")
            results['recommendations'] = []
        
        # Add summary for frontend
        results['summary'] = {
            'total_breaches': results.get('total_breaches', 0),
            'unique_data_types': len(results.get('exposed_data_types', [])),
            'overall_risk_score': results.get('risk_summary', {}).get('overall_risk_score', 0),
            'risk_level': results.get('risk_summary', {}).get('overall_risk_level', 'NONE')
        }
        
        return jsonify(results)
        
    except Exception as e:
        print(f"Search API Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Search failed: {str(e)}'}), 500


@app.route('/bulk')
def bulk_page():
    """Bulk upload page"""
    return render_template('bulk.html')


@app.route('/api/bulk-upload', methods=['POST'])
def api_bulk_upload():
    """API: Bulk Excel upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.endswith(('.xlsx', '.xls')):
        return jsonify({'error': 'Please upload Excel file (.xlsx or .xls)'}), 400
    
    # Save file
    filename = secure_filename(file.filename)
    filepath = Path(app.config['UPLOAD_FOLDER']) / filename
    file.save(filepath)
    
    # Process in background
    def process_bulk():
        try:
            processor = BulkProcessor(db)
            results = processor.process_bulk_search(filepath)
            return results
        except Exception as e:
            return {'error': str(e)}
    
    # Run synchronously for now (can be made async)
    results = process_bulk()
    
    return jsonify(results)


@app.route('/admin')
def admin_page():
    """Admin dashboard"""
    stats = db.get_statistics()
    return render_template('admin.html', stats=stats, crawler_status=crawler_status)


@app.route('/api/run-crawler', methods=['POST'])
def api_run_crawler():
    """API: Run data crawler"""
    global crawler_status
    
    if crawler_status['running']:
        return jsonify({'error': 'Crawler is already running'}), 400
    
    # Start crawler in background
    def run_crawler():
        global crawler_status
        crawler_status['running'] = True
        crawler_status['progress'] = 0
        crawler_status['status_message'] = 'Starting crawlers...'
        
        try:
            # Import and run crawler
            import subprocess
            import sys
            
            crawler_status['status_message'] = 'Running data collection...'
            crawler_status['progress'] = 25
            
            # Run demo.py to collect data
            root_dir = Path(__file__).parent.parent
            demo_script = root_dir / 'demo.py'
            
            crawler_status['status_message'] = 'Crawling HIBP, Pastebin, GitHub...'
            crawler_status['progress'] = 50
            
            result = subprocess.run(
                [sys.executable, str(demo_script)],
                cwd=str(root_dir),
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            crawler_status['status_message'] = 'Updating database...'
            crawler_status['progress'] = 75
            
            # Reload database
            breaches_loaded = db.load_all_breaches()
            db.build_search_index()
            db.save_database()
            
            crawler_status['running'] = False
            crawler_status['progress'] = 100
            crawler_status['status_message'] = f'Complete! Loaded {breaches_loaded} breaches'
            crawler_status['last_run'] = datetime.now().isoformat()
            crawler_status['breaches_collected'] = breaches_loaded
            
        except subprocess.TimeoutExpired:
            crawler_status['running'] = False
            crawler_status['status_message'] = 'Timeout: Crawler took too long'
            crawler_status['progress'] = 0
        except Exception as e:
            crawler_status['running'] = False
            crawler_status['status_message'] = f'Error: {str(e)}'
            crawler_status['progress'] = 0
    
    thread = threading.Thread(target=run_crawler, daemon=True)
    thread.start()
    
    return jsonify({'message': 'Crawler started', 'status': crawler_status})


@app.route('/api/crawler-status')
def api_crawler_status():
    """API: Get crawler status"""
    return jsonify(crawler_status)


@app.route('/api/statistics')
def api_statistics():
    """API: Get database statistics"""
    stats = db.get_statistics()
    
    # Add more stats
    stats['database_file'] = str(db.breach_db_file)
    stats['last_updated'] = datetime.now().isoformat()
    
    # Search history
    if db.search_log_file.exists():
        try:
            with open(db.search_log_file, 'r') as f:
                search_log = json.load(f)
                stats['total_searches'] = len(search_log.get('searches', []))
                stats['recent_searches'] = search_log.get('searches', [])[-5:]
        except:
            stats['total_searches'] = 0
    
    return jsonify(stats)


@app.route('/api/download-template')
def api_download_template():
    """API: Download Excel template"""
    template_file = Path('data/templates/sample_bulk_search.xlsx')
    if template_file.exists():
        return send_file(template_file, as_attachment=True, download_name='breach_search_template.xlsx')
    return jsonify({'error': 'Template not found'}), 404


@app.route('/api/download-results')
def api_download_results():
    """API: Download generated analysis results"""
    file_path = request.args.get('path')
    if not file_path:
        return jsonify({'error': 'No file path provided'}), 400
    
    full_path = Path(file_path)
    if full_path.exists():
        return send_file(full_path, as_attachment=True)
    return jsonify({'error': 'File not found'}), 404


@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Privacy Risk Analyzer Backend')
    parser.add_argument('--port', type=int, default=int(os.environ.get('PORT', 5000)), help='Port to run the server on')
    args = parser.parse_args()
    
    print("\n" + "="*80)
    print("🔐 PRIVACY RISK ANALYZER - WEB INTERFACE")
    print("="*80)
    print(f"\n✅ Database loaded: {len(db.breach_database):,} breaches")
    print(f"📊 Server starting at port {args.port}...")
    print(f"🌐 Open your browser: http://localhost:{args.port}")
    print("\n" + "="*80 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=args.port)
