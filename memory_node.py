"""
Memory Node - Manages debate memory and provides agent-specific context slices
"""
from typing import Dict, List, Optional
from datetime import datetime
import json

class MemoryNode:
    """
    Maintains structured debate memory.
    
    Features:
    - Tracks all arguments with metadata
    - Provides agent-specific context slices (last 2-3 rounds)
    - Maintains debate summary
    - Prevents full-state broadcast
    """
    
    CONTEXT_WINDOW = 3  # Number of recent turns to provide as context
    
    def __init__(self):
        """Initialize memory structure."""
        self.memory = {
            "topic": None,
            "start_time": None,
            "turns": [],  # All arguments
            "summary": None
        }
    
    def initialize(self, topic: str) -> Dict:
        """
        Initialize memory for new debate.
        
        Args:
            topic: Debate topic
        
        Returns:
            Memory structure
        """
        self.memory = {
            "topic": topic,
            "start_time": datetime.now().isoformat(),
            "turns": [],
            "summary": None
        }
        
        return {
            "status": "initialized",
            "topic": topic,
            "message": "Memory initialized for debate"
        }
    
    def add_turn(
        self,
        round_num: int,
        agent_id: str,
        argument: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Record a new argument in memory.
        
        Args:
            round_num: Current round (1-8)
            agent_id: "A" or "B"
            argument: The argument text
            metadata: Optional metadata dict
        
        Returns:
            Updated memory summary
        """
        
        turn_entry = {
            "round": round_num,
            "agent_id": agent_id,
            "agent_name": "Scientist" if agent_id == "A" else "Philosopher",
            "argument": argument,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.memory["turns"].append(turn_entry)
        
        return {
            "status": "recorded",
            "total_turns": len(self.memory["turns"]),
            "message": f"Round {round_num} argument from Agent {agent_id} recorded"
        }
    
    def get_agent_context(
        self,
        requesting_agent: str,
        current_round: int
    ) -> Dict:
        """
        Provide agent-specific memory slice.
        
        Only returns relevant recent context, not full memory.
        
        Args:
            requesting_agent: "A" or "B"
            current_round: Current round number
        
        Returns:
            {
                "topic": str,
                "recent_turns": list (last N turns),
                "opponent_last_argument": str or None,
                "your_previous_arguments": list,
                "memory_slice_size": int
            }
        """
        
        # Get all turns for opponent
        opponent_id = "B" if requesting_agent == "A" else "A"
        opponent_arguments = [
            t for t in self.memory["turns"]
            if t["agent_id"] == opponent_id
        ]
        
        # Get agent's own previous arguments
        own_arguments = [
            t for t in self.memory["turns"]
            if t["agent_id"] == requesting_agent
        ]
        
        # Get recent turns (context window)
        recent_turns = self.memory["turns"][max(0, len(self.memory["turns"]) - self.CONTEXT_WINDOW):]
        
        # Extract opponent's last argument if any
        opponent_last = None
        if opponent_arguments:
            opponent_last = opponent_arguments[-1]["argument"]
        
        return {
            "topic": self.memory["topic"],
            "current_round": current_round,
            "recent_turns": recent_turns,  # Last N turns (both agents)
            "opponent_last_argument": opponent_last,
            "your_previous_arguments": [t["argument"] for t in own_arguments],
            "memory_slice_size": len(recent_turns),
            "message": f"Memory slice prepared for Agent {requesting_agent} (last {len(recent_turns)} turns visible)"
        }
    
    def update_summary(self, round_num: int) -> Dict:
        """
        Update debate summary after each round.
        
        Args:
            round_num: Current round
        
        Returns:
            Updated summary
        """
        
        if not self.memory["turns"]:
            self.memory["summary"] = "Debate just started."
            return {"summary": self.memory["summary"]}
        
        # Extract key points from recent turns
        agent_a_args = [t["argument"] for t in self.memory["turns"] if t["agent_id"] == "A"]
        agent_b_args = [t["argument"] for t in self.memory["turns"] if t["agent_id"] == "B"]
        
        summary = f"""
Debate Summary (Round {round_num}/8):
Topic: {self.memory['topic']}

Agent A (Scientist) Arguments: {len(agent_a_args)}
- Key point: {agent_a_args[-1][:80] if agent_a_args else 'Pending'}

Agent B (Philosopher) Arguments: {len(agent_b_args)}
- Key point: {agent_b_args[-1][:80] if agent_b_args else 'Pending'}

Progress: {len(self.memory['turns'])} total arguments so far
        """.strip()
        
        self.memory["summary"] = summary
        
        return {
            "round": round_num,
            "summary": summary,
            "arguments_count": len(self.memory["turns"])
        }
    
    def get_full_memory(self) -> Dict:
        """
        Get complete memory (for judge node only).
        
        Returns:
            Complete memory structure
        """
        return self.memory.copy()
    
    def get_memory_json(self) -> str:
        """
        Export memory as JSON string.
        
        Returns:
            JSON string of memory
        """
        return json.dumps(self.memory, indent=2, default=str)
    
    def get_agent_own_arguments(self, agent_id: str) -> List[str]:
        """
        Get all previous arguments by an agent.
        Used for repetition checking.
        
        Args:
            agent_id: "A" or "B"
        
        Returns:
            List of argument texts
        """
        return [
            t["argument"]
            for t in self.memory["turns"]
            if t["agent_id"] == agent_id
        ]
    
    def get_all_arguments(self) -> List[str]:
        """
        Get all arguments from both agents.
        Used for coherence checking.
        
        Returns:
            List of all argument texts
        """
        return [t["argument"] for t in self.memory["turns"]]