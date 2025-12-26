#!/usr/bin/env python3
"""
Multi-Agent Debate System - Main CLI Entry Point
Orchestrates the complete debate workflow using LangGraph-style nodes
"""
import argparse
import sys

# Import all nodes
from user_input_node import UserInputNode
from agent_node import AgentNode
from coordinator_node import RoundsCoordinator, TurnOrderError
from memory_node import MemoryNode
from validation_node import ValidationNode
from judge_node import JudgeNode
from logger_node import LoggerNode


class DebateOrchestrator:
    """Orchestrates the complete debate workflow."""

    def __init__(self, seed=None, log_path="./logs/"):
        """
        Initialize debate system.

        Args:
            seed: Optional random seed for deterministic behavior
            log_path: Path for log files
        """
        # Initialize all nodes
        self.user_input = UserInputNode()
        self.coordinator = RoundsCoordinator()
        self.memory = MemoryNode()
        self.validator = ValidationNode()
        self.logger = LoggerNode(log_path)
        self.judge = JudgeNode()
        self.seed = seed

        # Agent personas
        self.scientist_prompt = """
You are a Scientist in a structured debate. Your approach is:
- Evidence-based and data-driven
- Focused on empirical research and measurable outcomes
- Systematic and methodical in reasoning
- Acknowledge limitations and caveats
- Reference scientific consensus when relevant
"""

        self.philosopher_prompt = """
You are a Philosopher in a structured debate. Your approach is:
- Principle-based and conceptual
- Focused on deeper implications and ethical dimensions
- Examine arguments from multiple perspectives
- Consider long-term societal consequences
- Use logical reasoning and thought experiments
"""

        # Create agent nodes
        self.agent_a = AgentNode("A", self.scientist_prompt, llm_client=None, seed=seed)
        self.agent_b = AgentNode("B", self.philosopher_prompt, llm_client=None, seed=seed)

        self.topic = None

    def run(self, topic=None):
        """
        Execute complete debate workflow.

        Args:
            topic: Optional pre-provided topic (for testing)

        Returns:
            Final verdict dictionary
        """

        print("\n" + "=" * 70)
        print("🎭 MULTI-AGENT DEBATE SYSTEM - LangGraph Implementation")
        print("=" * 70)

        # ===== STEP 1: User Input =====
        print("\n[1/7] Capturing debate topic...")
        user_input_result = self.user_input.execute(topic)

        if not user_input_result["valid"]:
            print(f"❌ Invalid input: {user_input_result['errors']}")
            return None

        self.topic = user_input_result["topic"]
        self.logger.log_user_input(self.topic, True)
        print(f"✅ Topic accepted: '{self.topic}'")

        # ===== STEP 2: Initialize Coordinator & Memory =====
        print("\n[2/7] Initializing debate infrastructure...")
        coordinator_init = self.coordinator.start()
        self.logger.log_coordinator_state(coordinator_init)
        print(f"✅ {coordinator_init['message']}")

        self.memory.initialize(self.topic)
        print("✅ Memory initialized for debate")

        # ===== STEP 3: Start logging session =====
        log_file = self.logger.start_logging(self.topic)
        print(f"✅ Logging to: {log_file}")

        # ===== STEP 4: Main Debate Loop =====
        print("\n[3/7] Starting 8-round debate...\n")
        print("-" * 70)

        try:
            # 4 turns per agent → 8 turns total
            while (
                self.coordinator.agent_a_turns < 4
                or self.coordinator.agent_b_turns < 4
            ):
                current_round = self.coordinator.current_round + 1

                # Agent A's turn if still has turns left
                if self.coordinator.agent_a_turns < 4:
                    print(f"\n🔵 ROUND {current_round}/8 - Agent A's Turn (Scientist)")
                    self._execute_agent_turn("A", current_round)

                # Agent B's turn if still has turns left
                if self.coordinator.agent_b_turns < 4:
                    print(f"\n🔴 ROUND {current_round}/8 - Agent B's Turn (Philosopher)")
                    self._execute_agent_turn("B", current_round)

                # Update memory summary after both have spoken in this round
                self.memory.update_summary(current_round)

                # Stop if coordinator marks debate complete
                if self.coordinator.is_complete:
                    break

        except KeyboardInterrupt:
            print("\n\n❌ Debate interrupted by user")
            return None
        except TurnOrderError as e:
            print(f"\n❌ Turn order error: {e}")
            return None
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            return None

        print("\n" + "-" * 70)
        print("\n✅ All 8 rounds complete!")

        # ===== STEP 5: Judge's Verdict =====
        print("\n[4/7] Judge reviewing debate...")
        full_memory = self.memory.get_full_memory()
        verdict = self.judge.judge(self.topic, full_memory, "Debate complete")

        self.logger.log_final_verdict(verdict)

        # ===== STEP 6: Display Results =====
        print("\n[5/7] Generating final verdict...\n")
        self._display_verdict(verdict)

        # ===== STEP 7: Save Log & Finish =====
        print("\n[6/7] Saving debate log...")
        self.logger.log_session_end()
        saved_log = self.logger.save_log()

        print("\n[7/7] Debate complete!")
        print("\n" + "=" * 70)
        print("📊 DEBATE SUMMARY")
        print("=" * 70)
        print(f"Topic: {self.topic}")
        print("Duration: 8 rounds (4 per agent)")
        print(f"Winner: {verdict.get('winner_name', 'N/A')}")
        print(f"Log file: {saved_log}")
        print("=" * 70 + "\n")

        return verdict

    def _execute_agent_turn(self, agent_id: str, round_num: int):
        """Execute a single agent's turn."""

        # 1) Validate turn
        is_valid_turn, msg = self.coordinator.validate_turn(agent_id)
        if not is_valid_turn:
            raise TurnOrderError(msg)

        # 2) Get memory context
        context = self.memory.get_agent_context(agent_id, round_num)

        # 3) Generate argument
        agent = self.agent_a if agent_id == "A" else self.agent_b
        previous_own = self.memory.get_agent_own_arguments(agent_id)
        all_previous = self.memory.get_all_arguments()

        argument_result = agent.execute(
            topic=self.topic,
            round_num=round_num,
            memory_context=context.get("recent_turns", []),
            previous_arguments=previous_own
        )

        self.logger.log_agent_argument(
            agent_id,
            round_num,
            argument_result["argument"],
            argument_result["metadata"]
        )

        # 4) Validate argument
        is_valid, validation = self.validator.validate_argument(
            argument=argument_result["argument"],
            agent_id=agent_id,
            previous_own_args=previous_own,
            all_previous_args=all_previous,
            topic=self.topic,
            round_num=round_num
        )

        self.logger.log_validation(validation)

        # 5) Update memory
        self.memory.add_turn(
            round_num=round_num,
            agent_id=agent_id,
            argument=argument_result["argument"],
            metadata=argument_result["metadata"]
        )

        self.logger.log_memory_update(
            agent_id,
            round_num,
            argument_result["argument"]
        )

        # 6) Advance coordinator
        coordinator_result = self.coordinator.next_turn(
            agent_id,
            argument_result["argument"]
        )
        self.logger.log_coordinator_state(coordinator_result)

        # 7) Display argument + validation result
        agent_name = "Scientist" if agent_id == "A" else "Philosopher"
        print(f"\n💬 {agent_name}:")
        print(f"   {argument_result['argument']}")
        print(f"\n   📊 Metadata:")
        print(f"   - Word count: {argument_result['metadata']['word_count']}")
        print(f"   - Coherence: {argument_result['metadata']['coherence_score']}")
        print(f"   - References prior: {argument_result['references_prior']}")

        errors = validation.get("errors", [])
        warnings = validation.get("warnings", [])

        if errors:
            print(f"   ⚠️  Validation errors: {', '.join(errors)}")
        elif warnings:
            print(f"   ⚠️  Validation warnings: {', '.join(warnings)}")
        else:
            print("   ✅ Validation passed")

    def _display_verdict(self, verdict):
        """Display judge's final verdict."""

        print("🏛️  JUDGE'S VERDICT")
        print("-" * 70)
        print(f"\n🏆 WINNER: {verdict.get('winner_name', 'TIE').upper()}")

        print("\n📝 Justification:")
        print(verdict.get("justification", "N/A"))

        analysis = verdict.get("debate_analysis", {})
        print("\n📊 Scoring:")
        print(f"   Agent A (Scientist):  {analysis.get('agent_a_score', 0):.1f}/100")
        print(f"   Agent B (Philosopher): {analysis.get('agent_b_score', 0):.1f}/100")

        print("\n💪 Agent A Strengths:")
        for strength in analysis.get("agent_a_strengths", []):
            print(f"   • {strength}")

        print("\n💪 Agent B Strengths:")
        for strength in analysis.get("agent_b_strengths", []):
            print(f"   • {strength}")


def main():
    """CLI entry point."""

    parser = argparse.ArgumentParser(
        description="Multi-Agent Debate System using LangGraph",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_debate.py
  python run_debate.py --seed 42
  python run_debate.py --log-path ./my_logs/
  python run_debate.py --topic "Should AI be regulated?"
        """
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for deterministic runs"
    )

    parser.add_argument(
        "--log-path",
        type=str,
        default="./logs/",
        help="Directory for log files (default: ./logs/)"
    )

    parser.add_argument(
        "--topic",
        type=str,
        default=None,
        help="Debate topic (optional, will prompt if not provided)"
    )

    args = parser.parse_args()

    orchestrator = DebateOrchestrator(
        seed=args.seed,
        log_path=args.log_path
    )

    verdict = orchestrator.run(topic=args.topic)

    return 0 if verdict else 1


if __name__ == "__main__":
    sys.exit(main())
