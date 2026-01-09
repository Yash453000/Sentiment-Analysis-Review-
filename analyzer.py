from textblob import TextBlob

def analyze_sentiment(reviews):
    """
    Analyzes the sentiment of a list of reviews.
    Returns a dictionary with score, breakdown, and processed reviews.
    """
    total_polarity = 0
    breakdown = {'positive': 0, 'neutral': 0, 'negative': 0}
    processed_reviews = []

    for review in reviews:
        analysis = TextBlob(review)
        polarity = analysis.sentiment.polarity
        
        if polarity > 0.1:
            sentiment = 'positive'
            breakdown['positive'] += 1
        elif polarity < -0.1:
            sentiment = 'negative'
            breakdown['negative'] += 1
        else:
            sentiment = 'neutral'
            breakdown['neutral'] += 1
            
        total_polarity += polarity
        processed_reviews.append({
            'text': review,
            'sentiment': sentiment,
            'score': round(polarity, 2)
        })

    avg_polarity = total_polarity / len(reviews) if reviews else 0
    # Normalize polarity (-1 to 1) to a 0-100 score
    marketing_score = int((avg_polarity + 1) * 50)

    return {
        'score': marketing_score,
        'breakdown': breakdown,
        'reviews': processed_reviews,
        'total_reviews': len(reviews)
    }
