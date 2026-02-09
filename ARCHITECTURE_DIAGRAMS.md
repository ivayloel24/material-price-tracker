# Cloud Architecture Diagrams

## Simple Static Deployment (Web Version Only)

```
┌─────────────────────────────────────────────────────────────┐
│                         INTERNET                             │
└─────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                     CDN / Web Host                           │
│              (Vercel, Netlify, or AWS S3)                   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │   commodity_tracker_web.html                        │    │
│  │   ├─ HTML/CSS Structure                            │    │
│  │   ├─ JavaScript Logic                              │    │
│  │   ├─ Chart.js Visualizations                       │    │
│  │   └─ Mock Data Generation                          │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘

Cost: FREE
Complexity: ⭐ (Very Easy)
Update Frequency: Manual (upload new file)
```

---

## Full Stack Deployment (Python Backend + Frontend)

```
┌──────────────────────────────────────────────────────────────────────────┐
│                              USER'S BROWSER                               │
│  https://commodity-tracker.herokuapp.com                                 │
└──────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ↓
┌──────────────────────────────────────────────────────────────────────────┐
│                          LOAD BALANCER (SSL/HTTPS)                       │
└──────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ↓
┌──────────────────────────────────────────────────────────────────────────┐
│                        WEB SERVER (Gunicorn)                             │
│                                                                           │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │                    Flask Application (app.py)                   │     │
│  │                                                                 │     │
│  │  Routes:                                                        │     │
│  │  ├─ GET  /                → commodity_tracker_web.html         │     │
│  │  ├─ GET  /api/prices      → Current commodity data            │     │
│  │  ├─ GET  /api/device-cost → Cost calculations                 │     │
│  │  ├─ GET  /api/health      → Health check                      │     │
│  │  └─ GET  /api/config      → Configuration info                │     │
│  │                                                                 │     │
│  └────────────────────────────────────────────────────────────────┘     │
│                                    │                                     │
│                                    ↓                                     │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │         Business Logic (commodity_tracker.py)                   │     │
│  │                                                                 │     │
│  │  ├─ CommodityDataFetcher  → Get price data                    │     │
│  │  ├─ PriceAnalyzer         → Analyze trends                    │     │
│  │  ├─ CostEstimator         → Calculate costs                   │     │
│  │  └─ ReportGenerator       → Create reports                    │     │
│  │                                                                 │     │
│  └────────────────────────────────────────────────────────────────┘     │
└──────────────────────────────────────────────────────────────────────────┘
                            │                    │
                            ↓                    ↓
            ┌──────────────────────┐   ┌──────────────────────┐
            │  External APIs       │   │  Database            │
            │  (Optional)          │   │  (PostgreSQL)        │
            │                      │   │  (Optional)          │
            │  ├─ Alpha Vantage   │   │                      │
            │  ├─ Metals-API      │   │  ├─ Price History    │
            │  └─ World Bank      │   │  ├─ Cost Records     │
            │                      │   │  └─ User Data        │
            └──────────────────────┘   └──────────────────────┘

Cost: $0-7/month (Heroku), $10/month (AWS EC2)
Complexity: ⭐⭐⭐ (Moderate)
Update Frequency: Automatic (scheduled jobs)
```

---

## Serverless Architecture (AWS Lambda + API Gateway)

