# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)

### Step 1: Install Dependencies
```bash
cd c:\Users\HP\OneDrive\Desktop\Chatbot
pip install -r requirements.txt
```

### Step 2: Start the Server
```bash
python main.py
```

You should see:
```
╔══════════════════════════════════════════════════════════════╗
║     Customer Support Chatbot with CRM Integration             ║
║                                                                ║
║  Features:                                                     ║
║  • NLP-powered intent detection and entity extraction         ║
║  • Sentiment analysis for customer satisfaction tracking      ║
║  • CRM integration (Salesforce/HubSpot)                       ║
║  • Smart escalation to human agents                           ║
║  • Comprehensive analytics and reporting                      ║
║  • FAQ support and product recommendations                    ║
║  • Troubleshooting assistance                                 ║
║  • User interaction logging and analytics                     ║
╚══════════════════════════════════════════════════════════════╝
```

The server will start on `http://localhost:5000`

### Step 3: Test the API

In a new terminal, try these commands:

**Start a chat session:**
```bash
curl -X POST http://localhost:5000/api/v1/chat/start ^
  -H "Content-Type: application/json" ^
  -d "{\"user_id\":\"user_123\"}"
```

**Send a message:**
```bash
curl -X POST http://localhost:5000/api/v1/chat/message ^
  -H "Content-Type: application/json" ^
  -d "{\"session_id\":\"YOUR_SESSION_ID\",\"message\":\"How do I track my order?\"}"
```

**Get analytics:**
```bash
curl http://localhost:5000/api/v1/analytics/interactions
```

### Step 4: Run Examples
```bash
python examples.py
```

This will demonstrate:
- FAQ support
- Product recommendations
- Troubleshooting
- Escalation handling
- Analytics retrieval
- CRM integration
- NLP parsing

### Step 5: Run Tests
```bash
pytest tests/test_chatbot.py -v
```

## 📊 Key Features

### Natural Language Processing
- Detects user intent (FAQ, product recommendation, troubleshooting, etc.)
- Extracts entities (email, phone, budget, keywords)
- Analyzes sentiment (positive, negative, neutral)

### CRM Integration
- Salesforce support
- HubSpot support
- Mock service for testing
- Logs all interactions
- Creates support tickets automatically

### Analytics & Reporting
- Track sentiment trends
- Analyze intent distribution
- Monitor user interactions
- Export data (JSON/CSV)
- Generate reports

### Escalation
- Automatic escalation for complex issues
- Escalation based on sentiment and intent
- Creates support tickets with customer context

## 📚 API Endpoints

### Chat
- `POST /api/v1/chat/start` - Start session
- `POST /api/v1/chat/message` - Send message
- `POST /api/v1/chat/session/{id}/end` - End session
- `GET /api/v1/chat/session/{id}/history` - Get history

### Analytics
- `GET /api/v1/analytics/interactions` - Interaction stats
- `GET /api/v1/analytics/sessions` - Session stats
- `GET /api/v1/analytics/sentiments` - Sentiment trends
- `GET /api/v1/analytics/intents` - Intent distribution
- `GET /api/v1/analytics/user/{id}` - User analytics
- `GET /api/v1/analytics/report` - Generate report
- `GET /api/v1/analytics/export` - Export data

### CRM
- `GET /api/v1/customer/{id}` - Get customer info
- `PUT /api/v1/customer/{id}` - Update customer info

### NLP
- `POST /api/v1/nlp/parse` - Parse message

See `API_DOCUMENTATION.md` for detailed API reference.

## 🔧 Configuration

Edit `config/config.json` to customize:
- CRM provider (mock, salesforce, hubspot)
- Server host/port
- Logging settings
- NLP confidence thresholds

## 🐳 Docker Deployment

```bash
docker build -t chatbot:latest .
docker run -p 5000:5000 chatbot:latest
```

## 📖 Documentation

- `README.md` - Full project documentation
- `API_DOCUMENTATION.md` - Detailed API reference
- `examples.py` - Code examples and use cases
- `config/config.json` - Configuration options

## ❓ Troubleshooting

**Port 5000 already in use:**
- Edit `config/config.json` and change `server.port` to another value
- Or kill the process using port 5000

**Dependencies not installing:**
- Make sure you have Python 3.11+
- Run `pip install --upgrade pip` first
- Try `pip install -r requirements.txt --no-cache-dir`

**Tests failing:**
- Make sure all dependencies are installed
- Check that `logs/` directory exists
- Review error messages in console

## 🎯 Next Steps

1. **Customize responses** - Edit response templates in `chatbot_core.py`
2. **Add FAQ items** - Expand FAQ database in `_handle_faq()` method
3. **Configure CRM** - Set up your Salesforce or HubSpot credentials
4. **Deploy** - Use Docker or cloud platform of choice
5. **Monitor** - Check analytics dashboard regularly

## 💡 Tips

- Use the mock CRM provider for development/testing
- Check `logs/` directory for application logs
- Export analytics regularly for backup
- Monitor sentiment trends to identify customer issues
- Use high escalation rates to identify FAQ gaps

## 📞 Support

For issues:
1. Check `logs/chatbot.log` for error messages
2. Review `API_DOCUMENTATION.md` for endpoint usage
3. Check `README.md` for advanced configuration
4. Run `python examples.py` for working examples

Enjoy using your Customer Support Chatbot! 🎉
