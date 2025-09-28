# 🤖 Google Gemini API Setup Guide

## 🚀 Quick Setup (2 minutes)

### Step 1: Get Your Free API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

### Step 2: Set Environment Variable

#### Windows (PowerShell):
```powershell
$env:GOOGLE_AI_API_KEY="your_api_key_here"
```

#### Windows (Command Prompt):
```cmd
set GOOGLE_AI_API_KEY=your_api_key_here
```

#### macOS/Linux:
```bash
export GOOGLE_AI_API_KEY=your_api_key_here
```

### Step 3: Test AI Features
```bash
python ai_terminal.py
```

Then try:
```
ai "create a folder named test"
ai "show me all Python files"
ai "go to the desktop"
```

## 🎯 Benefits of Google Gemini

- ✅ **Completely FREE** (generous free tier)
- ✅ **No credit card required**
- ✅ **Fast and reliable**
- ✅ **Great for natural language processing**
- ✅ **Easy to set up**

## 🔧 Troubleshooting

### If AI features don't work:
1. Make sure you set the environment variable correctly
2. Restart your terminal/command prompt
3. Check that your API key is valid
4. Try running: `echo $env:GOOGLE_AI_API_KEY` (Windows) or `echo $GOOGLE_AI_API_KEY` (Mac/Linux)

### Example API Key Format:
```
AIzaSyBxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## 🎉 That's it!

Your AI-powered terminal will now understand natural language commands like:
- "create a folder named documents"
- "show me system information"
- "list all files in this directory"
- "go to the desktop folder"

**Happy coding! 🚀**
