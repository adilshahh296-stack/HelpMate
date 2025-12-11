"""
Core Chatbot Engine
Handles message processing, intent detection, and response generation
"""

import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class ChatbotCore:
    """Main chatbot engine for processing user queries and generating responses"""

    def __init__(self, config: Dict):
        """
        Initialize the chatbot core

        Args:
            config: Configuration dictionary containing chatbot settings
        """
        self.config = config
        self.conversation_history = []
        self.user_id = None
        self.session_id = None

    def set_user_context(self, user_id: str, session_id: str) -> None:
        """
        Set user context for personalization

        Args:
            user_id: Unique user identifier
            session_id: Current session identifier
        """
        self.user_id = user_id
        self.session_id = session_id

    def process_message(
        self,
        user_message: str,
        nlp_engine,
        crm_service,
        analytics_service,
    ) -> Dict:
        """
        Process incoming user message and generate response

        Args:
            user_message: User's input message
            nlp_engine: NLP processor instance
            crm_service: CRM service instance
            analytics_service: Analytics logging service

        Returns:
            Dictionary containing response and metadata
        """
        timestamp = datetime.utcnow().isoformat()

        # Parse message with NLP
        parsed_message = nlp_engine.parse_message(user_message)
        intent = parsed_message["intent"]
        confidence = parsed_message["confidence"]
        entities = parsed_message["entities"]

        # Perform sentiment analysis
        sentiment = nlp_engine.analyze_sentiment(user_message)

        # Log interaction to CRM
        interaction_id = crm_service.log_interaction(
            user_id=self.user_id,
            session_id=self.session_id,
            message=user_message,
            intent=intent,
            sentiment=sentiment,
            timestamp=timestamp,
        )

        # Determine if escalation is needed based on sentiment and intent
        requires_escalation = self._should_escalate(
            sentiment, confidence, intent
        )

        # Generate response
        if confidence < 0.3:
            response = self._handle_low_confidence(user_message, nlp_engine)
            response_type = "fallback"
        elif requires_escalation:
            response = self._handle_escalation(
                user_message, sentiment, crm_service
            )
            response_type = "escalation"
        else:
            response, response_type = self._generate_response(
                intent, entities, nlp_engine
            )

        # Log interaction to analytics
        analytics_service.log_interaction(
            user_id=self.user_id,
            session_id=self.session_id,
            intent=intent,
            sentiment=sentiment,
            response_type=response_type,
            confidence=confidence,
            timestamp=timestamp,
            interaction_id=interaction_id,
        )

        # Store in conversation history
        self.conversation_history.append(
            {
                "timestamp": timestamp,
                "user_message": user_message,
                "bot_response": response,
                "intent": intent,
                "sentiment": sentiment,
                "confidence": confidence,
                "interaction_id": interaction_id,
            }
        )

        return {
            "response": response,
            "intent": intent,
            "sentiment": sentiment,
            "confidence": confidence,
            "requires_escalation": requires_escalation,
            "interaction_id": interaction_id,
            "timestamp": timestamp,
            "response_type": response_type,
        }

    def _should_escalate(
        self, sentiment: Dict, confidence: float, intent: str
    ) -> bool:
        """
        Determine if conversation should be escalated to human agent

        Args:
            sentiment: Sentiment analysis results
            confidence: Intent detection confidence score
            intent: Detected intent

        Returns:
            Boolean indicating if escalation is needed
        """
        # Escalate if negative sentiment is strong
        if sentiment.get("label") == "negative" and sentiment.get(
            "score", 0
        ) > 0.8:
            return True

        # Escalate if intent is "escalate" or "complaint"
        if intent in ["escalate", "complaint", "technical_issue"]:
            return True

        # Escalate if multiple failed attempts in conversation
        if len(self.conversation_history) > 2:
            recent_low_confidence = sum(
                1
                for msg in self.conversation_history[-3:]
                if msg.get("confidence", 1) < 0.4
            )
            if recent_low_confidence >= 2:
                return True

        return False

    def _handle_escalation(
        self, user_message: str, sentiment: Dict, crm_service
    ) -> str:
        """
        Handle conversation escalation to human agent

        Args:
            user_message: Original user message
            sentiment: Sentiment analysis results
            crm_service: CRM service instance

        Returns:
            Escalation response message
        """
        priority = (
            "high" if sentiment.get("score", 0) > 0.7 else "medium"
        )

        ticket_id = crm_service.create_support_ticket(
            user_id=self.user_id,
            session_id=self.session_id,
            priority=priority,
            conversation_history=self.conversation_history,
            reason="User query requires human assistance",
        )

        return f"""I understand this is important to you. I'm escalating your case to our support team for personalized assistance.

Your support ticket ID is: {ticket_id}

Our team will contact you shortly. Is there anything else I can help you with while we wait?"""

    def _handle_low_confidence(
        self, user_message: str, nlp_engine
    ) -> str:
        """
        Handle messages with low intent confidence

        Args:
            user_message: Original user message
            nlp_engine: NLP processor instance

        Returns:
            Response asking for clarification
        """
        suggestions = nlp_engine.get_intent_suggestions(user_message)

        response = (
            "I'm not quite sure what you're looking for. "
            "Could you please clarify? Here are some things I can help with:\n"
        )
        for i, suggestion in enumerate(suggestions[:3], 1):
            response += f"{i}. {suggestion}\n"

        return response

    def _generate_response(
        self, intent: str, entities: Dict, nlp_engine
    ) -> Tuple[str, str]:
        """
        Generate response based on detected intent

        Args:
            intent: Detected user intent
            entities: Extracted entities from message
            nlp_engine: NLP processor instance

        Returns:
            Tuple of (response_message, response_type)
        """
        intent_handlers = {
            "faq": self._handle_faq,
            "product_recommendation": self._handle_product_recommendation,
            "troubleshooting": self._handle_troubleshooting,
            "account_info": self._handle_account_info,
            "billing": self._handle_billing,
            "general": self._handle_general,
        }

        handler = intent_handlers.get(intent, self._handle_general)
        response = handler(entities)

        return response, intent

    def _handle_faq(self, entities: Dict) -> str:
        """Handle FAQ queries"""
        topic = entities.get("topic", "general")
        faqs = {
            "shipping": "Shipping typically takes 3-5 business days. We offer free shipping on orders over $50.",
            "returns": "We accept returns within 30 days of purchase. Items must be in original condition.",
            "payment": "We accept all major credit cards, PayPal, and Apple Pay.",
            "account": "You can reset your password using the 'Forgot Password' link on the login page.",
            "general": "Is there something specific I can help you with?",
        }
        return faqs.get(topic, faqs["general"])

    def _handle_product_recommendation(self, entities: Dict) -> str:
        """Handle product recommendation requests"""
        category = entities.get("category", "general")
        budget = entities.get("budget")

        return f"""Based on your interest in {category}, I'd recommend checking out our best-sellers in that category.
        
What's your budget range? This will help me suggest the best options for you."""

    def _handle_troubleshooting(self, entities: Dict) -> str:
        """Handle troubleshooting issues"""
        issue = entities.get("issue", "general")

        troubleshooting_steps = {
            "login": [
                "Clear your browser cache",
                "Try a different browser",
                "Reset your password",
                "Contact support if issue persists",
            ],
            "payment": [
                "Verify your card details",
                "Check your internet connection",
                "Try a different payment method",
                "Contact your bank if declined",
            ],
            "general": [
                "Refresh the page",
                "Clear browser cache",
                "Try a different device",
                "Contact support for more help",
            ],
        }

        steps = troubleshooting_steps.get(issue, troubleshooting_steps["general"])
        response = f"Here are the troubleshooting steps for {issue}:\n"
        for i, step in enumerate(steps, 1):
            response += f"{i}. {step}\n"

        return response

    def _handle_account_info(self, entities: Dict) -> str:
        """Handle account information requests"""
        return "Please note that for security reasons, I can provide limited account information. For detailed account information, please log in to your account or contact our support team."

    def _handle_billing(self, entities: Dict) -> str:
        """Handle billing inquiries"""
        return "For billing inquiries, please provide your order number or email associated with your account. I can help you check your invoice or discuss payment options."

    def _handle_general(self, entities: Dict) -> str:
        """Handle general queries"""
        return "I'm here to help! Could you tell me more about what you need assistance with?"

    def get_conversation_summary(self) -> Dict:
        """
        Get summary of current conversation

        Returns:
            Dictionary containing conversation metrics
        """
        if not self.conversation_history:
            return {}

        sentiments = [msg.get("sentiment", {}) for msg in self.conversation_history]
        intents = [msg.get("intent") for msg in self.conversation_history]

        return {
            "total_messages": len(self.conversation_history),
            "user_id": self.user_id,
            "session_id": self.session_id,
            "intents": intents,
            "overall_sentiment": self._calculate_overall_sentiment(sentiments),
            "escalation_occurred": any(
                msg.get("requires_escalation")
                for msg in self.conversation_history
            ),
        }

    def _calculate_overall_sentiment(self, sentiments: List[Dict]) -> str:
        """Calculate overall sentiment from conversation"""
        if not sentiments:
            return "neutral"

        positive_count = sum(
            1 for s in sentiments if s.get("label") == "positive"
        )
        negative_count = sum(
            1 for s in sentiments if s.get("label") == "negative"
        )

        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"

    def export_conversation(self, format: str = "json") -> str:
        """
        Export conversation history

        Args:
            format: Export format (json, text)

        Returns:
            Formatted conversation data
        """
        if format == "json":
            return json.dumps(self.conversation_history, indent=2)
        else:
            result = f"Conversation Summary\nUser: {self.user_id}\nSession: {self.session_id}\n\n"
            for msg in self.conversation_history:
                result += f"[{msg['timestamp']}]\nUser: {msg['user_message']}\nBot: {msg['bot_response']}\n\n"
            return result
