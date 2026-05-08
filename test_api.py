#!/usr/bin/env python3
"""
Test script for Jenkins FAQ Chatbot API
Run this after starting the Flask server to test the /chat endpoint
"""

import requests
import json

# API endpoint
API_URL = "http://localhost:5000/chat"

# Test questions
test_questions = [
    "What is Jenkins?",
    "How do I install Jenkins?",
    "What are pipelines?",
    "Tell me about plugins",
    "How to backup?",
    "Random gibberish that doesn't make sense xyz123"
]

def test_chatbot():
    """Test the chatbot with sample questions"""
    print("=" * 60)
    print("Jenkins FAQ Chatbot - API Test")
    print("=" * 60)
    print()
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n[Test {i}/{len(test_questions)}]")
        print(f"Question: {question}")
        print("-" * 60)
        
        try:
            # Send POST request
            response = requests.post(
                API_URL,
                json={"message": question},
                headers={"Content-Type": "application/json"}
            )
            
            # Check response
            if response.status_code == 200:
                data = response.json()
                answer = data.get("response", "No response")
                print(f"Answer: {answer[:200]}...")  # Print first 200 chars
                print(f"Status: ✅ Success")
            else:
                print(f"Status: ❌ Error (Status Code: {response.status_code})")
                
        except Exception as e:
            print(f"Status: ❌ Error - {str(e)}")
        
        print()
    
    print("=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    print("\nMake sure Flask server is running on http://localhost:5000")
    print("Start server with: python app.py\n")
    
    try:
        test_chatbot()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\n\nTest failed: {str(e)}")
