"""
Unit Tests for Debate System
Tests for turn control, memory management, validation, and integration
"""
import pytest
from coordinator_node import RoundsCoordinator, TurnOrderError
from memory_node import MemoryNode
from validation_node import ValidationNode
from agent_node import AgentNode


class TestRoundsCoordinator:
    """Test turn control and round sequencing."""
    
    def test_initialization(self):
        """Test coordinator initializes correctly."""
        coord = RoundsCoordinator()
        assert coord.current_round == 0
        assert coord.current_agent == "A"
        assert coord.agent_a_turns == 0
        assert coord.agent_b_turns == 0
        assert coord.is_complete == False
    
    def test_turn_validation_correct_agent(self):
        """Test validation passes for correct agent."""
        coord = RoundsCoordinator()
        coord.start()
        
        is_valid, msg = coord.validate_turn("A")
        assert is_valid == True
    
    def test_turn_validation_wrong_agent(self):
        """Test validation fails for wrong agent."""
        coord = RoundsCoordinator()
        coord.start()
        
        is_valid, msg = coord.validate_turn("B")
        assert is_valid == False
        assert "not Agent B's turn" in msg
    
    def test_turn_advancement(self):
        """Test proper turn advancement."""
        coord = RoundsCoordinator()
        coord.start()
        
        # Agent A's turn
        result = coord.next_turn("A", "test argument A")
        assert coord.agent_a_turns == 1
        assert coord.current_agent == "B"
        
        # Agent B's turn
        result = coord.next_turn("B", "test argument B")
        assert coord.agent_b_turns == 1
        assert coord.current_agent == "A"
    
    def test_eight_rounds_completion(self):
        """Test that debate ends after 8 rounds (16 total turns)."""
        coord = RoundsCoordinator()
        coord.start()
        
        # Alternate turns for 8 rounds
        for i in range(8):
            if i % 2 == 0:
                coord.next_turn("A", f"A argument {i}")
            else:
                coord.next_turn("B", f"B argument {i}")
        
        # After 16 turns (8 A + 8 B), should be incomplete
        assert coord.agent_a_turns == 8
        assert coord.agent_b_turns == 8
    
    def test_turn_limit_enforcement(self):
        """Test that agents can only speak 4 times."""
        coord = RoundsCoordinator()
        coord.start()
        
        # Have Agent A take all 4 turns
        coord.next_turn("A", "arg1")
        coord.next_turn("B", "arg1")
        coord.next_turn("A", "arg2")
        coord.next_turn("B", "arg2")
        coord.next_turn("A", "arg3")
        coord.next_turn("B", "arg3")
        coord.next_turn("A", "arg4")
        coord.next_turn("B", "arg4")
        
        # Now Agent A should be exhausted
        is_valid, msg = coord.validate_turn("A")
        assert is_valid == False
        assert "exhausted" in msg.lower()


class TestMemoryNode:
    """Test memory management and context slicing."""
    
    def test_memory_initialization(self):
        """Test memory initializes correctly."""
        mem = MemoryNode()
        result = mem.initialize("Test topic")
        
        assert mem.memory["topic"] == "Test topic"
        assert len(mem.memory["turns"]) == 0
        assert result["status"] == "initialized"
    
    def test_add_turn_to_memory(self):
        """Test adding arguments to memory."""
        mem = MemoryNode()
        mem.initialize("Test topic")
        
        mem.add_turn(1, "A", "First argument")
        assert len(mem.memory["turns"]) == 1
        assert mem.memory["turns"][0]["agent_id"] == "A"
        
        mem.add_turn(1, "B", "Second argument")
        assert len(mem.memory["turns"]) == 2
    
    def test_agent_context_slicing(self):
        """Test context provided to agents is limited."""
        mem = MemoryNode()
        mem.initialize("Test topic")
        
        # Add several turns
        for i in range(5):
            agent = "A" if i % 2 == 0 else "B"
            mem.add_turn(i+1, agent, f"Argument {i}")
        
        # Get context for Agent A
        context = mem.get_agent_context("A", 5)
        
        # Should have limited recent turns, not all turns
        assert len(context["recent_turns"]) <= mem.CONTEXT_WINDOW
        assert context["topic"] == "Test topic"
    
    def test_get_own_arguments(self):
        """Test retrieving agent's own prior arguments."""
        mem = MemoryNode()
        mem.initialize("Test topic")
        
        mem.add_turn(1, "A", "A's first arg")
        mem.add_turn(1, "B", "B's arg")
        mem.add_turn(2, "A", "A's second arg")
        
        own_args = mem.get_agent_own_arguments("A")
        assert len(own_args) == 2
        assert "A's first arg" in own_args
        assert "A's second arg" in own_args


