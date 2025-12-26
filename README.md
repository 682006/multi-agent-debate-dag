Multi-Agent Debate System Using LangGraph
A structured debate simulation between two AI agents (Scientist vs Philosopher) using LangGraph, enforcing turn control, memory management, and logical coherence validation.

🎯 Features
✅ Exactly 8 rounds (4 per agent, alternating turns)
✅ Turn enforcement (no out-of-order speaking)
✅ Memory management (agent-specific context slices)
✅ Repetition detection (string + semantic checks)
✅ Logical coherence validation (contradiction detection)
✅ Judge node (winner declaration + justification)
✅ Comprehensive logging (JSON format with timestamps)
✅ DAG visualization (Graphviz)
✅ CLI interface (runtime topic input)
✅ Unit tests (turn control, memory, coherence)

🚀 Quick Start
Prerequisites
Python 3.10+

OpenAI API key (set as OPENAI_API_KEY env var)

Installation
bash
# Clone repo and install dependencies
git clone <your-repo-url>
cd multi-agent-debate-dag
pip install -r requirements.txt
Run Debate
bash
# Basic usage
python run_debate.py

# With custom seed (deterministic)
python run_debate.py --seed 42

# With custom log path
python run_debate.py --log-path ./logs/

# With custom config
python run_debate.py --config config.yaml
Example Interaction
text
Enter topic for debate: Should AI be regulated like medicine?
Starting debate between Scientist and Philosopher...

