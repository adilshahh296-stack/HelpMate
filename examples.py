"""
Sample usage scenarios and integration examples
"""

from src.chatbot_core import ChatbotCore
from src.nlp_engine import NLPEngine
from src.crm_service import MockCRMService, SalesforceService, HubSpotService
from src.analytics_service import AnalyticsService
import json


def scenario_1_faq_support():
    """Scenario: Customer asking about shipping policy"""
    print("\n=== Scenario 1: FAQ Support ===")

    # Initialize services
    with open("config/config.json") as f:
        config = json.load(f)

    chatbot = ChatbotCore(config)
    chatbot.set_user_context("user_001", "session_001")

    nlp = NLPEngine()
    crm = MockCRMService()
    analytics = AnalyticsService()

    # Process user query
    user_message = "How long does shipping typically take?"

    response = chatbot.process_message(
        user_message=user_message,
        nlp_engine=nlp,
        crm_service=crm,
        analytics_service=analytics,
    )

    print(f"User: {user_message}")
    print(f"Bot: {response['response']}")
    print(f"Intent: {response['intent']}")
    print(f"Sentiment: {response['sentiment']['label']}")


def scenario_2_product_recommendation():
    """Scenario: Customer seeking product recommendation"""
    print("\n=== Scenario 2: Product Recommendation ===")

    with open("config/config.json") as f:
        config = json.load(f)

    chatbot = ChatbotCore(config)
    chatbot.set_user_context("user_002", "session_002")

    nlp = NLPEngine()
    crm = MockCRMService()
    analytics = AnalyticsService()

    user_message = "I'm looking for a good laptop under $1500"

    response = chatbot.process_message(
        user_message=user_message,
        nlp_engine=nlp,
        crm_service=crm,
        analytics_service=analytics,
    )

    print(f"User: {user_message}")
    print(f"Bot: {response['response']}")
    print(f"Detected Budget: {nlp.parse_message(user_message)['entities'].get('budget')}")


def scenario_3_troubleshooting():
    """Scenario: Customer with technical issue"""
    print("\n=== Scenario 3: Troubleshooting ===")

    with open("config/config.json") as f:
        config = json.load(f)

    chatbot = ChatbotCore(config)
    chatbot.set_user_context("user_003", "session_003")

    nlp = NLPEngine()
    crm = MockCRMService()
    analytics = AnalyticsService()

    user_message = "I can't login to my account, it says invalid password"

    response = chatbot.process_message(
        user_message=user_message,
        nlp_engine=nlp,
        crm_service=crm,
        analytics_service=analytics,
    )

    print(f"User: {user_message}")
    print(f"Bot: {response['response']}")
    print(f"Response Type: {response['response_type']}")


def scenario_4_escalation():
    """Scenario: Angry customer requiring escalation"""
    print("\n=== Scenario 4: Escalation ===")

    with open("config/config.json") as f:
        config = json.load(f)

    chatbot = ChatbotCore(config)
    chatbot.set_user_context("user_004", "session_004")

    nlp = NLPEngine()
    crm = MockCRMService()
    analytics = AnalyticsService()

    user_message = "This is unacceptable! I'm very angry about this terrible service!"

    response = chatbot.process_message(
        user_message=user_message,
        nlp_engine=nlp,
        crm_service=crm,
        analytics_service=analytics,
    )

    print(f"User: {user_message}")
    print(f"Bot: {response['response']}")
    print(f"Requires Escalation: {response['requires_escalation']}")
    print(f"Sentiment: {response['sentiment']['label']} (score: {response['sentiment']['score']})")


def scenario_5_analytics():
    """Scenario: Analyzing conversation data"""
    print("\n=== Scenario 5: Analytics ===")

    analytics = AnalyticsService()

    # Simulate some interactions
    for i in range(5):
        analytics.log_interaction(
            user_id=f"user_{i}",
            session_id=f"session_{i}",
            intent="faq" if i % 2 == 0 else "product_recommendation",
            sentiment={"label": "positive" if i % 2 == 0 else "neutral", "score": 0.7},
            response_type="faq",
            confidence=0.85,
            timestamp="2024-12-11T10:00:00Z",
            interaction_id=f"interaction_{i}",
        )

    # Get statistics
    stats = analytics.get_interaction_stats()
    print(f"Total Interactions: {stats['total_interactions']}")
    print(f"Intent Distribution: {stats['intents']}")
    print(f"Average Confidence: {stats['average_confidence']:.2f}")

    # Get sentiment trends
    trends = analytics.get_sentiment_trends()
    print(f"Sentiment Trends: {trends}")

    # Get intent distribution
    dist = analytics.get_intent_distribution()
    print(f"Intent Distribution: {dist['distribution']}")


def scenario_6_crm_integration():
    """Scenario: CRM integration"""
    print("\n=== Scenario 6: CRM Integration ===")

    crm = MockCRMService()

    # Get customer info
    customer = crm.get_customer_info("user_123")
    print(f"Customer: {customer['name']}")
    print(f"Email: {customer['email']}")
    print(f"Account Type: {customer['account_type']}")

    # Log interaction
    interaction_id = crm.log_interaction(
        user_id="user_123",
        session_id="session_123",
        message="How do I upgrade my account?",
        intent="account_info",
        sentiment={"label": "positive", "score": 0.6},
        timestamp="2024-12-11T10:00:00Z",
    )
    print(f"Logged Interaction: {interaction_id}")

    # Create support ticket
    ticket_id = crm.create_support_ticket(
        user_id="user_123",
        session_id="session_123",
        priority="high",
        conversation_history=[],
        reason="Upgrade request",
    )
    print(f"Created Ticket: {ticket_id}")


def scenario_7_nlp_parsing():
    """Scenario: NLP parsing examples"""
    print("\n=== Scenario 7: NLP Parsing ===")

    nlp = NLPEngine()

    test_messages = [
        "What's your return policy?",
        "Can you recommend a product?",
        "I can't login",
        "I'd like to speak with an agent",
        "How much will this cost?",
    ]

    for message in test_messages:
        parsed = nlp.parse_message(message)
        sentiment = nlp.analyze_sentiment(message)

        print(f"\nMessage: {message}")
        print(f"  Intent: {parsed['intent']} (confidence: {parsed['confidence']:.2f})")
        print(f"  Sentiment: {sentiment['label']} (score: {sentiment['score']:.2f})")
        print(f"  Entities: {parsed['entities']}")


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════════════╗
    ║         Chatbot Integration Examples and Scenarios                  ║
    ╚════════════════════════════════════════════════════════════════════╝
    """)

    scenario_1_faq_support()
    scenario_2_product_recommendation()
    scenario_3_troubleshooting()
    scenario_4_escalation()
    scenario_5_analytics()
    scenario_6_crm_integration()
    scenario_7_nlp_parsing()

    print("\n" + "=" * 70)
    print("Examples completed successfully!")
