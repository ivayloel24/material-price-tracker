#!/bin/bash

# Commodity Tracker - Heroku Quick Deploy Script
# This script automates deployment to Heroku

echo "🚀 Commodity Tracker - Heroku Deployment Script"
echo "================================================"
echo ""

# Check if Heroku CLI is installed
if ! command -v heroku &> /dev/null
then
    echo "❌ Error: Heroku CLI not found"
    echo "📥 Please install from: https://devcenter.heroku.com/articles/heroku-cli"
    exit 1
fi

echo "✅ Heroku CLI found"
echo ""

# Check if git is initialized
if [ ! -d .git ]; then
    echo "📦 Initializing Git repository..."
    git init
    git add .
    git commit -m "Initial commit - Commodity Tracker"
    echo "✅ Git initialized"
else
    echo "✅ Git repository already exists"
fi

echo ""

# Login to Heroku
echo "🔐 Logging in to Heroku..."
heroku login

echo ""

# Ask for app name
read -p "Enter your Heroku app name (e.g., commodity-tracker-yourname): " APP_NAME

if [ -z "$APP_NAME" ]; then
    echo "❌ Error: App name cannot be empty"
    exit 1
fi

echo ""
echo "📱 Creating Heroku app: $APP_NAME"

# Create Heroku app
heroku create $APP_NAME

if [ $? -ne 0 ]; then
    echo "❌ Error creating Heroku app. It may already exist or the name is taken."
    read -p "Use existing app? (y/n): " USE_EXISTING
    
    if [ "$USE_EXISTING" != "y" ]; then
        exit 1
    fi
    
    # Set git remote for existing app
    heroku git:remote -a $APP_NAME
fi

echo "✅ Heroku app configured"
echo ""

# Ask about API keys
echo "🔑 API Key Configuration (Optional)"
echo "Do you have commodity API keys? (Recommended for real data)"
echo ""

read -p "Do you have an Alpha Vantage API key? (y/n): " HAS_ALPHA
if [ "$HAS_ALPHA" = "y" ]; then
    read -p "Enter your Alpha Vantage API key: " ALPHA_KEY
    heroku config:set ALPHA_VANTAGE_KEY=$ALPHA_KEY
    echo "✅ Alpha Vantage key configured"
fi

echo ""
read -p "Do you have a Metals-API key? (y/n): " HAS_METALS
if [ "$HAS_METALS" = "y" ]; then
    read -p "Enter your Metals-API key: " METALS_KEY
    heroku config:set METALS_API_KEY=$METALS_KEY
    echo "✅ Metals-API key configured"
fi

echo ""
echo "📤 Deploying to Heroku..."
echo "This may take a few minutes..."
echo ""

# Deploy
git push heroku master

if [ $? -ne 0 ]; then
    echo "❌ Deployment failed. Please check the errors above."
    exit 1
fi

echo ""
echo "🎉 Deployment Complete!"
echo "========================"
echo ""
echo "Your app is live at: https://$APP_NAME.herokuapp.com"
echo ""
echo "Useful commands:"
echo "  heroku logs --tail              # View live logs"
echo "  heroku open                     # Open app in browser"
echo "  heroku ps                       # Check dyno status"
echo "  heroku config                   # View environment variables"
echo "  heroku restart                  # Restart the app"
echo ""
echo "Next steps:"
echo "  1. Open your app: heroku open"
echo "  2. Test the API: curl https://$APP_NAME.herokuapp.com/api/health"
echo "  3. View logs: heroku logs --tail"
echo ""
