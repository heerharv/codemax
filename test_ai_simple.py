#!/usr/bin/env python3
"""
Simple AI test
"""

import os
from ai_terminal import AITerminal

# Set API key
os.environ['GOOGLE_AI_API_KEY'] = 'AIzaSyCWEZAew5_8O88flguLJg2m2L5rGY_zBP0'

# Create terminal
terminal = AITerminal()

print("🤖 Testing AI Commands:")
print("-" * 30)

# Test AI commands
terminal.execute_command('ai "create a test folder"')
terminal.execute_command('ai "list all files"')
terminal.execute_command('ai "show system info"')
terminal.execute_command('rm test')

print("\n✅ AI testing completed!")
