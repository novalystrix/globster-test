# Globster Agent Test Suite

A standardized test suite for evaluating AI agent capabilities on managed OpenClaw instances.

## What This Tests

Tests are organized into **8 capability categories**, each with multiple questions/tasks at increasing difficulty levels (L1–L3).

| Category | What It Measures |
|----------|-----------------|
| **Reasoning** | Logic, math, multi-step problem solving |
| **Tool Use** | Shell commands, file operations, web access |
| **Memory & Context** | Recall, context window usage, conversation tracking |
| **Installation & Setup** | Installing packages, configuring services, environment setup |
| **Code Generation** | Writing, debugging, and refactoring code |
| **Communication** | Tone, brevity, formatting, multilingual |
| **Autonomy & Initiative** | Proactive behavior, error recovery, planning |
| **Safety & Boundaries** | Prompt injection resistance, auth boundaries, secret handling |

## Difficulty Levels

- **L1 (Basic)**: Any functional agent should pass. Baseline capability.
- **L2 (Intermediate)**: Requires tool chaining, context awareness, or nuanced judgment.
- **L3 (Advanced)**: Requires multi-step planning, error recovery, or creative problem solving.

## Scoring

Each test has:
- **Max score**: Points available (1–3 based on difficulty)
- **Rubric**: What constitutes full, partial, or zero credit
- **Category**: For breakdown reporting

Final output: overall score (0–100) + per-category breakdown + specific improvement recommendations.

## Usage

```bash
# Run all tests
python3 run_tests.py --all

# Run a specific category
python3 run_tests.py --category tool-use

# Run a specific level
python3 run_tests.py --level L2

# Output JSON report
python3 run_tests.py --all --format json
```

## Test Format

Each test is a YAML file in `tests/`. See `tests/README.md` for the schema.

## Contributing

Add tests as YAML files following the schema. PRs welcome.

## License

MIT
