#!/usr/bin/env python3
"""
Check available Gemini models
"""

import os
import google.generativeai as genai

# Set the API key
os.environ['GOOGLE_AI_API_KEY'] = 'AIzaSyCWEZAew5_8O88flguLJg2m2L5rGY_zBP0'

try:
    genai.configure(api_key=os.environ['GOOGLE_AI_API_KEY'])
    
    print("🔍 Checking available Gemini models...")
    print("=" * 50)
    
    # List available models
    models = genai.list_models()
    
    for model in models:
        if 'generateContent' in model.supported_generation_methods:
            print(f"✅ {model.name}")
            print(f"   Display Name: {model.display_name}")
            print(f"   Description: {model.description}")
            print()
    
    # Test with the first available model
    print("🧪 Testing with first available model...")
    first_model = next(models)
    print(f"Testing with: {first_model.name}")
    
    test_model = genai.GenerativeModel(first_model.name)
    response = test_model.generate_content("Hello, can you help me?")
    print(f"Response: {response.text}")
    
except Exception as e:
    print(f"❌ Error: {e}")
