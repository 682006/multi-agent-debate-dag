#!/usr/bin/env python3
"""
DAG Visualization - Generates Graphviz diagram of the debate workflow
"""
import os

def generate_dag():
    """Generate DAG diagram as Graphviz DOT."""
    
    dot_content = '''
digraph DebateDAG {
    rankdir=TB;
    node [shape=box, style=rounded, fontname="Arial"];
    edge [color="#2c3e50", arrowsize=1.5];
    
    // Define node styles
    node [fillcolor="#ecf0f1", style="rounded,filled"];
    input_node [label="UserInputNode\\n(Topic Input)", fillcolor="#3498db", fontcolor="white"];
    
    node [fillcolor="#2ecc71", fontcolor="white"];
    coordinator_init [label="RoundsCoordinator\\n(Initialize)"];
    memory_init [label="MemoryNode\\n(Initialize)"];
    logger_init [label="LoggerNode\\n(Start Session)"];
    
    node [fillcolor="#e74c3c", fontcolor="white"];
    agent_a [label="Agent A\\n(Scientist)"];
    agent_b [label="Agent B\\n(Philosopher)"];
    
    node [fillcolor="#f39c12", fontcolor="white"];
    validator [label="ValidationNode\\n(Check Quality)"];
    memory_update [label="MemoryNode\\n(Record Turn)"];
    
    node [fillcolor="#9b59b6", fontcolor="white"];
    judge [label="JudgeNode\\n(Final Verdict)"];
    
    node [fillcolor="#34495e", fontcolor="white"];
    logger_end [label="LoggerNode\\n(Save & Close)"];
    
    // Define subgraphs for rounds
    subgraph cluster_rounds {
        label="8-Round Debate Loop (4 per agent)";
        style=dashed;
        color="#34495e";
        fontcolor="#34495e";
        
        round_control [label="Round Counter\\n(1-8)", shape=diamond, fillcolor="#95a5a6", fontcolor="white"];
        turn_control [label="Turn Validator\\n(A↔B)", shape=diamond, fillcolor="#95a5a6", fontcolor="white"];
        memory_fetch [label="MemoryNode\\n(Get Context)", fillcolor="#2ecc71", fontcolor="white"];
        
        round_control -> turn_control;
        turn_control -> memory_fetch;
        memory_fetch -> agent_a;
        turn_control -> agent_b;
    }
    
    // Control flow
    input_node -> coordinator_init;
    coordinator_init -> memory_init;
    memory_init -> logger_init;
    logger_init -> round_control;
    
    // Round flow (simplified)
    memory_fetch -> agent_a;
    agent_a -> validator;
    validator -> memory_update;
    memory_update -> logger_init [style=dotted, label="Log each turn"];
    memory_update -> turn_control;
    
    memory_fetch -> agent_b;
    agent_b -> validator;
    
    // After 8 rounds
    turn_control -> judge [label="After round 8"];
    judge -> logger_end;
    logger_end -> output [label="Complete", fillcolor="#27ae60", fontcolor="white"];
    
    // Legend
    subgraph cluster_legend {
        label="Legend";
        style=dashed;
        leg1 [label="Input/Output", fillcolor="#3498db", fontcolor="white", shape=box];
        leg2 [label="Core Logic", fillcolor="#2ecc71", fontcolor="white", shape=box];
        leg3 [label="Agent Logic", fillcolor="#e74c3c", fontcolor="white", shape=box];
        leg4 [label="Validation", fillcolor="#f39c12", fontcolor="white", shape=box];
        leg5 [label="Judging", fillcolor="#9b59b6", fontcolor="white", shape=box];
        leg6 [label="Control Flow", shape=diamond, fillcolor="#95a5a6", fontcolor="white"];
    }
}
'''
    
    return dot_content


