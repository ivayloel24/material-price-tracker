# Cloud Deployment - Quick Start Cheat Sheet

## 🚀 Fastest Deployment (3 Minutes)

### Option 1: Heroku (Recommended for Beginners)

```bash
# 1. Install Heroku CLI
# Download from: https://devcenter.heroku.com/articles/heroku-cli

# 2. Login
heroku login

# 3. Create app
heroku create commodity-tracker-yourname

# 4. Deploy
git init
git add .
git commit -m "Initial commit"
git push heroku master

# 5. Open
heroku open
```

**Your app is live!** 🎉  
URL: `https://commodity-tracker-yourname.herokuapp.com`

---

### Option 2: Vercel (Web Version Only - 30 Seconds!)

```bash
# 1. Install Vercel CLI
npm install -g vercel

# 2. Deploy
vercel deploy

# Done! ✨
```

**Your app is live!**  
URL provided by Vercel

---

## 📱 Platform Quick Reference

| Platform | Command | Time | Cost |
|----------|---------|------|------|
| **Heroku** | `git push heroku master` | 3 min | Free |
| **Vercel** | `vercel deploy` | 30 sec | Free |
| **AWS S3** | `aws s3 sync . s3://bucket` | 5 min | $0.50/mo |
| **Netlify** | Drag & drop files | 10 sec | Free |

---

## 🔑 Environment Variables

### Set API Keys (Heroku):
```bash
heroku config:set ALPHA_VANTAGE_KEY=your_key_here
heroku config:set METALS_API_KEY=your_key_here
```

### Set API Keys (Vercel):
```bash
vercel env add ALPHA_VANTAGE_KEY
vercel env add METALS_API_KEY
```

---

## 🐛 Troubleshooting

### App Won't Start
```bash
# Check logs
heroku logs --tail

# Common fix: Restart
heroku restart
```

### Module Not Found
```bash
# Ensure requirements.txt is correct
cat requirements_cloud.txt

# Redeploy
git commit --allow-empty -m "Rebuild"
git push heroku master
```

### Port Error
```python
# In app.py, ensure:
port = int(os.environ.get('PORT', 5000))
app.run(host='0.0.0.0', port=port)
```

---

## 📊 API Endpoints

Once deployed, your app will have:

- **`/`** - Web interface
- **`/api/prices`** - Get all commodity prices
- **`/api/device-cost/thermostat`** - Cost for specific device
- **`/api/health`** - Health check
- **`/api/config`** - Configuration info

### Test API:
```bash
curl https://your-app.herokuapp.com/api/health
```

---

## 💰 Cost Estimate

### Free Tier (Perfect for Testing):
- Heroku: 550 hours/month free
- Vercel: Unlimited deployments
- Netlify: 100 GB bandwidth
- AWS S3: 5 GB storage (12 months)

### After Free Tier:
- Heroku Hobby: $7/month
- AWS EC2 t3.micro: $10/month
- Google Cloud Run: Pay per use (~$5/month)

---

## ⚡ Most Common Flow

```bash
# 1. Prepare files
cd commodity-tracker
ls  # Should see: app.py, Procfile, requirements_cloud.txt

# 2. Initialize Git
git init
git add .
git commit -m "Initial"

# 3. Deploy to Heroku
heroku create
git push heroku master

# 4. Open app
heroku open

# 5. View logs
heroku logs --tail
```

---

## 🎯 Files You Need

**Minimum required:**
- ✅ `app.py` - Flask application
- ✅ `commodity_tracker.py` - Main program
- ✅ `commodity_tracker_web.html` - Frontend
- ✅ `requirements_cloud.txt` - Dependencies
- ✅ `Procfile` - Heroku config

**Optional but recommended:**
- `runtime.txt` - Python version
- `Dockerfile` - For containerization
- `.gitignore` - Exclude files from git
- `deploy-heroku.sh` - Automated deployment

---

## 🔄 Update Deployed App

```bash
# 1. Make changes to your code

# 2. Commit changes
git add .
git commit -m "Update: description of changes"

# 3. Deploy
git push heroku master

# App automatically restarts with new code! ✨
```

---

## 📞 Get Help

**Heroku:**
```bash
heroku help
heroku logs --tail
heroku ps
```

**Vercel:**
```bash
vercel --help
vercel logs
```

**Community:**
- Heroku DevCenter: https://devcenter.heroku.com
- Stack Overflow: Tag with `heroku` or `vercel`

---

## ✅ Deployment Checklist

- [ ] Code works locally (`python app.py`)
- [ ] All files present (app.py, Procfile, requirements_cloud.txt)
- [ ] Git initialized (`git init`)
- [ ] Committed changes (`git commit`)
- [ ] Heroku app created (`heroku create`)
- [ ] Deployed (`git push heroku master`)
- [ ] Tested (`heroku open`)
- [ ] Logs checked (`heroku logs`)

---

**Remember:** Start with Heroku (easiest), then explore other platforms as needed!

🎉 **Happy Deploying!**
