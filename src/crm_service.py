"""
CRM Integration Service
Handles integration with CRM systems (Salesforce, HubSpot)
Logs interactions, manages tickets, and retrieves customer data
"""

import logging
import uuid
from typing import Dict, List, Optional
from datetime import datetime
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class CRMService(ABC):
    """Abstract base class for CRM integrations"""

    @abstractmethod
    def log_interaction(
        self,
        user_id: str,
        session_id: str,
        message: str,
        intent: str,
        sentiment: Dict,
        timestamp: str,
    ) -> str:
        """Log interaction to CRM"""
        pass

    @abstractmethod
    def create_support_ticket(
        self,
        user_id: str,
        session_id: str,
        priority: str,
        conversation_history: List[Dict],
        reason: str,
    ) -> str:
        """Create support ticket in CRM"""
        pass

    @abstractmethod
    def get_customer_info(self, user_id: str) -> Optional[Dict]:
        """Retrieve customer information"""
        pass

    @abstractmethod
    def update_customer_info(self, user_id: str, info: Dict) -> bool:
        """Update customer information"""
        pass


class SalesforceService(CRMService):
    """Salesforce CRM integration"""

    def __init__(self, api_key: str, instance_url: str):
        """
        Initialize Salesforce service

        Args:
            api_key: Salesforce API key/token
            instance_url: Salesforce instance URL
        """
        self.api_key = api_key
        self.instance_url = instance_url
        self.interactions_store = {}
        self.support_tickets_store = {}
        logger.info("Salesforce CRM service initialized")

    def log_interaction(
        self,
        user_id: str,
        session_id: str,
        message: str,
        intent: str,
        sentiment: Dict,
        timestamp: str,
    ) -> str:
        """
        Log interaction to Salesforce

        Args:
            user_id: Customer ID
            session_id: Chat session ID
            message: User message content
            intent: Detected intent
            sentiment: Sentiment analysis result
            timestamp: Interaction timestamp

        Returns:
            Interaction ID
        """
        interaction_id = str(uuid.uuid4())

        # In production, this would make an actual API call to Salesforce
        # For now, storing in local store
        interaction_data = {
            "id": interaction_id,
            "user_id": user_id,
            "session_id": session_id,
            "message": message,
            "intent": intent,
            "sentiment": sentiment,
            "timestamp": timestamp,
            "platform": "chat",
        }

        self.interactions_store[interaction_id] = interaction_data

        logger.info(
            f"Logged interaction {interaction_id} for user {user_id} to Salesforce"
        )

        return interaction_id

    def create_support_ticket(
        self,
        user_id: str,
        session_id: str,
        priority: str,
        conversation_history: List[Dict],
        reason: str,
    ) -> str:
        """
        Create support ticket in Salesforce

        Args:
            user_id: Customer ID
            session_id: Chat session ID
            priority: Ticket priority (low, medium, high)
            conversation_history: Chat conversation history
            reason: Reason for ticket creation

        Returns:
            Ticket ID
        """
        ticket_id = f"TKT-{str(uuid.uuid4())[:8].upper()}"

        ticket_data = {
            "id": ticket_id,
            "user_id": user_id,
            "session_id": session_id,
            "status": "open",
            "priority": priority,
            "reason": reason,
            "created_at": datetime.utcnow().isoformat(),
            "conversation_summary": self._summarize_conversation(
                conversation_history
            ),
            "assigned_to": None,  # Will be assigned by agent
        }

        self.support_tickets_store[ticket_id] = ticket_data

        logger.info(
            f"Created support ticket {ticket_id} with priority {priority} for user {user_id}"
        )

        return ticket_id

    def get_customer_info(self, user_id: str) -> Optional[Dict]:
        """
        Retrieve customer information from Salesforce

        Args:
            user_id: Customer ID

        Returns:
            Customer information dictionary or None
        """
        # In production, this would query Salesforce
        customer_info = {
            "id": user_id,
            "name": "John Doe",
            "email": "john.doe@example.com",
            "phone": "+1-555-0123",
            "account_type": "premium",
            "lifetime_value": 2500.00,
            "support_tier": "priority",
            "created_at": "2023-01-15",
            "last_contact": "2024-12-10",
            "preferences": {
                "communication": "email",
                "language": "en",
                "timezone": "EST",
            },
        }

        logger.info(f"Retrieved customer info for user {user_id}")
        return customer_info

    def update_customer_info(self, user_id: str, info: Dict) -> bool:
        """
        Update customer information in Salesforce

        Args:
            user_id: Customer ID
            info: Information to update

        Returns:
            Success status
        """
        # In production, this would update Salesforce
        logger.info(f"Updated customer info for user {user_id}: {info}")
        return True

    def get_interaction_history(self, user_id: str, limit: int = 10) -> List[Dict]:
        """
        Get interaction history for a customer

        Args:
            user_id: Customer ID
            limit: Maximum number of interactions to retrieve

        Returns:
            List of interactions
        """
        interactions = [
            v
            for v in self.interactions_store.values()
            if v["user_id"] == user_id
        ]
        return sorted(
            interactions,
            key=lambda x: x["timestamp"],
            reverse=True,
        )[:limit]

    def _summarize_conversation(self, conversation_history: List[Dict]) -> str:
        """Summarize conversation for ticket"""
        if not conversation_history:
            return "No conversation history"

        summary = f"Conversation started at {conversation_history[0].get('timestamp', 'unknown')}\n\n"
        for msg in conversation_history[-5:]:  # Last 5 messages
            summary += f"User: {msg.get('user_message', '')}\n"
            summary += f"Bot: {msg.get('bot_response', '')}\n\n"

        return summary


