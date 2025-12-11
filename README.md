# Customer Support Chatbot

An intelligent customer support chatbot with NLP, sentiment analysis, CRM integration, and comprehensive analytics for e-commerce and SaaS environments.

## Features

### 🤖 Core Capabilities
- **Natural Language Processing (NLP)**: Intelligent intent detection and entity extraction
- **Sentiment Analysis**: Real-time customer satisfaction tracking
- **CRM Integration**: Seamless integration with Salesforce and HubSpot
- **Smart Escalation**: Automatic escalation to human agents based on sentiment and complexity
- **Conversation Management**: Full conversation history and context tracking

### 📊 Support Features
- **FAQ Management**: Answer frequently asked questions automatically
- **Product Recommendations**: Personalized product suggestions
- **Troubleshooting**: Step-by-step troubleshooting guidance
- **Account Support**: Password resets, account information queries
- **Billing Inquiries**: Handle payment and refund questions

### 📈 Analytics & Reporting
- **Interaction Logging**: Complete audit trail of all conversations
- **Sentiment Trends**: Track customer sentiment over time
- **Intent Distribution**: Analyze common user queries
- **User Analytics**: Individual user interaction patterns
- **Report Generation**: Comprehensive JSON/CSV exports
- **Session Tracking**: Monitor session duration and quality

## Architecture

```
chatbot/
├── src/
│   ├── __init__.py
│   ├── chatbot_core.py        # Main chatbot engine
│   ├── nlp_engine.py          # NLP processing
│   ├── crm_service.py         # CRM integrations
│   ├── analytics_service.py   # Analytics and logging
│   └── api_server.py          # REST API server
├── config/
│   └── config.json            # Configuration file
├── logs/                       # Log files directory
├── tests/
│   └── test_chatbot.py        # Unit tests
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
└── README.md                   # Documentation
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd chatbot
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure the application:
```bash
# Edit config/config.json with your settings
```

## Configuration

### config.json Settings

```json
{
  "chatbot": {
    "name": "Customer Support Assistant",
    "max_conversation_length": 100
  },
  "crm": {
    "provider": "mock|salesforce|hubspot",
    "api_key": "your_api_key",
    "instance_url": "your_instance_url"
  },
  "server": {
    "host": "0.0.0.0",
    "port": 5000,
    "debug": false
  }
}
```

### CRM Providers

- **mock**: For testing and development
- **salesforce**: Production Salesforce integration
- **hubspot**: Production HubSpot integration

## Running the Application

### Start the API Server
```bash
python main.py
```

The server will start on `http://0.0.0.0:5000`

## API Endpoints

### Chat Endpoints

#### Start Session
```
POST /api/v1/chat/start
Content-Type: application/json

{
  "user_id": "optional_user_id"
}

Response:
{
  "success": true,
  "session_id": "uuid",
  "user_id": "user_id",
  "message": "Chat session started"
}
```

#### Send Message
```
POST /api/v1/chat/message
Content-Type: application/json

{
  "session_id": "uuid",
  "message": "Hello, I need help with my order"
}

Response:
{
  "success": true,
  "response": "bot response",
  "intent": "detected_intent",
  "sentiment": {
    "label": "positive|negative|neutral",
    "score": 0.0-1.0
  },
  "confidence": 0.0-1.0,
  "requires_escalation": false
}
```

#### End Session
```
POST /api/v1/chat/session/{session_id}/end
```

#### Get Conversation History
```
GET /api/v1/chat/session/{session_id}/history
```

### Analytics Endpoints

#### Interaction Statistics
```
GET /api/v1/analytics/interactions?user_id=optional_user_id
```

#### Session Statistics
```
GET /api/v1/analytics/sessions
```

#### Sentiment Trends
```
GET /api/v1/analytics/sentiments?days=30
```

#### Intent Distribution
```
GET /api/v1/analytics/intents
```

#### User Analytics
```
GET /api/v1/analytics/user/{user_id}
```

#### Generate Report
```
GET /api/v1/analytics/report
```

#### Export Analytics
```
GET /api/v1/analytics/export?format=json|csv&output_file=optional_path
```

### CRM Endpoints

#### Get Customer Info
```
GET /api/v1/customer/{user_id}
```

