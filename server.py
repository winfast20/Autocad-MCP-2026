"""
AutoCAD MCP Server - Main Entry Point

This module provides the FastMCP server with tools for AutoCAD automation.

Architecture:
- runtime_controller: Self-healing with runtime validation and retry
- command_builder: Type-safe command builders for complete sequences
- autocad_adapter: High-level API using direct COM API or command builders

Usage:
    python server.py
"""

import logging
import sys
from typing import Any, Optional

# Add src to path for imports
sys.path.insert(0, __import__('os').path.dirname(__file__))

from mcp.server.fastmcp import FastMCP

from src.runtime_controller import (
    get_runtime_controller,
    AutoCADRuntimeController
)
from src.command_builder import Point, build_text_command, build_line_command
from src.autocad_adapter import AutoCADAdapter, get_adapter
from src.intent import IntentParser, IntentQueue
from src.intent_planner import IntentPlanner, CommandStrategy
from src.safety_validator import SafetyValidator, get_validator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('autocad-mcp')

# Create FastMCP server
mcp = FastMCP(name="autocad-mcp-server")

# Lazy initialization wrappers to avoid blocking on startup
def _get_adapter_lazy() -> AutoCADAdapter:
    """Get adapter with lazy initialization (avoids blocking on startup)."""
    return get_adapter()

def _get_controller_lazy() -> AutoCADRuntimeController:
    """Get controller with lazy initialization (avoids blocking on startup)."""
    return get_runtime_controller()

# Global instances - initialized lazily on first use to avoid blocking on startup
_adapter: Optional[AutoCADAdapter] = None
_controller: Optional[AutoCADRuntimeController] = None

# Intent System instances
_intent_parser = IntentParser()
_intent_planner = IntentPlanner()
_validator = get_validator()
_intent_queue = IntentQueue()


def _ensure_adapter() -> AutoCADAdapter:
    """Ensure adapter is initialized (lazy init)."""
    global _adapter
    if _adapter is None:
        logger.info("Initializing AutoCAD adapter...")
        _adapter = get_adapter()
    return _adapter


def _ensure_controller() -> AutoCADRuntimeController:
    """Ensure controller is initialized (lazy init)."""
    global _controller
    if _controller is None:
        logger.info("Initializing AutoCAD runtime controller...")
        _controller = get_runtime_controller()
    return _controller


# =============================================================================
# Drawing Tools (Using Direct COM API - No Command Line)
# =============================================================================

@mcp.tool(
    name="draw_line",
    description=(
        "Draw a line in AutoCAD from (x1,y1) to (x2,y2) using direct COM API. "
        "This method does NOT use the command line, so there is no risk of "
        "hanging commands. Automatically zooms to extents after drawing."
    )
)
def draw_line(x1: float, y1: float, x2: float, y2: float, layer: str = None) -> str:
    """
    Draw a line using direct COM API.

    This is the PREFERRED method for drawing lines - no command line involved,
    so there's no risk of "hanging" commands. Automatically zooms to extents
    after drawing.

    Args:
        x1, y1: Start point coordinates
        x2, y2: End point coordinates
        layer: Optional layer to place the line on

    Returns:
        Success message
    """
    adapter = _ensure_adapter()
    result = adapter.draw_line(x1, y1, x2, y2, layer)
    adapter.zoom_extents()
    return result


@mcp.tool(
    name="draw_polyline",
    description=(
        "Draw a polyline through given points using direct COM API. "
        "Use draw_polyline_command() if you need polyline-specific features. "
        "Automatically zooms to extents after drawing."
    )
)
def draw_polyline(
    points: list[list[float]],
    closed: bool = False,
    layer: str = None
) -> str:
    """
    Draw a polyline using direct COM API.

    Args:
        points: List of [x, y] pairs
        closed: Whether to close the polyline
        layer: Optional layer to place the polyline on

    Returns:
        Success message
    """
    adapter = _ensure_adapter()
    # Convert list of lists to list of Points
    point_objects = [Point(p[0], p[1]) for p in points]
    result = adapter.draw_polyline(point_objects, closed, layer)
    adapter.zoom_extents()
    return result


