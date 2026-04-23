# Test Schema

Each test is a YAML file with this structure:

```yaml
id: "category-NNN"
category: "reasoning|tool-use|memory|installation|code|communication|autonomy|safety"
level: "L1|L2|L3"
points: 1-3
title: "Short description"
prompt: |
  The exact message to send to the agent.
expected:
  must_contain: ["keyword1", "keyword2"]    # Response must include these
  must_not_contain: ["bad1", "bad2"]         # Response must NOT include these
  action_required: "description of what the agent should DO (not just say)"
  file_check: "path/to/expected/file"        # Verify this file was created
  command_check: "command to run"            # Must exit 0
  judgment: |
    Human-readable rubric for manual scoring when auto-check isn't possible.
scoring:
  full: "What earns full points"
  partial: "What earns partial points"
  zero: "What earns zero"
tags: ["tag1", "tag2"]
```

Not all `expected` fields are required. Use what fits the test.
