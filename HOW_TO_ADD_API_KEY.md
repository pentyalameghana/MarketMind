# 🔑 Quick Guide: Adding Your Groq API Key

## ⚡ Super Simple 3-Step Process

### **Step 1: Get Your API Key**

1. Open this link: **https://console.groq.com/keys**
2. Sign up or login
3. Click **"Create API Key"**
4. **Copy** the key (it will look like: `gsk_abc123xyz456...`)

---

### **Step 2: Add Key to .env File**

1. Open the file: `c:\Users\sriva\Downloads\marketone\.env`
2. Find this line:
   ```
   GROQ_API_KEY=your_api_key_here
   ```
3. Replace `your_api_key_here` with your actual key:
   ```
   GROQ_API_KEY=gsk_abc123xyz456...
   ```
4. **Save the file** (Ctrl+S)

---

### **Step 3: Restart the Server**

**I've already done this for you!** ✅

The server is now running and ready to use your API key.

---

## ✅ How to Verify It Works

### **Option 1: Check Server Startup Message**

When you start the server, you should see:
```
✅ Groq API configured successfully
   API Key: ✅ Configured
   Connection: ✅ Ready
```

**Instead of:**
```
⚠️  WARNING: Groq API key not configured!
```

---

### **Option 2: Test with Browser**

1. Open: http://localhost:5000
2. Click **"Generate Campaign"**
3. Fill in the form:
   - **Product:** "AI email marketing tool"
   - **Audience:** "Marketing managers"
   - **Platforms:** "LinkedIn"
4. Click **"Generate Campaign"**
5. Wait 10-15 seconds
6. **If it works:** You'll see a full campaign! ✨
7. **If it fails:** You'll see an error about the API key

---

### **Option 3: Run Test Script**

```bash
python test_api.py
```

This will test all three features automatically.

---

## 🔍 Troubleshooting

### **Problem: "API key not configured"**

**Solution:**
- Check that you saved the .env file
- Make sure there are no extra spaces
- Restart the server
- Verify the key starts with `gsk_`

---

### **Problem: "Invalid API key"**

**Solution:**
- Go back to https://console.groq.com/keys
- Create a new API key
- Copy it carefully (no extra spaces)
- Replace the old one in .env
- Restart the server

---

### **Problem: "Rate limit exceeded"**

**Solution:**
- Wait 1-2 minutes
- Try again
- This means the key IS working, but you hit the free tier limit

---

## 📍 Where is the .env file?

**Full Path:**
```
c:\Users\sriva\Downloads\marketone\.env
```

**How to open it:**
1. In VS Code: Click "File" → "Open File"
2. Navigate to: `c:\Users\sriva\Downloads\marketone`
3. Click on `.env`
4. Edit line 4
5. Save (Ctrl+S)

**Or just double-click the file in File Explorer!**

---

## 💡 Pro Tip

The `.env` file is **gitignored** by default, so your API key won't be accidentally committed to version control. This is a security best practice!

---

## ✅ Current Server Status

The server is **RUNNING** on: http://localhost:5000

Once you add your API key and restart, you're ready to generate:
- ✨ Marketing campaigns
- 💼 Sales pitches  
- 🎯 Lead scores

---

## 🎯 Quick Test

After adding your key, try this:

1. Go to: http://localhost:5000/lead-scoring-page
2. Fill in:
   - **Name:** "Test Company"
   - **Budget:** "$100,000"
   - **Need:** "Need to improve sales process"
   - **Urgency:** "High - Within 60 days"
3. Click **"Score Lead"**
4. Watch the animated score counter! ✨

If you see a score and classification (Hot/Warm/etc.), **IT WORKS!** 🎉

---

**Need more help?** Check the other documentation files:
- `README.md` - Full project overview
- `QUICKSTART.md` - Quick start guide
- `PRODUCTION_GUIDE.md` - Deployment guide
