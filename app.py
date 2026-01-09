from flask import Flask, render_template, request, jsonify
from scraper import scrape_reviews
from analyzer import analyze_sentiment
import json
import os
from datetime import datetime

app = Flask(__name__)
HISTORY_FILE = 'history.json'

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

def save_history_entry(entry):
    history = load_history()
    # Add timestamp
    entry['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Prepend to list (newest first)
    history.insert(0, entry)
    # Keep only last 50 entries
    history = history[:50]
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/history', methods=['GET'])
def get_history():
    return jsonify(load_history())

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    try:
        reviews = scrape_reviews(url)
        if not reviews:
             return jsonify({'error': 'No reviews found or failed to scrape'}), 404

        sentiment_data = analyze_sentiment(reviews)
        
        # Save to history
        save_history_entry({
            'url': url,
            'score': sentiment_data['score'],
            'total_reviews': sentiment_data['total_reviews'],
            'sentiment_breakdown': sentiment_data['breakdown']
        })
        
        return jsonify(sentiment_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
