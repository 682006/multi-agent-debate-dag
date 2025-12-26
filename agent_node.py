"""
Agent Node - Generates arguments with persona-driven behavior
Supports Agent A (Scientist) and Agent B (Philosopher)
"""
import random
from typing import Dict, List, Optional
from datetime import datetime

class AgentNode:
    """
    Generates debate arguments for an agent.
    - Persona-driven (Scientist vs Philosopher)
    - References prior arguments
    - Avoids repetition
    """
    
    def __init__(self, agent_id: str, persona_prompt: str, llm_client=None, seed: Optional[int] = None):
        """
        Initialize agent.
        
        Args:
            agent_id: "A" or "B"
            persona_prompt: Instructions for agent's perspective
            llm_client: LLM API wrapper (if None, uses template-based responses)
            seed: Random seed for deterministic output
        """
        self.agent_id = agent_id
        self.persona_prompt = persona_prompt
        self.llm_client = llm_client
        self.seed = seed
        if seed is not None:
            random.seed(seed)
        
        self.response_templates = {
            "A": [
                "Based on empirical evidence, {topic_context}. Research demonstrates that {claim}. Furthermore, {supporting_point}.",
                "From a scientific standpoint, {claim}. The data shows that {evidence}. Therefore, {conclusion}.",
                "Consider the quantifiable risks: {claim}. We have {supporting_point}. This leads to {conclusion}.",
                "Building on my previous argument, {claim}. Additional evidence suggests {supporting_point}.",
            ],
            "B": [
                "Philosophically speaking, {claim}. One could argue that {counter_perspective}. Yet fundamentally, {conclusion}.",
                "From first principles, {claim}. This raises the question: {philosophical_question}. In essence, {conclusion}.",
                "Considering the deeper implications, {claim}. Historically, {historical_context}. Thus, {conclusion}.",
                "Expanding on the ethical dimension, {claim}. When we examine {concept_analysis}, we find {conclusion}.",
            ]
        }
    
    def execute(
        self,
        topic: str,
        round_num: int,
        memory_context: List[Dict],
        previous_arguments: List[str]
    ) -> Dict:
        """
        Generate argument for current round.
        
        Args:
            topic: Debate topic
            round_num: Current round (1-8)
            memory_context: Recent debate history
            previous_arguments: Agent's own prior arguments (for repetition avoidance)
        
        Returns:
            {
                "agent": str,
                "round": int,
                "argument": str,
                "metadata": {
                    "references_prior": bool,
                    "word_count": int,
                    "uses_evidence": bool,
                    "coherence_score": float
                },
                "timestamp": str
            }
        """
        
        # Generate argument
        if self.llm_client:
            argument = self._generate_with_llm(
                topic,
                round_num,
                memory_context,
                previous_arguments
            )
        else:
            argument = self._generate_with_template(
                topic,
                round_num,
                memory_context,
                previous_arguments
            )
        
        # Compute metadata
        metadata = self._compute_metadata(argument, memory_context)
        
        result = {
            "agent": f"Agent {self.agent_id} ({self._get_persona_name()})",
            "agent_id": self.agent_id,
            "round": round_num,
            "argument": argument,
            "metadata": metadata,
            "timestamp": datetime.now().isoformat(),
            "references_prior": len(memory_context) > 0
        }
        
        return result
    
    def _get_persona_name(self) -> str:
        """Return human-readable persona name."""
        if self.agent_id == "A":
            return "Scientist"
        return "Philosopher"
    
    def _generate_with_template(
        self,
        topic: str,
        round_num: int,
        memory_context: List[Dict],
        previous_arguments: List[str]
    ) -> str:
        """Generate argument using template-based approach."""
        
        templates = self.response_templates[self.agent_id]
        template = random.choice(templates)
        
        # Prepare context fragments
        context_fragments = self._prepare_fragments(
            topic,
            round_num,
            memory_context,
            self.agent_id
        )
        
        try:
            argument = template.format(**context_fragments)
        except KeyError:
            # Fallback if fragment is missing
            argument = f"Regarding '{topic}', I maintain that my previous position stands strong. The evidence and logic support my argument fully."
        
        return argument
    
    def _generate_with_llm(
        self,
        topic: str,
        round_num: int,
        memory_context: List[Dict],
        previous_arguments: List[str]
    ) -> str:
        """Generate argument using LLM API."""
        
        # Build context from memory
        context_str = self._format_memory_context(memory_context)
        
        # Build prompt
        prompt = f"""
You are a {self._get_persona_name()} participating in a structured debate.

Topic: {topic}

Round: {round_num} of 8

Your Previous Arguments:
{chr(10).join([f"- {arg[:100]}..." for arg in previous_arguments]) if previous_arguments else "None yet"}

Recent Debate Context:
{context_str}

Your Persona Instructions:
{self.persona_prompt}

Generate a NEW argument that:
1. Advances your position on the topic
2. References or responds to the opponent's recent arguments
3. Avoids repeating your own prior statements
4. Is 1-3 sentences, professional and coherent

Argument:
"""
        
        try:
            response = self.llm_client.generate(
                prompt=prompt,
                max_tokens=200,
                temperature=0.7
            )
            return response.strip()
        except Exception as e:
            print(f"⚠️  LLM Error: {e}, using template fallback")
            return self._generate_with_template(topic, round_num, memory_context, previous_arguments)
    
    def _format_memory_context(self, memory_context: List[Dict]) -> str:
        """Format memory for prompt inclusion."""
        if not memory_context:
            return "No prior turns yet."
        
        formatted = []
        for turn in memory_context[-3:]:  # Last 3 turns max
            agent_name = "Scientist" if turn.get("agent_id") == "A" else "Philosopher"
            arg = turn.get("argument", "")[:100]
            formatted.append(f"[{agent_name}] {arg}...")
        
        return "\n".join(formatted)
    
    def _prepare_fragments(
        self,
        topic: str,
        round_num: int,
        memory_context: List[Dict],
        agent_id: str
    ) -> Dict[str, str]:
        """Prepare template fragments based on agent persona."""
        
        if agent_id == "A":  # Scientist
            fragments = {
                "topic_context": f"when addressing '{topic}'",
                "claim": "systematic analysis shows clear causal relationships",
                "supporting_point": "peer-reviewed studies validate this approach",
                "evidence": "measurable outcomes support this conclusion",
                "conclusion": "this rigorous framework provides the best pathway forward"
            }
        else:  # Philosopher
            fragments = {
                "claim": "one must consider the fundamental nature of this question",
                "counter_perspective": "the opposing view has philosophical merit",
                "conclusion": "deeper analysis reveals a more nuanced truth",
                "philosophical_question": "what does this principle mean for human agency?",
                "historical_context": "similar dilemmas have shaped civilization",
                "concept_analysis": "the boundaries of this concept carefully",
            }
        
        # Add contextual information
        fragments["topic_context"] = topic
        
        return fragments
    
    def _compute_metadata(self, argument: str, memory_context: List[Dict]) -> Dict:
        """Compute metadata about the argument."""
        
        word_count = len(argument.split())
        
        # Check for evidence-based language (Scientist)
        evidence_keywords = ["research", "data", "study", "evidence", "shows", "demonstrates", "proves"]
        uses_evidence = any(kw in argument.lower() for kw in evidence_keywords)
        
        # Simple coherence score (0-1)
        # Based on presence of connectives and logical flow
        connectives = ["therefore", "thus", "hence", "moreover", "furthermore", "however", "while", "because"]
        coherence_score = min(1.0, sum(1 for c in connectives if c in argument.lower()) / 5)
        
        return {
            "word_count": word_count,
            "uses_evidence": uses_evidence,
            "coherence_score": round(coherence_score, 2),
            "length_valid": 20 <= word_count <= 200
        }