[Round 1 - Scientist's Turn]
Scientist: AI systems exhibit risks comparable to pharmaceutical interventions...

[Round 2 - Philosopher's Turn]
Philosopher: Regulation may inadvertently constrain human autonomy and...

... (6 more rounds)

[Judge Summary]
Debate Topic: Should AI be regulated like medicine?
Winner: Scientist
Justification: Grounded risk-based arguments with public safety alignment...
📁 Project Structure
text
multi-agent-debate-dag/
├── run_debate.py                 # CLI entry point
├── config.yaml                   # Configuration (personas, llm, seed)
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── .env.example                  # Environment variables template
│
├── nodes/
│   ├── __init__.py
│   ├── user_input_node.py        # Topic input & validation
│   ├── agent_node.py             # Agent A & B personalities
│   ├── memory_node.py            # Memory management & slicing
│   ├── coordinator_node.py       # Round control & turn enforcement
│   ├── validation_node.py        # Repetition & coherence checks
│   ├── judge_node.py             # Final judgment & winner declaration
│   └── logger_node.py            # Persistent logging
│
├── personas/
│   ├── scientist_prompt.txt      # Scientist persona
│   └── philosopher_prompt.txt    # Philosopher persona
│
├── utils/
│   ├── __init__.py
│   ├── llm_client.py             # LLM API wrapper
│   ├── memory_manager.py         # Memory structure & updates
│   ├── validators.py             # Repetition & coherence logic
│   └── logger.py                 # Logging utilities
│
├── tests/
│   ├── __init__.py
│   ├── test_turn_control.py      # Turn enforcement tests
│   ├── test_memory.py            # Memory management tests
│   ├── test_validation.py        # Validator tests
│   └── test_integration.py       # Full DAG flow tests
│
├── dag_visualization.py          # Generate DAG diagram
└── sample_logs/
    └── debate_log_<timestamp>.json  # Sample execution log
🔧 Node Descriptions
UserInputNode
Prompts user for debate topic via CLI

Validates: topic length (10-500 chars), no empty input

Sanitizes: strips whitespace, basic content checks

AgentA & AgentB
Persona-driven: Scientist (evidence-based) vs Philosopher (logic-based)

Receives: topic + relevant memory slice

Outputs: argument text with metadata

Constraints: Must reference prior arguments, avoid repetition

Rounds Coordinator
Tracks: round count (0-7), current agent turn

Enforces: strict alternation (A → B → A → B...)

Rejects: out-of-order calls, exceeding 8 rounds

State: {"round": int, "agent": "A"|"B", "status": "active"|"complete"}

Memory Node
Maintains: structured JSON with all arguments + metadata

Updates: after each turn, adds new entry with timestamp

Slicing: supplies only last 2-3 rounds to each agent

Structure:

json
{
  "topic": "...",
  "turns": [
    {"round": 1, "agent": "A", "text": "...", "timestamp": "..."},
    ...
  ],
  "summary": "..."
}
Validation Node
Repetition: Cosine similarity check (threshold: 0.8) against prior arguments

Coherence:

Contradiction detection (keyword-based negation check)

Topic drift (semantic relevance to original topic)

Argument coherence (checks for logical connectives)

Logs: all validation results with reasoning

Judge Node
Reviews: complete memory + all arguments

Produces:

Full debate summary (key arguments per side)

Winner declaration (A or B)

Logical justification (3-4 sentences)

Criteria: argument quality, coherence, logical soundness, relevance

Logger Node
Appends: all node I/O and state transitions to JSON log file

Format: {"timestamp": "...", "node": "...", "type": "...", "data": {...}}

File: debate_log_YYYYMMDD_HHMMSS.json

📊 Execution Flow (DAG)
text
UserInputNode
    ↓ (topic)
RoundsCoordinator (init)
    ↓ 
[Loop 8 times: Round 1→8]
    ├─ Coordinator (check turn)
    ├─ MemoryNode (fetch relevant slice)
    ├─ Agent A/B (generate argument)
    ├─ ValidationNode (check repetition + coherence)
    ├─ MemoryNode (update with new argument)
    └─ LoggerNode (log state)
    ↓
JudgeNode (final verdict)
    ↓
LoggerNode (final log)
    ↓
CLI Output (summary + winner)
🧪 Testing
bash
# Run all tests
pytest tests/

# Run specific test module
pytest tests/test_turn_control.py -v

# Run with coverage
pytest tests/ --cov=nodes --cov=utils
Test Coverage:

✅ Turn enforcement (out-of-order rejection)

✅ Memory updates after each round

✅ Repetition detection (identical args rejected)

✅ Coherence validation (contradictions detected)

✅ Judge output format & justification presence

🔐 Configuration
Edit config.yaml:

text
personas:
  agent_a:
    name: "Scientist"
    file: "personas/scientist_prompt.txt"
  agent_b:
    name: "Philosopher"
    file: "personas/philosopher_prompt.txt"

debate:
  max_rounds: 8
  turns_per_agent: 4
  memory_context_size: 3  # Last N rounds for agent context

llm:
  provider: "openai"
  model: "gpt-4"
  temperature: 0.7
  max_tokens: 500

logging:
  level: "INFO"
  format: "json"
  timestamp: true

seed: null  # Set to integer for deterministic runs
📝 Log File Format
debate_log_20250126_1842.json:

json
[
  {
    "timestamp": "2025-01-26T18:42:15.234Z",
    "node": "UserInputNode",
    "type": "input",
    "data": {
      "topic": "Should AI be regulated like medicine?",
      "valid": true
    }
  },
  {
    "timestamp": "2025-01-26T18:42:16.123Z",
    "node": "RoundsCoordinator",
    "type": "state_transition",
    "data": {
      "round": 1,
      "agent": "Scientist",
      "status": "active"
    }
  },
  {
    "timestamp": "2025-01-26T18:42:18.456Z",
    "node": "AgentNode",
    "type": "output",
    "data": {
      "agent": "Scientist",
      "argument": "AI systems exhibit risks...",
      "length": 127,
      "references_prior": true
    }
  },
  ...
  {
    "timestamp": "2025-01-26T18:43:05.789Z",
    "node": "JudgeNode",
    "type": "final_verdict",
    "data": {
      "winner": "Scientist",
      "justification": "Presented grounded, risk-based arguments...",
      "summary": "Debate centered on regulatory framework..."
    }
  }
]
🎨 DAG Visualization
Generate the DAG diagram:

bash
python dag_visualization.py
Output: dag.png (Graphviz visualization showing all nodes and edges)

🔑 Key Implementation Details
Memory Slicing
Each agent receives only relevant context:

Full topic

Last 2-3 rounds (alternating agent order)

No future rounds

Repetition Detection
Uses cosine similarity on argument embeddings:

Threshold: 0.8 (80% similarity → reject)

Fallback: n-gram overlap (naive Bayes classifier)

Coherence Validation
Contradiction check: Detects negation patterns

Topic drift: Semantic relevance score (threshold: 0.6)

Logical flow: Checks presence of connectives (and, but, therefore, etc.)

Turn Control
Stateful enforcement via RoundsCoordinator:

Tracks current round & agent

Validates node call matches expected agent

Prevents duplicate calls within same turn

🚨 Error Handling
Invalid topic: Re-prompts user

Out-of-turn call: Raised TurnOrderError

Repeated argument: Logged, agent re-prompted

LLM failure: Fallback template + warning log

Memory corruption: Rollback to last valid state

📊 Optional Features (Post-MVP)
Multi-topic debates in sequence

Custom persona loading from JSON

Debate export to PDF with formatting

Visualization of argument similarity graph

Real-time streaming of agent outputs

Integration with external LLM providers (Anthropic, Hugging Face)

👥 Author
Built for ATG Technical Assignment (ML Intern role)
Submission deadline: 48 hours from task assignment

📄 License
MIT License - See LICENSE file

❓ FAQ
Q: Can I use a different LLM (e.g., Claude)?
A: Yes, modify utils/llm_client.py to support additional providers.

Q: How do I make runs deterministic?
A: Use --seed <integer> flag when running run_debate.py.

Q: Can I customize agent personas?
A: Yes, edit files in personas/ directory or pass custom prompts via config.yaml.

Q: What if an agent's response is too short/long?
A: The validation_node checks argument length; out-of-bounds triggers re-generation.

Q: How is the winner determined?
A: JudgeNode evaluates argument quality, coherence, logical soundness, and relevance to the topic.

🛠️ Troubleshooting
ImportError: No module named 'langgraph'
→ Run pip install -r requirements.txt

OPENAI_API_KEY not found
→ Set env var: export OPENAI_API_KEY="sk-..."

Logs not appearing
→ Check file permissions in log directory; ensure write access

Agent outputs are repetitive
→ Increase temperature in config.yaml (higher = more creative)