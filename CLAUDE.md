# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AutoCAD MCP Server is a Model Context Protocol server that enables AI agents to automate AutoCAD through Python. It provides a self-healing system with runtime validation, automatic recovery, and both direct COM API and command-line interfaces.

**Key Technologies:**
- Python 3.8+
- FastMCP (MCP server framework)
- pyautocad (AutoCAD COM automation)
- Windows-only (AutoCAD COM requirement)

## Development Commands

### Environment Setup

```bash
# Install dependencies (preferred)
uv sync

# Or with pip
pip install -r requirements.txt
```

### Running the Server

```bash
# Start MCP server
uv run python server.py

# Or with python directly
python server.py
```

### Testing

```bash
# Run component tests
python test_components.py

# Run real AutoCAD integration tests (requires AutoCAD running)
python test_real_autocad.py

# Run specific test file
python test_<name>.py
```

### Code Quality

```bash
# Format code
black server.py src/

# Sort imports
isort server.py src/

# Lint
ruff check server.py src/

# Type check
mypy server.py src/
```

## Architecture

### Three-Layer Design

```
FastMCP Server (server.py)
    ↓
┌─────────────────┬──────────────────┬─────────────────────┐
│ AutoCAD Adapter │ Command Builder  │ Runtime Controller  │
│ (High-level API)│ (Type-safe cmds) │ (Self-healing)      │
└─────────────────┴──────────────────┴─────────────────────┘
    ↓
AutoCAD COM API
```

### Core Components

**1. Runtime Controller (`src/runtime_controller.py`)**
- Self-healing execution with automatic recovery
- Entity count validation (verifies drawing changes)
- Retry logic (up to 3 attempts with recovery between)
- State management (IDLE, BUSY, WAITING_INPUT)
- Comprehensive statistics tracking

**2. AutoCAD Adapter (`src/autocad_adapter.py`)**
- **Direct COM API methods** (PREFERRED - no command line, no hanging):
  - `draw_line()`, `draw_polyline()`, `draw_rectangle()`
  - `draw_circle()`, `draw_arc()`, `draw_ellipse()`
  - `draw_text()`, `draw_mtext()`
  - `insert_block()`
- **Command-based methods** (when COM API insufficient):
  - `draw_polyline_command()`, `trim_objects()`, `extend_objects()`
- **Utility methods**: `undo()`, `redraw()`, `zoom_extents()`, `set_layer()`, `create_layer()`

**3. Command Builder (`src/command_builder.py`)**
- Type-safe builders that guarantee complete command sequences
- All builders return fully-terminated strings (with newlines)
- Prevents "dangling commands" that cause AutoCAD to hang
- Functions: `build_text_command()`, `build_line_command()`, `build_circle_command()`, etc.

**4. Intent System (`src/intent.py`, `src/intent_planner.py`)**
- Natural language to AutoCAD command translation
- Multi-step plan generation for complex drawings
- Intent parsing and validation

**5. Safety Validator (`src/safety_validator.py`)**
- Pre-execution validation of commands
- Boundary checking and constraint enforcement

**6. MEP Modules (`src/mep_*.py`)**
- Specialized tools for MEP (Mechanical, Electrical, Plumbing) drawings
- HVAC, electrical, fire protection, dimensions, routing

### Execution Pipeline

```
1. ensure_idle() → Check AutoCAD ready
2. save_entity_baseline() → Record current entity count
3. send_command() → Execute command
4. wait_for_completion() → Wait with timeout
5. validate() → Verify entity count increased & AutoCAD idle
6. if fail → recover() [ESC + newline] → sleep(0.3) → retry (up to 3x)
```

## Critical Patterns

### Always Prefer Direct COM API

**DO THIS:**
```python
# Direct COM API - no command line, no hanging possible
adapter.draw_text("Hello", 10, 10, height=2.5)
adapter.draw_line(0, 0, 10, 10)
adapter.draw_circle(5, 5, radius=3)
```

**NOT THIS:**
```python
# Command line - can hang if incomplete
send_command("TEXT")  # AutoCAD waits forever for parameters
```

### Complete Command Sequences

When command line is necessary, always provide ALL parameters:

```python
# WRONG - dangling command
send_raw_command("TEXT")  # Hangs waiting for input

# RIGHT - complete sequence
controller.execute_with_params(
    base_command="TEXT",
    params=["10,10", "2.5", "0", "Hello World"]
)
```

### Error Recovery

The system automatically recovers from hanging commands:

