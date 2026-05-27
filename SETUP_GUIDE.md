# AutoCAD MCP Server - Setup Guide

## Prerequisites

1. **AutoCAD** - Must be installed on Windows
2. **Python** - 3.8 or higher
3. **AutoCAD COM Interface** - Must be properly registered

## Setup Steps

### Step 1: Install Dependencies

```bash
cd autocad-mcp-server
pip install -r requirements.txt
```

### Step 2: Ensure AutoCAD is Running

AutoCAD must be running before using the server:

1. Open AutoCAD
2. Make sure it's fully loaded
3. Keep it running while using the server

### Step 3: Verify COM Interface

AutoCAD COM interface must be registered. If you get "Class not registered" errors:

1. Close AutoCAD
2. Open Command Prompt as Administrator
3. Run:
   ```cmd
   regsvr32 acad.exe
   ```
4. Restart AutoCAD

### Step 4: Test Connection

Run the test script:
```bash
python test_real_autocad.py
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    FastMCP Server                            │
│                    (server.py)                               │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌───────────────┐   ┌───────────────┐   ┌───────────────┐
│  AutoCAD      │   │  Command      │   │  AutoCAD      │
│  Adapter      │   │  Builder      │   │  Runtime      │
│               │   │               │   │  Controller   │
│ - draw_line() │   │ - build_text()│   │               │
│ - draw_text() │   │ - build_line()│   │ - execute_with│
│ - ...         │   │ - ...         │   │   _validation()│
└───────────────┘   └───────────────┘   │ - recover()     │
        │                   │           │ - is_idle()     │
        └───────────────────┴───────────┘ - get_entity_count()
                            │
                            ▼
                    ┌───────────────┐
                    │   AutoCAD     │
                    │   (COM API)   │
                    └───────────────┘
```

## Key Components

### 1. Runtime Controller (`src/runtime_controller.py`)

Self-healing system with:
- Runtime validation before/after command execution
- Entity count tracking for verification
- Automatic recovery with retry logic
- Comprehensive logging

**Main Methods:**
- `execute_with_validation(command)` - Execute with validation
- `execute_with_params(base_command, params)` - Execute with parameters
- `is_autocad_idle()` - Check if AutoCAD is ready
- `recover()` - Recovery from failed command
- `get_entity_count()` - Get current entity count

### 2. Command Builder (`src/command_builder.py`)

Type-safe command builders:
- `build_text_command()` - TEXT command
- `build_line_command()` - LINE command
- `build_circle_command()` - CIRCLE command
- `build_polyline_command()` - PLINE command
- And more...

### 3. AutoCAD Adapter (`src/autocad_adapter.py`)

High-level API:
- Direct COM API for drawing operations (PREFERRED)
- Command builders for command-line operations
- Automatic state management

## Usage Examples

### Example 1: Draw Text (Recommended)

```python
from src.autocad_adapter import get_adapter

adapter = get_adapter()

# Direct COM API - no command line, no hanging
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

### Example 3: Send Command with Validation

```python
from src.runtime_controller import get_runtime_controller

controller = get_runtime_controller()

# Command with automatic validation and retry
result = controller.execute_with_params(
    base_command="TEXT",
    params=["10,10", "2.5", "0", "Hello World"]
)
print(result.message)  # "Command 'TEXT' completed successfully"
```

### Example 4: Handle Stuck AutoCAD

```python
from src.runtime_controller import get_runtime_controller

controller = get_runtime_controller()

# Check status
status = controller.get_status()
print(f"State: {status['state']}")

# If stuck, recover
if controller.is_autocad_busy():
    controller.recover()
    print("AutoCAD recovered")
```

## Execution Pipeline

```
1. ensure_idle()
   └─> Check if AutoCAD is ready

2. save_entity_baseline()
   └─> Record current entity count

3. send_command()
   └─> Execute the command

4. wait_for_completion()
   └─> Wait with timeout

5. validate()
   ├─> Entity count increased?
   ├─> AutoCAD idle?
   └─> Command completed?

6. if fail:
   ├─> recover()  [ESC + newline]
   ├─> sleep(0.3)
   └─> retry (up to 3 times)
```

## Troubleshooting

### "Class not registered" Error

This means AutoCAD COM interface is not registered:

1. Close AutoCAD
2. Open Command Prompt as Administrator
3. Run: `regsvr32 acad.exe`
4. Restart AutoCAD

### AutoCAD Not Found

1. Make sure AutoCAD is running
2. Check tasklist: `tasklist | findstr acad`
3. Restart AutoCAD

### Commands Hanging

1. Check status: `controller.get_status()`
2. Cancel active command: `controller.recover()`
3. Use direct COM API instead: `adapter.draw_text()`

## Testing

Run tests:
```bash
# Unit tests
python test_components.py

# Real AutoCAD tests
python test_real_autocad.py
```

## Files

| File | Purpose |
|------|---------|
| `server.py` | FastMCP server entry point |
| `src/runtime_controller.py` | Self-healing with validation & retry |
| `src/command_builder.py` | Type-safe command builders |
| `src/autocad_adapter.py` | High-level API adapter |
| `src/__init__.py` | Package exports |
| `test_components.py` | Unit tests |
| `test_real_autocad.py` | Real AutoCAD tests |
| `SETUP_GUIDE.md` | This file |

## Summary

This AutoCAD MCP Server provides:

- ✅ **Self-healing** - Automatic recovery from hanging commands
- ✅ **Runtime validation** - Entity count tracking and state verification
- ✅ **Automatic retry** - Up to 3 retries with recovery
- ✅ **Direct COM API** - No command line for drawing operations
- ✅ **Comprehensive logging** - Debug runtime issues
- ✅ **Statistics tracking** - Monitor health and performance
