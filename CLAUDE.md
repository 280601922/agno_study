# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **AgnoOS multi-agent workflow system** that demonstrates the integration of Agno 2.0's runtime environment with a three-stage pipeline:

1. **Prompt Agent** - Refines user objectives into detailed prompts
2. **Solution Agent** - Generates comprehensive solutions based on refined prompts
3. **Image Agent** - Creates images using CogView-4 based on the workflow context

The system uses **AgentOS** (Agno 2.0 runtime) which provides a local development server that connects to the Agno Control Plane web interface.

## UV-Based Development Commands

This project uses **uv** exclusively for dependency management and script execution:

### Environment Setup
```bash
uv sync                    # Install dependencies and create virtual environment
uv lock && uv sync         # Update dependencies and sync environment
```

### Running the Application
```bash
uv run python main.py      # Start AgentOS server (default: localhost:7777)
```

### Development Tools
```bash
uv run pytest              # Run all tests
uv run pytest tests/test_workflow.py  # Run specific test file
uv run ruff check          # Lint code
uv run ruff format         # Format code
uv run mypy                # Type checking
```

### Testing with Coverage
```bash
uv run pytest --cov=agno_study  # Run tests with coverage report
```

## Architecture Overview

### Core Components

- **AgentOS Instance** (`src/agno_study/agentos/os_app.py`): Main application factory that creates and serves the AgnoOS instance
- **Multi-Stage Workflow** (`src/agno_study/workflows/multi_stage_workflow.py`): Orchestrates the three-agent pipeline
- **Agent Builders** (`src/agno_study/agents/`): Factory functions for creating specialized agents
- **Service Layer** (`src/agno_study/services/`): Business logic abstraction over agent interactions
- **Client Layer** (`src/agno_study/clients/`): API clients for external services (LLM and image generation)

### Workflow Pattern

The system implements both:
1. **Composite Pattern**: Direct orchestration with `MultiStageWorkflow` class
2. **Agno Workflow**: Native Agno workflow wrapper for AgentOS integration

### Configuration System

Settings are managed through `src/agno_study/config/settings.py` with:
- Environment variable loading from `.env` file
- Custom parsing functions with Chinese error messages
- Configuration classes for different components (LLM, Image Generation, OS)
- Cached settings using `lru_cache`

## Key Dependencies

- **agno>=2.1.1** - Core Agno framework and AgentOS runtime
- **fastapi[standard]** - Web framework (used by AgentOS)
- **zai-sdk>=0.0.4** - ZhipuAI SDK for CogView-4 image generation
- **pydantic-settings** - Configuration management
- **httpx** - HTTP client for API calls

## External APIs

The system integrates with two external services:

1. **SiliconFlow API** (`SILICON_API_*`): Provides LLM capabilities using Qwen/Qwen3-8B model
2. **CogView-4 API** (`PIC_GENERATE_MODEL_*`): Image generation via ZhipuAI service

## Development Patterns

### Agent Building Pattern
```python
def build_<agent_type>_agent(settings: Settings) -> Agent:
    model = build_llm_model(settings.<agent_type>_config, api_key=settings.silicon_api_key)
    return Agent(
        id="<agent-id>",
        name="<Agent Name>",
        model=model,
        instructions=[...],
        expected_output="<output description>"
    )
```

### Service Pattern
Services abstract agent interactions and provide clean interfaces for workflow orchestration.

### Testing Pattern
Uses stubbed dependencies for unit testing, avoiding external API calls while maintaining workflow logic validation.

## Configuration Requirements

The `.env` file must contain:
- `SILICON_API_BASE_URL`, `SILICON_API_KEY`, `SILICON_API_MODEL` - LLM configuration
- `PIC_GENERATE_MODEL_API_URL`, `PIC_GENERATE_MODEL_API_KEY`, `PIC_GENERATE_MODEL_ID` - Image generation
- `OS_SECURITY_KEY` - AgentOS security (minimum 10 characters)
- `DEFAULT_AGENT_OS_PORT` - Server port (default: 7777)

## AgentOS Integration Notes

- The application runs locally on port 7777 by default
- Connect to the Agno Control Plane web interface to interact with agents
- The OS_SECURITY_KEY must be exported as environment variable when starting
- AgentOS provides automatic API endpoints for all registered agents and workflows

## Common Issues

1. **Port Conflicts**: Change `DEFAULT_AGENT_OS_PORT` if 7777 is occupied
2. **API Key Errors**: Ensure all required API keys are present in `.env`
3. **Image Generation**: CogView-4 returns URLs that need to be downloaded separately
4. **AgentOS Connection**: Verify OS_SECURITY_KEY is properly exported before starting