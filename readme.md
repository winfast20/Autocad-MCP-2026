# AutoCAD MCP Server v0.2 - Self-Healing System

A Model Context Protocol (MCP) server that enables AI agents to interact with AutoCAD through Python automation. This server provides safe, self-healing AutoCAD automation with runtime validation and automatic recovery.

## 🚀 Features

- **Self-Healing System**: Automatic recovery from hanging commands
- **Runtime Validation**: Entity count tracking and state verification
- **Automatic Retry**: Up to 3 retries with recovery between attempts
- **Direct COM API**: No command line for drawing operations (no hanging)
- **Command Builders**: Type-safe builders for complete command sequences
- **Comprehensive Logging**: Debug runtime issues with detailed logs
- **Statistics Tracking**: Monitor health and performance

## 📋 Available Tools

### Direct COM API (Recommended - No Command Line)

| Tool | Description | Parameters |
|------|-------------|------------|
| `draw_line` | Draw a line between two points | `x1, y1, x2, y2` |
| `draw_polyline` | Draw a polyline through multiple points | `points` (list of [x, y] pairs) |
| `draw_rectangle` | Draw a rectangle with opposite corners | `x1, y1, x2, y2` |
| `draw_circle` | Draw a circle with center and radius | `x, y, radius` |
| `draw_ellipse` | Draw an ellipse with center and axes | `x, y, major, minor` |
| `draw_arc` | Draw an arc with center, radius, and angles | `x, y, radius, start_angle, end_angle` |
| `draw_text` | Add text at specified position | `text, x, y, height` |
| `draw_multiline_text` | Add MText at specified position | `text, x, y, width` |
| `insert_block` | Insert a block at specified location | `block_name, x, y, scale_x` |

### Command-Based Tools (With Validation)

| Tool | Description | Parameters |
|------|-------------|------------|
| `send_complete_command` | Send command with validation and retry | `command, parameters` |
| `draw_polyline_command` | Draw polyline using PLINE command | `points, close` |
| `cancel_active_command` | Cancel active command with ESC | - |
| `ensure_autocad_idle` | Wait for AutoCAD to be idle | `max_retries` |

### Utility Tools

| Tool | Description |
|------|-------------|
| `undo_last` | Undo last operation |
| `undo_multiple` | Undo multiple operations |
| `redraw` | Redraw screen |
| `regenerate` | Regenerate drawing |
| `zoom_extents` | Zoom to extents |
| `set_layer` | Set current layer |
| `create_layer` | Create new layer |
| `get_autocad_status` | Get AutoCAD status |
| `get_controller_stats` | Get validation statistics |

## 🛠️ Prerequisites

- **AutoCAD**: Must be installed and running on Windows
- **Python**: 3.8 or higher
- **uv**: Python package manager (recommended)

## 📦 Installation

1. Clone this repository:
```bash
git clone https://github.com/vigneshpbmenon/autocad-mcp-server.git
cd autocad-mcp-server
```

2. Install dependencies:
```bash
uv sync
```

Or with pip:
```bash
pip install -r requirements.txt
```

## ⚙️ Configuration

1. Ensure AutoCAD is running on your system
2. Add the server configuration to your MCP client:

```json
{
  "mcpServers": {
    "autocad": {
      "command": "uv",
      "args": ["run", "python", "server.py"]
    }
  }
}
```

## 🚀 Usage

### Starting the Server

```bash
uv run python server.py
```

### Example AI Agent Commands

Once connected to an MCP-enabled AI assistant, you can use natural language commands:

- "Draw a line from (0,0) to (10,10)"
- "Create a rectangle with corners at (5,5) and (15,15)"
- "Draw a circle at the origin with radius 5"
- "Make an arc centered at (10,10) with radius 8 from 0° to 90°"
- "Add text 'Hello' at position (10,10) with height 2.5"

### Direct API Usage

```python
from mcp.client import Client

# Connect to the server
client = Client()

# Draw a line (direct COM API - no command line)
result = client.call_tool("draw_line", {
    "x1": 0, "y1": 0, 
    "x2": 10, "y2": 10
})

# Draw text (direct COM API - no command line)
result = client.call_tool("draw_text", {
    "text": "Hello World",
    "x": 10, "y": 10,
    "height": 2.5
})

# Send command with validation
result = client.call_tool("send_complete_command", {
    "command": "TEXT",
    "parameters": ["10,10", "2.5", "0", "Hello"]
})
```

## 🔧 Architecture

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

### Execution Pipeline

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

## 📁 Project Structure

```
autocad-mcp-server/
├── server.py                    # Main MCP server implementation
├── requirements.txt             # Python dependencies
├── readme.md                   # This file
├── ARCHITECTURE.md             # Detailed architecture documentation
├── COMMAND_GUIDE.md            # Command execution guide
├── src/
│   ├── __init__.py             # Package exports
│   ├── runtime_controller.py   # Self-healing with validation & retry
│   ├── command_builder.py      # Type-safe command builders
│   └── autocad_adapter.py      # High-level API adapter
└── test_components.py          # Component tests
```

## 🧪 Testing

Run component tests:
```bash
python test_components.py
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 Version History

- **v0.2** - Self-healing system with runtime validation
  - Runtime validation with entity count tracking
  - Automatic recovery with retry logic
  - Direct COM API for all drawing operations
  - Command builders for complete sequences
  - Comprehensive logging and statistics

- **v0.1** - Initial release with basic drawing tools
  - Lines, polylines, rectangles, circles, ellipses, and arcs
  - Basic MCP server implementation
  - AutoCAD integration via pyautocad

## 🔮 Roadmap

- Advanced drawing tools (splines, hatches, dimensions)
- Layer management
- Block insertion and manipulation
- 3D drawing capabilities
- Drawing modification tools (move, copy, rotate, scale)
- File operations (open, save, import, export)
- Custom command validation rules
- Performance optimization

## ⚠️ Known Limitations

- Windows only (due to AutoCAD COM interface requirements)
- Requires AutoCAD to be running
- Basic error handling (improvements planned for future versions)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FastMCP](https://github.com/jlowin/fastmcp) for the MCP server framework
- [pyautocad](https://github.com/reclosedev/pyautocad) for AutoCAD automation
- The Model Context Protocol community

## 📞 Support

If you encounter any issues or have questions:

1. Check the [Issues](https://github.com/yourusername/autocad-mcp-server/issues) page
2. Create a new issue with detailed information
3. Join the discussion in the MCP community

---