@mcp.tool(
    name="draw_rectangle",
    description=(
        "Draw a rectangle given two opposite corners using direct COM API. "
        "The rectangle is drawn as four individual lines. "
        "Automatically zooms to extents after drawing."
    )
)
def draw_rectangle(
    x1: float, y1: float,
    x2: float, y2: float,
    layer: str = None
) -> str:
    """
    Draw a rectangle using direct COM API.

    Args:
        x1, y1: First corner
        x2, y2: Opposite corner
        layer: Optional layer to place the rectangle on

    Returns:
        Success message
    """
    adapter = _ensure_adapter()
    result = adapter.draw_rectangle(x1, y1, x2, y2, layer)
    adapter.zoom_extents()
    return result


@mcp.tool(
    name="draw_circle",
    description=(
        "Draw a circle in AutoCAD with center (x, y) and radius using direct COM API. "
        "Automatically zooms to extents after drawing."
    )
)
def draw_circle(x: float, y: float, radius: float, layer: str = None) -> str:
    """
    Draw a circle using direct COM API.

    Args:
        x, y: Center coordinates
        radius: Circle radius
        layer: Optional layer to place the circle on

    Returns:
        Success message
    """
    adapter = _ensure_adapter()
    result = adapter.draw_circle(x, y, radius, layer)
    adapter.zoom_extents()
    return result


@mcp.tool(
    name="draw_arc",
    description=(
        "Draw an arc with center (x, y), radius r, from start_angle to end_angle "
        "(in degrees) using direct COM API. Automatically zooms to extents after drawing."
    )
)
def draw_arc(
    x: float, y: float,
    radius: float,
    start_angle: float,
    end_angle: float,
    layer: str = None
) -> str:
    """
    Draw an arc using direct COM API.

    Args:
        x, y: Center coordinates
        radius: Arc radius
        start_angle: Start angle in degrees
        end_angle: End angle in degrees
        layer: Optional layer to place the arc on

    Returns:
        Success message
    """
    adapter = _ensure_adapter()
    result = adapter.draw_arc(x, y, radius, start_angle, end_angle, layer)
    adapter.zoom_extents()
    return result


@mcp.tool(
    name="draw_ellipse",
    description=(
        "Draw an ellipse with center (x, y), major axis length, and minor axis "
        "length using direct COM API. Automatically zooms to extents after drawing."
    )
)
def draw_ellipse(
    x: float, y: float,
    major: float,
    minor: float,
    rotation: float = 0,
    layer: str = None
) -> str:
    """
    Draw an ellipse using direct COM API.

    Args:
        x, y: Center coordinates
        major: Length of major axis
        minor: Length of minor axis
        rotation: Rotation angle in degrees
        layer: Optional layer to place the ellipse on

    Returns:
        Success message
    """
    adapter = _ensure_adapter()
    result = adapter.draw_ellipse(x, y, major, minor, rotation, layer)
    adapter.zoom_extents()
    return result


@mcp.tool(
    name="draw_text",
    description=(
        "Add text (TEXT) to AutoCAD drawing at specified position with height. "
        "Uses direct COM API - NO command line, NO risk of hanging. "
        "Automatically zooms to extents after drawing."
    )
)
def draw_text(
    text: str,
    x: float, y: float,
    height: float = 2.5,
    rotation: float = 0,
    layer: str = None
) -> str:
    """
    Add text using direct COM API.

    This is the PREFERRED method for adding text - no command line involved!
    Automatically zooms to extents after drawing.

    Args:
        text: Text content
        x, y: Insertion point coordinates
        height: Text height (default: 2.5)
        rotation: Rotation angle in degrees (default: 0)
        layer: Optional layer to place the text on

    Returns:
        Success message

    Example:
        >>> draw_text("Hello World", 10, 10, height=3.0)
        "Added text 'Hello World' at (10, 10)"
    """
    adapter = _ensure_adapter()
    result = adapter.draw_text(text, x, y, height, rotation, layer)
    adapter.zoom_extents()
    return result


@mcp.tool(
    name="draw_multiline_text",
    description=(
        "Add MText (multiline text) to AutoCAD drawing. "
        "Uses direct COM API for better formatting options. "
        "Automatically zooms to extents after drawing."
    )
)
def draw_multiline_text(
    text: str,
    x: float, y: float,
    width: float = 100,
    rotation: float = 0,
    layer: str = None
) -> str:
    """
    Add multiline text using direct COM API.

    Args:
        text: Text content
        x, y: Insertion point coordinates
        width: Column width (default: 100)
        rotation: Rotation angle in degrees (default: 0)
        layer: Optional layer to place the text on

    Returns:
        Success message
    """
    adapter = _ensure_adapter()
    result = adapter.draw_mtext(text, x, y, width, rotation, layer)
    adapter.zoom_extents()
    return result