#### Update Customer Info
```
PUT /api/v1/customer/{user_id}
Content-Type: application/json

{
  "phone": "+1-555-0000",
  "preferences": { "language": "es" }
}
```

### NLP Endpoints

#### Parse Message
```
POST /api/v1/nlp/parse
Content-Type: application/json

{
  "message": "How do I reset my password?"
}

Response:
{
  "intent": "account_info",
  "confidence": 0.85,
  "entities": {
    "topic": "account"
  },
  "sentiment": {
    "label": "neutral",
    "score": 0.5
  }
}
```

## Usage Examples

### Python Client Example
```python
import requests
import json

BASE_URL = "http://localhost:5000/api/v1"

# Start a chat session
response = requests.post(
    f"{BASE_URL}/chat/start",
    json={"user_id": "user_123"}
)
session = response.json()
session_id = session["session_id"]

# Send a message
response = requests.post(
    f"{BASE_URL}/chat/message",
    json={
        "session_id": session_id,
        "message": "How do I track my order?"
    }
)
result = response.json()
print(result["response"])

# Get analytics
response = requests.get(f"{BASE_URL}/analytics/interactions")
stats = response.json()
print(json.dumps(stats, indent=2))

# End session
requests.post(f"{BASE_URL}/chat/session/{session_id}/end")
```

### cURL Examples
```bash
# Start session
curl -X POST http://localhost:5000/api/v1/chat/start \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user_123"}'

# Send message
curl -X POST http://localhost:5000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{"session_id":"SESSION_ID","message":"Hello"}'

# Get analytics
curl http://localhost:5000/api/v1/analytics/interactions

# Export analytics
curl "http://localhost:5000/api/v1/analytics/export?format=json" \
  > analytics.json
```

## Testing

Run the test suite:
```bash
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

## NLP Features

### Intent Detection
- **faq**: Frequently asked questions
- **product_recommendation**: Product suggestions
- **troubleshooting**: Technical issue resolution
- **account_info**: Account-related queries
- **billing**: Payment and billing inquiries
- **escalate**: Escalation requests
- **general**: General conversation

### Sentiment Analysis
- **Positive**: Customer satisfaction indicators
- **Negative**: Customer dissatisfaction signals
- **Neutral**: Objective information requests

### Entity Extraction
- Topic/Category identification
- Budget extraction
- Email and phone number extraction
- Order number identification
- Issue type classification

## CRM Integration

### Salesforce Integration
```python
from src.crm_service import SalesforceService

crm = SalesforceService(
    api_key="your_api_key",
    instance_url="https://your-instance.salesforce.com"
)
```

### HubSpot Integration
```python
from src.crm_service import HubSpotService

crm = HubSpotService(api_key="your_api_key")
```

## Analytics Features

### Metrics Tracked
- Total interactions and sessions
- Intent distribution
- Sentiment trends over time
- User satisfaction metrics
- Escalation rates
- Response quality indicators

### Report Generation
```python
analytics.generate_report(output_file="report.json")
```

### Data Export
```python
# JSON export
analytics.export_analytics(format="json", output_file="export.json")

# CSV export
analytics.export_analytics(format="csv", output_file="export.csv")
```

## Deployment

### Docker Support
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

### Environment Variables
```bash
export CRM_API_KEY="your_api_key"
export CRM_INSTANCE_URL="your_instance_url"
export FLASK_HOST="0.0.0.0"
export FLASK_PORT="5000"
```

## Performance Optimization

- Response caching for FAQ answers
- Session pooling for concurrent users
- Batch analytics processing
- Efficient sentiment scoring
- NLP confidence thresholding

## Troubleshooting

### Low Intent Confidence
- Improve training data for NLP model
- Add more intent patterns to nlp_engine.py
- Check message normalization

### High Escalation Rate
- Expand FAQ coverage
- Improve troubleshooting steps
- Analyze escalation patterns

### CRM Connection Issues
- Verify API credentials
- Check network connectivity
- Review CRM service logs

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions, please open an issue on the repository.

## Roadmap

- [ ] Advanced ML-based NLP model
- [ ] Multi-language support
- [ ] Voice/Audio chat support
- [ ] GraphQL API
- [ ] Real-time dashboards
- [ ] Integration with more CRM systems
- [ ] Advanced personalization engine
- [ ] Proactive chat initiation