```python
# Check status
status = controller.get_status()
if status['state'] == 'WAITING_INPUT':
    # Automatic recovery via ESC
    controller.recover()
```

## Common Tasks

### Adding a New Drawing Tool

1. **Prefer Direct COM API** - Add method to `AutoCADAdapter`:
```python
def draw_new_shape(self, x: float, y: float, ...) -> str:
    """Draw using direct COM API."""
    try:
        # Use self.acad.model.Add* methods
        entity = self.acad.model.AddCircle(...)
        return f"Drew shape at ({x}, {y})"
    except Exception as e:
        return f"Error: {str(e)}"
```

2. **If command line needed** - Add builder to `command_builder.py`:
```python
def build_new_command(param1: str, param2: str) -> str:
    """Build complete command with all parameters."""
    return f"COMMAND\n{param1}\n{param2}\n"
```

3. **Expose via MCP** - Add tool to `server.py`:
```python
@mcp.tool(name="draw_new_shape", description="...")
def draw_new_shape(x: float, y: float) -> str:
    result = _adapter.draw_new_shape(x, y)
    _adapter.zoom_extents()  # Always zoom after drawing
    return result
```

### Testing New Features

1. Write unit test in `test_components.py`
2. Write integration test in `test_<feature>.py`
3. Manually test with AutoCAD running
4. Verify entity count increases correctly
5. Check logs for errors or warnings

### Debugging Hanging Commands

1. Check AutoCAD state: `controller.get_status()`
2. Review logs for timeout messages
3. Verify command is complete (has all parameters + newlines)
4. Try direct COM API instead of command line
5. Use `controller.recover()` to cancel stuck command

## File Organization

```
autocad-mcp-server/
├── server.py                    # FastMCP server with @mcp.tool() decorators
├── requirements.txt             # Python dependencies
├── pyproject.toml              # Project metadata and build config
├── src/
│   ├── __init__.py             # Package exports
│   ├── runtime_controller.py   # Self-healing execution engine
│   ├── command_builder.py      # Type-safe command builders
│   ├── autocad_adapter.py      # High-level drawing API
│   ├── intent.py               # Natural language parsing
│   ├── intent_planner.py       # Multi-step plan generation
│   ├── safety_validator.py     # Pre-execution validation
│   ├── block_library.py        # Block management
│   ├── routing_engine.py       # Path routing for MEP
│   ├── mep_*.py                # MEP-specific modules
│   └── pre_draw_validator.py   # Drawing validation
├── test_*.py                   # Test files (many variations)
├── ARCHITECTURE.md             # Detailed architecture docs
├── COMMAND_GUIDE.md            # Command execution guide
├── SETUP_GUIDE.md              # Setup instructions
└── readme.md                   # Project overview
```

## Important Constraints

### Windows-Only
- AutoCAD COM interface only available on Windows
- Use `pyautocad` which wraps `win32com`

### AutoCAD Must Be Running
- Server requires active AutoCAD instance
- Check with: `tasklist | findstr acad`
- COM interface must be registered: `regsvr32 acad.exe`

### Command Line Risks
- Incomplete commands cause AutoCAD to hang
- Always use complete sequences with all parameters
- Prefer direct COM API to avoid command line entirely

### Entity Count Validation
- Runtime controller tracks entity count before/after
- Validates that drawing operations actually created entities
- If count doesn't increase, command is considered failed

## Troubleshooting

### "Class not registered" Error
```bash
# Run as Administrator
regsvr32 acad.exe
# Restart AutoCAD
```

### Commands Timing Out
- Check if AutoCAD is busy: `controller.is_autocad_busy()`
- Increase timeout: `AutoCADRuntimeController(timeout=10.0)`
- Use direct COM API instead of command line

### Entity Count Not Increasing
- Verify command syntax is correct
- Check AutoCAD command line for error messages
- Ensure parameters are in correct order
- Review logs for validation failures

### Import Errors
- Ensure `src/` is in Python path (handled by `server.py`)
- Check virtual environment is activated
- Verify all dependencies installed: `uv sync`

## Best Practices

1. **Always use direct COM API** for standard drawing operations
2. **Always provide complete command sequences** when using command line
3. **Always call `zoom_extents()`** after drawing operations
4. **Never use `send_raw_command()`** unless you need full control
5. **Check AutoCAD state** before batch operations
6. **Handle errors gracefully** - return descriptive error messages
7. **Log important operations** for debugging
8. **Validate inputs** before sending to AutoCAD
9. **Test with real AutoCAD** - unit tests can't catch COM issues
10. **Monitor statistics** - use `controller.get_stats()` to track health