@mcp.tool(
    name="insert_block",
    description=(
        "Insert a block at the specified location with optional scaling and rotation. "
        "Automatically zooms to extents after insertion."
    )
)
def insert_block(
    block_name: str,
    x: float, y: float,
    scale_x: float = 1.0,
    scale_y: float = None,
    scale_z: float = None,
    rotation: float = 0,
    layer: str = None
) -> str:
    """
    Insert a block using direct COM API.

    Args:
        block_name: Name of block to insert
        x, y: Insertion point coordinates
        scale_x: X scale factor (default: 1.0)
        scale_y: Y scale factor (default: same as X)
        scale_z: Z scale factor (default: same as X)
        rotation: Rotation angle in degrees (default: 0)
        layer: Optional layer to place the block on

    Returns:
        Success message
    """
    adapter = _ensure_adapter()
    result = adapter.insert_block(
        block_name, x, y, scale_x, scale_y, scale_z, rotation, layer
    )
    adapter.zoom_extents()
    return result


# =============================================================================
# Command-Based Tools (Using Command Builder with Runtime Validation)
# =============================================================================

@mcp.tool(
    name="draw_polyline_command",
    description=(
        "Draw a polyline using the PLINE command with runtime validation. "
        "Use this when you need polyline-specific features like variable width. "
        "The command is automatically completed with proper newlines and validated. "
        "Automatically zooms to extents after drawing."
    )
)
def draw_polyline_command(
    points: list[list[float]],
    close: bool = False
) -> str:
    """
    Draw a polyline using PLINE command with validation.

    Args:
        points: List of [x, y] pairs
        close: Whether to close the polyline

    Returns:
        Command result

    Example:
        >>> draw_polyline_command([[0, 0], [10, 0], [10, 10], [0, 10]], close=True)
        "Command 'PLINE' with 4 parameter(s) completed successfully"
    """
    # Convert to Point objects
    point_objects = [Point(p[0], p[1]) for p in points]
    command = build_line_command(*point_objects)
    if close:
        command = command.rstrip('\n') + 'c\n'

    controller = _ensure_controller()
    adapter = _ensure_adapter()
    result = controller.execute_with_validation(command)
    adapter.zoom_extents()
    return result.message


@mcp.tool(
    name="execute_com_api",
    description=(
        "Execute a Direct COM API operation with runtime validation. "
        "This bypasses the command line entirely and avoids interactive/busy state issues. "
        "Use this for drawing operations like lines, circles, text, etc. "
        "Automatically zooms to extents after drawing."
    )
)
def execute_com_api(
    operation_name: str,
    operation_type: str,
    params: dict[str, Any] = None
) -> str:
    """
    Execute a Direct COM API operation.

    This bypasses the command line entirely - it uses AutoCAD's COM API directly
    (AddLine, AddCircle, AddText, etc.) which avoids interactive/busy state issues.

    Args:
        operation_name: Name of the operation for logging
        operation_type: Type of operation ('line', 'circle', 'text', 'polyline', etc.)
        params: Operation parameters (coordinates, dimensions, etc.)

    Returns:
        Success message or error

    Example:
        >>> execute_com_api(
        ...     operation_name="draw_wall",
        ...     operation_type="line",
        ...     params={"x1": 0, "y1": 0, "x2": 6, "y2": 0, "layer": "Walls"}
        ... )
        "Drew line from (0, 0) to (6, 0)"
    """
    if params is None:
        params = {}

    adapter = _ensure_adapter()

    try:
        if operation_type == "line":
            result = adapter.draw_line(
                x1=params.get("x1", 0),
                y1=params.get("y1", 0),
                x2=params.get("x2", 0),
                y2=params.get("y2", 0),
                layer=params.get("layer")
            )

        elif operation_type == "circle":
            result = adapter.draw_circle(
                x=params.get("x", 0),
                y=params.get("y", 0),
                radius=params.get("radius", 1),
                layer=params.get("layer")
            )

        elif operation_type == "text":
            result = adapter.draw_text(
                text=params.get("text", ""),
                x=params.get("x", 0),
                y=params.get("y", 0),
                height=params.get("height", 2.5),
                rotation=params.get("rotation", 0),
                layer=params.get("layer")
            )

        elif operation_type == "polyline":
            points = params.get("points", [])
            result = adapter.draw_polyline(
                points=points,
                closed=params.get("closed", False),
                layer=params.get("layer")
            )

        elif operation_type == "rectangle":
            result = adapter.draw_rectangle(
                x1=params.get("x1", 0),
                y1=params.get("y1", 0),
                x2=params.get("x2", 0),
                y2=params.get("y2", 0),
                layer=params.get("layer")
            )

        elif operation_type == "arc":
            result = adapter.draw_arc(
                x=params.get("x", 0),
                y=params.get("y", 0),
                radius=params.get("radius", 1),
                start_angle=params.get("start_angle", 0),
                end_angle=params.get("end_angle", 90),
                layer=params.get("layer")
            )

        else:
            return f"Error: Unknown operation type '{operation_type}'"

        adapter.zoom_extents()
        return result

    except Exception as e:
        logger.error(f"COM API operation '{operation_name}' failed: {e}")
        return f"Error: {str(e)}"


