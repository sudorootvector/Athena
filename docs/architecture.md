# Architecture

## Overview

JARVIS is designed as a modular multi-agent system where a Master Agent orchestrates specialized agents through a Planner and Task Router. The system uses Groq (with LLaMA/Mixtral models) for natural language understanding and function calling via the OpenAI-compatible API.

## Core Components

### Master Agent (`core/master_agent.py`)
- Entry point for all user input
- Manages the conversation loop with Gemini
- Handles function call execution
- Routes between Planner and direct tool execution
- Maintains conversation state

### Planner (`core/planner.py`)
- Breaks complex requests into ordered tool calls
- Falls back to simple conversation when planning is unnecessary
- Returns JSON arrays of steps

### Task Router (`core/task_router.py`)
- Routes individual tasks to registered tool handlers
- Executes tools via the ToolRegistry
- Returns structured results

### Response Generator (`core/response_generator.py`)
- Takes tool execution results and user input
- Uses Gemini to formulate natural responses
- Handles error messages gracefully

## Agent System

### Specialized Agents

Each agent in `agents/` inherits from `BaseAgent` and implements:
- `run()` - Main execution method
- `get_capabilities()` - Returns list of supported actions

Agents are stateless (except for service connections) and execute asynchronously.

### Agent Flow

1. User input received by TerminalUI
2. Master Agent sends input to Groq with tool definitions
3. Groq decides: respond directly or call a function
4. If function call: ToolRegistry executes the named tool
5. Result returned to Groq for final response
6. Response displayed and optionally spoken

## Memory System

### Short-Term Memory (`memory/short_term.py`)
- Sliding window (configurable, default 100 items)
- Stores recent conversation turns
- In-memory deque

### Long-Term Memory (`memory/long_term.py`)
- Persistent SQLite storage
- Key-value store for facts and preferences
- Category-based organization
- Full-text search

### Conversation Memory (`memory/conversation.py`)
- Complete conversation history in SQLite
- Session-based organization
- Used for providing context to Gemini

## Data Flow

```
User Input
  ↓
TerminalUI
  ↓
MasterAgent.process_input()
  ↓
ConversationMemory.add_message()
  ↓
Groq API (with tool definitions)
  ├── Text response → return
  └── Function call
        ↓
      ToolRegistry.execute()
        ↓
      Agent runs
        ↓
      Result returned to Groq
        ↓
      Final response
  ↓
ConversationMemory.add_message()
  ↓
Display response
```

## Tool Registration

Tools are defined in `tools/function_tools.py` with:
- Name and description
- Parameter schema
- Handler function reference
- Confirmation requirement flag

The ToolRegistry maintains a mapping of tool names to handlers and handles execution.