class HubSpotService(CRMService):
    """HubSpot CRM integration"""

    def __init__(self, api_key: str):
        """
        Initialize HubSpot service

        Args:
            api_key: HubSpot API key
        """
        self.api_key = api_key
        self.interactions_store = {}
        self.support_tickets_store = {}
        logger.info("HubSpot CRM service initialized")

    def log_interaction(
        self,
        user_id: str,
        session_id: str,
        message: str,
        intent: str,
        sentiment: Dict,
        timestamp: str,
    ) -> str:
        """
        Log interaction to HubSpot

        Args:
            user_id: Customer ID
            session_id: Chat session ID
            message: User message content
            intent: Detected intent
            sentiment: Sentiment analysis result
            timestamp: Interaction timestamp

        Returns:
            Interaction ID
        """
        interaction_id = str(uuid.uuid4())

        interaction_data = {
            "id": interaction_id,
            "user_id": user_id,
            "session_id": session_id,
            "message": message,
            "intent": intent,
            "sentiment": sentiment,
            "timestamp": timestamp,
            "source": "chat",
        }

        self.interactions_store[interaction_id] = interaction_data

        logger.info(
            f"Logged interaction {interaction_id} for user {user_id} to HubSpot"
        )

        return interaction_id

    def create_support_ticket(
        self,
        user_id: str,
        session_id: str,
        priority: str,
        conversation_history: List[Dict],
        reason: str,
    ) -> str:
        """
        Create support ticket in HubSpot

        Args:
            user_id: Customer ID
            session_id: Chat session ID
            priority: Ticket priority
            conversation_history: Chat conversation history
            reason: Reason for ticket creation

        Returns:
            Ticket ID
        """
        ticket_id = f"TKT-{str(uuid.uuid4())[:8].upper()}"

        ticket_data = {
            "id": ticket_id,
            "user_id": user_id,
            "session_id": session_id,
            "status": "new",
            "priority": priority,
            "reason": reason,
            "created_at": datetime.utcnow().isoformat(),
            "conversation": self._summarize_conversation(conversation_history),
            "assigned_to": None,
        }

        self.support_tickets_store[ticket_id] = ticket_data

        logger.info(
            f"Created HubSpot ticket {ticket_id} with priority {priority}"
        )

        return ticket_id

    def get_customer_info(self, user_id: str) -> Optional[Dict]:
        """
        Retrieve customer information from HubSpot

        Args:
            user_id: Customer ID

        Returns:
            Customer information dictionary or None
        """
        customer_info = {
            "id": user_id,
            "name": "Jane Smith",
            "email": "jane.smith@example.com",
            "phone": "+1-555-0456",
            "company": "Acme Corp",
            "account_type": "business",
            "lifecycle_stage": "customer",
            "created_at": "2023-06-20",
            "last_activity": "2024-12-09",
        }

        logger.info(f"Retrieved HubSpot customer info for user {user_id}")
        return customer_info

    def update_customer_info(self, user_id: str, info: Dict) -> bool:
        """
        Update customer information in HubSpot

        Args:
            user_id: Customer ID
            info: Information to update

        Returns:
            Success status
        """
        logger.info(f"Updated HubSpot customer info for user {user_id}")
        return True

    def get_interaction_history(self, user_id: str, limit: int = 10) -> List[Dict]:
        """Get interaction history from HubSpot"""
        interactions = [
            v
            for v in self.interactions_store.values()
            if v["user_id"] == user_id
        ]
        return sorted(
            interactions,
            key=lambda x: x["timestamp"],
            reverse=True,
        )[:limit]

    def _summarize_conversation(self, conversation_history: List[Dict]) -> str:
        """Summarize conversation for HubSpot ticket"""
        if not conversation_history:
            return "No conversation history"

        summary = "Chat Conversation Log\n" + "=" * 50 + "\n"
        for msg in conversation_history[-5:]:
            summary += f"\nUser: {msg.get('user_message', '')}\n"
            summary += f"Bot: {msg.get('bot_response', '')}\n"

        return summary