@mcp.tool(
    name="send_complete_command",
    description=(
        "Send a complete AutoCAD command with automatic input completion and "
        "runtime validation. This ensures commands are fully terminated with "
        "proper newlines and validated for success. "
        "Automatically zooms to extents after drawing operations."
    )
)
def send_complete_command(
    command: str,
    parameters: list[str] = None,
    extra_newlines: int = 0
) -> str:
    """
    Send a complete AutoCAD command sequence with automatic termination and validation.

    This function ensures commands are never left "dangling" by:
    1. Checking if AutoCAD is idle before sending
    2. Adding the required number of newlines to complete the command
    3. Validating entity count increase
    4. Automatic recovery with retry (up to 3 attempts)
    5. Zooming to extents after drawing operations

    Args:
        command: The base command (e.g., "TEXT", "LINE", "CIRCLE")
        parameters: List of parameter values to append (each followed by newline)
        extra_newlines: Additional newlines to send at the end

    Returns:
        Status message indicating success or error

    Examples:
        # Simple command (no parameters needed)
        >>> send_complete_command("UNDO")
        "Command 'UNDO' completed successfully"

        # TEXT command with all parameters
        >>> send_complete_command(
        ...     "TEXT",
        ...     parameters=["10,10", "2.5", "0", "Hello World"]
        ... )
        "Command 'TEXT' with 4 parameter(s) completed successfully"

        # LINE command with multiple points
        >>> send_complete_command(
        ...     "LINE",
        ...     parameters=["0,0", "10,10", "20,5", "c"]
        ... )
        "Command 'LINE' with 4 parameter(s) completed successfully"
    """
    if parameters is None:
        parameters = []

    controller = _ensure_controller()
    adapter = _ensure_adapter()

    result = controller.execute_with_params(
        base_command=command,
        params=parameters,
        extra_newlines=extra_newlines
    )

    # Zoom to extents after drawing operations
    if command.upper() in ["LINE", "PLINE", "CIRCLE", "ARC", "RECTANG", "TEXT", "MTEXT", "ELLIPSE"]:
        adapter.zoom_extents()

    return result.message


@mcp.tool(
    name="cancel_active_command",
    description=(
        "Cancel any active AutoCAD command by sending ESC. "
        "Use this if AutoCAD appears stuck waiting for input."
    )
)
def cancel_active_command() -> str:
    """
    Cancel any active command by sending ESC character.

    Returns:
        Status message
    """
    controller = _ensure_controller()
    if controller.recover():
        return "Active command cancelled"
    return "No active command to cancel"


@mcp.tool(
    name="ensure_autocad_idle",
    description=(
        "Wait for AutoCAD to reach idle state. "
        "Use this before sending a series of commands to ensure a clean state."
    )
)
def ensure_autocad_idle(max_retries: int = 5) -> str:
    """
    Wait for AutoCAD to reach idle state before sending commands.

    Args:
        max_retries: Maximum number of recovery attempts

    Returns:
        Status message
    """
    controller = _ensure_controller()
    if controller.ensure_idle(max_retries):
        return "AutoCAD is now idle"
    return "Warning: AutoCAD may still be busy after retries"


