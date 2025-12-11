"""
Natural Language Processing Engine
Handles intent detection, entity extraction, and sentiment analysis
"""

import logging
import re
from typing import Dict, List
from datetime import datetime

logger = logging.getLogger(__name__)


class NLPEngine:
    """NLP processor for understanding user intent and sentiment"""

    def __init__(self):
        """Initialize NLP engine with intent patterns and models"""
        self.intent_patterns = {
            "faq": [
                r"\b(how|what|where|when|why|is)\b.*\b(shipping|return|payment|cost|price|refund|warranty|support|help)\b",
                r"\b(can i|do you|does|have you|will you)\b",
                r"\b(question|problem|issue|help)\b",
            ],
            "product_recommendation": [
                r"\b(recommend|suggest|best|product|item|good)\b",
                r"\b(looking for|need|want|interested in)\b",
                r"\b(what.*should|which.*better)\b",
            ],
            "troubleshooting": [
                r"\b(error|bug|not working|crash|fail|broken|issue|problem)\b",
                r"\b(can't|cannot|doesn't|not)\b.*\b(work|login|pay|access|connect)\b",
                r"\b(help|fix|solve|debug)\b",
            ],
            "account_info": [
                r"\b(account|profile|password|username|email|login)\b",
                r"\b(my|my account|your account)\b",
                r"\b(change|update|reset|recover)\b.*\b(password|account)\b",
            ],
            "billing": [
                r"\b(billing|invoice|receipt|charge|payment|refund|money)\b",
                r"\b(credit card|order cost|price)\b",
                r"\b(why.*charge|refund request)\b",
            ],
            "escalate": [
                r"\b(speak to|human|agent|representative|manager|supervisor)\b",
                r"\b(complaint|complain|angry|frustrated|upset)\b",
                r"\b(not satisfied|unacceptable)\b",
            ],
            "general": [],
        }

        self.sentiment_words = {
            "positive": [
                "good",
                "great",
                "excellent",
                "amazing",
                "wonderful",
                "perfect",
                "love",
                "awesome",
                "fantastic",
                "happy",
                "satisfied",
                "thanks",
                "thank you",
            ],
            "negative": [
                "bad",
                "terrible",
                "awful",
                "horrible",
                "hate",
                "angry",
                "frustrated",
                "disappointed",
                "upset",
                "broken",
                "doesn't work",
                "problem",
                "issue",
                "complaint",
            ],
        }

    def parse_message(self, message: str) -> Dict:
        """
        Parse user message to detect intent and extract entities

        Args:
            message: User input message

        Returns:
            Dictionary containing detected intent, confidence, and entities
        """
        message_lower = message.lower()

        # Intent detection
        intent_scores = {}
        for intent, patterns in self.intent_patterns.items():
            matches = sum(1 for pattern in patterns if re.search(pattern, message_lower))
            intent_scores[intent] = matches

        # Find best intent
        best_intent = max(intent_scores, key=intent_scores.get)
        max_score = intent_scores[best_intent]

        # Calculate confidence
        confidence = (
            min(max_score / 3.0, 1.0) if max_score > 0 else 0.1
        )  # Normalize to 0-1

        # Extract entities
        entities = self._extract_entities(message)

        return {
            "intent": best_intent if confidence > 0.2 else "general",
            "confidence": confidence,
            "entities": entities,
            "raw_scores": intent_scores,
        }

    def _extract_entities(self, message: str) -> Dict:
        """
        Extract named entities from message

        Args:
            message: User input message

        Returns:
            Dictionary of extracted entities
        """
        entities = {}
        message_lower = message.lower()

        # Extract topic/category
        topics = [
            "shipping",
            "return",
            "payment",
            "account",
            "billing",
            "product",
            "order",
        ]
        for topic in topics:
            if topic in message_lower:
                entities["topic"] = topic
                break

        # Extract issue type
        issues = ["login", "payment", "access", "download", "upload"]
        for issue in issues:
            if issue in message_lower:
                entities["issue"] = issue
                break

        # Extract category
        categories = [
            "electronics",
            "clothing",
            "home",
            "books",
            "sports",
            "food",
        ]
        for category in categories:
            if category in message_lower:
                entities["category"] = category
                break

        # Extract budget if mentioned
        budget_pattern = r"\$?(\d+(?:,\d{3})*(?:\.\d{2})?)"
        budget_match = re.search(budget_pattern, message)
        if budget_match:
            entities["budget"] = budget_match.group(1)

        # Extract product name/keywords
        words = message.split()
        if len(words) > 2:
            entities["keywords"] = " ".join(words[1:4])

        return entities

    def analyze_sentiment(self, message: str) -> Dict:
        """
        Analyze sentiment of user message

        Args:
            message: User input message

        Returns:
            Dictionary containing sentiment label and score
        """
        message_lower = message.lower()

        positive_count = sum(
            1 for word in self.sentiment_words["positive"] if word in message_lower
        )
        negative_count = sum(
            1 for word in self.sentiment_words["negative"] if word in message_lower
        )

        # Determine sentiment
        if positive_count > negative_count:
            label = "positive"
            score = min(positive_count / 5.0, 1.0)
        elif negative_count > positive_count:
            label = "negative"
            score = min(negative_count / 5.0, 1.0)
        else:
            label = "neutral"
            score = 0.5

        # Apply intensity modifiers
        if "very" in message_lower or "really" in message_lower:
            score = min(score * 1.2, 1.0)

        if "not" in message_lower and (positive_count > 0 or negative_count > 0):
            label = "negative" if label == "positive" else "positive"

        return {
            "label": label,
            "score": score,
            "positive_keywords": positive_count,
            "negative_keywords": negative_count,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def get_intent_suggestions(self, message: str) -> List[str]:
        """
        Get suggested intents for user message

        Args:
            message: User input message

        Returns:
            List of suggested intents
        """
        suggestions = [
            "Answer a common question",
            "Get product recommendations",
            "Troubleshoot an issue",
            "Check account information",
            "Discuss billing or refunds",
            "Speak with a human agent",
        ]
        return suggestions

    def extract_email(self, message: str) -> str:
        """
        Extract email address from message

        Args:
            message: User input message

        Returns:
            Extracted email or empty string
        """
        email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        match = re.search(email_pattern, message)
        return match.group(0) if match else ""

    def extract_phone(self, message: str) -> str:
        """
        Extract phone number from message

        Args:
            message: User input message

        Returns:
            Extracted phone number or empty string
        """
        phone_pattern = r"\b(\d{3}[-.]?\d{3}[-.]?\d{4})\b"
        match = re.search(phone_pattern, message)
        return match.group(1) if match else ""

    def extract_order_number(self, message: str) -> str:
        """
        Extract order number from message

        Args:
            message: User input message

        Returns:
            Extracted order number or empty string
        """
        # Order numbers typically start with ORDER- or #
        pattern = r"(?:ORDER-|#)(\w{6,10})"
        match = re.search(pattern, message, re.IGNORECASE)
        return match.group(1) if match else ""

    def normalize_text(self, text: str) -> str:
        """
        Normalize text for processing

        Args:
            text: Input text

        Returns:
            Normalized text
        """
        # Remove extra whitespace
        text = " ".join(text.split())
        # Remove special characters but keep spaces
        text = re.sub(r"[^\w\s@.\-]", "", text)
        return text.lower()
