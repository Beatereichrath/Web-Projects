"""
Lumière Events - Python Flask Backend
======================================
Handles:
  - Serving the website
  - Contact form submissions
  - Newsletter subscriptions

SETUP INSTRUCTIONS:
  1. Install dependencies:
       pip install flask flask-mail

  2. Run the app:
       python app.py

  3. Visit: http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
import datetime

app = Flask(__name__, static_folder='.', template_folder='.')

# ─────────────────────────────────────────────
# CONFIG  (replace with real SMTP details later)
# ─────────────────────────────────────────────
app.config['SECRET_KEY'] = 'lumiere-events-secret-2025'

# File paths for storing submissions (no database needed for now)
SUBMISSIONS_FILE = 'submissions.json'
NEWSLETTER_FILE  = 'newsletter.json'


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def load_json(filepath):
    """Load JSON data from a file, return empty list if not found."""
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return []


def save_json(filepath, data):
    """Save data to a JSON file."""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────
@app.route('/')
def home():
    """Serve the main HTML page."""
    return send_from_directory('.', 'index.html')


@app.route('/styles.css')
def styles():
    """Serve the CSS file."""
    return send_from_directory('.', 'styles.css')


@app.route('/submit', methods=['POST'])
def submit_contact():
    """
    Handle contact form submissions.
    Accepts both HTML form POST and JSON (AJAX).
    """
    # Determine content type
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()

    # Validate required fields
    required = ['firstName', 'lastName', 'email']
    for field in required:
        if not data.get(field, '').strip():
            error_msg = f'Missing required field: {field}'
            if request.is_json:
                return jsonify({'success': False, 'error': error_msg}), 400
            return error_msg, 400

    # Build the submission record
    submission = {
        'id':         len(load_json(SUBMISSIONS_FILE)) + 1,
        'timestamp':  datetime.datetime.now().isoformat(),
        'firstName':  data.get('firstName', '').strip(),
        'lastName':   data.get('lastName', '').strip(),
        'email':      data.get('email', '').strip(),
        'phone':      data.get('phone', '').strip(),
        'eventType':  data.get('eventType', '').strip(),
        'eventDate':  data.get('eventDate', '').strip(),
        'message':    data.get('message', '').strip(),
        'status':     'new'
    }

    # Save submission
    submissions = load_json(SUBMISSIONS_FILE)
    submissions.append(submission)
    save_json(SUBMISSIONS_FILE, submissions)

    print(f"[NEW ENQUIRY] #{submission['id']} from {submission['firstName']} {submission['lastName']} <{submission['email']}>")

    # Respond
    if request.is_json:
        return jsonify({'success': True, 'message': "Thank you! We'll be in touch within 24 hours."})

    # Redirect back to page with success flag (for non-JS fallback)
    return '''
        <html><body style="font-family:sans-serif;text-align:center;padding:80px">
          <h2 style="color:#C9A84C">✅ Enquiry Received!</h2>
          <p>Thank you! Our team will contact you within 24 hours.</p>
          <a href="/" style="color:#C9A84C">← Back to Homepage</a>
        </body></html>
    '''


@app.route('/newsletter', methods=['POST'])
def newsletter_subscribe():
    """Handle newsletter sign-up."""
    data = request.get_json() or request.form.to_dict()
    email = data.get('email', '').strip()

    if not email or '@' not in email:
        return jsonify({'success': False, 'error': 'Invalid email address'}), 400

    subscribers = load_json(NEWSLETTER_FILE)

    # Check for duplicates
    existing_emails = [s['email'] for s in subscribers]
    if email in existing_emails:
        return jsonify({'success': False, 'error': 'Already subscribed!'}), 409

    subscribers.append({
        'email':     email,
        'subscribed_at': datetime.datetime.now().isoformat()
    })
    save_json(NEWSLETTER_FILE, subscribers)
    print(f"[NEWSLETTER] New subscriber: {email}")

    return jsonify({'success': True, 'message': 'Subscribed successfully!'})


@app.route('/admin/submissions')
def view_submissions():
    """
    Simple admin view — lists all contact form submissions.
    ⚠️  In production, protect this route with authentication!
    """
    submissions = load_json(SUBMISSIONS_FILE)
    html = '<html><head><style>body{font-family:sans-serif;padding:40px;max-width:900px;margin:auto}</style></head><body>'
    html += f'<h1>Contact Submissions ({len(submissions)})</h1><hr/>'

    if not submissions:
        html += '<p>No submissions yet.</p>'
    else:
        for s in reversed(submissions):
            html += f"""
            <div style="border:1px solid #ddd;padding:20px;margin-bottom:16px;border-radius:4px">
              <strong>#{s['id']} — {s['firstName']} {s['lastName']}</strong>
              <span style="float:right;color:#999;font-size:0.85rem">{s['timestamp'][:16]}</span><br/>
              📧 {s['email']}  📞 {s.get('phone','—')}<br/>
              🎉 Event: {s.get('eventType','—')}  📅 Date: {s.get('eventDate','—')}<br/>
              <p style="margin-top:8px;color:#555">{s.get('message','')}</p>
            </div>"""

    html += '</body></html>'
    return html


# ─────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────
if __name__ == '__main__':
    print("=" * 50)
    print("  Lumière Events — Flask Server")
    print("  http://127.0.0.1:5000")
    print("  Admin: http://127.0.0.1:5000/admin/submissions")
    print("=" * 50)
    app.run(debug=True, port=5000)
