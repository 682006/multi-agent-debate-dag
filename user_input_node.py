"""
User Input Node - Captures and validates debate topic from CLI
"""
import re
from typing import Optional
from datetime import datetime

class UserInputNode:
    """
    Validates debate topic input.
    - Length: 10-500 characters
    - Content: Non-empty, sanitized
    """
    
    MIN_LENGTH = 10
    MAX_LENGTH = 500
    
    def __init__(self):
        self.validation_errors = []
    
    def execute(self, topic: Optional[str] = None) -> dict:
        """
        Process user input for debate topic.
        
        Args:
            topic: Optional pre-provided topic (for testing)
        
        Returns:
            {
                "topic": str,
                "valid": bool,
                "errors": list,
                "timestamp": str
            }
        """
        
        if topic is None:
            topic = input("\n📝 Enter debate topic: ").strip()
        else:
            topic = topic.strip()
        
        self.validation_errors = []
        is_valid = self._validate(topic)
        
        cleaned_topic = self._sanitize(topic) if is_valid else topic
        
        result = {
            "topic": cleaned_topic,
            "valid": is_valid,
            "errors": self.validation_errors,
            "timestamp": datetime.now().isoformat(),
            "original_input": topic
        }
        
        return result
    
    def _validate(self, topic: str) -> bool:
        """Validate topic against rules."""
        
        # Check empty
        if not topic or len(topic.strip()) == 0:
            self.validation_errors.append("Topic cannot be empty")
            return False
        
        # Check length
        if len(topic) < self.MIN_LENGTH:
            self.validation_errors.append(
                f"Topic too short (min {self.MIN_LENGTH} chars, got {len(topic)})"
            )
            return False
        
        if len(topic) > self.MAX_LENGTH:
            self.validation_errors.append(
                f"Topic too long (max {self.MAX_LENGTH} chars, got {len(topic)})"
            )
            return False
        
        # Check for valid characters (alphanumeric + basic punctuation)
        if not re.match(r"^[a-zA-Z0-9\s\?\.\,\!\-\'\"]+$", topic):
            self.validation_errors.append(
                "Topic contains invalid characters (only alphanumeric and basic punctuation allowed)"
            )
            return False
        
        return True
    
    def _sanitize(self, topic: str) -> str:
        """Clean and normalize topic."""
        # Remove extra whitespace
        topic = " ".join(topic.split())
        
        # Ensure question mark at end if not present
        if not topic.endswith("?") and not topic.endswith("."):
            if not topic.endswith("!"):
                topic = topic + "?"
        
        return topic