class TestValidationNode:
    """Test argument validation."""
    
    def test_argument_too_short(self):
        """Test rejection of short arguments."""
        val = ValidationNode()
        
        is_valid, report = val.validate_argument(
            argument="Too short",
            agent_id="A",
            previous_own_args=[],
            all_previous_args=[],
            topic="Test topic",
            round_num=1
        )
        
        assert is_valid == False
        assert any("short" in err.lower() for err in report["errors"])
    
    def test_argument_acceptable_length(self):
        """Test acceptance of properly-sized arguments."""
        val = ValidationNode()
        
        arg = "This is a properly sized argument with enough words to pass validation checks"
        is_valid, report = val.validate_argument(
            argument=arg,
            agent_id="A",
            previous_own_args=[],
            all_previous_args=[],
            topic="Test topic",
            round_num=1
        )
        
        assert is_valid == True
    
    def test_repetition_detection(self):
        """Test detection of repeated arguments."""
        val = ValidationNode()
        
        arg1 = "This is my original argument with specific points about the topic"
        arg2 = "This is my original argument with specific points about the topic"  # Identical
        
        is_valid, report = val.validate_argument(
            argument=arg2,
            agent_id="A",
            previous_own_args=[arg1],
            all_previous_args=[arg1],
            topic="Test topic",
            round_num=2
        )
        
        assert is_valid == False
        assert any("repetition" in err.lower() for err in report["errors"])
    
    def test_valid_argument_with_no_prior(self):
        """Test first argument passes validation."""
        val = ValidationNode()
        
        arg = "This is my first argument with reasonable length and proper structure"
        is_valid, report = val.validate_argument(
            argument=arg,
            agent_id="A",
            previous_own_args=[],
            all_previous_args=[],
            topic="Test topic",
            round_num=1
        )
        
        assert is_valid == True or len(report["errors"]) == 0


class TestAgentNode:
    """Test agent argument generation."""
    
    def test_agent_initialization(self):
        """Test agent initializes with correct persona."""
        agent = AgentNode("A", "Test persona", llm_client=None, seed=42)
        
        assert agent.agent_id == "A"
        assert agent.persona_prompt == "Test persona"
        assert agent.seed == 42
    
    def test_agent_generates_argument(self):
        """Test agent generates arguments."""
        agent = AgentNode("A", "Test persona", llm_client=None, seed=42)
        
        result = agent.execute(
            topic="Test topic",
            round_num=1,
            memory_context=[],
            previous_arguments=[]
        )
        
        assert "argument" in result
        assert len(result["argument"]) > 0
        assert result["agent_id"] == "A"
        assert result["round"] == 1
    
    def test_agent_metadata_computation(self):
        """Test that metadata is computed correctly."""
        agent = AgentNode("A", "Test persona", llm_client=None)
        
        result = agent.execute(
            topic="Test topic",
            round_num=1,
            memory_context=[],
            previous_arguments=[]
        )
        
        metadata = result["metadata"]
        assert "word_count" in metadata
        assert "coherence_score" in metadata
        assert 0 <= metadata["coherence_score"] <= 1


# Integration tests
class TestIntegration:
    """Integration tests for full debate flow."""
    
    def test_full_debate_flow(self):
        """Test complete debate setup and flow."""
        coordinator = RoundsCoordinator()
        memory = MemoryNode()
        validator = ValidationNode()
        agent_a = AgentNode("A", "Scientist prompt", seed=42)
        agent_b = AgentNode("B", "Philosopher prompt", seed=42)
        
        topic = "Should artificial intelligence be regulated?"
        
        # Initialize
        coordinator.start()
        memory.initialize(topic)
        
        # Execute one full round
        # Agent A's turn
        context = memory.get_agent_context("A", 1)
        arg_a = agent_a.execute(topic, 1, context["recent_turns"], [])
        
        is_valid, val_result = validator.validate_argument(
            arg_a["argument"], "A", [], [], topic, 1
        )
        
        assert is_valid == True
        assert arg_a["argument"] is not None
        
        # Agent B's turn
        memory.add_turn(1, "A", arg_a["argument"], arg_a["metadata"])
        coordinator.next_turn("A", arg_a["argument"])
        
        context = memory.get_agent_context("B", 1)
        arg_b = agent_b.execute(topic, 1, context["recent_turns"], [])
        
        is_valid_b, _ = validator.validate_argument(
            arg_b["argument"], "B", [], [arg_a["argument"]], topic, 1
        )
        
        assert is_valid_b == True
        assert arg_b["argument"] is not None
        
        memory.add_turn(1, "B", arg_b["argument"], arg_b["metadata"])
        coordinator.next_turn("B", arg_b["argument"])
        
        # Verify state
        assert coordinator.agent_a_turns == 1
        assert coordinator.agent_b_turns == 1
        assert len(memory.memory["turns"]) == 2


if __name__ == "__main__":
    # Run tests with: pytest test_debate_system.py -v
    pytest.main([__file__, "-v"])