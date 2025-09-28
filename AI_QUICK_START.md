# 🤖 AI Terminal Quick Start Guide

## 🚀 **Start AI Features (3 Steps):**

### **Step 1: Set API Key**
```bash
# Windows PowerShell
$env:GOOGLE_AI_API_KEY="AIzaSyCWEZAew5_8O88flguLJg2m2L5rGY_zBP0"
```

### **Step 2: Start Terminal**
```bash
python ai_terminal.py
```

### **Step 3: Use AI Commands**
```
ai "your command here"
```

## 🎯 **AI Command Examples:**

### **File Operations:**
```
ai "create a folder named test"
ai "list all files"
ai "go to desktop"
ai "delete the test folder"
```

### **System Information:**
```
ai "show me system performance"
ai "display CPU usage"
ai "check memory usage"
```

### **File Management:**
```
ai "find all Python files"
ai "show me large files"
ai "organize files by type"
```

## ✅ **Verify AI is Working:**

When you start the terminal, you should see:
```
✓ AI features enabled (Google Gemini 2.0 Flash)
```

If you see this instead:
```
⚠ AI features disabled (no API key found)
```

Then run the API key command first!

## 🎪 **Demo Commands to Try:**

```
# Start with these
ai "create a demo folder"
ai "list all files"
ai "show system information"
ai "tell me a joke"
```

## 🛠️ **Troubleshooting:**

### **If AI doesn't work:**
1. Make sure you set the API key: `$env:GOOGLE_AI_API_KEY="your_key"`
2. Restart the terminal: `python ai_terminal.py`
3. Check you see: `✓ AI features enabled`

### **If commands don't work:**
- Use quotes around your command: `ai "your command"`
- Be specific: `ai "create a folder named test"`
- Check the help: `help`

## 🎉 **You're Ready!**

Your AI terminal can understand natural language and convert it to terminal commands automatically!
