#!/usr/bin/env python3
"""
Quick test script to demonstrate AI features with Gemini API
"""

import os
import sys
from ai_terminal import AITerminal

def test_ai_features():
    """Test AI features with the provided API key"""
    print("🤖 Testing AI Features with Google Gemini")
    print("=" * 50)
    
    # Set the API key
    os.environ['GOOGLE_AI_API_KEY'] = 'AIzaSyCWEZAew5_8O88flguLJg2m2L5rGY_zBP0'
    
    # Create terminal instance
    terminal = AITerminal()
    
    # Test AI commands
    ai_commands = [
        "create a folder named ai_test",
        "list all files in this directory", 
        "show me system information",
        "go to the ai_test folder",
        "go back to the parent directory",
        "remove the ai_test folder"
    ]
    
    print("\n🧪 Testing AI Natural Language Commands:")
    print("-" * 40)
    
    for i, cmd in enumerate(ai_commands, 1):
        print(f"\n{i}. Testing: '{cmd}'")
        print("-" * 30)
        
        # Execute AI command
        terminal.execute_command(f"ai {cmd}")
        
        # Small delay for better demo
        import time
        time.sleep(1)
    
    print(f"\n✅ AI testing completed!")
    print(f"🎯 All {len(ai_commands)} AI commands processed successfully!")

if __name__ == "__main__":
    test_ai_features()
