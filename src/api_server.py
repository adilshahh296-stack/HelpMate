"""
REST API Server for Chatbot
Provides HTTP endpoints for chat interactions, analytics, and management
"""

from flask import Flask, request, jsonify
import logging
import uuid
import json
from datetime import datetime
from typing import Dict

from src.chatbot_core import ChatbotCore
from src.nlp_engine import NLPEngine
from src.crm_service import create_crm_service
from src.analytics_service import AnalyticsService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

# Load configuration
with open("config/config.json", "r") as f:
    CONFIG = json.load(f)

# Initialize services
nlp_engine = NLPEngine()
crm_service = create_crm_service(
    provider=CONFIG.get("crm", {}).get("provider", "mock"),
    api_key=CONFIG.get("crm", {}).get("api_key"),
    instance_url=CONFIG.get("crm", {}).get("instance_url"),
)
analytics_service = AnalyticsService(log_dir=CONFIG.get("logs", {}).get("directory", "logs"))

# Store active chatbot sessions
active_sessions = {}


@app.route("/api/v1/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify(
        {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
        }
    )


@app.route("/api/v1/chat/start", methods=["POST"])
def start_session():
    """Start a new chat session"""
    data = request.get_json() or {}
    user_id = data.get("user_id", f"user_{uuid.uuid4().hex[:8]}")
    session_id = str(uuid.uuid4())

    # Initialize chatbot for this session
    chatbot = ChatbotCore(config=CONFIG)
    chatbot.set_user_context(user_id, session_id)

    active_sessions[session_id] = chatbot

    # Log session start
    analytics_service.log_session_start(
        session_id=session_id,
        user_id=user_id,
        metadata={
            "ip": request.remote_addr,
            "user_agent": request.headers.get("User-Agent"),
        },
    )

    return jsonify(
        {
            "success": True,
            "session_id": session_id,
            "user_id": user_id,
            "message": "Chat session started",
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@app.route("/api/v1/chat/message", methods=["POST"])
def send_message():
    """Send a message in the chat session"""
    data = request.get_json() or {}
    session_id = data.get("session_id")
    user_message = data.get("message", "").strip()

    # Validate inputs
    if not session_id:
        return (
            jsonify({"error": "session_id is required"}),
            400,
        )
    if not user_message:
        return (
            jsonify({"error": "message is required"}),
            400,
        )

    # Get or create chatbot session
    if session_id not in active_sessions:
        return (
            jsonify({"error": "Invalid session_id"}),
            404,
        )

    chatbot = active_sessions[session_id]

    try:
        # Process message
        response = chatbot.process_message(
            user_message=user_message,
            nlp_engine=nlp_engine,
            crm_service=crm_service,
            analytics_service=analytics_service,
        )

        return jsonify(
            {
                "success": True,
                "session_id": session_id,
                "response": response["response"],
                "intent": response["intent"],
                "sentiment": response["sentiment"],
                "confidence": response["confidence"],
                "requires_escalation": response["requires_escalation"],
                "interaction_id": response["interaction_id"],
                "timestamp": response["timestamp"],
            }
        )

    except Exception as e:
        logger.error(f"Error processing message: {str(e)}", exc_info=True)
        return (
            jsonify({"error": "Failed to process message"}),
            500,
        )


@app.route("/api/v1/chat/session/<session_id>/end", methods=["POST"])
def end_session(session_id: str):
    """End a chat session"""
    if session_id not in active_sessions:
        return (
            jsonify({"error": "Invalid session_id"}),
            404,
        )

    chatbot = active_sessions[session_id]
    conversation_summary = chatbot.get_conversation_summary()

    # Log session end
    analytics_service.log_session_end(
        session_id=session_id,
        user_id=chatbot.user_id,
        conversation_summary=conversation_summary,
    )

    # Remove session
    del active_sessions[session_id]

    return jsonify(
        {
            "success": True,
            "session_id": session_id,
            "conversation_summary": conversation_summary,
            "message": "Session ended",
        }
    )


@app.route("/api/v1/chat/session/<session_id>/history", methods=["GET"])
def get_conversation_history(session_id: str):
    """Get conversation history for a session"""
    if session_id not in active_sessions:
        return (
            jsonify({"error": "Invalid session_id"}),
            404,
        )

    chatbot = active_sessions[session_id]
    history = chatbot.conversation_history

    return jsonify(
        {
            "success": True,
            "session_id": session_id,
            "conversation_history": history,
            "message_count": len(history),
        }
    )


@app.route("/api/v1/analytics/interactions", methods=["GET"])
def get_interaction_stats():
    """Get interaction statistics"""
    user_id = request.args.get("user_id")
    stats = analytics_service.get_interaction_stats(user_id=user_id)

    return jsonify(
        {
            "success": True,
            "statistics": stats,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@app.route("/api/v1/analytics/sessions", methods=["GET"])
def get_session_stats():
    """Get session statistics"""
    stats = analytics_service.get_session_stats()

    return jsonify(
        {
            "success": True,
            "statistics": stats,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@app.route("/api/v1/analytics/sentiments", methods=["GET"])
def get_sentiment_trends():
    """Get sentiment trends"""
    days = request.args.get("days", type=int)
    trends = analytics_service.get_sentiment_trends(days=days)

    return jsonify(
        {
            "success": True,
            "trends": trends,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@app.route("/api/v1/analytics/intents", methods=["GET"])
def get_intent_distribution():
    """Get intent distribution"""
    distribution = analytics_service.get_intent_distribution()

    return jsonify(
        {
            "success": True,
            "distribution": distribution,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@app.route("/api/v1/analytics/user/<user_id>", methods=["GET"])
def get_user_analytics(user_id: str):
    """Get analytics for specific user"""
    analytics = analytics_service.get_user_analytics(user_id=user_id)

    return jsonify(
        {
            "success": True,
            "analytics": analytics,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@app.route("/api/v1/analytics/report", methods=["GET"])
def generate_report():
    """Generate comprehensive report"""
    report_file = analytics_service.generate_report()

    return jsonify(
        {
            "success": True,
            "report_file": report_file,
            "message": "Report generated successfully",
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@app.route("/api/v1/analytics/export", methods=["GET"])
def export_analytics():
    """Export analytics data"""
    format_type = request.args.get("format", "json")
    output_file = request.args.get("output_file")

    try:
        data = analytics_service.export_analytics(
            format=format_type,
            output_file=output_file,
        )

        return jsonify(
            {
                "success": True,
                "format": format_type,
                "output_file": output_file,
                "data": data if format_type == "json" else None,
            }
        )
    except ValueError as e:
        return (
            jsonify({"error": str(e)}),
            400,
        )


@app.route("/api/v1/customer/<user_id>", methods=["GET"])
def get_customer_info(user_id: str):
    """Get customer information from CRM"""
    customer_info = crm_service.get_customer_info(user_id=user_id)

    if not customer_info:
        return (
            jsonify({"error": "Customer not found"}),
            404,
        )

    return jsonify(
        {
            "success": True,
            "customer": customer_info,
        }
    )


@app.route("/api/v1/customer/<user_id>", methods=["PUT"])
def update_customer_info(user_id: str):
    """Update customer information in CRM"""
    data = request.get_json() or {}

    success = crm_service.update_customer_info(user_id=user_id, info=data)

    if not success:
        return (
            jsonify({"error": "Failed to update customer information"}),
            500,
        )

    return jsonify(
        {
            "success": True,
            "message": "Customer information updated",
        }
    )


@app.route("/api/v1/nlp/parse", methods=["POST"])
def parse_message():
    """Parse a message for intent and entities"""
    data = request.get_json() or {}
    message = data.get("message", "").strip()

    if not message:
        return (
            jsonify({"error": "message is required"}),
            400,
        )

    parsed = nlp_engine.parse_message(message)
    sentiment = nlp_engine.analyze_sentiment(message)

    return jsonify(
        {
            "success": True,
            "message": message,
            "intent": parsed["intent"],
            "confidence": parsed["confidence"],
            "entities": parsed["entities"],
            "sentiment": sentiment,
        }
    )


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return (
        jsonify({"error": "Endpoint not found"}),
        404,
    )


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return (
        jsonify({"error": "Internal server error"}),
        500,
    )


def run_server(host: str = "0.0.0.0", port: int = 5000, debug: bool = False):
    """Run the Flask server"""
    logger.info(f"Starting chatbot API server on {host}:{port}")
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    run_server(
        host=CONFIG.get("server", {}).get("host", "0.0.0.0"),
        port=CONFIG.get("server", {}).get("port", 5000),
        debug=CONFIG.get("server", {}).get("debug", False),
    )
