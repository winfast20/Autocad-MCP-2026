# AutoCAD Command Execution Guide

## Overview

This guide explains how to correctly send commands to AutoCAD through the MCP server.

## The Problem: "Hanging" Commands

When sending commands like `TEXT` to AutoCAD:

1. AutoCAD enters command mode and waits for input
2. If you don't provide all required parameters, AutoCAD keeps waiting
3. The server thinks AutoCAD is frozen (timeout)
4. This creates a "false hang" - AutoCAD is waiting, not crashed

## Solution: Complete Command Sequences

Every command must be **complete** - all parameters provided, all prompts answered.

### Wrong Way (Dangling Command)

```python
# This sends only "TEXT" - AutoCAD waits for input forever
send_raw_command("TEXT")
```

### Right Way (Complete Command)

```python
# This sends TEXT with ALL parameters, then completes with newlines
send_complete_command(
    "TEXT",
    parameters=["10,10", "2.5", "0", "Hello World"]
)
```

## Command Patterns

### 1. Simple Commands (No Parameters)

Some commands don't require additional input:

```python
send_complete_command("UNDO")
send_complete_command("REDRAW")
send_complete_command("ZOOM E")  # Zoom Extents
```

### 2. Commands with Fixed Parameters

For commands like `TEXT` that have known parameters:

```python
# TEXT requires: insertion point, height, rotation, text content
send_complete_command(
    "TEXT",
    parameters=[
        "10,10",    # insertion point (x,y)
        "2.5",      # height
        "0",        # rotation (degrees)
        "Hello"     # text content
    ]
)
```

### 3. Commands with Multiple Points

For commands like `LINE` that accept multiple points:

```python
send_complete_command(
    "LINE",
    parameters=[
        "0,0",      # start point
        "10,10",    # first point
        "20,5",     # second point
        "c"         # close (optional)
    ]
)
```

### 4. Commands with Options

For commands with options (like `LINE` with `width`):

```python
send_complete_command(
    "LINE",
    parameters=[
        "w",        # width option
        "0.5",      # line width
        "0,0",      # start point
        "10,10"     # end point
    ]
)
```

## API Reference

### `send_complete_command(command, parameters=[], extra_newlines=0)`

The safe way to send commands.

| Parameter | Type | Description |
|-----------|------|-------------|
| `command` | string | Base command (e.g., "TEXT", "LINE") |
| `parameters` | list[string] | Values for each prompt, in order |
| `extra_newlines` | int | Additional newlines at end |

### `send_raw_command(command_string)`

Raw command sending. Use only when you need full control.

**Warning:** This does NOT add automatic newlines!

```python
# You must include newlines yourself
send_raw_command("TEXT\n10,10\n2.5\n0\nHello\n")
```

### `cancel_active_command()`

If AutoCAD appears stuck, cancel the active command:

```python
cancel_active_command()  # Sends ESC
```

### `ensure_autocad_idle()`

Wait for AutoCAD to be ready:

```python
ensure_autocad_idle()  # Blocks until idle
```

## Examples

### Example 1: Draw Text

```python
# Correct - all parameters provided
send_complete_command(
    "TEXT",
    parameters=["5,5", "3.0", "0", "Sample Text"]
)
```

### Example 2: Draw Line with Width

```python
send_complete_command(
    "LINE",
    parameters=[
        "w",        # width option
        "0.25",     # line width
        "0,0",      # start
        "100,100"   # end
    ]
)
```

### Example 3: Draw Circle

```python
send_complete_command(
    "CIRCLE",
    parameters=[
        "50,50",    # center
        "25"        # radius
    ]
)
```

### Example 4: Draw Rectangle (Using POLYLINE)

```python
send_complete_command(
    "PLINE",
    parameters=[
        "0,0",      # start
        "100,0",    # corner 1
        "100,50",   # corner 2
        "0,50",     # corner 3
        "c"         # close
    ]
)
```

## Direct API vs Command Line

### Direct API (Recommended)

Uses AutoCAD's COM objects directly - no command line involved:

```python
# These use direct API - no command line, no hanging possible
draw_text("Hello", 10, 10, height=2.5)
draw_line(0, 0, 10, 10)
draw_circle(5, 5, radius=3)
```

### Command Line (Use with send_complete_command)

Uses AutoCAD's command line - requires complete sequences:

```python
send_complete_command("TEXT", parameters=["10,10", "2.5", "0", "Hello"])
send_complete_command("LINE", parameters=["0,0", "10,10"])
```

## Best Practices

1. **Prefer Direct API** for standard drawing operations
   - `draw_text()`, `draw_line()`, etc.
   - No command line = no hanging = no newlines needed

2. **Use `send_complete_command()`** for complex commands
   - Always provide all parameters
   - Let the function handle newlines

3. **Never use `send_raw_command()`** unless you need full control
   - You must add all newlines yourself
   - Easy to create dangling commands

4. **Check status before batch operations**
   ```python
   ensure_autocad_idle()
   # Now send multiple commands
   ```

5. **Handle errors gracefully**
   ```python
   result = send_complete_command("TEXT", [...])
   if result.startswith("Error"):
       print(f"Command failed: {result}")
   ```

## Troubleshooting

### AutoCAD Still "Hanging"

1. Check if command is actually complete:
   ```python
   get_autocad_status()  # See if command_active is True
   ```

2. Cancel and retry:
   ```python
   cancel_active_command()
   time.sleep(0.1)
   send_complete_command(...)
   ```

3. Use direct API instead:
   ```python
   # Instead of: send_complete_command("TEXT", [...])
   # Use:
   draw_text("text", x, y)
   ```

### Command Not Working

1. Verify AutoCAD is focused/active
2. Check command name spelling
3. Ensure parameters are in correct order
4. Try with explicit newlines:
   ```python
   send_complete_command("TEXT", extra_newlines=2)
   ```
