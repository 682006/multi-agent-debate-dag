"""
Rounds Coordinator Node - Enforces turn control and round sequencing
Ensures exactly 8 rounds with strict alternation: A → B → A → B...
"""
from typing import Dict, Tuple
from datetime import datetime

class TurnOrderError(Exception):
    """Raised when turn order is violated."""
    pass

class RoundsCoordinator:
    """
    Enforces game rules for 8-round debate.
    
    Rules:
    - Exactly 8 rounds total
    - 4 turns per agent
    - Strict alternation (A → B → A → B...)
    - No repeated turns
    - State validation
    """
    
    MAX_ROUNDS = 8
    TURNS_PER_AGENT = 4
    
    def __init__(self):
        """Initialize coordinator state."""
        self.current_round = 0
        self.current_agent = "A"  # Agent A starts
        self.agent_a_turns = 0
        self.agent_b_turns = 0
        self.round_history = []
        self.is_complete = False
    
    def get_state(self) -> Dict:
        """Get current state."""
        return {
            "round": self.current_round,
            "agent": self.current_agent,
            "agent_a_turns": self.agent_a_turns,
            "agent_b_turns": self.agent_b_turns,
            "is_complete": self.is_complete,
            "status": "complete" if self.is_complete else "active"
        }
    
    def start(self) -> Dict:
        """
        Initialize coordinator for new debate.
        
        Returns:
            {
                "status": "initialized",
                "round": 0,
                "agent": "A",
                "message": "..."
            }
        """
        self.current_round = 0
        self.current_agent = "A"
        self.agent_a_turns = 0
        self.agent_b_turns = 0
        self.round_history = []
        self.is_complete = False
        
        return {
            "status": "initialized",
            "round": self.current_round,
            "agent": self.current_agent,
            "message": "Debate starting: Agent A goes first",
            "timestamp": datetime.now().isoformat()
        }
    
    def validate_turn(self, requesting_agent: str) -> Tuple[bool, str]:
        """
        Validate if requesting agent can take a turn.
        
        Args:
            requesting_agent: "A" or "B"
        
        Returns:
            (is_valid, message)
        """
        
        # Check if debate is complete
        if self.is_complete:
            return False, f"❌ Debate already complete! No more turns allowed."
        
        # Check if requesting agent matches current agent
        if requesting_agent != self.current_agent:
            return False, f"❌ Not Agent {requesting_agent}'s turn! It's Agent {self.current_agent}'s turn (Round {self.current_round + 1}/8)"
        
        # Check if agent exceeded turn limit
        if requesting_agent == "A" and self.agent_a_turns >= self.TURNS_PER_AGENT:
            return False, f"❌ Agent A has exhausted their {self.TURNS_PER_AGENT} turns!"
        
        if requesting_agent == "B" and self.agent_b_turns >= self.TURNS_PER_AGENT:
            return False, f"❌ Agent B has exhausted their {self.TURNS_PER_AGENT} turns!"
        
        return True, "✅ Turn validated"
    
    def next_turn(self, agent_id: str, argument: str) -> Dict:
        """
        Advance to next turn after agent completes their argument.
        
        Args:
            agent_id: "A" or "B"
            argument: The argument text (for logging)
        
        Returns:
            {
                "round": int,
                "agent_just_spoke": str,
                "next_agent": str,
                "round_complete": bool,
                "debate_complete": bool,
                "message": str
            }
        
        Raises:
            TurnOrderError: If turn order violated
        """
        
        is_valid, msg = self.validate_turn(agent_id)
        if not is_valid:
            raise TurnOrderError(msg)
        
        # Record turn
        if agent_id == "A":
            self.agent_a_turns += 1
        else:
            self.agent_b_turns += 1
        
        # Record in history
        self.round_history.append({
            "round": self.current_round + 1,
            "agent": agent_id,
            "timestamp": datetime.now().isoformat(),
            "argument_preview": argument[:80] + "..." if len(argument) > 80 else argument
        })
        
        # Check if round is complete (both agents have spoken in this round)
        round_complete = (self.agent_a_turns + self.agent_b_turns) > 0 and \
                        (self.agent_a_turns + self.agent_b_turns) % 2 == 0
        
        if round_complete:
            self.current_round += 1
        
        # Switch agent for next turn
        self.current_agent = "B" if self.current_agent == "A" else "A"
        
        # Check if debate is complete (8 rounds = 16 total turns)
        total_turns = self.agent_a_turns + self.agent_b_turns
        self.is_complete = total_turns >= 2 * self.MAX_ROUNDS
        
        message = f"✅ Round {self.current_round + (0 if round_complete else 1)}/8 - Agent {agent_id} has spoken"
        if round_complete and not self.is_complete:
            message += f" | Next: Agent {self.current_agent}"
        elif self.is_complete:
            message += " | 🏁 Debate complete!"
        
        return {
            "round": self.current_round,
            "agent_just_spoke": agent_id,
            "next_agent": self.current_agent if not self.is_complete else None,
            "round_complete": round_complete,
            "debate_complete": self.is_complete,
            "total_turns_so_far": total_turns,
            "agent_a_turns_completed": self.agent_a_turns,
            "agent_b_turns_completed": self.agent_b_turns,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_progress(self) -> Dict:
        """Get debate progress summary."""
        total_turns = self.agent_a_turns + self.agent_b_turns
        
        return {
            "current_round": self.current_round,
            "total_turns_completed": total_turns,
            "max_turns": 2 * self.MAX_ROUNDS,
            "agent_a_progress": f"{self.agent_a_turns}/{self.TURNS_PER_AGENT}",
            "agent_b_progress": f"{self.agent_b_turns}/{self.TURNS_PER_AGENT}",
            "percent_complete": round(100 * total_turns / (2 * self.MAX_ROUNDS), 1),
            "is_complete": self.is_complete,
            "history": self.round_history[-3:]  # Last 3 turns
        }
    
    def get_full_history(self) -> list:
        """Return complete round history."""
        return self.round_history.copy()