```
┌────────────────────────────────────────────────────────────────┐
│                         USER'S BROWSER                          │
└────────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌────────────────────────────────────────────────────────────────┐
│                  CloudFront (CDN)                              │
│                  commodity-tracker.com                          │
└────────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ↓                           ↓
    ┌──────────────────┐         ┌──────────────────────┐
    │   S3 Bucket      │         │   API Gateway        │
    │   (Static Web)   │         │   /api/*             │
    │                  │         │                      │
    │  ├─ index.html   │         │  Routes:             │
    │  ├─ css/         │         │  ├─ /prices          │
    │  └─ js/          │         │  ├─ /device-cost     │
    │                  │         │  └─ /health          │
    └──────────────────┘         └──────────────────────┘
                                            │
                                            ↓
                              ┌──────────────────────────┐
                              │   Lambda Functions       │
                              │   (Python 3.11)          │
                              │                          │
                              │  ├─ get_prices()         │
                              │  ├─ calculate_cost()     │
                              │  └─ update_prices()      │
                              │                          │
                              └──────────────────────────┘
                                      │           │
                        ┌─────────────┼───────────┼─────────────┐
                        ↓             ↓           ↓             ↓
              ┌─────────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
              │ DynamoDB    │  │ RDS      │  │ External │  │ S3       │
              │ (NoSQL)     │  │ (SQL)    │  │ APIs     │  │ (Files)  │
              │             │  │          │  │          │  │          │
              │ Price Cache │  │ History  │  │ Metals   │  │ Reports  │
              └─────────────┘  └──────────┘  └──────────┘  └──────────┘
                                                                │
                                                                ↓
                                                    ┌────────────────────┐
                                                    │  EventBridge       │
                                                    │  (Scheduler)       │
                                                    │                    │
                                                    │  Daily @ 9 AM:     │
                                                    │  → update_prices() │
                                                    └────────────────────┘

Cost: Pay-per-use (~$5-15/month)
Complexity: ⭐⭐⭐⭐ (Advanced)
Update Frequency: Automatic + Event-driven
Scalability: Unlimited (auto-scaling)
```

---

## Data Flow - Price Update Process

```
┌─────────────────────────────────────────────────────────────────┐
│                    SCHEDULED TRIGGER                             │
│            (Every day at 9:00 AM UTC)                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 1: FETCH DATA                                              │
│ ┌─────────────────────────────────────────────────────────────┐ │
│ │  CommodityDataFetcher.fetch_historical_prices()             │ │
│ │                                                              │ │
│ │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │ │
│ │  │ Alpha Vantage│  │  Metals-API  │  │ World Bank   │      │ │
│ │  │   (Gold,     │→ │  (All metals)│→ │  (Fallback)  │      │ │
│ │  │   Silver)    │  │              │  │              │      │ │
│ │  └──────────────┘  └──────────────┘  └──────────────┘      │ │
│ │                            │                                 │ │
│ │                            ↓                                 │ │
│ │                   Aggregate & Normalize                      │ │
│ └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 2: ANALYZE TRENDS                                          │
│ ┌─────────────────────────────────────────────────────────────┐ │
│ │  PriceAnalyzer.calculate_changes()                          │ │
│ │                                                              │ │
│ │  ├─ Calculate YoY change                                    │ │
│ │  ├─ Calculate month-over-month                              │ │
│ │  ├─ Detect anomalies                                        │ │
│ │  └─ Generate predictions (linear regression)                │ │
│ │                                                              │ │
│ └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 3: CALCULATE COSTS                                         │
│ ┌─────────────────────────────────────────────────────────────┐ │
│ │  CostEstimator.calculate_device_cost()                      │ │
│ │                                                              │ │
│ │  For each device type:                                       │ │
│ │  ├─ Multiply material qty × current price                   │ │
│ │  ├─ Sum total material cost                                 │ │
│ │  ├─ Calculate predicted cost                                │ │
│ │  └─ Compute % change                                        │ │
│ │                                                              │ │
│ └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 4: STORE DATA                                              │
│ ┌─────────────────────────────────────────────────────────────┐ │
│ │  Database.save_prices()                                      │ │
│ │                                                              │ │
│ │  ┌──────────────────────────────────────────────────────┐   │ │
│ │  │ PostgreSQL / DynamoDB                                │   │ │
│ │  │                                                       │   │ │
│ │  │  Tables:                                             │   │ │
│ │  │  ├─ commodity_prices (historical data)              │   │ │
│ │  │  ├─ device_costs (cost history)                     │   │ │
│ │  │  ├─ predictions (forecast data)                     │   │ │
│ │  │  └─ alerts (price anomalies)                        │   │ │
│ │  │                                                       │   │ │
│ │  └──────────────────────────────────────────────────────┘   │ │
│ └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│ Step 5: NOTIFY (Optional)                                       │
│ ┌─────────────────────────────────────────────────────────────┐ │
│ │  Alert Service                                               │ │
│ │                                                              │ │
│ │  If price change > 5%:                                       │ │
│ │  ├─ Send email (SendGrid/AWS SES)                           │ │
│ │  ├─ Send SMS (Twilio)                                       │ │
│ │  ├─ Post to Slack                                           │ │
│ │  └─ Update dashboard                                        │ │
│ │                                                              │ │
│ └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ↓
                        ✅ COMPLETE!
                 (Ready for API requests)
```

