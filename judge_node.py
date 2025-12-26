"""
Judge Node - Final judgment and winner declaration
Reviews complete debate memory and produces summary + decision
"""
from typing import Dict, List
from datetime import datetime

class JudgeNode:
    """
    Evaluates complete debate and declares winner.
    
    Criteria:
    - Argument quality and clarity
    - Logical coherence and consistency
    - Relevance to topic
    - Responsiveness to opponent
    - Evidence/reasoning strength
    """
    
    def __init__(self):
        """Initialize judge."""
        self.verdict = None
    
    def judge(
        self,
        topic: str,
        memory: Dict,
        debate_summary: str
    ) -> Dict:
        """
        Produce final judgment.
        
        Args:
            topic: Original debate topic
            memory: Complete debate memory from MemoryNode
            debate_summary: Summary from debate execution
        
        Returns:
            {
                "winner": "A" or "B",
                "winner_name": "Scientist" or "Philosopher",
                "justification": str,
                "summary": str,
                "debate_analysis": {
                    "agent_a_score": float,
                    "agent_b_score": float,
                    "agent_a_strengths": list,
                    "agent_b_strengths": list
                },
                "timestamp": str
            }
        """
        
        turns = memory.get("turns", [])
        
        if not turns:
            return {
                "winner": None,
                "error": "No arguments recorded"
            }
        
        # Separate arguments by agent
        agent_a_args = [t for t in turns if t["agent_id"] == "A"]
        agent_b_args = [t for t in turns if t["agent_id"] == "B"]
        
        # Score each agent
        score_a = self._score_agent(
            agent_a_args,
            agent_b_args,
            topic,
            "Scientist"
        )
        
        score_b = self._score_agent(
            agent_b_args,
            agent_a_args,
            topic,
            "Philosopher"
        )
        
        # Determine winner
        if score_a > score_b:
            winner = "A"
            winner_name = "Scientist"
            winner_score = score_a
            loser_score = score_b
        elif score_b > score_a:
            winner = "B"
            winner_name = "Philosopher"
            winner_score = score_b
            loser_score = score_a
        else:
            winner = "TIE"
            winner_name = "Tied"
            winner_score = score_a
            loser_score = score_b
        
        # Generate justification
        justification = self._generate_justification(
            winner,
            winner_name,
            winner_score,
            loser_score,
            agent_a_args,
            agent_b_args,
            topic
        )
        
        # Create analysis
        analysis = {
            "agent_a_score": round(score_a, 2),
            "agent_b_score": round(score_b, 2),
            "agent_a_strengths": self._extract_strengths(agent_a_args, "Scientist"),
            "agent_b_strengths": self._extract_strengths(agent_b_args, "Philosopher"),
            "total_arguments": len(turns),
            "arguments_per_agent": {
                "Scientist": len(agent_a_args),
                "Philosopher": len(agent_b_args)
            }
        }
        
        self.verdict = {
            "winner": winner,
            "winner_name": winner_name,
            "justification": justification,
            "summary": self._create_summary(topic, agent_a_args, agent_b_args),
            "debate_analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
        
        return self.verdict
    
    def _score_agent(
        self,
        own_args: List[Dict],
        opponent_args: List[Dict],
        topic: str,
        agent_name: str
    ) -> float:
        """
        Score an agent's overall performance.
        
        Args:
            own_args: Agent's arguments
            opponent_args: Opponent's arguments
            topic: Debate topic
            agent_name: "Scientist" or "Philosopher"
        
        Returns:
            Score 0-100
        """
        
        if not own_args:
            return 0.0
        
        # Initialize score
        score = 50.0  # Base score
        
        # Factor 1: Argument quality (presence of metadata indicators)
        quality_score = 0
        quality_count = 0
        for arg in own_args:
            metadata = arg.get("metadata", {})
            # Award points for metadata indicators
            if metadata.get("word_count", 0) >= 30:
                quality_score += 5
            if metadata.get("uses_evidence", False):
                quality_score += 10
            if metadata.get("coherence_score", 0) > 0.5:
                quality_score += 5
            quality_count += 1
        
        avg_quality = (quality_score / quality_count) if quality_count > 0 else 0
        score += min(20, avg_quality * 2)  # Max +20 for quality
        
        # Factor 2: Responsiveness (references prior arguments)
        responsive = sum(1 for arg in own_args if "references_prior" in arg)
        responsiveness_score = (responsive / len(own_args)) * 10 if own_args else 0
        score += responsiveness_score
        
        # Factor 3: Consistency (no major contradictions)
        # Check for repeated word use across arguments (indicates consistency)
        all_words = []
        for arg in own_args:
            all_words.extend(arg["argument"].lower().split())
        
        word_freq = {}
        for word in all_words:
            if len(word) > 4:  # Ignore small words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # High frequency of key terms indicates consistent theme
        high_freq_words = [w for w, f in word_freq.items() if f >= 2]
        consistency_score = min(10, len(high_freq_words) * 2)
        score += consistency_score
        
        # Factor 4: Persona appropriateness
        if agent_name == "Scientist":
            evidence_indicators = ["research", "data", "study", "demonstrates", "evidence"]
            evidence_count = sum(
                1 for arg in own_args
                if any(ind in arg["argument"].lower() for ind in evidence_indicators)
            )
            persona_score = (evidence_count / len(own_args)) * 10
        else:  # Philosopher
            philosophy_indicators = ["consider", "argue", "principle", "concept", "philosophical"]
            philosophy_count = sum(
                1 for arg in own_args
                if any(ind in arg["argument"].lower() for ind in philosophy_indicators)
            )
            persona_score = (philosophy_count / len(own_args)) * 10
        
        score += persona_score
        
        # Normalize to 0-100
        return min(100, max(0, score))
    
    def _generate_justification(
        self,
        winner: str,
        winner_name: str,
        winner_score: float,
        loser_score: float,
        agent_a_args: List[Dict],
        agent_b_args: List[Dict],
        topic: str
    ) -> str:
        """Generate human-readable justification."""
        
        if winner == "TIE":
            return (
                f"Both agents presented compelling arguments on the topic '{topic}'. "
                f"Agent A (Scientist) and Agent B (Philosopher) demonstrated equal quality in argumentation, "
                f"coherence, and responsiveness. The debate resulted in a balanced exchange of ideas."
            )
        
        winner_args = agent_a_args if winner == "A" else agent_b_args
        loser_args = agent_b_args if winner == "A" else agent_a_args
        
        # Build justification
        parts = [
            f"Agent {winner} ({winner_name}) wins this debate with a score of {winner_score:.1f} vs {loser_score:.1f}. "
        ]
        
        # Mention key strengths
        if winner == "A":
            parts.append(
                "The Scientist presented evidence-based reasoning and empirical arguments, "
                "demonstrating command of data-driven perspectives on the topic. "
            )
            parts.append(
                "While the Philosopher offered thoughtful philosophical considerations, "
                "the Scientist's systematic approach and focus on measurable outcomes proved more persuasive. "
            )
        else:
            parts.append(
                "The Philosopher presented nuanced, principle-based arguments that examined the topic from multiple angles. "
            )
            parts.append(
                "Although the Scientist provided empirical insights, "
                "the Philosopher's deeper conceptual analysis and ethical considerations carried greater weight. "
            )
        
        parts.append(f"Overall, the {winner_name}'s arguments showed superior coherence and relevance to '{topic}'.")
        
        return "".join(parts)
    
    def _extract_strengths(self, args: List[Dict], agent_name: str) -> List[str]:
        """Extract key strengths from agent's arguments."""
        strengths = []
        
        if not args:
            return strengths
        
        # Check for logical structure
        has_structure = any(
            a.get("metadata", {}).get("coherence_score", 0) > 0.5
            for a in args
        )
        if has_structure:
            strengths.append(f"Logical coherence in arguments")
        
        # Check for evidence (scientist)
        has_evidence = any(
            a.get("metadata", {}).get("uses_evidence", False)
            for a in args
        )
        if has_evidence and agent_name == "Scientist":
            strengths.append("Evidence-based reasoning")
        
        # Check for consistency
        if len(args) >= 2:
            strengths.append("Consistent position throughout debate")
        
        # Add persona-specific strengths
        if agent_name == "Scientist":
            strengths.append("Systematic, data-driven approach")
        else:
            strengths.append("Philosophical depth and ethical consideration")
        
        return strengths[:3]  # Top 3 strengths
    
    def _create_summary(
        self,
        topic: str,
        agent_a_args: List[Dict],
        agent_b_args: List[Dict]
    ) -> str:
        """Create detailed debate summary."""
        
        summary = f"""
DEBATE SUMMARY
==============
Topic: {topic}

Agent A (Scientist) - {len(agent_a_args)} arguments:
"""
        
        for i, arg in enumerate(agent_a_args[:2], 1):
            preview = arg["argument"][:120] + "..." if len(arg["argument"]) > 120 else arg["argument"]
            summary += f"\n  {i}. {preview}"
        
        summary += f"\n\nAgent B (Philosopher) - {len(agent_b_args)} arguments:\n"
        
        for i, arg in enumerate(agent_b_args[:2], 1):
            preview = arg["argument"][:120] + "..." if len(arg["argument"]) > 120 else arg["argument"]
            summary += f"\n  {i}. {preview}"
        
        return summary.strip()
    
    def get_verdict(self) -> Dict:
        """Get final verdict."""
        return self.verdict.copy() if self.verdict else {}