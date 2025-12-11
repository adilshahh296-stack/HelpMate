"""
Main entry point for the chatbot application
"""

import logging
import logging.handlers
import json
from pathlib import Path

from src.api_server import run_server, app


def setup_logging():
    """Configure logging for the application"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # Load logging config
    with open("config/config.json", "r") as f:
        config = json.load(f)

    log_config = config.get("logging", {})
    log_level = getattr(logging, log_config.get("level", "INFO"))
    log_format = log_config.get(
        "format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    log_file = log_config.get("log_file", "logs/chatbot.log")

    # Create formatter
    formatter = logging.Formatter(log_format)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Add file handler
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10485760,  # 10MB
        backupCount=5,
    )
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    # Add console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    logger = logging.getLogger(__name__)
    logger.info("Logging configured successfully")


def main():
    """Main entry point"""
    print("""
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
    """)

    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)

    # Load configuration
    with open("config/config.json", "r") as f:
        config = json.load(f)

    logger.info("Starting Chatbot Application")
    logger.info(f"Chatbot: {config['chatbot']['name']} v{config['chatbot']['version']}")

    # Run the server
    try:
        server_config = config.get("server", {})
        run_server(
            host=server_config.get("host", "0.0.0.0"),
            port=server_config.get("port", 5000),
            debug=server_config.get("debug", False),
        )
    except KeyboardInterrupt:
        logger.info("Shutting down chatbot server")
        print("\nShutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