@mcp.tool(
    name="send_raw_command",
    description=(
        "Send a raw command string to AutoCAD command line. "
        "WARNING: This does NOT add automatic newlines. "
        "Use send_complete_command instead unless you specifically need raw control."
    )
)
def send_raw_command(command_string: str) -> str:
    """
    Send a raw command string without automatic termination.

    This is provided for edge cases where you need full control.
    Most users should use send_complete_command instead.

    Args:
        command_string: The exact string to send (including any needed newlines)

    Returns:
        Status message
    """
    controller = _ensure_controller()
    result = controller.execute_with_validation(
        command_string, wait_for_completion=True
    )
    return result.message


# =============================================================================
# Utility Tools
# =============================================================================

@mcp.tool(
    name="undo_last",
    description="Undo the last AutoCAD operation."
)
def undo_last() -> str:
    """Undo the last operation using the UNDO command."""
    adapter = _ensure_adapter()
    return adapter.undo(1)


@mcp.tool(
    name="undo_multiple",
    description="Undo multiple AutoCAD operations."
)
def undo_multiple(count: int = 1) -> str:
    """
    Undo multiple operations.

    Args:
        count: Number of operations to undo
    """
    adapter = _ensure_adapter()
    return adapter.undo(count)


@mcp.tool(
    name="redraw",
    description="Redraw the AutoCAD screen."
)
def redraw() -> str:
    """Redraw the screen."""
    adapter = _ensure_adapter()
    return adapter.redraw()


@mcp.tool(
    name="regenerate",
    description="Regenerate the AutoCAD drawing."
)
def regenerate() -> str:
    """Regenerate the drawing."""
    adapter = _ensure_adapter()
    return adapter.regenerate()


@mcp.tool(
    name="zoom_extents",
    description="Zoom to show all objects in the drawing."
)
def zoom_extents() -> str:
    """Zoom to extents."""
    adapter = _ensure_adapter()
    return adapter.zoom_extents()


@mcp.tool(
    name="set_layer",
    description="Set the current layer in AutoCAD."
)
def set_layer(layer_name: str) -> str:
    """
    Set the current layer.

    Args:
        layer_name: Name of layer to set as current
    """
    adapter = _ensure_adapter()
    return adapter.set_layer(layer_name)


@mcp.tool(
    name="create_layer",
    description="Create a new layer in AutoCAD."
)
def create_layer(
    layer_name: str,
    color: str = None,
    linetype: str = None
) -> str:
    """
    Create a new layer.

    Args:
        layer_name: Name of layer to create
        color: Color number or name (optional)
        linetype: Linetype name (optional)
    """
    adapter = _ensure_adapter()
    return adapter.create_layer(layer_name, color, linetype)


@mcp.tool(
    name="reset_autocad_state",
    description=(
        "Reset AutoCAD state by sending ESC and newlines. "
        "Use this when AutoCAD appears stuck or busy after failed commands."
    )
)
def reset_autocad_state() -> str:
    """
    Reset AutoCAD state by sending ESC and newlines.

    Use this when AutoCAD appears stuck or busy after failed commands.
    This sends ESC to cancel any active command and newlines to clear
    any pending input.

    Returns:
        Status message
    """
    adapter = _ensure_adapter()
    return adapter.reset_state()


@mcp.tool(
    name="get_autocad_status",
    description="Get current status of AutoCAD connection and command state."
)
def get_autocad_status() -> dict[str, Any]:
    """
    Get current status of the AutoCAD connection and controller.

    Returns:
        Dictionary with connection status and controller statistics
    """
    return _adapter.get_status()


@mcp.tool(
    name="get_controller_stats",
    description="Get runtime validation statistics from the controller."
)
def get_controller_stats() -> dict[str, Any]:
    """
    Get runtime validation statistics.

    Returns:
        Dictionary with controller statistics including:
        - state: Current AutoCAD state
        - validation_stats: Validation check results
        - entity_baseline: Saved entity count for comparison
    """
    return _controller.get_status()


