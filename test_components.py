"""
Test module for AutoCAD MCP Server components with runtime validation.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


def test_command_builder():
    """Test command builder functions."""
    from command_builder import (
        Point,
        build_text_command,
        build_line_command,
        build_circle_command,
        build_polyline_command,
    )

    print("Testing command builders...")

    # Test TEXT command
    cmd = build_text_command("Hello", Point(10, 10), height=3.0)
    assert "TEXT" in cmd
    assert "10,10" in cmd
    assert "3.0" in cmd
    print(f"  TEXT: {repr(cmd)}")

    # Test LINE command
    cmd = build_line_command((0, 0), (10, 10), (20, 5))
    assert "LINE" in cmd
    assert "0,0" in cmd
    assert "10,10" in cmd
    assert "20,5" in cmd
    print(f"  LINE: {repr(cmd)}")

    # Test CIRCLE command
    cmd = build_circle_command((5, 5), radius=3)
    assert "CIRCLE" in cmd
    assert "5,5" in cmd
    assert "3" in cmd
    print(f"  CIRCLE: {repr(cmd)}")

    # Test PLINE command
    cmd = build_polyline_command([(0, 0), (10, 0), (10, 10), (0, 10)], close=True)
    assert "PLINE" in cmd
    assert "c" in cmd
    print(f"  PLINE: {repr(cmd)}")

    print("All command builder tests passed!")


def test_runtime_controller():
    """Test runtime controller (without actual AutoCAD)."""
    from runtime_controller import (
        AutoCADRuntimeController,
        AutoCADState,
        get_runtime_controller
    )

    print("\nTesting runtime controller...")

    controller = AutoCADRuntimeController(timeout=2.0, max_retries=2)

    # Test initial state
    assert controller.state == AutoCADState.IDLE
    print("  Initial state: IDLE")

    # Test is_idle
    assert controller.is_autocad_idle() == True
    print("  is_autocad_idle() returns True")

    # Test is_busy
    assert controller.is_autocad_busy() == False
    print("  is_autocad_busy() returns False")

    # Test get_status
    status = controller.get_status()
    assert "state" in status
    assert "validation_stats" in status
    print(f"  get_status() returns state: {status['state']}")

    # Test validation stats
    stats = controller.validation_stats
    assert stats.total_validations == 0
    print("  Validation stats initialized correctly")

    print("All runtime controller tests passed!")


def test_adapter():
    """Test adapter initialization."""
    from src.autocad_adapter import AutoCADAdapter

    print("\nTesting adapter...")

    adapter = AutoCADAdapter()

    # Test adapter has required methods
    assert hasattr(adapter, 'draw_line')
    assert hasattr(adapter, 'draw_text')
    assert hasattr(adapter, 'draw_circle')
    assert hasattr(adapter, 'draw_polyline')
    assert hasattr(adapter, 'draw_rectangle')
    assert hasattr(adapter, 'zoom_extents')
    print("  Adapter has all required methods")

    # Note: Adapter may or may not have controller attached depending on initialization
    print("  Adapter initialization complete")

    print("Adapter test passed!")


def test_execution_flow():
    """Test the complete execution flow."""
    from runtime_controller import AutoCADRuntimeController
    from command_builder import build_text_command, Point

    print("\nTesting execution flow...")

    controller = AutoCADRuntimeController(timeout=2.0, max_retries=2)

    # Build a complete TEXT command
    command = build_text_command("Test", Point(5, 5), height=2.5)
    print(f"  Built command: {repr(command)}")

    # Verify command has all newlines
    assert command.count('\n') >= 4  # At least 4 newlines for TEXT
    print("  Command has sufficient newlines")

    # Verify command starts with TEXT
    assert command.startswith("TEXT")
    print("  Command starts with TEXT")

    print("Execution flow test passed!")


if __name__ == "__main__":
    print("=" * 60)
    print("AutoCAD MCP Server - Component Tests")
    print("=" * 60)

    test_command_builder()
    test_runtime_controller()
    test_adapter()
    test_execution_flow()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
