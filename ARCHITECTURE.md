# AutoCAD MCP Server - Architecture

## Overview

This project provides a safe, reliable AutoCAD automation server using MCP (Model Context Protocol) with Python.

## Architecture

The system is organized into three main layers:

```
autocad-mcp-server/
├── server.py              # FastMCP server entry point
├── src/
│   ├── __init__.py        # Package exports
│   ├── command_executor.py   # Safe command execution
│   ├── command_builder.py    # Type-safe command builders
│   └── autocad_adapter.py    # High-level API adapter
├── test_components.py     # Component tests
└── COMMAND_GUIDE.md       # User guide
```

### 1. Command Executor (`command_executor.py`)

**Purpose**: Safe command execution with timeout and recovery

**Key Features**:
- Complete command sequences (no dangling commands)
- AutoCAD state detection (IDLE, WAITING_INPUT, BUSY)
- Automatic recovery via ESC character
- Timeout protection (default: 5 seconds)
- Comprehensive statistics tracking

**Main Class**: `AutoCADCommandExecutor`

```python
class AutoCADCommandExecutor:
    def execute(command: str) -> (bool, str)
    def execute_with_params(base_command, params) -> (bool, str)
    def ensure_idle(max_retries) -> bool
    def cancel_active_command() -> bool
    def is_busy() -> bool
    def is_idle() -> bool
    def force_reset() -> None
    def get_status() -> dict
```

### 2. Command Builder (`command_builder.py`)

**Purpose**: Type-safe command builders that guarantee complete sequences

**Key Features**:
- All builders return fully-terminated command strings
- Type hints for parameters
- Handles all AutoCAD command variations

**Available Builders**:
- `build_text_command()` - TEXT command
- `build_mtext_command()` - MTEXT command
- `build_line_command()` - LINE command
- `build_polyline_command()` - PLINE command
- `build_circle_command()` - CIRCLE command
- `build_arc_command()` - ARC command
- `build_rectangle_command()` - Rectangle (PLINE or 4 lines)
- `build_ellipse_command()` - ELLIPSE command
- `build_insert_block_command()` - INSERT command
- `build_layer_command()` - LAYER command
- `build_trim_command()` - TRIM command
- `build_extend_command()` - EXTEND command
- `build_hatch_command()` - HATCH command
- And more...

### 3. AutoCAD Adapter (`autocad_adapter.py`)

**Purpose**: High-level API using direct COM API or command builders

**Key Features**:
- Prefers direct COM API (no command line, no hanging)
- Falls back to command builders when needed
- Automatic state management
- Clean, intuitive API

**Main Class**: `AutoCADAdapter`

**Direct COM API Methods** (No Command Line):
- `draw_line()` - Draw line
- `draw_polyline()` - Draw polyline
- `draw_rectangle()` - Draw rectangle
- `draw_circle()` - Draw circle
- `draw_arc()` - Draw arc
- `draw_ellipse()` - Draw ellipse
- `draw_text()` - Add text (PREFERRED - no command line)
- `draw_mtext()` - Add multiline text
- `insert_block()` - Insert block

**Command-Based Methods**:
- `draw_polyline_command()` - PLINE command
- `trim_objects()` - TRIM command
- `extend_objects()` - EXTEND command
- `hatch_boundary()` - HATCH command
- `execute_command()` - Raw command execution

**Utility Methods**:
- `undo()` - Undo operations
- `redraw()` - Redraw screen
- `regenerate()` - Regenerate drawing
- `zoom_extents()` - Zoom to extents
- `set_layer()` - Set current layer
- `create_layer()` - Create new layer

## How It Works

### The Problem (Before)

```python
# OLD WAY - DANGEROUS
acad.doc.SendCommand("TEXT")  # AutoCAD waits for input!
# Command hangs, server thinks AutoCAD is frozen
```

### The Solution (After)

```python
# NEW WAY - SAFE
# Option 1: Direct COM API (BEST - no command line)
adapter.draw_text("Hello", 10, 10, height=2.5)

# Option 2: Command builder with automatic termination
command = build_text_command("Hello", Point(10, 10), height=2.5)
# Result: "TEXT\n10,10\n2.5\n0\nHello\n"
executor.execute(command)
```

## Usage Examples

### Example 1: Draw Text (Recommended)

```python
from src.autocad_adapter import get_adapter

adapter = get_adapter()

# Use direct COM API - no command line, no hanging
result = adapter.draw_text("Hello World", 10, 10, height=3.0)
print(result)  # "Added text 'Hello World' at (10, 10)"
```

