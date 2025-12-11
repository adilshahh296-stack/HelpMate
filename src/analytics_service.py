"""
Analytics and Logging Service
Tracks and logs chatbot interactions for analytics, reporting, and insights
"""

import logging
import json
import csv
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
from collections import defaultdict

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for tracking and analyzing chatbot interactions"""

    def __init__(self, log_dir: str = "logs"):
        """
        Initialize analytics service

        Args:
            log_dir: Directory for storing analytics logs
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        self.interactions_log_file = self.log_dir / "interactions.jsonl"
        self.sessions_log_file = self.log_dir / "sessions.jsonl"
        self.analytics_cache = defaultdict(list)

        logger.info(f"Analytics service initialized with log directory: {log_dir}")

    def log_interaction(
        self,
        user_id: str,
        session_id: str,
        intent: str,
        sentiment: Dict,
        response_type: str,
        confidence: float,
        timestamp: str,
        interaction_id: str,
    ) -> None:
        """
        Log a single interaction

        Args:
            user_id: User identifier
            session_id: Session identifier
            intent: Detected intent
            sentiment: Sentiment analysis result
            response_type: Type of response given
            confidence: Intent detection confidence
            timestamp: Interaction timestamp
            interaction_id: Unique interaction identifier
        """
        interaction_log = {
            "interaction_id": interaction_id,
            "user_id": user_id,
            "session_id": session_id,
            "intent": intent,
            "sentiment": sentiment,
            "response_type": response_type,
            "confidence": confidence,
            "timestamp": timestamp,
        }

        # Write to JSONL file
        try:
            with open(self.interactions_log_file, "a") as f:
                f.write(json.dumps(interaction_log) + "\n")
        except IOError as e:
            logger.error(f"Failed to write interaction log: {e}")

        # Cache for in-memory analytics
        self.analytics_cache[session_id].append(interaction_log)

    def log_session_start(
        self, session_id: str, user_id: str, metadata: Optional[Dict] = None
    ) -> None:
        """
        Log session start event

        Args:
            session_id: Session identifier
            user_id: User identifier
            metadata: Optional session metadata
        """
        session_log = {
            "session_id": session_id,
            "user_id": user_id,
            "event": "session_start",
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {},
        }

        try:
            with open(self.sessions_log_file, "a") as f:
                f.write(json.dumps(session_log) + "\n")
        except IOError as e:
            logger.error(f"Failed to write session log: {e}")

    def log_session_end(
        self,
        session_id: str,
        user_id: str,
        conversation_summary: Dict,
        metadata: Optional[Dict] = None,
    ) -> None:
        """
        Log session end event

        Args:
            session_id: Session identifier
            user_id: User identifier
            conversation_summary: Summary of conversation
            metadata: Optional metadata
        """
        session_log = {
            "session_id": session_id,
            "user_id": user_id,
            "event": "session_end",
            "timestamp": datetime.utcnow().isoformat(),
            "conversation_summary": conversation_summary,
            "metadata": metadata or {},
        }

        try:
            with open(self.sessions_log_file, "a") as f:
                f.write(json.dumps(session_log) + "\n")
        except IOError as e:
            logger.error(f"Failed to write session end log: {e}")

    def get_interaction_stats(self, user_id: Optional[str] = None) -> Dict:
        """
        Get statistics on interactions

        Args:
            user_id: Optional user ID to filter by

        Returns:
            Dictionary containing interaction statistics
        """
        interactions = self._read_interactions_log()

        if user_id:
            interactions = [i for i in interactions if i.get("user_id") == user_id]

        if not interactions:
            return {"total_interactions": 0}

        intent_counts = defaultdict(int)
        sentiment_counts = defaultdict(int)
        response_type_counts = defaultdict(int)
        confidence_scores = []

        for interaction in interactions:
            intent_counts[interaction.get("intent")] += 1
            sentiment_counts[interaction.get("sentiment", {}).get("label")] += 1
            response_type_counts[interaction.get("response_type")] += 1
            confidence_scores.append(interaction.get("confidence", 0))

        return {
            "total_interactions": len(interactions),
            "intents": dict(intent_counts),
            "sentiments": dict(sentiment_counts),
            "response_types": dict(response_type_counts),
            "average_confidence": (
                sum(confidence_scores) / len(confidence_scores)
                if confidence_scores
                else 0
            ),
            "min_confidence": min(confidence_scores) if confidence_scores else 0,
            "max_confidence": max(confidence_scores) if confidence_scores else 0,
        }

    def get_session_stats(self) -> Dict:
        """
        Get session statistics

        Returns:
            Dictionary containing session statistics
        """
        sessions = self._read_sessions_log()

        session_starts = [
            s for s in sessions if s.get("event") == "session_start"
        ]
        session_ends = [s for s in sessions if s.get("event") == "session_end"]

        return {
            "total_sessions": len(session_starts),
            "completed_sessions": len(session_ends),
            "average_messages_per_session": self._calculate_avg_messages_per_session(),
            "user_count": self._count_unique_users(),
        }

    def get_sentiment_trends(self, days: Optional[int] = None) -> Dict:
        """
        Get sentiment trends over time

        Args:
            days: Optional number of days to look back

        Returns:
            Dictionary containing sentiment trends
        """
        interactions = self._read_interactions_log()

        # Filter by date if specified
        if days:
            cutoff_date = (
                datetime.utcnow()
                .replace(hour=0, minute=0, second=0, microsecond=0)
                .timestamp()
            )
            interactions = [
                i
                for i in interactions
                if datetime.fromisoformat(
                    i.get("timestamp", "")
                ).timestamp()
                >= cutoff_date
            ]

        sentiment_timeline = defaultdict(lambda: {"positive": 0, "negative": 0, "neutral": 0})

        for interaction in interactions:
            timestamp = interaction.get("timestamp", "")[:10]  # YYYY-MM-DD
            sentiment = interaction.get("sentiment", {}).get("label", "neutral")
            sentiment_timeline[timestamp][sentiment] += 1

        return dict(sentiment_timeline)

    def get_intent_distribution(self) -> Dict:
        """
        Get distribution of detected intents

        Returns:
            Dictionary with intent distribution
        """
        interactions = self._read_interactions_log()

        intent_dist = defaultdict(int)
        for interaction in interactions:
            intent = interaction.get("intent", "unknown")
            intent_dist[intent] += 1

        total = sum(intent_dist.values())
        percentages = {
            intent: (count / total * 100) if total > 0 else 0
            for intent, count in intent_dist.items()
        }

        return {
            "distribution": dict(intent_dist),
            "percentages": percentages,
            "total": total,
        }

    def export_analytics(self, format: str = "json", output_file: Optional[str] = None) -> str:
        """
        Export analytics data

        Args:
            format: Export format ('json', 'csv')
            output_file: Optional output file path

        Returns:
            Exported data as string
        """
        if format == "json":
            return self._export_json(output_file)
        elif format == "csv":
            return self._export_csv(output_file)
        else:
            raise ValueError(f"Unsupported export format: {format}")

    def _export_json(self, output_file: Optional[str] = None) -> str:
        """Export analytics as JSON"""
        data = {
            "exported_at": datetime.utcnow().isoformat(),
            "interaction_stats": self.get_interaction_stats(),
            "session_stats": self.get_session_stats(),
            "sentiment_trends": self.get_sentiment_trends(),
            "intent_distribution": self.get_intent_distribution(),
        }

        json_str = json.dumps(data, indent=2)

        if output_file:
            with open(output_file, "w") as f:
                f.write(json_str)
            logger.info(f"Analytics exported to {output_file}")

        return json_str

    def _export_csv(self, output_file: Optional[str] = None) -> str:
        """Export analytics as CSV"""
        interactions = self._read_interactions_log()

        if not interactions:
            return "No interaction data to export"

        csv_lines = [
            "interaction_id,user_id,session_id,intent,sentiment,response_type,confidence,timestamp"
        ]

        for interaction in interactions:
            csv_lines.append(
                f"{interaction.get('interaction_id')},"
                f"{interaction.get('user_id')},"
                f"{interaction.get('session_id')},"
                f"{interaction.get('intent')},"
                f"{interaction.get('sentiment', {}).get('label')},"
                f"{interaction.get('response_type')},"
                f"{interaction.get('confidence')},"
                f"{interaction.get('timestamp')}"
            )

        csv_str = "\n".join(csv_lines)

        if output_file:
            with open(output_file, "w", newline="") as f:
                f.write(csv_str)
            logger.info(f"Analytics exported to {output_file}")

        return csv_str

    def get_user_analytics(self, user_id: str) -> Dict:
        """
        Get analytics for specific user

        Args:
            user_id: User identifier

        Returns:
            User-specific analytics
        """
        interactions = self._read_interactions_log()
        user_interactions = [i for i in interactions if i.get("user_id") == user_id]

        if not user_interactions:
            return {"user_id": user_id, "total_interactions": 0}

        intents = [i.get("intent") for i in user_interactions]
        sentiments = [i.get("sentiment", {}).get("label") for i in user_interactions]
        confidences = [i.get("confidence", 0) for i in user_interactions]

        return {
            "user_id": user_id,
            "total_interactions": len(user_interactions),
            "primary_intent": max(set(intents), key=intents.count) if intents else None,
            "primary_sentiment": max(set(sentiments), key=sentiments.count) if sentiments else None,
            "average_confidence": sum(confidences) / len(confidences) if confidences else 0,
            "first_interaction": user_interactions[0].get("timestamp"),
            "last_interaction": user_interactions[-1].get("timestamp"),
        }

    def _read_interactions_log(self) -> List[Dict]:
        """Read all interactions from log file"""
        if not self.interactions_log_file.exists():
            return []

        interactions = []
        try:
            with open(self.interactions_log_file, "r") as f:
                for line in f:
                    if line.strip():
                        interactions.append(json.loads(line))
        except IOError as e:
            logger.error(f"Failed to read interactions log: {e}")

        return interactions

    def _read_sessions_log(self) -> List[Dict]:
        """Read all sessions from log file"""
        if not self.sessions_log_file.exists():
            return []

        sessions = []
        try:
            with open(self.sessions_log_file, "r") as f:
                for line in f:
                    if line.strip():
                        sessions.append(json.loads(line))
        except IOError as e:
            logger.error(f"Failed to read sessions log: {e}")

        return sessions

    def _calculate_avg_messages_per_session(self) -> float:
        """Calculate average messages per session"""
        interactions = self._read_interactions_log()
        sessions = defaultdict(int)

        for interaction in interactions:
            sessions[interaction.get("session_id")] += 1

        if not sessions:
            return 0

        return sum(sessions.values()) / len(sessions)

    def _count_unique_users(self) -> int:
        """Count unique users in interactions"""
        interactions = self._read_interactions_log()
        return len(set(i.get("user_id") for i in interactions if i.get("user_id")))

    def generate_report(self, output_file: str = "chatbot_report.json") -> str:
        """
        Generate comprehensive chatbot report

        Args:
            output_file: Output file path

        Returns:
            Report file path
        """
        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "interaction_statistics": self.get_interaction_stats(),
            "session_statistics": self.get_session_stats(),
            "intent_distribution": self.get_intent_distribution(),
            "sentiment_analysis": self.get_sentiment_trends(),
            "recommendations": self._generate_recommendations(),
        }

        with open(output_file, "w") as f:
            json.dump(report, f, indent=2)

        logger.info(f"Report generated: {output_file}")
        return output_file

    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on analytics"""
        recommendations = []

        stats = self.get_interaction_stats()
        if stats.get("average_confidence", 0) < 0.5:
            recommendations.append(
                "Consider improving NLP model training data to improve intent detection confidence"
            )

        sentiment_trends = self.get_sentiment_trends()
        negative_ratio = sum(
            v.get("negative", 0) for v in sentiment_trends.values()
        ) / max(
            sum(sum(v.values()) for v in sentiment_trends.values()), 1
        )

        if negative_ratio > 0.3:
            recommendations.append(
                "High negative sentiment detected. Review conversation patterns and improve response quality"
            )

        intent_dist = self.get_intent_distribution()
        if intent_dist.get("percentages", {}).get("escalate", 0) > 0.2:
            recommendations.append(
                "High escalation rate. Consider expanding FAQ coverage and troubleshooting steps"
            )

        return recommendations
