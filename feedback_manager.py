#!/usr/bin/env python3
"""
Feedback Manager - SQLite-based storage for user feedback
Captures explicit and implicit signals to enable self-improvement.
"""

import sqlite3
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class FeedbackManager:
    """Manages user feedback storage and retrieval using SQLite."""
    
    def __init__(self, db_path: str = "feedback.db"):
        """
        Initialize FeedbackManager.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Create tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Interactions table - stores each search session
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                query TEXT NOT NULL,
                model TEXT,
                metadata_json TEXT,
                results_json TEXT,
                raw_answer TEXT
            )
        """)
        
        # Feedback table - stores user actions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interaction_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                feedback_type TEXT NOT NULL,
                target_poem_id TEXT,
                feedback_text TEXT,
                FOREIGN KEY (interaction_id) REFERENCES interactions(id)
            )
        """)
        
        # Create index for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_query 
            ON interactions(query)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_feedback_type 
            ON feedback(feedback_type)
        """)
        
        conn.commit()
        conn.close()
        logger.info(f"Feedback database initialized at {self.db_path}")
    
    def log_interaction(
        self,
        query: str,
        model: str,
        metadata: Dict,
        results: List[Dict],
        raw_answer: str = ""
    ) -> str:
        """
        Log a search interaction.
        
        Args:
            query: User's search query
            model: Model used for analysis
            metadata: Extracted metadata from query
            results: List of poem results returned
            raw_answer: Raw LLM answer if available
            
        Returns:
            Interaction ID (UUID)
        """
        interaction_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO interactions 
            (id, timestamp, query, model, metadata_json, results_json, raw_answer)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            interaction_id,
            timestamp,
            query,
            model,
            json.dumps(metadata, ensure_ascii=False),
            json.dumps([r.get('poem_id') or r.get('id') for r in results], ensure_ascii=False),
            raw_answer
        ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Logged interaction {interaction_id} for query: {query[:50]}...")
        return interaction_id
    
    def log_feedback(
        self,
        interaction_id: str,
        feedback_type: str,
        poem_id: Optional[str] = None,
        feedback_text: Optional[str] = None
    ):
        """
        Log user feedback.
        
        Args:
            interaction_id: ID of the search interaction
            feedback_type: Type of feedback ("like", "best", "copy", "all_bad")
            poem_id: ID of the poem (if applicable)
            feedback_text: User's written feedback (for "all_bad")
        """
        timestamp = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO feedback 
            (interaction_id, timestamp, feedback_type, target_poem_id, feedback_text)
            VALUES (?, ?, ?, ?, ?)
        """, (
            interaction_id,
            timestamp,
            feedback_type,
            poem_id,
            feedback_text
        ))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Logged {feedback_type} feedback for interaction {interaction_id}")
    
    def get_best_result(self, query: str) -> Optional[str]:
        """
        Get cached best result for a query if it exists.
        
        Args:
            query: Search query
            
        Returns:
            Poem ID of the best result, or None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT f.target_poem_id
            FROM feedback f
            JOIN interactions i ON f.interaction_id = i.id
            WHERE i.query = ? 
            AND f.feedback_type = 'best'
            ORDER BY f.timestamp DESC
            LIMIT 1
        """, (query,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            logger.info(f"Found cached best result for query: {query}")
            return result[0]
        return None
    
    def get_failed_queries(self, limit: int = 100) -> List[Dict]:
        """
        Get queries that received 'all_bad' feedback.
        
        Args:
            limit: Maximum number of queries to return
            
        Returns:
            List of failed query data with feedback text
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                i.query,
                i.model,
                i.metadata_json,
                f.feedback_text,
                f.timestamp
            FROM feedback f
            JOIN interactions i ON f.interaction_id = i.id
            WHERE f.feedback_type = 'all_bad'
            ORDER BY f.timestamp DESC
            LIMIT ?
        """, (limit,))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'query': row[0],
                'model': row[1],
                'metadata': json.loads(row[2]) if row[2] else {},
                'feedback_text': row[3],
                'timestamp': row[4]
            })
        
        conn.close()
        return results
    
    def get_stats(self) -> Dict:
        """Get overall feedback statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Total interactions
        cursor.execute("SELECT COUNT(*) FROM interactions")
        stats['total_searches'] = cursor.fetchone()[0]
        
        # Feedback counts by type
        cursor.execute("""
            SELECT feedback_type, COUNT(*) 
            FROM feedback 
            GROUP BY feedback_type
        """)
        stats['feedback_by_type'] = dict(cursor.fetchall())
        
        conn.close()
        return stats
