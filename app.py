"""
Jenkins FAQ Chatbot - Flask Backend
This application uses keyword matching to answer Jenkins-related questions
Lightweight version that avoids numpy/sklearn issues on Windows Python 3.13
"""

from flask import Flask, request, jsonify, render_template
import difflib
import pandas as pd
import re

# Initialize Flask app
app = Flask(__name__)

# Load FAQ dataset from CSV
print("Loading FAQ dataset...")
try:
    faq_rows = []
    with open('data/jenkins_faq.csv', encoding='utf-8-sig') as faq_file:
        next(faq_file, None)
        for raw_line in faq_file:
            line = raw_line.strip()
            if not line:
                continue

            question, separator, answer = line.partition(',')
            if not separator:
                continue

            faq_rows.append({
                'question': question.strip().strip('"'),
                'answer': answer.strip().strip('"')
            })

    faq_df = pd.DataFrame(faq_rows)
    print(f"Successfully loaded {len(faq_df)} FAQ entries")
except FileNotFoundError:
    print("ERROR: data/jenkins_faq.csv not found!")
    exit(1)
except Exception as e:
    print(f"Error loading FAQ dataset: {e}")
    exit(1)

# Confidence threshold
CONFIDENCE_THRESHOLD = 0.35  # Minimum similarity score


def preprocess_text(text):
    """Convert text to lowercase and split into words"""
    # Handle non-string types
    if not isinstance(text, str):
        return set()
    
    text = text.lower()
    # Remove punctuation and special characters
    text = re.sub(r'[^\w\s]', ' ', text)
    # Split into words
    words = text.split()
    return set(words)


def normalize_text(text):
    """Normalize text for exact and fuzzy matching"""
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


def calculate_similarity(user_text, faq_text):
    """Calculate similarity based on common keywords"""
    normalized_user = normalize_text(user_text)
    normalized_faq = normalize_text(faq_text)

    if not normalized_user:
        return 0

    # Fast path for exact matches after normalization.
    if normalized_user == normalized_faq:
        return 1.0

    user_words = preprocess_text(user_text)
    faq_words = preprocess_text(faq_text)
    
    # Find common words
    common = user_words.intersection(faq_words)
    
    # Combine keyword overlap with a fuzzy string ratio.
    keyword_score = len(common) / len(user_words)
    fuzzy_score = difflib.SequenceMatcher(None, normalized_user, normalized_faq).ratio()

    return max(keyword_score, fuzzy_score)


def find_best_match(user_message):
    """Find the best matching FAQ entry based on keyword similarity"""
    best_match_idx = -1
    best_score = 0
    
    faq_questions = faq_df['question'].tolist()
    
    for idx, question in enumerate(faq_questions):
        score = calculate_similarity(user_message, question)
        if score > best_score:
            best_score = score
            best_match_idx = idx
    
    return best_match_idx, best_score


# Pre-generate keyword sets for all FAQ questions
print("Preparing FAQ dataset...")
faq_df['keywords'] = faq_df['question'].apply(preprocess_text)
print("FAQ dataset ready!")


@app.route('/')
def home():
    """Render the chatbot UI"""
    return render_template('index.html')


@app.route('/chat', methods=['POST'])
def chat():
    """
    API endpoint to handle user questions
    Receives: JSON with 'message' field
    Returns: JSON with 'response' field
    """
    try:
        # Get user message from request
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        # Validate input
        if not user_message:
            return jsonify({'response': 'Please ask a question about Jenkins.'}), 400
        
        # Find best matching FAQ
        best_match_idx, best_score = find_best_match(user_message)
        
        # Check if confidence is high enough
        if best_score < CONFIDENCE_THRESHOLD:
            response = "Sorry, I could not understand your Jenkins question. Please try rephrasing or ask about Jenkins installation, pipelines, plugins, or troubleshooting."
        else:
            # Get the best matching answer from FAQ dataset
            if best_match_idx >= 0:
                response = faq_df.iloc[best_match_idx]['answer']
            else:
                response = "Sorry, I could not find a matching answer. Please try again."
        
        # Log for debugging (optional)
        print(f"User: {user_message}")
        print(f"Match Score: {best_score:.2f}")
        if best_match_idx >= 0:
            print(f"Matched Question: {faq_df.iloc[best_match_idx]['question']}")
        
        return jsonify({'response': response}), 200
    
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'response': 'An error occurred. Please try again.'}), 500


if __name__ == '__main__':
    print("Jenkins Chatbot is ready!")
    print("Open http://localhost:5000 in your browser")
    app.run(host='0.0.0.0', port=5000, debug=True)
