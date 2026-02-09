# Complete Guide: Deploying Commodity Tracker to the Cloud

## 📋 Table of Contents
1. [Overview - Cloud Deployment Options](#overview)
2. [Option 1: AWS (Amazon Web Services)](#option-1-aws)
3. [Option 2: Google Cloud Platform](#option-2-google-cloud)
4. [Option 3: Microsoft Azure](#option-3-azure)
5. [Option 4: Heroku (Easiest)](#option-4-heroku-easiest)
6. [Option 5: Vercel/Netlify (For Web Version)](#option-5-vercelnetlify)
7. [Database Integration](#database-integration)
8. [API Integration for Real-Time Data](#api-integration)
9. [Automation & Scheduling](#automation-scheduling)
10. [Security Best Practices](#security-best-practices)

---

## Overview

### What Does "Cloud Deployment" Mean?

Instead of running the program on your local computer, you deploy it to a **cloud server** that:
- ✅ Runs 24/7 without your computer being on
- ✅ Can be accessed from anywhere via web browser
- ✅ Automatically updates data on a schedule
- ✅ Scales to handle multiple users
- ✅ Stores historical data in a database

### Architecture Options

**Option A: Simple Web App (Static)**
```
User Browser → Web Host (Vercel/Netlify) → HTML/JS runs in browser
```
- Best for: Web version only
- Cost: FREE
- Complexity: ⭐ (Very Easy)

**Option B: Backend + Frontend**
```
User Browser → Frontend (HTML/JS) → Backend API (Python/Flask) → Database
                                   ↓
                            Real-time Commodity APIs
```
- Best for: Full application with database
- Cost: $5-50/month
- Complexity: ⭐⭐⭐ (Moderate)

**Option C: Serverless**
```
User → API Gateway → Lambda Functions → Database
                   ↓
            Scheduled CloudWatch Events
```
- Best for: Automatic updates, scalability
- Cost: Pay-per-use (often <$10/month)
- Complexity: ⭐⭐⭐⭐ (Advanced)

---

## Option 1: AWS (Amazon Web Services)

### Method A: Deploy Web Version to S3 (Static Website)

**Difficulty:** ⭐ Easy  
**Cost:** ~$0.50-2/month  
**Best For:** Web version only, no backend needed

#### Step-by-Step:

**Step 1: Create AWS Account**
```
1. Go to https://aws.amazon.com
2. Click "Create an AWS Account"
3. Enter email, password, account name
4. Add payment method (free tier available for 12 months)
5. Verify identity
```

**Step 2: Create S3 Bucket**
```
1. Sign in to AWS Console
2. Search for "S3" in services
3. Click "Create bucket"
4. Bucket name: commodity-tracker-yourname (must be globally unique)
5. Region: Choose closest to your users (e.g., us-east-1)
6. Uncheck "Block all public access" (we need public website)
7. Acknowledge the warning
8. Click "Create bucket"
```

**Step 3: Upload Files**
```
1. Click on your bucket name
2. Click "Upload"
3. Add files:
   - commodity_tracker_web.html
   - (Any other assets if needed)
4. Click "Upload"
```

**Step 4: Enable Static Website Hosting**
```
1. Go to bucket → Properties tab
2. Scroll to "Static website hosting"
3. Click "Edit"
4. Enable: "Static website hosting"
5. Index document: commodity_tracker_web.html
6. Click "Save changes"
7. Note the URL (e.g., http://bucket-name.s3-website-us-east-1.amazonaws.com)
```

**Step 5: Set Bucket Policy (Make Public)**
```
1. Go to bucket → Permissions tab
2. Scroll to "Bucket policy"
3. Click "Edit"
4. Paste this policy (replace YOUR-BUCKET-NAME):
```

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::YOUR-BUCKET-NAME/*"
        }
    ]
}
```

```
5. Click "Save changes"
```

**Step 6: Access Your Site**
```
Open the URL from Step 4 in your browser
Example: http://commodity-tracker-yourname.s3-website-us-east-1.amazonaws.com
```

**✅ Done! Your web app is now live on AWS.**

---

### Method B: Deploy Python Backend to AWS EC2

**Difficulty:** ⭐⭐⭐ Moderate  
**Cost:** FREE tier (12 months), then ~$10/month  
**Best For:** Full application with API and scheduled updates

#### Step-by-Step:

**Step 1: Launch EC2 Instance**
```
1. AWS Console → EC2
2. Click "Launch Instance"
3. Name: commodity-tracker-server
4. AMI: Ubuntu Server 22.04 LTS (Free tier eligible)
5. Instance type: t2.micro (Free tier eligible)
6. Key pair: Create new → Download .pem file (IMPORTANT: Save this!)
7. Network settings:
   - Allow SSH (port 22)
   - Allow HTTP (port 80)
   - Allow HTTPS (port 443)
8. Storage: 8 GB (default)
9. Click "Launch instance"
10. Wait ~2 minutes for instance to start
```

**Step 2: Connect to Your Server**

**On Windows:**
```powershell
# Install OpenSSH or use PuTTY
# Convert .pem to .ppk using PuTTYgen if using PuTTY

# Or use Windows PowerShell:
ssh -i "path/to/your-key.pem" ubuntu@YOUR-EC2-PUBLIC-IP
```

**On Mac/Linux:**
```bash
# Set permissions on key file
chmod 400 your-key.pem

# Connect
ssh -i "your-key.pem" ubuntu@YOUR-EC2-PUBLIC-IP
```

**Step 3: Install Dependencies**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3-pip python3-venv nginx -y

# Install Git
sudo apt install git -y
```

**Step 4: Upload Your Application**

**Method A: Using SCP (from your computer)**
```bash
# From your local machine
scp -i your-key.pem commodity_tracker.py ubuntu@YOUR-EC2-IP:/home/ubuntu/
scp -i your-key.pem requirements.txt ubuntu@YOUR-EC2-IP:/home/ubuntu/
```

**Method B: Using Git**
```bash
# On EC2 server
cd /home/ubuntu
git clone YOUR-REPOSITORY-URL
cd your-repo
```

**Step 5: Set Up Python Environment**
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

**Step 6: Create Flask Web Application**

Create a new file: `app.py`

```python
from flask import Flask, jsonify, send_file
from commodity_tracker import CommodityDataFetcher, PriceAnalyzer, CostEstimator
import os

app = Flask(__name__)

@app.route('/')
def index():
    return send_file('commodity_tracker_web.html')

@app.route('/api/prices')
def get_prices():
    # Fetch latest data
    fetcher = CommodityDataFetcher(use_mock_data=True)
    price_data = fetcher.fetch_historical_prices()
    
    analyzer = PriceAnalyzer(price_data)
    comparison_df = analyzer.calculate_changes()
    predictions = analyzer.predict_next_month()
    
    current_prices = comparison_df.set_index('Material')['Current_Month'].to_dict()
    estimator = CostEstimator(current_prices, predictions)
    current_cost, predicted_cost, percent_change = estimator.calculate_device_cost()
    
    return jsonify({
        'prices': comparison_df.to_dict('records'),
        'predictions': predictions,
        'cost_analysis': {
            'current': current_cost,
            'predicted': predicted_cost,
            'change': percent_change
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

**Step 7: Install Flask**
```bash
pip install flask flask-cors
```

**Step 8: Test Your Application**
```bash
python app.py
```

**Step 9: Set Up Nginx as Reverse Proxy**

Create nginx config:
```bash
sudo nano /etc/nginx/sites-available/commodity-tracker
```

Paste this configuration:
```nginx
server {
    listen 80;
    server_name YOUR-EC2-PUBLIC-IP;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/commodity-tracker /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**Step 10: Run Application with Gunicorn (Production)**
```bash
pip install gunicorn

# Test
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**Step 11: Create Systemd Service (Auto-start)**

```bash
sudo nano /etc/systemd/system/commodity-tracker.service
```

```ini
[Unit]
Description=Commodity Tracker Flask App
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu
Environment="PATH=/home/ubuntu/venv/bin"
ExecStart=/home/ubuntu/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app

[Install]
WantedBy=multi-user.target
```

Start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl start commodity-tracker
sudo systemctl enable commodity-tracker
sudo systemctl status commodity-tracker
```

**Step 12: Access Your Application**
```
Open browser: http://YOUR-EC2-PUBLIC-IP
```

**✅ Your Python app is now running 24/7 on AWS EC2!**

---

## Option 2: Google Cloud Platform

### Deploy to Google Cloud Run (Easiest GCP Option)

**Difficulty:** ⭐⭐ Easy-Moderate  
**Cost:** FREE tier includes 2 million requests/month  
**Best For:** Containerized apps, auto-scaling

#### Step-by-Step:

**Step 1: Install Google Cloud CLI**

**Windows:**
```powershell
# Download installer from:
https://cloud.google.com/sdk/docs/install

# Run installer and follow prompts
```

**Mac:**
```bash
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
gcloud init
```

**Linux:**
```bash
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
gcloud init
```

**Step 2: Create GCP Project**
```bash
# Login
gcloud auth login

# Create project
gcloud projects create commodity-tracker-PROJECT-ID --name="Commodity Tracker"

# Set as default
gcloud config set project commodity-tracker-PROJECT-ID

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

**Step 3: Create Dockerfile**

Create file: `Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT=8080

CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 app:app
```

**Step 4: Update requirements.txt**
```txt
pandas>=2.0.0
numpy>=1.24.0
flask>=3.0.0
gunicorn>=21.0.0
flask-cors>=4.0.0
```

**Step 5: Build and Deploy**
```bash
# Build container
gcloud builds submit --tag gcr.io/commodity-tracker-PROJECT-ID/commodity-tracker

# Deploy to Cloud Run
gcloud run deploy commodity-tracker \
    --image gcr.io/commodity-tracker-PROJECT-ID/commodity-tracker \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --memory 512Mi
```

**Step 6: Get Your URL**
```
Service URL will be displayed after deployment
Example: https://commodity-tracker-abc123-uc.a.run.app
```

**✅ Done! Your app is live on Google Cloud Run.**

---

## Option 3: Microsoft Azure

### Deploy to Azure App Service

**Difficulty:** ⭐⭐⭐ Moderate  
**Cost:** FREE tier available, then ~$13/month  
**Best For:** .NET or Python web apps

#### Step-by-Step:

**Step 1: Install Azure CLI**

**Windows:**
```powershell
# Download and run:
https://aka.ms/installazurecliwindows
```

**Mac:**
```bash
brew install azure-cli
```

**Linux:**
```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
```

**Step 2: Login and Create Resources**
```bash
# Login
az login

# Create resource group
az group create --name commodity-tracker-rg --location eastus

# Create App Service plan
az appservice plan create \
    --name commodity-tracker-plan \
    --resource-group commodity-tracker-rg \
    --sku B1 \
    --is-linux

# Create web app
az webapp create \
    --resource-group commodity-tracker-rg \
    --plan commodity-tracker-plan \
    --name commodity-tracker-YOURNAME \
    --runtime "PYTHON:3.11"
```

**Step 3: Configure Deployment**
```bash
# Initialize Git (if not already)
git init
git add .
git commit -m "Initial commit"

# Configure Azure deployment
az webapp deployment source config-local-git \
    --name commodity-tracker-YOURNAME \
    --resource-group commodity-tracker-rg

# Get deployment URL
az webapp deployment list-publishing-credentials \
    --name commodity-tracker-YOURNAME \
    --resource-group commodity-tracker-rg \
    --query scmUri --output tsv
```

**Step 4: Deploy Code**
```bash
# Add Azure remote
git remote add azure <deployment-url-from-previous-step>

# Push to Azure
git push azure master
```

**Step 5: Access Your App**
```
URL: https://commodity-tracker-YOURNAME.azurewebsites.net
```

**✅ Your app is live on Azure!**

---

## Option 4: Heroku (Easiest!)

### Deploy to Heroku

**Difficulty:** ⭐ Very Easy  
**Cost:** FREE tier (limited hours), $7/month for always-on  
**Best For:** Quick deployments, minimal configuration

#### Step-by-Step:

**Step 1: Create Heroku Account**
```
1. Go to https://www.heroku.com
2. Click "Sign up for free"
3. Verify email
```

**Step 2: Install Heroku CLI**

**Windows:**
```
Download from: https://devcenter.heroku.com/articles/heroku-cli
```

**Mac:**
```bash
brew tap heroku/brew && brew install heroku
```

**Linux:**
```bash
curl https://cli-assets.heroku.com/install.sh | sh
```

**Step 3: Login**
```bash
heroku login
```

**Step 4: Create Required Files**

**Procfile** (tells Heroku how to run your app):
```
web: gunicorn app:app
```

**runtime.txt** (Python version):
```
python-3.11.7
```

**requirements.txt** (already have this)

**app.py** (Flask application - create this):
```python
from flask import Flask, jsonify, send_file
from commodity_tracker import CommodityDataFetcher, PriceAnalyzer, CostEstimator
import os

app = Flask(__name__)

@app.route('/')
def index():
    return send_file('commodity_tracker_web.html')

@app.route('/api/prices')
def get_prices():
    fetcher = CommodityDataFetcher(use_mock_data=True)
    price_data = fetcher.fetch_historical_prices()
    
    analyzer = PriceAnalyzer(price_data)
    comparison_df = analyzer.calculate_changes()
    predictions = analyzer.predict_next_month()
    
    current_prices = comparison_df.set_index('Material')['Current_Month'].to_dict()
    estimator = CostEstimator(current_prices, predictions)
    current_cost, predicted_cost, percent_change = estimator.calculate_device_cost()
    
    return jsonify({
        'prices': comparison_df.to_dict('records'),
        'predictions': predictions,
        'cost_analysis': {
            'current': current_cost,
            'predicted': predicted_cost,
            'change': percent_change
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
```

**Step 5: Initialize Git and Deploy**
```bash
# Initialize Git (if not already)
git init

# Create .gitignore
echo "venv/" > .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

# Add files
git add .
git commit -m "Initial commit"

# Create Heroku app
heroku create commodity-tracker-YOURNAME

# Deploy
git push heroku master

# Open in browser
heroku open
```

**Step 6: View Logs**
```bash
heroku logs --tail
```

**✅ Your app is live on Heroku!**

**URL:** `https://commodity-tracker-YOURNAME.herokuapp.com`

---

## Option 5: Vercel/Netlify (For Web Version Only)

### Deploy Static Web Version

**Difficulty:** ⭐ Very Easy  
**Cost:** FREE  
**Best For:** HTML/JavaScript only (no backend)

### Vercel:

**Step 1: Create Account**
```
1. Go to https://vercel.com
2. Sign up with GitHub, GitLab, or email
```

**Step 2: Deploy**
```
1. Click "Add New Project"
2. Import Git Repository (or upload files)
3. Select commodity_tracker_web.html
4. Click "Deploy"
```

**Step 3: Configure**
```
1. Set index.html to commodity_tracker_web.html in settings
2. Custom domain (optional): Add your domain
```

**✅ Done! Live at: https://your-project.vercel.app**

### Netlify:

**Drag and Drop Method:**
```
1. Go to https://www.netlify.com
2. Sign up
3. Drag commodity_tracker_web.html into deploy box
4. Done! Instant deployment
```

**CLI Method:**
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Login
netlify login

# Deploy
netlify deploy --dir=. --prod
```

**✅ Live at: https://random-name-123.netlify.app**

---

## Database Integration

### Add PostgreSQL Database (for storing historical data)

**Step 1: Choose Database Provider**

**Option A: Heroku Postgres (Easiest)**
```bash
# Add to existing Heroku app
heroku addons:create heroku-postgresql:essential-0

# Get connection string
heroku config:get DATABASE_URL
```

**Option B: AWS RDS**
```
1. AWS Console → RDS
2. Create database
3. Engine: PostgreSQL
4. Template: Free tier
5. DB instance identifier: commodity-tracker-db
6. Master password: (set strong password)
7. Create database
```

**Option C: Google Cloud SQL**
```bash
gcloud sql instances create commodity-tracker-db \
    --database-version=POSTGRES_15 \
    --tier=db-f1-micro \
    --region=us-central1
```

**Step 2: Update requirements.txt**
```txt
pandas>=2.0.0
numpy>=1.24.0
flask>=3.0.0
gunicorn>=21.0.0
psycopg2-binary>=2.9.0
sqlalchemy>=2.0.0
```

**Step 3: Create Database Schema**

Create file: `database.py`

```python
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Get database URL from environment
DATABASE_URL = os.environ.get('DATABASE_URL')

# Fix for Heroku (they use postgres:// but SQLAlchemy needs postgresql://)
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class CommodityPrice(Base):
    __tablename__ = "commodity_prices"
    
    id = Column(Integer, primary_key=True, index=True)
    material = Column(String, index=True)
    price = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    source = Column(String)

class DeviceCost(Base):
    __tablename__ = "device_costs"
    
    id = Column(Integer, primary_key=True, index=True)
    device_type = Column(String)
    total_cost = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)

def save_prices(prices_dict):
    """Save commodity prices to database"""
    session = SessionLocal()
    for material, price in prices_dict.items():
        price_record = CommodityPrice(
            material=material,
            price=price,
            source="Mock Data"
        )
        session.add(price_record)
    session.commit()
    session.close()

def get_historical_prices(material, days=30):
    """Get historical prices for a material"""
    session = SessionLocal()
    from datetime import timedelta
    start_date = datetime.utcnow() - timedelta(days=days)
    
    prices = session.query(CommodityPrice).filter(
        CommodityPrice.material == material,
        CommodityPrice.timestamp >= start_date
    ).all()
    
    session.close()
    return prices
```

**Step 4: Update app.py to use database**

```python
from flask import Flask, jsonify, send_file
from commodity_tracker import CommodityDataFetcher, PriceAnalyzer, CostEstimator
from database import save_prices, get_historical_prices
import os

app = Flask(__name__)

@app.route('/')
def index():
    return send_file('commodity_tracker_web.html')

@app.route('/api/prices')
def get_prices():
    fetcher = CommodityDataFetcher(use_mock_data=True)
    price_data = fetcher.fetch_historical_prices()
    
    analyzer = PriceAnalyzer(price_data)
    comparison_df = analyzer.calculate_changes()
    predictions = analyzer.predict_next_month()
    
    current_prices = comparison_df.set_index('Material')['Current_Month'].to_dict()
    
    # Save to database
    save_prices(current_prices)
    
    estimator = CostEstimator(current_prices, predictions)
    current_cost, predicted_cost, percent_change = estimator.calculate_device_cost()
    
    return jsonify({
        'prices': comparison_df.to_dict('records'),
        'predictions': predictions,
        'cost_analysis': {
            'current': current_cost,
            'predicted': predicted_cost,
            'change': percent_change
        }
    })

@app.route('/api/history/<material>')
def get_history(material):
    """Get historical prices for a material"""
    prices = get_historical_prices(material, days=30)
    return jsonify([{
        'price': p.price,
        'timestamp': p.timestamp.isoformat()
    } for p in prices])

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
```

**Step 5: Set Environment Variable**

**Heroku:**
```bash
# Already set when you added the addon
heroku config
```

**AWS/Other:**
```bash
export DATABASE_URL="postgresql://user:password@host:5432/dbname"
```

---

## API Integration for Real-Time Data

### Connect to Real Commodity Price APIs

**Step 1: Get API Keys**

**Alpha Vantage (Free):**
```
1. Go to https://www.alphavantage.co/support/#api-key
2. Enter email
3. Get free API key (500 requests/day)
4. Save key: ALPHA_VANTAGE_KEY=your_key_here
```

**Metals-API (Free tier):**
```
1. Go to https://metals-api.com/
2. Sign up for free account
3. Get API key (50 requests/month)
4. Save key: METALS_API_KEY=your_key_here
```

**Step 2: Store API Keys Securely**

**Heroku:**
```bash
heroku config:set ALPHA_VANTAGE_KEY=your_key_here
heroku config:set METALS_API_KEY=your_key_here
```

**AWS EC2:**
```bash
# Add to ~/.bashrc
export ALPHA_VANTAGE_KEY=your_key_here
export METALS_API_KEY=your_key_here
```

**Google Cloud:**
```bash
gcloud run services update commodity-tracker \
    --set-env-vars ALPHA_VANTAGE_KEY=your_key_here,METALS_API_KEY=your_key_here
```

**Step 3: Update commodity_tracker.py**

```python
import os

class CommodityDataFetcher:
    def __init__(self, use_mock_data: bool = False):
        self.use_mock_data = use_mock_data
        self.alpha_key = os.environ.get('ALPHA_VANTAGE_KEY')
        self.metals_key = os.environ.get('METALS_API_KEY')
        
    def fetch_historical_prices(self) -> pd.DataFrame:
        if self.use_mock_data or not (self.alpha_key or self.metals_key):
            return self._generate_mock_data()
        else:
            return self._fetch_from_api()
```

---

## Automation & Scheduling

### Set Up Automatic Price Updates

**Option A: Heroku Scheduler (Easiest)**

```bash
# Add scheduler addon
heroku addons:create scheduler:standard

# Open scheduler dashboard
heroku addons:open scheduler

# In dashboard:
# 1. Click "Create job"
# 2. Command: python update_prices.py
# 3. Frequency: Every day at... (choose time)
# 4. Save
```

Create `update_prices.py`:
```python
from commodity_tracker import CommodityDataFetcher, PriceAnalyzer
from database import save_prices

def update():
    fetcher = CommodityDataFetcher(use_mock_data=False)
    price_data = fetcher.fetch_historical_prices()
    
    analyzer = PriceAnalyzer(price_data)
    comparison_df = analyzer.calculate_changes()
    
    current_prices = comparison_df.set_index('Material')['Current_Month'].to_dict()
    save_prices(current_prices)
    
    print("Prices updated successfully!")

if __name__ == "__main__":
    update()
```

**Option B: AWS Lambda + CloudWatch Events**

Create `lambda_function.py`:
```python
import json
from commodity_tracker import CommodityDataFetcher, PriceAnalyzer
from database import save_prices

def lambda_handler(event, context):
    fetcher = CommodityDataFetcher(use_mock_data=False)
    price_data = fetcher.fetch_historical_prices()
    
    analyzer = PriceAnalyzer(price_data)
    comparison_df = analyzer.calculate_changes()
    
    current_prices = comparison_df.set_index('Material')['Current_Month'].to_dict()
    save_prices(current_prices)
    
    return {
        'statusCode': 200,
        'body': json.dumps('Prices updated!')
    }
```

Set up CloudWatch Events:
```bash
# Create EventBridge rule
aws events put-rule \
    --name commodity-price-update \
    --schedule-expression "rate(1 day)"

# Add Lambda as target
aws events put-targets \
    --rule commodity-price-update \
    --targets "Id"="1","Arn"="arn:aws:lambda:REGION:ACCOUNT:function:update-prices"
```

**Option C: Cron Job (Linux Server)**

```bash
# Edit crontab
crontab -e

# Add daily update at 9 AM
0 9 * * * cd /home/ubuntu/commodity-tracker && /home/ubuntu/venv/bin/python update_prices.py >> /var/log/commodity-tracker.log 2>&1
```

---

## Security Best Practices

### 1. Environment Variables (Never Hard-Code Keys!)

❌ **Bad:**
```python
API_KEY = "abc123secret"  # NEVER DO THIS!
```

✅ **Good:**
```python
import os
API_KEY = os.environ.get('API_KEY')
```

### 2. HTTPS/SSL Certificate

**Heroku:** Automatic HTTPS ✅

**AWS EC2:** Use Let's Encrypt
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

**Google Cloud Run:** Automatic HTTPS ✅

### 3. Input Validation

```python
from flask import request, abort

@app.route('/api/prices/<material>')
def get_material_price(material):
    # Validate input
    allowed_materials = ['Copper', 'Tin', 'Silver', 'Gold']
    if material not in allowed_materials:
        abort(400, "Invalid material")
    
    # Continue...
```

### 4. Rate Limiting

```bash
pip install flask-limiter
```

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)

@app.route('/api/prices')
@limiter.limit("10 per minute")
def get_prices():
    # Your code...
```

### 5. CORS Configuration

```python
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {
        "origins": ["https://yourdomain.com"]
    }
})
```

### 6. Database Connection Pooling

```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10
)
```

---

## Cost Comparison

| Platform | Free Tier | Paid Tier | Best For |
|----------|-----------|-----------|----------|
| **Heroku** | 550 hours/month | $7/month | Quick deploys |
| **AWS EC2** | t2.micro 12 months | $10/month | Full control |
| **AWS S3** | 5GB storage | $0.50/month | Static sites |
| **Google Cloud Run** | 2M requests/month | Pay-per-use | Containers |
| **Azure App Service** | Limited | $13/month | Enterprise |
| **Vercel/Netlify** | Unlimited | Free for static | HTML/JS only |

---

## Recommended Stack for Commodity Tracker

### For Beginners:
```
Frontend: Vercel (free, static web version)
Backend: Heroku (free tier, easy deployment)
Database: Heroku Postgres (free tier)
Scheduling: Heroku Scheduler (free)
```

### For Production:
```
Frontend: AWS S3 + CloudFront (CDN)
Backend: AWS EC2 or Google Cloud Run
Database: AWS RDS or Google Cloud SQL
Scheduling: AWS Lambda + EventBridge
Monitoring: CloudWatch or Datadog
```

---

## Quick Start Command Summary

### Heroku (Fastest):
```bash
heroku login
heroku create commodity-tracker
git push heroku master
heroku open
```

### AWS S3 (Static):
```bash
aws s3 mb s3://commodity-tracker-yourname
aws s3 website s3://commodity-tracker-yourname --index-document commodity_tracker_web.html
aws s3 sync . s3://commodity-tracker-yourname --acl public-read
```

### Vercel (Easiest for web):
```bash
npm i -g vercel
vercel deploy
```

---

## Troubleshooting

### Common Issues:

**1. Port Already in Use**
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9
```

**2. Module Not Found**
```bash
pip install -r requirements.txt
```

**3. Database Connection Error**
```bash
# Check DATABASE_URL
echo $DATABASE_URL

# Test connection
psql $DATABASE_URL
```

**4. Deployment Failed**
```bash
# Check logs
heroku logs --tail  # Heroku
journalctl -u commodity-tracker -f  # Linux systemd
```

---

## Next Steps

1. ✅ Choose your cloud platform
2. ✅ Deploy the web version first (easiest)
3. ✅ Add backend API when ready
4. ✅ Integrate database for historical data
5. ✅ Connect real-time APIs
6. ✅ Set up automated updates
7. ✅ Add monitoring and alerts
8. ✅ Scale as needed

**Remember:** Start simple, then add features incrementally!

---

*Last Updated: January 30, 2026*
