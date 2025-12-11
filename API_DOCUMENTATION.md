# API Documentation

## Base URL
```
http://localhost:5000/api/v1
```

## Authentication
Currently, the API does not require authentication. In production, implement JWT or API key authentication.

---

## Chat Management Endpoints

### 1. Start Chat Session
**Endpoint:** `POST /chat/start`

**Description:** Initiates a new chat session with optional user context.

**Request Body:**
```json
{
  "user_id": "optional_user_id_string"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user_123",
  "message": "Chat session started",
  "timestamp": "2024-12-11T10:30:00.000000"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/v1/chat/start \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user_123"}'
```

---

### 2. Send Message
**Endpoint:** `POST /chat/message`

**Description:** Sends a message in an active chat session and receives a response.

**Request Body:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "How long does shipping take?"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "response": "Shipping typically takes 3-5 business days.",
  "intent": "faq",
  "sentiment": {
    "label": "neutral",
    "score": 0.5,
    "positive_keywords": 0,
    "negative_keywords": 0,
    "timestamp": "2024-12-11T10:30:05.000000"
  },
  "confidence": 0.85,
  "requires_escalation": false,
  "interaction_id": "int_550e8400-e29b-41d4-a716",
  "timestamp": "2024-12-11T10:30:05.000000"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "message is required"
}
```

**Error Response (404 Not Found):**
```json
{
  "error": "Invalid session_id"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/v1/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "session_id":"550e8400-e29b-41d4-a716-446655440000",
    "message":"How long does shipping take?"
  }'