---

## Request Flow - User Accessing Dashboard

```
User opens: https://commodity-tracker.herokuapp.com
                              │
                              ↓
                    ┌──────────────────┐
                    │  Load HTML/CSS   │
                    │  Load JavaScript │
                    └──────────────────┘
                              │
                              ↓
        JavaScript makes AJAX request to /api/prices
                              │
                              ↓
                    ┌──────────────────┐
                    │  Flask API       │
                    │  (app.py)        │
                    └──────────────────┘
                              │
                              ↓
        ┌─────────────────────┼─────────────────────┐
        ↓                     ↓                     ↓
┌────────────┐      ┌──────────────┐      ┌──────────────┐
│  Check     │      │  Fetch fresh │      │  Query       │
│  cache     │  →   │  data from   │  →   │  database    │
│  (Redis)   │      │  APIs        │      │  for history │
└────────────┘      └──────────────┘      └──────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              ↓
                    ┌──────────────────┐
                    │  Process data    │
                    │  Calculate costs │
                    │  Format JSON     │
                    └──────────────────┘
                              │
                              ↓
                    Return JSON to browser
                              │
                              ↓
                    ┌──────────────────┐
                    │  JavaScript      │
                    │  ├─ Update UI    │
                    │  ├─ Draw charts  │
                    │  └─ Show tables  │
                    └──────────────────┘
                              │
                              ↓
                    User sees updated data! 🎉
```

---

## Deployment Methods Comparison

```
┌─────────────┬──────────────┬──────────────┬──────────────┬──────────────┐
│   Method    │ Complexity   │     Cost     │     Speed    │     Scale    │
├─────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ Static      │              │              │              │              │
│ (S3/Vercel) │   ⭐         │   FREE       │   30 sec     │   Medium     │
├─────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ Heroku      │   ⭐⭐       │ $0-7/month   │   3 min      │   Low-Med    │
├─────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ AWS EC2     │   ⭐⭐⭐     │ $10/month    │   10 min     │   High       │
├─────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ Docker/     │              │              │              │              │
│ Cloud Run   │   ⭐⭐⭐     │ Pay-per-use  │   5 min      │   Very High  │
├─────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
│ Serverless  │              │              │              │              │
│ (Lambda)    │   ⭐⭐⭐⭐   │ Pay-per-use  │   15 min     │   Unlimited  │
└─────────────┴──────────────┴──────────────┴──────────────┴──────────────┘
```

---

## Recommended Architecture for Different Needs

### 1. Personal Use / Portfolio Project
```
Frontend: Vercel (Free)
Backend: None (use web version)
Database: Not needed
Total Cost: $0/month
```

### 2. Small Business / Startup
```
Frontend + Backend: Heroku ($7/month)
Database: Heroku Postgres (Free tier or $9/month)
External APIs: Alpha Vantage (Free)
Monitoring: Heroku Metrics (Built-in)
Total Cost: $7-16/month
```

### 3. Production / Enterprise
```
Frontend: AWS S3 + CloudFront ($5/month)
Backend: AWS EC2 or ECS ($20-50/month)
Database: AWS RDS Multi-AZ ($30-100/month)
Cache: Redis/ElastiCache ($15/month)
External APIs: Metals-API Premium ($50/month)
Monitoring: CloudWatch + Datadog ($20/month)
Total Cost: $140-240/month
```

This comprehensive guide should help you choose the right deployment strategy!