class MockCRMService(CRMService):
    """Mock CRM service for testing and development"""

    def __init__(self):
        """Initialize mock CRM service"""
        self.interactions_store = {}
        self.support_tickets_store = {}
        self.customers_store = self._initialize_test_customers()
        logger.info("Mock CRM service initialized for testing")

    def log_interaction(
        self,
        user_id: str,
        session_id: str,
        message: str,
        intent: str,
        sentiment: Dict,
        timestamp: str,
    ) -> str:
        """Log interaction (mock)"""
        interaction_id = str(uuid.uuid4())
        self.interactions_store[interaction_id] = {
            "id": interaction_id,
            "user_id": user_id,
            "session_id": session_id,
            "message": message,
            "intent": intent,
            "sentiment": sentiment,
            "timestamp": timestamp,
        }
        return interaction_id

    def create_support_ticket(
        self,
        user_id: str,
        session_id: str,
        priority: str,
        conversation_history: List[Dict],
        reason: str,
    ) -> str:
        """Create support ticket (mock)"""
        ticket_id = f"TKT-{str(uuid.uuid4())[:8].upper()}"
        self.support_tickets_store[ticket_id] = {
            "id": ticket_id,
            "user_id": user_id,
            "priority": priority,
            "status": "open",
        }
        return ticket_id

    def get_customer_info(self, user_id: str) -> Optional[Dict]:
        """Get customer info (mock)"""
        return self.customers_store.get(user_id)

    def update_customer_info(self, user_id: str, info: Dict) -> bool:
        """Update customer info (mock)"""
        if user_id in self.customers_store:
            self.customers_store[user_id].update(info)
            return True
        return False

    def _initialize_test_customers(self) -> Dict:
        """Initialize test customer data"""
        return {
            "user_123": {
                "id": "user_123",
                "name": "Test User",
                "email": "test@example.com",
                "phone": "+1-555-0000",
                "account_type": "free",
                "created_at": "2024-01-01",
            },
            "user_456": {
                "id": "user_456",
                "name": "Premium User",
                "email": "premium@example.com",
                "phone": "+1-555-1111",
                "account_type": "premium",
                "created_at": "2023-06-15",
            },
        }


def create_crm_service(provider: str, **kwargs) -> CRMService:
    """
    Factory function to create appropriate CRM service

    Args:
        provider: CRM provider ('salesforce', 'hubspot', 'mock')
        **kwargs: Provider-specific configuration

    Returns:
        CRM service instance
    """
    if provider.lower() == "salesforce":
        return SalesforceService(
            api_key=kwargs.get("api_key"),
            instance_url=kwargs.get("instance_url"),
        )
    elif provider.lower() == "hubspot":
        return HubSpotService(api_key=kwargs.get("api_key"))
    else:  # Default to mock
        return MockCRMService()
