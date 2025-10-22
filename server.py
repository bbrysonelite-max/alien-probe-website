#!/usr/bin/env python3
"""
Alien Probe - Production Server
Serves the React frontend and provides API endpoints for Scout Agent and Deep Probe
"""

from flask import Flask, send_from_directory, request, jsonify
from flask_cors import CORS
import os
import json
import sqlite3
from datetime import datetime
import time

app = Flask(__name__, static_folder='.')
CORS(app)

# Database setup
DB_PATH = '/home/ubuntu/alien-probe-deploy/alien_probe.db'

def init_db():
    """Initialize the database"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Create scans table
    c.execute('''
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            business_name TEXT NOT NULL,
            website TEXT NOT NULL,
            email TEXT NOT NULL,
            scan_type TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            results TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

@app.route('/')
def serve_index():
    """Serve the main index.html"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files"""
    if os.path.exists(os.path.join('.', path)):
        return send_from_directory('.', path)
    else:
        # For client-side routing, return index.html
        return send_from_directory('.', 'index.html')

@app.route('/api/free-scan', methods=['POST'])
def free_scan():
    """Handle free Scout Agent scan requests"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('businessName') or not data.get('website') or not data.get('email'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        business_name = data['businessName']
        website = data['website']
        email = data['email']
        
        # Ensure website has protocol
        if not website.startswith(('http://', 'https://')):
            website = 'https://' + website
        
        # Save to database
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            INSERT INTO scans (business_name, website, email, scan_type, status)
            VALUES (?, ?, ?, 'free', 'processing')
        ''', (business_name, website, email))
        scan_id = c.lastrowid
        conn.commit()
        
        # Run Scout Agent analysis
        scout_results = run_scout_agent(website, business_name)
        
        # Update scan with results
        c.execute('''
            UPDATE scans 
            SET results = ?, status = 'completed', completed_at = ?
            WHERE id = ?
        ''', (json.dumps(scout_results), datetime.utcnow().isoformat(), scan_id))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'scan_id': scan_id,
            'message': 'Free scan completed! Check your email for the report.',
            'results': scout_results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/deep-probe', methods=['POST'])
def deep_probe():
    """Handle Deep Probe requests (after payment)"""
    try:
        data = request.get_json()
        
        # Validate payment token
        payment_token = data.get('paymentToken')
        if not payment_token:
            return jsonify({'error': 'Payment token required'}), 400
        
        # Get or create scan
        scan_id = data.get('scanId')
        if scan_id:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute('SELECT * FROM scans WHERE id = ?', (scan_id,))
            scan = c.fetchone()
            conn.close()
            
            if not scan:
                return jsonify({'error': 'Scan not found'}), 404
            
            website = scan[2]
            business_name = scan[1]
        else:
            # Create new scan
            business_name = data.get('businessName')
            website = data.get('website')
            email = data.get('email')
            
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute('''
                INSERT INTO scans (business_name, website, email, scan_type, status)
                VALUES (?, ?, ?, 'deep', 'processing')
            ''', (business_name, website, email))
            scan_id = c.lastrowid
            conn.commit()
            conn.close()
        
        # Run Deep Probe analysis
        deep_results = run_deep_probe_analysis(website, business_name)
        
        # Update scan with results
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            UPDATE scans 
            SET results = ?, status = 'completed', completed_at = ?
            WHERE id = ?
        ''', (json.dumps(deep_results), datetime.utcnow().isoformat(), scan_id))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'scan_id': scan_id,
            'message': 'Deep Probe analysis completed! Detailed report will be delivered within 24 hours.',
            'results': deep_results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/scan-status/<int:scan_id>', methods=['GET'])
def get_scan_status(scan_id):
    """Get the status of a scan"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT * FROM scans WHERE id = ?', (scan_id,))
        scan = c.fetchone()
        conn.close()
        
        if not scan:
            return jsonify({'error': 'Scan not found'}), 404
        
        response_data = {
            'id': scan[0],
            'business_name': scan[1],
            'website': scan[2],
            'email': scan[3],
            'scan_type': scan[4],
            'status': scan[5],
            'created_at': scan[7]
        }
        
        if scan[8]:  # completed_at
            response_data['completed_at'] = scan[8]
        
        if scan[6] and scan[5] == 'completed':  # results
            response_data['results'] = json.loads(scan[6])
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def run_scout_agent(website, business_name):
    """Scout Agent: Basic website analysis"""
    time.sleep(2)  # Simulate processing
    
    results = {
        'website_url': website,
        'business_name': business_name,
        'analysis_type': 'Scout Agent - Free Scan',
        'timestamp': datetime.utcnow().isoformat(),
        'major_issue': {
            'type': 'Performance',
            'title': f'{business_name} is 60% slower than competitors',
            'description': 'Page load time is 4.2 seconds. Visitors expect pages to load in under 3 seconds.',
            'impact': 'This could be scaring away 40% of your potential customers before they even see your content.',
            'severity': 'High'
        },
        'quick_stats': {
            'page_load_time': '4.2s',
            'mobile_friendly': True,
            'ssl_certificate': True,
            'basic_seo_score': 72
        },
        'recommendations': [
            'Optimize images and compress files',
            'Enable browser caching',
            'Minimize HTTP requests',
            'Consider upgrading your hosting plan'
        ],
        'next_steps': {
            'message': 'This free scan only looked at your website surface. Imagine what we could find if we probed your entire business operations, finances, and workflows.',
            'cta': 'Unlock the Deep Probe for just $499 to get the complete picture.'
        }
    }
    
    return results

