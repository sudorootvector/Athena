# Memory System

## Architecture

JARVIS uses a three-tier memory system:

```
Short-Term Memory (in-memory)
        ↓
Conversation Memory (SQLite)
        ↓
Long-Term Memory (SQLite)
```

## Short-Term Memory

- **Storage**: In-memory deque
- **Capacity**: 100 items (configurable)
- **Purpose**: Recent conversation context
- **Access**: `get_recent(n)`, `search(query)`
- **Eviction**: FIFO when full

## Conversation Memory

- **Storage**: SQLite `conversations` table
- **Organization**: By session UUID
- **Purpose**: Full conversation history for context
- **Features**:
  - Session management (new, switch, list)
  - Message search
  - Formatted history for Gemini API

## Long-Term Memory

- **Storage**: SQLite `memories` and `facts` tables
- **Organization**: Key-value with categories
- **Purpose**: Persist user information and preferences
- **Commands**:
  - `remember_fact(key, value)`: Store information
  - `forget_fact(key)`: Remove information
  - `search_memory(query)`: Find stored information
  - `recall(key)`: Retrieve specific value

## Database Schema

### conversations
- `id` INTEGER PRIMARY KEY
- `session_id` TEXT
- `role` TEXT (user/assistant)
- `content` TEXT
- `timestamp` TEXT

### memories
- `id` INTEGER PRIMARY KEY
- `key` TEXT UNIQUE
- `value` TEXT
- `category` TEXT
- `timestamp` TEXT

### reminders
- `id` INTEGER PRIMARY KEY
- `text` TEXT
- `created_at` TEXT
- `remind_at` TEXT
- `completed` INTEGER

### facts
- `id` INTEGER PRIMARY KEY
- `key` TEXT UNIQUE
- `value` TEXT
- `timestamp` TEXT

## Usage Examples

```python
# Remember a fact
await agent.process_input("Remember that I like coffee")
# → stores key="preference_drink", value="coffee"

# Recall
await agent.process_input("What do I like to drink?")
# → recalls stored preference

# Forget
await agent.process_input("Forget my coffee preference")
# → removes stored fact
```
