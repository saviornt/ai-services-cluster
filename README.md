# AI Services Container Group (WIP - Do Not Use - Still in early development)

A modular, self-hosted AI orchestration stack designed for local-first workflows, agentic automation, and multimodal capabilities (LLM, image generation, TTS, tools). This system is built around a clean separation of concerns and is intended to scale from a single developer machine to a distributed environment.

---

## Overview

The `ai-services` container group provides:

* Local LLM inference (via Ollama)
* Agent-based orchestration (tool use, planning, execution)
* UI-driven interaction (no direct container/bash usage required)
* Persistent and ephemeral memory layers
* Modular service integration (image generation, TTS, etc.)
* Extensible tool ecosystem via MCP

This is effectively a **self-hosted AI platform** that can act as:

* A Copilot-style coding assistant
* A multimodal AI workstation
* An automation engine
* A foundation for more advanced agent systems

---

## Architecture

### High-Level Diagram of Orchestration

```text
Web UI
   ↓
Backend Services
   ↓
GPU Scheduler (NEW CRITICAL LAYER)
   ↓
Ollama / ComfyUI / Piper
```

### Docker Container Groups Structures

```text
ai-services/
├── backend-services   # Backend core orchestration layer (brain) {renamed from "agent-api" to "backend-services"}
├── web-ui             # Frontend interface (chat + control panel)
├── ollama             # Local LLM runtime
├── mcp-tools          # Tool servers (filesystem, web, etc.)
├── comfyui            # Image generation (existing)
├── piper-tts          # Text-to-speech (existing)
```

```text
local-databases/
├── mongodb            # Long-term memory (persistent)
├── redis              # Short-term memory (fast cache)
```

---

## Core Concepts

### 1. Separation of Concerns

| Layer    | Responsibility                        |
| -------- | ------------------------------------- |
| LLM      | Reasoning / text generation           |
| Agent    | Decision-making / tool orchestration  |
| Tools    | Execution (filesystem, APIs, etc.)    |
| Services | Specialized capabilities (image, TTS) |
| UI       | User interaction                      |
| Memory   | State persistence                     |

---

### 2. Agent Loop (ReAct-style)

The system operates on a continuous loop:

```text
User Input
   ↓
Agent (prompt + tools)
   ↓
LLM (via Ollama)
   ↓
Tool Decision?
   ├── Yes → Execute Tool → Return Result → Loop
   └── No  → Final Response → Return to User
```

---

### 3. Tooling via MCP

Tools are exposed through the Model Context Protocol (MCP), enabling:

* Standardized tool schemas
* Easy extensibility
* Cross-service interoperability

Examples:

* Filesystem access
* Terminal execution
* Web search
* Code analysis

---

## Services

### Ollama (LLM Runtime)

* Hosts local models (e.g., llama3, deepseek-coder)
* Stateless inference layer
* Exposes HTTP API

---

### Backend Services (Core Brain)

* Implements the agent loop
* Manages sessions and memory
* Routes tool calls
* Integrates all services

Suggested stack:

* FastAPI (Python) or Express (Node.js)

Key features:

* Tool registry system
* OpenAI-compatible API (optional but recommended)
* Streaming responses

---

### Web UI (Frontend Orchestration)

Provides a user-friendly interface to interact with the system.

#### Features

* Chat interface (Copilot-style)
* Tool execution visualization
* Session/history viewer
* Model selection
* Service status dashboard
* File explorer (optional)
* Prompt templates
* Model training and fine-tuning interface

#### Suggested stack

* React / Next.js
* TailwindCSS
* WebSocket or SSE for streaming

#### UX Goals

* No direct Docker/container interaction required
* Transparent tool usage (see what the agent is doing)
* Fast, responsive interaction

---

### MCP Tools

A collection of tool servers providing capabilities such as:

* File system operations
* Terminal command execution
* Web search (via external APIs)
* Image processing
* Code parsing

Each tool should:

* Be small and focused
* Have a clear schema
* Return structured results

---

### ComfyUI (Image Generation)

* Node-based image generation system
* Used as a callable tool by the agent

---

### Piper TTS

* Local text-to-speech engine
* Converts agent responses into audio

---

### MongoDB (Long-Term Memory)

Stores:

* Conversation history
* Task history
* Persistent context
* User preferences

Use cases:

* Resume sessions
* Context-aware interactions
* Knowledge accumulation

---

### Redis (Short-Term Memory)

Stores:

* Active session state
* Tool results cache
* Temporary context

Use cases:

* Fast access during agent loops
* Reducing redundant tool calls

---

## Docker Setup

### Example `docker-compose.yml`

```yaml
version: "3.9"

services:
  ollama:
    image: ollama/ollama
    volumes:
      - ollama_data:/root/.ollama
    ports:
      - "11434:11434"

  backend-services:
    build: ./backend-services
    ports:
      - "3001:3000"
    depends_on:
      - ollama
      - mongodb
      - redis

  web-ui:
    build: ./web-ui
    ports:
      - "3000:3000"
    depends_on:
      - backend-services

  mcp-tools:
    build: ./mcp-tools

  comfyui:
    image: your-comfyui-image

  piper:
    image: your-piper-image

  mongodb:
    image: mongo:latest
    volumes:
      - mongo_data:/data/db

  redis:
    image: redis:latest

volumes:
  ollama_data:
  mongo_data:
```

---

## API Design

### Agent Endpoint

```text
POST /chat
```

Request:

```json
{
  "message": "Your prompt here",
  "session_id": "optional"
}
```

Response (streamed preferred):

```json
{
  "response": "Final answer",
  "tools_used": [...]
}
```

---

### Optional OpenAI-Compatible Endpoint

```text
POST /v1/chat/completions
```

Allows integration with:

* VS Code extensions
* Third-party tools
* Future UI systems

---

## Tool Schema Example

```json
{
  "name": "read_file",
  "description": "Read contents of a file",
  "parameters": {
    "path": "string"
  }
}
```

---

## Development Guidelines

### Keep It Simple First

Start with:

* Basic agent loop
* 2–3 tools
* Minimal UI

Then expand.

---

### Avoid Overengineering

Do NOT:

* Add unnecessary frameworks
* Combine responsibilities across services
* Overcomplicate tool schemas

---

### Logging & Observability

Highly recommended:

* Log every tool call
* Log model responses
* Track latency per step

This is critical for debugging agent behavior.

---

## Security Considerations

* Sandbox terminal execution
* Restrict filesystem access
* Validate all tool inputs
* Use API keys for external services
* Isolate containers properly

---

## Future Enhancements

* Multi-agent collaboration
* Distributed workloads
* GPU scheduling
* Voice interaction loop (TTS + STT)
* Unreal Engine integration (for your game workflows)
* Plugin/tool marketplace

---

## Use Cases

* AI-assisted coding
* Game development pipelines
* Content generation (text, image, voice)
* Automation workflows
* Personal AI assistant

---

## Contributing

If publishing to GitHub:

* Keep services modular
* Document each container clearly
* Provide example configs
* Include sample tools
* Add setup scripts

---

## Philosophy

This project is built on:

* Local-first AI
* Modularity over monoliths
* Transparency over abstraction
* Control over convenience

---

## Final Notes

This system is not a “plug-and-play AI assistant.”

It is a **foundation for building one**—with full control over:

* Behavior
* Capabilities
* Data
* Infrastructure

Start small. Expand intentionally. Keep the architecture clean.

---