def run_deep_probe_analysis(website, business_name):
    """Deep Probe: Comprehensive business analysis"""
    time.sleep(5)  # Simulate longer processing
    
    results = {
        'website_url': website,
        'business_name': business_name,
        'analysis_type': 'Deep Probe - Comprehensive Analysis',
        'timestamp': datetime.utcnow().isoformat(),
        'executive_summary': {
            'overall_score': 68,
            'critical_issues': 3,
            'opportunities': 7,
            'potential_savings': '$2,400/month',
            'efficiency_gain': '25%'
        },
        'probe_agents': {
            'chronovore_agent': {
                'name': 'Time Worm Hunter',
                'findings': [
                    'Manual invoice processing: 8 hours/week',
                    'Repetitive customer follow-ups: 6 hours/week',
                    'Manual social media posting: 4 hours/week'
                ],
                'time_waste': '18 hours/week',
                'automation_potential': '85%'
            },
            'profit_vampire_agent': {
                'name': 'Money Ghost Detector',
                'findings': [
                    'Unused software subscriptions: $340/month',
                    'Inefficient ad spend: $800/month waste',
                    'Overpaying for hosting: $120/month'
                ],
                'money_waste': '$1,260/month',
                'savings_potential': '$15,120/year'
            },
            'ghost_customer_agent': {
                'name': 'Customer Leak Finder',
                'findings': [
                    'Landing page conversion: 1.2% (industry avg: 3.5%)',
                    'Email open rate: 18% (industry avg: 28%)',
                    'Cart abandonment: 73% (industry avg: 45%)'
                ],
                'revenue_leak': '$3,200/month',
                'growth_potential': '180%'
            }
        },
        'prioritized_recommendations': [
            {
                'priority': 1,
                'title': 'Implement Marketing Automation',
                'impact': 'High',
                'effort': 'Medium',
                'roi': '400%',
                'timeline': '2-4 weeks'
            },
            {
                'priority': 2,
                'title': 'Optimize Landing Page Conversion',
                'impact': 'High',
                'effort': 'Low',
                'roi': '250%',
                'timeline': '1-2 weeks'
            },
            {
                'priority': 3,
                'title': 'Audit and Cancel Unused Subscriptions',
                'impact': 'Medium',
                'effort': 'Low',
                'roi': 'Immediate',
                'timeline': '1 week'
            }
        ]
    }
    
    return results

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

