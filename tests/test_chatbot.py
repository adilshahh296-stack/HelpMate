"""Test suite for chatbot components"""

import pytest
import json
from datetime import datetime

from src.chatbot_core import ChatbotCore
from src.nlp_engine import NLPEngine
from src.crm_service import MockCRMService
from src.analytics_service import AnalyticsService


class TestNLPEngine:
    """Tests for NLP engine"""

    def setup_method(self):
        """Setup test fixtures"""
        self.nlp = NLPEngine()

    def test_parse_faq_message(self):
        """Test FAQ message parsing"""
        result = self.nlp.parse_message("How much does shipping cost?")
        assert result["intent"] == "faq"
        assert result["confidence"] > 0.2

    def test_parse_troubleshooting_message(self):
        """Test troubleshooting message parsing"""
        result = self.nlp.parse_message("I can't login to my account")
        assert result["intent"] == "troubleshooting"

    def test_entity_extraction(self):
        """Test entity extraction"""
        result = self.nlp.parse_message("I want to return my shirt")
        assert "topic" in result["entities"]

    def test_sentiment_positive(self):
        """Test positive sentiment analysis"""
        sentiment = self.nlp.analyze_sentiment("Your product is amazing and fantastic!")
        assert sentiment["label"] == "positive"
        assert sentiment["score"] > 0.5

    def test_sentiment_negative(self):
        """Test negative sentiment analysis"""
        sentiment = self.nlp.analyze_sentiment("This is terrible and broken")
        assert sentiment["label"] == "negative"
        assert sentiment["score"] > 0.5

    def test_sentiment_neutral(self):
        """Test neutral sentiment analysis"""
        sentiment = self.nlp.analyze_sentiment("What is your address?")
        assert sentiment["label"] == "neutral"

    def test_email_extraction(self):
        """Test email extraction"""
        email = self.nlp.extract_email("Please contact me at test@example.com")
        assert email == "test@example.com"

    def test_phone_extraction(self):
        """Test phone extraction"""
        phone = self.nlp.extract_phone("Call me at 555-123-4567")
        assert phone == "555-123-4567"


class TestChatbotCore:
    """Tests for chatbot core"""

    def setup_method(self):
        """Setup test fixtures"""
        with open("config/config.json", "r") as f:
            self.config = json.load(f)

        self.chatbot = ChatbotCore(config=self.config)
        self.chatbot.set_user_context("test_user", "test_session")
        self.nlp = NLPEngine()
        self.crm = MockCRMService()
        self.analytics = AnalyticsService()

    def test_set_user_context(self):
        """Test setting user context"""
        self.chatbot.set_user_context("user_123", "session_456")
        assert self.chatbot.user_id == "user_123"
        assert self.chatbot.session_id == "session_456"

    def test_process_message_faq(self):
        """Test FAQ message processing"""
        response = self.chatbot.process_message(
            user_message="What is your shipping policy?",
            nlp_engine=self.nlp,
            crm_service=self.crm,
            analytics_service=self.analytics,
        )

        assert response["intent"] == "faq"
        assert response["response"]
        assert "interaction_id" in response

    def test_process_message_escalation(self):
        """Test escalation handling"""
        response = self.chatbot.process_message(
            user_message="I want to speak to a manager immediately!",
            nlp_engine=self.nlp,
            crm_service=self.crm,
            analytics_service=self.analytics,
        )

        assert "escalat" in response["response"].lower() or "TKT-" in response["response"]

    def test_conversation_history(self):
        """Test conversation history tracking"""
        self.chatbot.process_message(
            user_message="Hello",
            nlp_engine=self.nlp,
            crm_service=self.crm,
            analytics_service=self.analytics,
        )

        assert len(self.chatbot.conversation_history) == 1

    def test_conversation_summary(self):
        """Test conversation summary"""
        self.chatbot.process_message(
            user_message="How do I return an item?",
            nlp_engine=self.nlp,
            crm_service=self.crm,
            analytics_service=self.analytics,
        )

        summary = self.chatbot.get_conversation_summary()
        assert summary["total_messages"] == 1
        assert summary["user_id"] == "test_user"


class TestCRMService:
    """Tests for CRM service"""

    def setup_method(self):
        """Setup test fixtures"""
        self.crm = MockCRMService()

    def test_log_interaction(self):
        """Test interaction logging"""
        interaction_id = self.crm.log_interaction(
            user_id="test_user",
            session_id="test_session",
            message="Hello",
            intent="general",
            sentiment={"label": "neutral", "score": 0.5},
            timestamp=datetime.utcnow().isoformat(),
        )

        assert interaction_id
        assert interaction_id in self.crm.interactions_store

    def test_create_support_ticket(self):
        """Test support ticket creation"""
        ticket_id = self.crm.create_support_ticket(
            user_id="test_user",
            session_id="test_session",
            priority="high",
            conversation_history=[],
            reason="Test escalation",
        )

        assert "TKT-" in ticket_id
        assert ticket_id in self.crm.support_tickets_store

    def test_get_customer_info(self):
        """Test customer info retrieval"""
        customer = self.crm.get_customer_info("user_123")
        assert customer is not None
        assert "email" in customer

    def test_update_customer_info(self):
        """Test customer info update"""
        success = self.crm.update_customer_info(
            user_id="user_123",
            info={"phone": "+1-555-9999"},
        )

        assert success


class TestAnalyticsService:
    """Tests for analytics service"""

    def setup_method(self):
        """Setup test fixtures"""
        self.analytics = AnalyticsService()

    def test_log_interaction(self):
        """Test interaction logging"""
        self.analytics.log_interaction(
            user_id="test_user",
            session_id="test_session",
            intent="faq",
            sentiment={"label": "positive", "score": 0.8},
            response_type="faq",
            confidence=0.9,
            timestamp=datetime.utcnow().isoformat(),
            interaction_id="test_interaction",
        )

        # Verify log was written
        assert self.analytics.interactions_log_file.exists()

    def test_get_interaction_stats(self):
        """Test interaction statistics"""
        # Log some interactions
        for i in range(3):
            self.analytics.log_interaction(
                user_id="test_user",
                session_id="test_session",
                intent="faq",
                sentiment={"label": "positive", "score": 0.8},
                response_type="faq",
                confidence=0.9,
                timestamp=datetime.utcnow().isoformat(),
                interaction_id=f"interaction_{i}",
            )

        stats = self.analytics.get_interaction_stats()
        assert stats["total_interactions"] >= 3

    def test_get_session_stats(self):
        """Test session statistics"""
        self.analytics.log_session_start("test_session", "test_user")
        stats = self.analytics.get_session_stats()
        assert "total_sessions" in stats

    def test_export_analytics_json(self):
        """Test JSON export"""
        export_data = self.analytics.export_analytics(format="json")
        assert export_data
        data = json.loads(export_data)
        assert "exported_at" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
