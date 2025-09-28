#!/usr/bin/env python3
"""
Quick test of AI features
"""

import os
from ai_terminal import AITerminal

# Set API key
os.environ['GOOGLE_AI_API_KEY'] = 'AIzaSyCWEZAew5_8O88flguLJg2m2L5rGY_zBP0'

# Create terminal
terminal = AITerminal()

print("🤖 Testing AI Features:")
print("-" * 30)

# Test AI commands
terminal.execute_command('ai "create a folder named demo_test"')
terminal.execute_command('ai "list all files"')
terminal.execute_command('ai "show system information"')
terminal.execute_command('rm demo_test')

print("\n✅ AI testing completed!")