### Example 2: Draw Line

```python
from src.autocad_adapter import get_adapter

adapter = get_adapter()

# Direct COM API
result = adapter.draw_line(0, 0, 10, 10)
print(result)  # "Drew line from (0, 0) to (10, 10)"
```

### Example 3: Draw Polyline with Command

```python
from src.autocad_adapter import get_adapter

adapter = get_adapter()

# Use command-based method when needed
result = adapter.draw_polyline_command(
    [[0, 0], [10, 0], [10, 10], [0, 10]],
    close=True
)
print(result)  # "Command 'PLINE' with 4 parameter(s) completed"
```

### Example 4: Handle Stuck AutoCAD

```python
from src.autocad_adapter import get_adapter
from src.command_executor import get_executor

adapter = get_adapter()
executor = get_executor()

# Check status
status = executor.get_status()
print(f"State: {status['state']}")

# If stuck, cancel active command
if executor.is_busy():
    executor.cancel_active_command()
    print("Active command cancelled")
```

## State Management

The executor tracks AutoCAD state:

```
IDLE -> Ready for commands
BUSY -> Command executing
WAITING_INPUT -> Waiting for user input (recovery needed)
```

Automatic recovery:
1. Before each command, ensure idle state
2. If not idle, send ESC to cancel
3. Retry up to max_retries (default: 3)
4. If still stuck, force reset

## Statistics

The executor tracks:
- `total_commands` - Total commands sent
- `successful_commands` - Successfully completed
- `failed_commands` - Failed commands
- `timeout_commands` - Commands that timed out
- `recovered_commands` - Commands recovered via ESC
- `success_rate` - Success percentage
- `avg_execution_time` - Average execution time

## Configuration

### Timeout

Default timeout is 5 seconds. To change:

```python
from src.command_executor import AutoCADCommandExecutor

executor = AutoCADCommandExecutor(timeout=10.0)  # 10 seconds
```

### Logging

Logging is configured in `server.py`:

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## Testing

Run component tests:

```bash
python test_components.py
```

## Files

| File | Purpose |
|------|---------|
| `server.py` | FastMCP server entry point |
| `src/command_executor.py` | Safe command execution |
| `src/command_builder.py` | Type-safe command builders |
| `src/autocad_adapter.py` | High-level API adapter |
| `src/__init__.py` | Package exports |
| `test_components.py` | Component tests |
| `COMMAND_GUIDE.md` | User guide |
| `ARCHITECTURE.md` | This file |

## Migration Guide

### From Old Code

**Old (Dangerous)**:
```python
@mcp.tool()
def send_command(command_string: str) -> str:
    acad = Autocad(create_if_not_exists=False)
    acad.doc.SendCommand(command_string)
    return f"Sent: {command_string}"
```

**New (Safe)**:
```python
@mcp.tool()
def send_complete_command(
    command: str,
    parameters: list[str] = None
) -> str:
    success, message = _executor.execute_with_params(
        base_command=command,
        params=parameters or []
    )
    return message
```

### For Drawing Operations

**Old**:
```python
# Using command line
send_command("LINE\n0,0\n10,10\n")
```

**New**:
```python
# Direct COM API (BEST)
adapter.draw_line(0, 0, 10, 10)

# Or command builder
adapter.draw_polyline_command([[0, 0], [10, 10]])
```

## Best Practices

1. **Prefer Direct COM API** for drawing operations
   - No command line = no hanging = no newlines needed
   - Use `draw_text()`, `draw_line()`, etc.

2. **Use Command Builders** for complex commands
   - Always provide all parameters
   - Let the builder handle newlines

3. **Check Status** before batch operations
   ```python
   if not executor.is_idle():
       executor.cancel_active_command()
   ```

4. **Handle Errors** gracefully
   ```python
   result = adapter.draw_text("text", x, y)
   if result.startswith("Error"):
       print(f"Failed: {result}")
   ```

## Troubleshooting

### AutoCAD Still "Hanging"

1. Check status:
   ```python
   status = executor.get_status()
   print(status)
   ```

2. Cancel and retry:
   ```python
   executor.cancel_active_command()
   time.sleep(0.1)
   ```

3. Use direct COM API instead:
   ```python
   # Instead of command line
   adapter.draw_text("text", x, y)  # Direct COM API
   ```

### Command Not Working

1. Verify AutoCAD is focused
2. Check command name spelling
3. Ensure parameters are correct
4. Check logs for errors