```

---

### 3. End Session
**Endpoint:** `POST /chat/session/{session_id}/end`

**Description:** Closes a chat session and logs the conversation summary.

**Parameters:**
- `session_id` (path): The session ID to close

**Response (200 OK):**
```json
{
  "success": true,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "conversation_summary": {
    "total_messages": 5,
    "user_id": "user_123",
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "intents": ["faq", "product_recommendation", "faq"],
    "overall_sentiment": "positive",
    "escalation_occurred": false
  },
  "message": "Session ended"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/v1/chat/session/550e8400-e29b-41d4-a716-446655440000/end
```

---

### 4. Get Conversation History
**Endpoint:** `GET /chat/session/{session_id}/history`

**Description:** Retrieves the full conversation history for a session.

**Parameters:**
- `session_id` (path): The session ID

**Response (200 OK):**
```json
{
  "success": true,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "conversation_history": [
    {
      "timestamp": "2024-12-11T10:30:00.000000",
      "user_message": "Hello",
      "bot_response": "I'm here to help!",
      "intent": "general",
      "sentiment": {
        "label": "positive",
        "score": 0.7
      },
      "confidence": 0.5,
      "interaction_id": "int_550e8400-e29b-41d4-a716"
    }
  ],
  "message_count": 1
}
```

**Example:**
```bash
curl http://localhost:5000/api/v1/chat/session/550e8400-e29b-41d4-a716-446655440000/history
```

---

## Analytics Endpoints

### 5. Get Interaction Statistics
**Endpoint:** `GET /analytics/interactions`

**Description:** Retrieves statistics on all interactions or filtered by user.

**Query Parameters:**
- `user_id` (optional): Filter statistics by user ID

**Response (200 OK):**
```json
{
  "success": true,
  "statistics": {
    "total_interactions": 42,
    "intents": {
      "faq": 20,
      "product_recommendation": 12,
      "troubleshooting": 8,
      "general": 2
    },
    "sentiments": {
      "positive": 30,
      "neutral": 10,
      "negative": 2
    },
    "response_types": {
      "faq": 20,
      "product_recommendation": 12,
      "escalation": 2,
      "fallback": 8
    },
    "average_confidence": 0.75,
    "min_confidence": 0.15,
    "max_confidence": 0.99
  },
  "timestamp": "2024-12-11T10:35:00.000000"
}
```

**Example:**
```bash
curl "http://localhost:5000/api/v1/analytics/interactions?user_id=user_123"
```

---

### 6. Get Session Statistics
**Endpoint:** `GET /analytics/sessions`

**Description:** Retrieves aggregate session statistics.

**Response (200 OK):**
```json
{
  "success": true,
  "statistics": {
    "total_sessions": 15,
    "completed_sessions": 12,
    "average_messages_per_session": 2.8,
    "user_count": 10
  },
  "timestamp": "2024-12-11T10:35:00.000000"
}
```

**Example:**
```bash
curl http://localhost:5000/api/v1/analytics/sessions
```

---

### 7. Get Sentiment Trends
**Endpoint:** `GET /analytics/sentiments`

**Description:** Retrieves sentiment trends over time.

**Query Parameters:**
- `days` (optional): Look back N days (default: all time)

**Response (200 OK):**
```json
{
  "success": true,
  "trends": {
    "2024-12-11": {
      "positive": 15,
      "neutral": 8,
      "negative": 2
    },
    "2024-12-10": {
      "positive": 12,
      "neutral": 6,
      "negative": 1
    }
  },
  "timestamp": "2024-12-11T10:35:00.000000"
}
```

**Example:**
```bash
curl "http://localhost:5000/api/v1/analytics/sentiments?days=7"
```

---

### 8. Get Intent Distribution
**Endpoint:** `GET /analytics/intents`

**Description:** Retrieves the distribution of detected intents.

**Response (200 OK):**
```json
{
  "success": true,
  "distribution": {
    "distribution": {
      "faq": 45,
      "product_recommendation": 20,
      "troubleshooting": 18,
      "general": 12,
      "account_info": 8,
      "billing": 5,
      "escalate": 2
    },
    "percentages": {
      "faq": 40.5,
      "product_recommendation": 18.0,
      "troubleshooting": 16.2,
      "general": 10.8,
      "account_info": 7.2,
      "billing": 4.5,
      "escalate": 1.8
    },
    "total": 110
  },
  "timestamp": "2024-12-11T10:35:00.000000"
}
```

**Example:**
```bash
curl http://localhost:5000/api/v1/analytics/intents
```

---

### 9. Get User Analytics
**Endpoint:** `GET /analytics/user/{user_id}`

**Description:** Retrieves analytics for a specific user.

**Parameters:**
- `user_id` (path): The user ID

**Response (200 OK):**
```json
{
  "success": true,
  "analytics": {
    "user_id": "user_123",
    "total_interactions": 12,
    "primary_intent": "faq",
    "primary_sentiment": "positive",
    "average_confidence": 0.82,
    "first_interaction": "2024-12-01T08:00:00.000000",
    "last_interaction": "2024-12-11T10:30:00.000000"
  },
  "timestamp": "2024-12-11T10:35:00.000000"
}
```

**Example:**
```bash
curl http://localhost:5000/api/v1/analytics/user/user_123
```

---

### 10. Generate Report
**Endpoint:** `GET /analytics/report`

**Description:** Generates a comprehensive analytics report.

**Response (200 OK):**
```json
{
  "success": true,
  "report_file": "chatbot_report.json",
  "message": "Report generated successfully",
  "timestamp": "2024-12-11T10:35:00.000000"
}
```

**Example:**
```bash
curl http://localhost:5000/api/v1/analytics/report
```

---

### 11. Export Analytics
**Endpoint:** `GET /analytics/export`

**Description:** Exports analytics data in specified format.

**Query Parameters:**
- `format` (optional): Export format - `json` or `csv` (default: `json`)
- `output_file` (optional): File path to save export

**Response (200 OK) - JSON:**
```json
{
  "success": true,
  "format": "json",
  "output_file": "analytics_export.json",
  "data": {
    "exported_at": "2024-12-11T10:35:00.000000",
    "interaction_stats": { ... },
    "session_stats": { ... },
    "sentiment_trends": { ... },
    "intent_distribution": { ... }
  }
}
```

**Example:**
```bash
curl "http://localhost:5000/api/v1/analytics/export?format=json&output_file=export.json"
```

---

## Customer/CRM Endpoints

### 12. Get Customer Info
**Endpoint:** `GET /customer/{user_id}`

**Description:** Retrieves customer information from the CRM.

**Parameters:**
- `user_id` (path): The customer/user ID

**Response (200 OK):**
```json
{
  "success": true,
  "customer": {
    "id": "user_123",
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1-555-0123",
    "account_type": "premium",
    "lifetime_value": 2500.0,
    "support_tier": "priority",
    "created_at": "2023-01-15",
    "last_contact": "2024-12-10",
    "preferences": {
      "communication": "email",
      "language": "en",
      "timezone": "EST"
    }
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "error": "Customer not found"
}
```

**Example:**
```bash
curl http://localhost:5000/api/v1/customer/user_123
```

---

### 13. Update Customer Info
**Endpoint:** `PUT /customer/{user_id}`

**Description:** Updates customer information in the CRM.

**Parameters:**
- `user_id` (path): The customer/user ID

**Request Body:**
```json
{
  "phone": "+1-555-9999",
  "preferences": {
    "communication": "sms",
    "timezone": "PST"
  }
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Customer information updated"
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "error": "Failed to update customer information"
}
```

**Example:**
```bash
curl -X PUT http://localhost:5000/api/v1/customer/user_123 \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+1-555-9999",
    "preferences": {"communication": "sms"}
  }'
```

---

## NLP Endpoints

### 14. Parse Message
**Endpoint:** `POST /nlp/parse`

**Description:** Parses a message for intent, entities, and sentiment.

**Request Body:**
```json
{
  "message": "How do I reset my password?"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "How do I reset my password?",
  "intent": "account_info",
  "confidence": 0.85,
  "entities": {
    "topic": "account"
  },
  "sentiment": {
    "label": "neutral",
    "score": 0.5,
    "positive_keywords": 0,
    "negative_keywords": 0,
    "timestamp": "2024-12-11T10:35:00.000000"
  }
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/v1/nlp/parse \
  -H "Content-Type: application/json" \
  -d '{"message":"How do I reset my password?"}'
```

---

## Health Check

### 15. Health Check
**Endpoint:** `GET /health`

**Description:** Checks if the API server is running and healthy.

**Response (200 OK):**
```json
{
  "status": "healthy",
  "timestamp": "2024-12-11T10:35:00.000000",
  "version": "1.0.0"
}
```

**Example:**
```bash
curl http://localhost:5000/api/v1/health
```

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- **200 OK**: Successful request
- **400 Bad Request**: Invalid request parameters
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server-side error

Error responses follow this format:
```json
{
  "error": "Error description"
}
```

---

## Rate Limiting

Currently, no rate limiting is implemented. In production, consider implementing rate limiting to prevent abuse.

---

## Pagination

Currently, no pagination is implemented. For large datasets, consider implementing pagination in production.

---

## Webhooks

Webhook support can be added for:
- Session events (start, end)
- Escalation events
- Sentiment threshold events

---

## SDK Examples

### Python SDK Example
```python
import requests

BASE_URL = "http://localhost:5000/api/v1"

class ChatbotClient:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.session_id = None
    
    def start_session(self, user_id=None):
        response = requests.post(
            f"{self.base_url}/chat/start",
            json={"user_id": user_id}
        )
        data = response.json()
        self.session_id = data["session_id"]
        return data
    
    def send_message(self, message):
        response = requests.post(
            f"{self.base_url}/chat/message",
            json={
                "session_id": self.session_id,
                "message": message
            }
        )
        return response.json()
    
    def end_session(self):
        response = requests.post(
            f"{self.base_url}/chat/session/{self.session_id}/end"
        )
        return response.json()

# Usage
client = ChatbotClient()
client.start_session("user_123")
response = client.send_message("How do I track my order?")
print(response["response"])
client.end_session()
```

### JavaScript Example
```javascript
class ChatbotClient {
  constructor(baseUrl = 'http://localhost:5000/api/v1') {
    this.baseUrl = baseUrl;
    this.sessionId = null;
  }

  async startSession(userId = null) {
    const response = await fetch(`${this.baseUrl}/chat/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId })
    });
    const data = await response.json();
    this.sessionId = data.session_id;
    return data;
  }

  async sendMessage(message) {
    const response = await fetch(`${this.baseUrl}/chat/message`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: this.sessionId,
        message: message
      })
    });
    return await response.json();
  }

  async endSession() {
    const response = await fetch(
      `${this.baseUrl}/chat/session/${this.sessionId}/end`,
      { method: 'POST' }
    );
    return await response.json();
  }
}

// Usage
const client = new ChatbotClient();
await client.startSession('user_123');
const response = await client.sendMessage('How do I track my order?');
console.log(response.response);
await client.endSession();
```

---

## Versioning

The API uses versioning in the URL path (`/api/v1`). Future versions will maintain backward compatibility.