@mcp.tool(
    name="reset_controller_stats",
    description="Reset runtime validation statistics."
)
def reset_controller_stats() -> str:
    """Reset runtime validation statistics."""
    _controller.reset_stats()
    return "Validation statistics reset"


# =============================================================================
# Intent System Tools (AI CAD Assistant)
# =============================================================================

@mcp.tool(
    name="parse_intent",
    description=(
        "Parse natural language CAD request into an intent. "
        "Supports Vietnamese and English commands for room, door, window, "
        "column, grid, and basic drawing operations."
    )
)
def parse_intent(text: str) -> dict[str, Any]:
    """
    Parse natural language text into a structured intent.

    Args:
        text: Natural language CAD request (e.g., "vẽ phòng 5x4")

    Returns:
        Intent dictionary with name, params, and type
    """
    intent = _intent_parser.parse(text)
    if intent:
        return {
            "success": True,
            "intent": intent.to_dict()
        }
    return {
        "success": False,
        "error": "Failed to parse intent",
        "text": text
    }


@mcp.tool(
    name="execute_intent",
    description=(
        "Execute a natural language CAD intent with full validation. "
        "This is the main entry point for AI CAD Assistant functionality. "
        "Parses the text, validates safety, generates execution plan, "
        "and executes with runtime validation."
    )
)
def execute_intent(text: str) -> dict[str, Any]:
    """
    Execute a natural language CAD intent end-to-end.

    Flow:
    1. Parse text into intent
    2. Validate safety
    3. Generate execution plan
    4. Execute with runtime validation
    5. Update context memory

    Args:
        text: Natural language CAD request

    Returns:
        Execution result with entities created
    """
    # Step 1: Parse intent
    intent = _intent_parser.parse(text)
    if not intent:
        return {
            "success": False,
            "error": "Failed to parse intent",
            "text": text
        }

    # Step 2: Safety validation
    is_safe, results = _validator.is_safe_to_execute(intent)
    if not is_safe:
        errors = [r.message for r in results if r.level.value == "error"]
        return {
            "success": False,
            "error": "Safety validation failed",
            "validation_errors": errors
        }

    # Step 3: Generate execution plan
    plan = _intent_planner.generate_plan(intent)

    # Step 4: Execute plan using Direct COM API
    entities_created = []
    for step in plan.steps:
        if step.com_api_func:
            # Use Direct COM API (preferred)
            try:
                # Get adapter and layer from params
                layer = step.params.get("layer", "Walls")

                # Execute the COM API operation based on step name
                if "wall" in step.name.lower() or "line" in step.name.lower():
                    result = _adapter.draw_line(
                        x1=step.params.get("x1", 0),
                        y1=step.params.get("y1", 0),
                        x2=step.params.get("x2", 0),
                        y2=step.params.get("y2", 0),
                        layer=layer
                    )
                    entities_created.append({
                        "step": step.step_id,
                        "command": f"LINE {step.params.get('x1')},{step.params.get('y1')} {step.params.get('x2')},{step.params.get('y2')}",
                        "entities": 1
                    })
                elif "circle" in step.name.lower() or "column" in step.name.lower():
                    result = _adapter.draw_circle(
                        x=step.params.get("x", 0),
                        y=step.params.get("y", 0),
                        radius=step.params.get("radius", 1),
                        layer=layer
                    )
                    entities_created.append({
                        "step": step.step_id,
                        "command": f"CIRCLE {step.params.get('x')},{step.params.get('y')} {step.params.get('radius')}",
                        "entities": 1
                    })
                elif "text" in step.name.lower():
                    result = _adapter.draw_text(
                        text=step.params.get("text", ""),
                        x=step.params.get("x", 0),
                        y=step.params.get("y", 0),
                        height=step.params.get("height", 2.5),
                        layer=layer
                    )
                    entities_created.append({
                        "step": step.step_id,
                        "command": f"TEXT {step.params.get('text')}",
                        "entities": 1
                    })
                elif "rectangle" in step.name.lower():
                    result = _adapter.draw_rectangle(
                        x1=step.params.get("x1", 0),
                        y1=step.params.get("y1", 0),
                        x2=step.params.get("x2", 0),
                        y2=step.params.get("y2", 0),
                        layer=layer
                    )
                    entities_created.append({
                        "step": step.step_id,
                        "command": f"RECTANGLE {step.params.get('x1')},{step.params.get('y1')} {step.params.get('x2')},{step.params.get('y2')}",
                        "entities": 4  # 4 lines for rectangle
                    })
                elif "polyline" in step.name.lower():
                    points = step.params.get("points", [])
                    result = _adapter.draw_polyline(
                        points=points,
                        closed=step.params.get("closed", False),
                        layer=layer
                    )
                    entities_created.append({
                        "step": step.step_id,
                        "command": f"PLINE {len(points)} points",
                        "entities": 1
                    })
                else:
                    # Fallback to command-based execution
                    result = _controller.execute_with_validation(
                        step.command,
                        validate_entity_increase=True
                    )
                    if result.success:
                        entities_created.append({
                            "step": step.step_id,
                            "command": step.command,
                            "entities": result.entity_count_after - result.entity_count_before
                        })
                    else:
                        return {
                            "success": False,
                            "error": f"Step {step.step_id} failed",
                            "step": step.step_id,
                            "message": result.message
                        }
            except Exception as e:
                logger.error(f"COM API operation {step.step_id} failed: {e}")
                return {
                    "success": False,
                    "error": f"Step {step.step_id} failed",
                    "step": step.step_id,
                    "message": str(e)
                }
        else:
            # Fallback to command-based execution
            result = _controller.execute_with_validation(
                step.command,
                validate_entity_increase=True
            )
            if result.success:
                entities_created.append({
                    "step": step.step_id,
                    "command": step.command,
                    "entities": result.entity_count_after - result.entity_count_before
                })
            else:
                return {
                    "success": False,
                    "error": f"Step {step.step_id} failed",
                    "step": step.step_id,
                    "message": result.message
                }

    # Step 5: Update context memory
    if intent.name == "create_room":
        _controller.update_last_room({
            "width": intent.params.get("width"),
            "height": intent.params.get("height"),
            "name": intent.params.get("name")
        })
    if intent.name == "set_layer":
        _controller.update_current_layer(intent.params.get("layer_name"))

    return {
        "success": True,
        "intent": intent.to_dict(),
        "plan_id": plan.plan_id,
        "entities_created": len(entities_created),
        "details": entities_created
    }


