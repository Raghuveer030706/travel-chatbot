# 🚀 Deployment Guide

Complete guide to deploy the Travel Chatbot to AWS.

## Prerequisites

- AWS Account with Bedrock access
- Python 3.11+
- Git
- AWS CLI configured with IAM user

## Step 1: Create Lambda Deployment Package

```bash
mkdir deploy_fresh
cd deploy_fresh

# Copy project files
cp -r ../backend/lambda/* .
cp -r ../config .
cp ../requirements.txt .

# Install dependencies
pip install -r requirements.txt -t .

# Create ZIP (detailed in README)
```

## Step 2: Deploy Lambda

1. AWS Lambda Console → Create function
2. Upload ZIP file
3. Set handler: `handler.lambda_handler`
4. Timeout: 60 seconds
5. Add environment variables (from .env.example)

## Step 3: Add IAM Permissions

Add inline policy for Bedrock and DynamoDB access.

## Step 4: Create API Gateway

1. Create REST API
2. Create POST method → Lambda integration
3. Enable CORS
4. Deploy to `dev` stage

## Step 5: Create DynamoDB Table
Table: travel-chatbot-sessions
Partition Key: user_id (String)
Sort Key: session_timestamp (String)
TTL Attribute: ttl

## Step 6: Update Frontend

Edit `frontend/index.html` and update API endpoint with your Gateway URL.

## Step 7: Test

```bash
# Test locally first
python -m backend.lambda.handler

# Then test through API
curl -X POST YOUR_API_ENDPOINT ...
```

For detailed setup, see README.md
