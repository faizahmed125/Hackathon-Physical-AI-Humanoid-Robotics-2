from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import uuid


@dataclass
class QueryRecord:
    id: str
    query: str
    response: str
    context_used: str
    timestamp: datetime
    session_id: str


class QueryHistoryService:
    def __init__(self):
        # In-memory storage for query history (use a database in production)
        self.history: Dict[str, List[QueryRecord]] = {}

    def add_query(self, session_id: str, query: str, response: str, context_used: str) -> str:
        """
        Add a query to the history for a session

        Args:
            session_id: ID of the session
            query: The user's query
            response: The AI's response
            context_used: Context that was used to generate the response

        Returns:
            ID of the query record
        """
        query_id = str(uuid.uuid4())
        record = QueryRecord(
            id=query_id,
            query=query,
            response=response,
            context_used=context_used,
            timestamp=datetime.now(),
            session_id=session_id
        )

        if session_id not in self.history:
            self.history[session_id] = []

        self.history[session_id].append(record)
        return query_id

    def get_session_history(self, session_id: str, limit: Optional[int] = None) -> List[QueryRecord]:
        """
        Get query history for a specific session

        Args:
            session_id: ID of the session
            limit: Maximum number of records to return (None for all)

        Returns:
            List of query records for the session
        """
        if session_id not in self.history:
            return []

        session_history = self.history[session_id]
        if limit:
            return session_history[-limit:]  # Return the most recent records
        return session_history

    def get_recent_context(self, session_id: str, num_queries: int = 3) -> str:
        """
        Get the recent context from previous queries in the session

        Args:
            session_id: ID of the session
            num_queries: Number of recent queries to include

        Returns:
            String containing recent context
        """
        session_history = self.get_session_history(session_id, limit=num_queries)
        context_parts = []

        for record in session_history:
            context_parts.append(f"Q: {record.query}\nA: {record.response}")

        return "\n\n".join(context_parts)

    def clear_session_history(self, session_id: str):
        """
        Clear the query history for a specific session

        Args:
            session_id: ID of the session to clear
        """
        if session_id in self.history:
            del self.history[session_id]

    def get_all_sessions(self) -> List[str]:
        """
        Get a list of all session IDs

        Returns:
            List of session IDs
        """
        return list(self.history.keys())