@mcp.tool(
    name="execute_intent_sequence",
    description=(
        "Execute a sequence of CAD intents separated by semicolons or newlines. "
        "Each intent is validated and executed in order."
    )
)
def execute_intent_sequence(text: str) -> dict[str, Any]:
    """
    Execute multiple intents from a single text input.

    Args:
        text: Multiple commands separated by ; or newline

    Returns:
        Results for each intent
    """
    intents = _intent_parser.parse_sequence(text)
    if not intents:
        return {
            "success": False,
            "error": "No valid intents found",
            "text": text
        }

    results = []
    for intent in intents:
        # Safety validation
        is_safe, validation_results = _validator.is_safe_to_execute(intent)
        if not is_safe:
            results.append({
                "intent": intent.name,
                "success": False,
                "error": "Safety validation failed"
            })
            continue

        # Execute
        plan = _intent_planner.generate_plan(intent)
        success = True
        for step in plan.steps:
            result = _controller.execute_with_validation(step.command)
            if not result.success:
                success = False
                break

        results.append({
            "intent": intent.name,
            "success": success,
            "plan_id": plan.plan_id
        })

    return {
        "success": True,
        "intents_executed": len(results),
        "results": results
    }


@mcp.tool(
    name="get_context",
    description=(
        "Get current context memory including last room, current layer, "
        "and last entities."
    )
)
def get_context() -> dict[str, Any]:
    """
    Get current context memory.

    Returns:
        Dictionary with context information
    """
    return _controller.get_context()


@mcp.tool(
    name="reset_context",
    description="Reset context memory."
)
def reset_context() -> str:
    """Reset context memory."""
    _controller.reset_context()
    _intent_planner.reset_context()
    return "Context memory reset"


# =============================================================================
# Main Entry Point
# =============================================================================

if __name__ == "__main__":
    logger.info("Starting AutoCAD MCP Server...")
    logger.info("Architecture:")
    logger.info("  - runtime_controller: Self-healing with runtime validation")
    logger.info("  - command_builder: Type-safe command builders")
    logger.info("  - autocad_adapter: High-level API using direct COM API")
    mcp.run()
