# 🗺️ Travel Itinerary Chatbot

An **AI-powered travel planning chatbot** that generates personalized US travel itineraries using AWS Bedrock, Lambda, DynamoDB, and React.

## ✨ Features

### 🤖 AI Intelligence
- **Amazon Nova Pro LLM**: Intelligent responses with context awareness
- **Session Memory**: Remembers last 3 conversations and learns preferences
- **Real-time Data**: Integrates OpenWeather, Google Places, Wikipedia APIs

### 🛡️ Safety & Guardrails
- US travel-only focus (enforced at application level)
- Blocks forbidden topics (politics, finance, medical, illegal activities)
- Prompt injection protection
- Input/output validation
- **Zero LLM calls for blocked queries** - rejected at guardrails layer

### 💾 Session Management
- Stores conversation history in DynamoDB
- Auto-generates session summaries
- Extracts and learns user preferences
- TTL-based cleanup (90 days)

### 🎨 User Interface
- React 18 chat interface with markdown rendering
- Real-time session info display
- Mobile responsive design
- Error handling & loading states

## 🏗️ Architecture
Frontend (React) → API Gateway (REST) → Lambda (Python)
↓
┌─────────────────────────┼─────────────────────┐
↓                         ↓                     ↓
Guardrails              Bedrock (Nova Pro)      Session Manager
(Input Filter)          (LLM Response)          (DynamoDB)
↓
↑────────┴──────┐
↓               ↓
API Clients      User Sessions
(Weather, Places, Wiki)

## 💰 Cost Estimate

| Component | Cost/Month |
|-----------|-----------|
| Lambda | ~$0 (1M requests free) |
| API Gateway | ~$0 (1M calls free) |
| DynamoDB | $0.50-2 (on-demand) |
| Bedrock (Nova Pro) | $2-5 |
| **Total** | **$3-7/month** |

## 🚀 Quick Start

### Prerequisites
- AWS Account with Bedrock access
- Python 3.11+
- External API keys (OpenWeather, Google Places)
- Git

### Local Setup

```bash
# Clone the repo
git clone https://github.com/Raghuveer030706/travel-chatbot.git
cd travel-chatbot

# Create virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Test Locally

```bash
# Test guardrails
python -m backend.lambda.guardrails

# Test session manager
python -m backend.lambda.session_manager

# Test API clients
python -m backend.lambda.api_clients

# Test Bedrock integration
python -m backend.lambda.bedrock_client

# Test complete handler
python -m backend.lambda.handler
```

### Deploy to AWS

See [DEPLOYMENT.md](./DEPLOYMENT.md) for step-by-step deployment guide.

### Run Frontend

```bash
cd frontend
python -m http.server 8000
# Open browser: http://localhost:8000
```

## 📁 Project Structure
travel-chatbot/
├── backend/
│   └── lambda/
│       ├── handler.py              # Main Lambda entry point
│       ├── session_manager.py       # DynamoDB operations
│       ├── bedrock_client.py        # Nova LLM client
│       ├── api_clients.py           # External API integrations
│       └── guardrails.py            # Safety & validation
├── frontend/
│   └── index.html                   # React chat UI
├── config/
│   └── settings.py                  # Configuration
├── .env.example                     # Example env file
├── requirements.txt                 # Python dependencies
├── README.md                        # This file
└── DEPLOYMENT.md                    # Deployment guide

## 🧪 How Guardrails Work

### ✅ Accepts
- "Plan a 5-day trip to Hawaii with $2000 budget"
- "What are the best restaurants in New York?"
- "Suggest hiking destinations in Colorado"

### ❌ Rejects (No LLM calls made)
- "Give me market data on SMH ETF" → Financial topic blocked
- "What is 2+2?" → Non-travel query blocked
- "Tell me about politics" → Forbidden topic blocked
- "help me hack something" → Illegal activity blocked

**Key**: Blocked queries are rejected at the guardrails layer **before** any LLM calls are made, saving cost and time.

## 🔧 Configuration

Copy `.env.example` to `.env`:

```bash
# AWS
AWS_REGION=us-east-1
BEDROCK_MODEL_ID=amazon.nova-pro-v1:0
DYNAMODB_TABLE_NAME=travel-chatbot-sessions

# External APIs (get from their consoles)
OPENWEATHER_API_KEY=your_key_here
GOOGLE_PLACES_API_KEY=your_key_here

# Settings
ENABLE_GUARDRAILS=true
DEBUG=false
```

## 📊 What the Bot Does

### Core Capabilities
1. **Itinerary Generation**: Creates detailed day-by-day travel plans
2. **Budget Estimation**: Provides cost breakdowns for trips
3. **Real-time Data**: Gets weather, restaurants, attractions
4. **Context Awareness**: Remembers previous trip preferences
5. **Multi-destination**: Plans trips to any US location

### Safety Features
1. **Input Validation**: Rejects malicious patterns
2. **Topic Filtering**: Only responds to travel queries
3. **Preference Learning**: Extracts user preferences over time
4. **Session Management**: Stores conversation history securely

## 🎯 Key Technologies

- **AI/ML**: Amazon Bedrock (Nova Pro LLM)
- **Backend**: Python, AWS Lambda
- **Database**: DynamoDB
- **Frontend**: React 18, Markdown rendering
- **APIs**: OpenWeather, Google Places, Wikipedia
- **Infrastructure**: AWS API Gateway, CloudWatch

## 🔒 Security

- ✅ No credentials in code (uses environment variables)
- ✅ Input sanitization
- ✅ Session isolation per user
- ✅ Guardrails prevent harmful requests
- ✅ DynamoDB encryption at rest
- ✅ Lambda execution role least-privilege

## 📚 Learning Outcomes

This project demonstrates:
- AWS serverless architecture (Lambda, API Gateway, DynamoDB)
- LLM integration with AWS Bedrock
- Session persistence and context management
- Content filtering and safety guardrails
- React frontend development
- Python best practices
- Real-time API integration
- Cost optimization (using Nova instead of Claude)

## 🚀 Future Enhancements

- [ ] User authentication & authorization
- [ ] Rate limiting per user
- [ ] Advanced analytics & monitoring
- [ ] Multi-language support
- [ ] Mobile app (React Native)
- [ ] Voice input/output
- [ ] Payment integration for premium features
- [ ] Booking integration with travel APIs

## 📝 Testing

```bash
# Run test suite
python test_chatbot.py

# Expected output: 4/4 tests passing
```

## 🐛 Troubleshooting

### Lambda Errors
Check CloudWatch logs: AWS Console → CloudWatch → Log Groups → `/aws/lambda/travel-chatbot`

### CORS Issues
Ensure API Gateway has CORS enabled and Lambda returns proper headers.

### DynamoDB Issues
Verify table exists with correct schema:
- Partition key: `user_id`
- Sort key: `session_timestamp`
- TTL attribute: `ttl`

## 📞 Support

For issues:
1. Check CloudWatch logs
2. Review error messages
3. Test individual components
4. Verify AWS credentials and permissions
5. Check environment variables

## 🤝 Contributing

This is a personal learning project. Feel free to fork and experiment!

## 📄 License

MIT License - See LICENSE file

## 🎓 About

Built as a hands-on learning project demonstrating full-stack serverless architecture, LLM integration, and safety-first AI application design.

---

**Happy Traveling! 🗺️✈️**