def generate_png():
    """Generate PNG from DOT (requires graphviz system installation)."""
    
    dot_content = generate_dag()
    
    # Write to temp file
    with open("temp_dag.dot", "w") as f:
        f.write(dot_content)
    
    # Try to generate PNG
    try:
        os.system("dot -Tpng temp_dag.dot -o dag.png")
        print("✅ DAG generated: dag.png")
        os.remove("temp_dag.dot")
        return "dag.png"
    except Exception as e:
        print(f"⚠️  Could not generate PNG (requires graphviz): {e}")
        print("💡 Install with: apt-get install graphviz (Linux) or brew install graphviz (macOS)")
        return None


def generate_svg():
    """Generate SVG from DOT."""
    
    dot_content = generate_dag()
    
    with open("temp_dag.dot", "w") as f:
        f.write(dot_content)
    
    try:
        os.system("dot -Tsvg temp_dag.dot -o dag.svg")
        print("✅ DAG generated: dag.svg")
        os.remove("temp_dag.dot")
        return "dag.svg"
    except Exception as e:
        print(f"⚠️  Could not generate SVG: {e}")
        return None


def generate_text_description():
    """Generate text description of the DAG."""
    
    description = """
DEBATE DAG - Node Structure and Flow
====================================

NODES:
======

1. UserInputNode
   - Purpose: Capture and validate debate topic
   - Input: User input via CLI
   - Output: Validated topic
   - Constraints: 10-500 characters, non-empty

2. RoundsCoordinator
   - Purpose: Enforce turn control and round sequencing
   - Manages: Current round, agent turns, alternation
   - Rules: 8 rounds max, 4 per agent, strict alternation

3. MemoryNode
   - Purpose: Maintain debate memory and context
   - Tracks: All arguments with metadata
   - Provides: Agent-specific context slices (last 3 turns)

4. Agent A & B
   - Purpose: Generate arguments with persona-driven behavior
   - Agent A: Scientist (evidence-based)
   - Agent B: Philosopher (principle-based)
   - Input: Topic + memory context
   - Output: Argument text + metadata

5. ValidationNode
   - Purpose: Validate arguments for quality
   - Checks:
     a) Repetition detection (cosine similarity > 0.75)
     b) Logical coherence (topic relevance > 0.6)
     c) Argument structure (presence of connectives)
     d) Contradiction detection

6. JudgeNode
   - Purpose: Final evaluation and winner declaration
   - Input: Complete memory + all arguments
   - Output: Winner + justification + analysis
   - Criteria: Argument quality, coherence, responsiveness

7. LoggerNode
   - Purpose: Persistent logging of all events
   - Format: JSON lines with timestamps
   - Logs: Node execution, state transitions, verdicts

EXECUTION FLOW:
===============

1. Input Phase
   - UserInputNode → Get topic
   
2. Initialization Phase
   - RoundsCoordinator.start()
   - MemoryNode.initialize()
   - LoggerNode.start_logging()

3. Main Loop (8 iterations)
   For each round (1-8):
     a) Round Check: Is round < 8?
     b) Agent A's Turn:
        - Validate turn (A's turn?)
        - Fetch memory context
        - Generate argument
        - Validate argument
        - Update memory
        - Log event
     c) Agent B's Turn: (same as A)
     d) Update round counter

4. Judging Phase
   - JudgeNode.judge()
   - Evaluate both agents
   - Determine winner
   - Generate justification

5. Logging Phase
   - LoggerNode.save_log()
   - Output to JSON file

CONSTRAINTS & RULES:
====================

Turn Control:
  - Strictly alternates: A → B → A → B ...
  - Agent can't speak out of turn
  - Each agent gets exactly 4 turns
  - Total 8 rounds (16 turns)

Argument Quality:
  - Length: 15-500 words
  - Must reference prior arguments
  - No verbatim repetition
  - Coherent structure

Memory Management:
  - Full memory accessible to judge
  - Agents see only last 3 turns
  - Prevents information overload

Validation Thresholds:
  - Repetition: similarity > 0.75 → reject
  - Coherence: topic relevance < 0.6 → warn
  - Length: < 15 words → reject
  - Length: > 500 words → reject
"""
    
    return description


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "text":
        # Print text description
        print(generate_text_description())
    else:
        # Try to generate PNG
        png_path = generate_png()
        if not png_path:
            print("\n" + generate_text_description())