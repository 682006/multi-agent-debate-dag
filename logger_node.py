"""
Logger Node - Persistent logging of all debate events
Outputs JSON-formatted logs with timestamps
"""
import json
import os
from datetime import datetime
from typing import Dict, Any, List

class LoggerNode:
    """
    Logs all debate events to persistent JSON file.
    
    Logs:
    - Node execution (input/output)
    - State transitions
    - Validation results
    - Memory snapshots
    - Final verdict
    """
    
    def __init__(self, log_path: str = "./logs/"):
        """
        Initialize logger.
        
        Args:
            log_path: Directory for log files
        """
        self.log_path = log_path
        self.log_file = None
        self.events = []
        
        # Ensure log directory exists
        os.makedirs(log_path, exist_ok=True)
    
    def start_logging(self, topic: str) -> str:
        """
        Start new logging session.
        
        Args:
            topic: Debate topic
        
        Returns:
            Log file path
        """
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = os.path.join(
            self.log_path,
            f"debate_log_{timestamp}.json"
        )
        
        # Initialize log file with opening event
        self.events = []
        self._log_event(
            node="Logger",
            event_type="session_start",
            data={
                "topic": topic,
                "session_timestamp": datetime.now().isoformat(),
                "log_file": self.log_file
            }
        )
        
        return self.log_file
    
    def log_event(
        self,
        node: str,
        event_type: str,
        data: Dict[str, Any]
    ) -> None:
        """
        Log a single event.
        
        Args:
            node: Node name (e.g., "UserInputNode", "Agent A")
            event_type: Event type (e.g., "input", "output", "state_transition")
            data: Event data dict
        """
        self._log_event(node, event_type, data)
    
    def log_user_input(self, topic: str, valid: bool) -> None:
        """Log user input event."""
        self._log_event(
            node="UserInputNode",
            event_type="input",
            data={
                "topic": topic,
                "valid": valid
            }
        )
    
    def log_coordinator_state(self, state: Dict) -> None:
        """Log coordinator state change."""
        self._log_event(
            node="RoundsCoordinator",
            event_type="state_transition",
            data=state
        )
    
    def log_agent_argument(
        self,
        agent_id: str,
        round_num: int,
        argument: str,
        metadata: Dict
    ) -> None:
        """Log agent argument."""
        self._log_event(
            node=f"Agent{agent_id}",
            event_type="argument_generated",
            data={
                "agent": agent_id,
                "round": round_num,
                "argument": argument,
                "argument_length": len(argument.split()),
                "metadata": metadata
            }
        )
    
    def log_validation(self, validation_report: Dict) -> None:
        """Log validation results."""
        self._log_event(
            node="ValidationNode",
            event_type="validation_result",
            data=validation_report
        )
    
    def log_memory_update(
        self,
        agent_id: str,
        round_num: int,
        argument: str
    ) -> None:
        """Log memory update."""
        self._log_event(
            node="MemoryNode",
            event_type="argument_recorded",
            data={
                "agent": agent_id,
                "round": round_num,
                "argument_preview": argument[:100]
            }
        )
    
    def log_final_verdict(self, verdict: Dict) -> None:
        """Log final judge verdict."""
        self._log_event(
            node="JudgeNode",
            event_type="final_verdict",
            data=verdict
        )
    
    def log_session_end(self) -> None:
        """Log session end."""
        self._log_event(
            node="Logger",
            event_type="session_end",
            data={"session_end_time": datetime.now().isoformat()}
        )
    
    def _log_event(
        self,
        node: str,
        event_type: str,
        data: Dict[str, Any]
    ) -> None:
        """
        Internal method to log event.
        
        Args:
            node: Node name
            event_type: Event type
            data: Event data
        """
        
        event = {
            "timestamp": datetime.now().isoformat(),
            "node": node,
            "event_type": event_type,
            "data": data
        }
        
        self.events.append(event)
    
    def save_log(self) -> str:
        """
        Save complete log to file.
        
        Returns:
            Path to saved log file
        """
        
        if not self.log_file:
            self.log_file = os.path.join(
                self.log_path,
                f"debate_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            )
        
        try:
            with open(self.log_file, "w") as f:
                json.dump(self.events, f, indent=2, default=str)
            print(f"✅ Log saved to {self.log_file}")
            return self.log_file
        except Exception as e:
            print(f"❌ Error saving log: {e}")
            return None
    
    def get_events(self) -> List[Dict]:
        """Get all logged events."""
        return self.events.copy()
    
    def get_log_file(self) -> str:
        """Get log file path."""
        return self.log_file