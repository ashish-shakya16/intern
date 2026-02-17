# DEPLOYMENT GUIDE

## Quick Deploy to Render (Recommended - Free Tier)

### Step 1: Get OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)
5. **IMPORTANT**: Add at least $5-10 credit to your OpenAI account for testing

### Step 2: Push to GitHub
```bash
cd a:\codes\intern
git init
git add .
git commit -m "Initial commit: Research Portal - Earnings Call Analyzer"

# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/research-portal.git
git branch -M main
git push -u origin main
```

### Step 3: Deploy on Render
1. Go to https://render.com and sign up (free)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure the service:
   - **Name**: `research-portal`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: `Free`

5. Add Environment Variable:
   - Click "Environment" tab
   - Add: `OPENAI_API_KEY` = `sk-your-key-here`

6. Click "Create Web Service"
7. Wait 3-5 minutes for deployment
8. Your app will be live at: `https://research-portal-XXXX.onrender.com`

---

## Alternative: Deploy to Railway

1. Go to https://railway.app
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Add environment variable: `OPENAI_API_KEY`
6. Railway auto-detects Python and deploys
7. Get your public URL from the deployment

---

## Alternative: Deploy to Vercel

**Note**: Vercel has limitations with Python Flask. Render or Railway are better options.

```bash
npm install -g vercel
cd a:\codes\intern
vercel

# Follow prompts, then add environment variable:
vercel env add OPENAI_API_KEY
```

---

## Local Testing

1. **Create .env file**:
```bash
cd a:\codes\intern
copy .env.example .env
```

2. **Edit .env** and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

3. **Run the app**:
```bash
python app.py
```

4. **Test it**:
   - Open http://localhost:5000
   - Upload the `sample_transcript.txt` file
   - Click "Analyze Document"
   - Should see results in ~30 seconds

---

## Testing the Deployed App

### Test Files You Can Use:
1. **Included**: `sample_transcript.txt` - A sample earnings call
2. **Download real examples**:
   - Search "earnings call transcript PDF" on Google
   - Try: https://s22.q4cdn.com/959853165/files/doc_financials/2023/q4/transcript/AAPL-Q4-2023-Earnings-Call-Transcript.pdf

### What to Test:
- ✅ Upload PDF, DOCX, TXT files
- ✅ Processing time (30-60 seconds)
- ✅ Check all output sections appear
- ✅ Verify tone analysis makes sense
- ✅ Confirm "Not mentioned" appears for missing data

---

## Cost Estimation

**OpenAI API Costs (GPT-4 Turbo)**:
- ~$0.03 - $0.10 per analysis
- Depends on document length
- 10 test analyses = ~$1

**Hosting Costs**:
- Render Free Tier: $0 (750 hours/month)
- Railway Free Tier: $5 credit/month
- Vercel Free Tier: $0 (with limitations)

---

## Troubleshooting

### "OpenAI API Error"
- Check your API key is correct
- Verify you have credits in your OpenAI account
- Test API key at: https://platform.openai.com/playground

### "Module not found" 
```bash
pip install -r requirements.txt
```

### "Port already in use"
```bash
# Change port in app.py or:
python app.py  # It will use port 5000 by default
```

### Document parsing fails
- Ensure PDF is text-based (not scanned image)
- Try converting DOCX to TXT first
- Check file size is under 16MB

---

## Production Checklist

Before sharing the link:
- [ ] OpenAI API key added to environment variables
- [ ] At least 2-3 test analyses run successfully
- [ ] All output sections display correctly
- [ ] Error handling tested (invalid file, empty file)
- [ ] Health check works: `https://your-app.com/health`

---

## Public URL Format

After deployment, you'll get a URL like:
- Render: `https://research-portal-xxxx.onrender.com`
- Railway: `https://research-portal-production-xxxx.up.railway.app`
- Vercel: `https://research-portal-xxxx.vercel.app`

Share this URL in your submission!
