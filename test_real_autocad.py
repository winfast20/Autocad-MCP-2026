"""
Real AutoCAD Test Script

This script tests the AutoCAD MCP Server with a real AutoCAD instance.

Prerequisites:
1. AutoCAD must be installed and running
2. AutoCAD COM interface must be properly registered

Usage:
    python test_real_autocad.py
"""

import sys
import time
sys.path.insert(0, 'src')

from runtime_controller import AutoCADRuntimeController
from command_builder import build_text_command, build_line_command, Point
from autocad_adapter import AutoCADAdapter


def test_autocad_connection():
    """Test AutoCAD connection."""
    print("=" * 60)
    print("Test 1: AutoCAD Connection")
    print("=" * 60)

    adapter = AutoCADAdapter()

    try:
        acad = adapter.acad
        print(f"[OK] AutoCAD instance obtained: {acad}")
        print(f"  Version: {acad.Application.Version if acad else 'N/A'}")
        return True
    except Exception as e:
        error_msg = str(e)
        print(f"[FAIL] Failed to connect to AutoCAD: {e}")

        # Check for specific error codes
        if "-2147221164" in error_msg:
            print("\n[ERROR] Class not registered - AutoCAD COM interface issue")
            print("  1. Close AutoCAD completely")
            print("  2. Open Command Prompt as Administrator")
            print("  3. Run: regsvr32 acad.exe")
            print("  4. Restart AutoCAD")
        elif "-2147418111" in error_msg:
            print("\n[ERROR] Call was rejected by callee - AutoCAD is busy")
            print("  1. Make sure AutoCAD is not waiting for input")
            print("  2. Press ESC in AutoCAD to cancel any active command")
            print("  3. Try again")
        else:
            print("\nNote: AutoCAD must be running and COM interface must be registered.")
            print("Try: regsvr32 acad.exe or restart AutoCAD")
        return False


def test_draw_operations(adapter):
    """Test drawing operations using direct COM API."""
    print("\n" + "=" * 60)
    print("Test 2: Drawing Operations (Direct COM API)")
    print("=" * 60)
    print("Note: Each drawing operation automatically zooms to extents\n")

    tests = [
        ("Line", lambda: adapter.draw_line(0, 0, 100, 100)),
        ("Circle", lambda: adapter.draw_circle(50, 50, 25)),
        ("Text", lambda: adapter.draw_text("Hello AutoCAD", 10, 10, height=3.0)),
        ("Rectangle", lambda: adapter.draw_rectangle(0, 0, 50, 30)),
        ("Arc", lambda: adapter.draw_arc(50, 50, 20, 0, 90)),
    ]

    results = []
    for name, func in tests:
        try:
            result = func()
            print(f"[OK] {name}: {result}")
            results.append((name, True, result))
        except Exception as e:
            print(f"[FAIL] {name}: {e}")
            results.append((name, False, str(e)))

    return results


def test_utility_commands(adapter, controller):
    """Test utility commands (UNDO, REDRAW, ZOOM)."""
    print("\n" + "=" * 60)
    print("Test 3: Utility Commands")
    print("=" * 60)

    # Test UNDO
    print("\n--- Test 3.1: UNDO Command ---")
    try:
        result = adapter.undo(1)
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] UNDO: {e}")

    # Test REDRAW
    print("\n--- Test 3.2: REDRAW Command ---")
    try:
        result = adapter.redraw()
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] REDRAW: {e}")

    # Test ZOOM EXTENTS
    print("\n--- Test 3.3: ZOOM EXTENTS ---")
    try:
        result = adapter.zoom_extents()
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] ZOOM EXTENTS: {e}")


def test_state_management(controller):
    """Test state management and validation."""
    print("\n" + "=" * 60)
    print("Test 4: State Management")
    print("=" * 60)

    # Test 1: Check idle state
    print("\n--- Test 4.1: Idle State ---")
    print(f"Is idle: {controller.is_autocad_idle()}")
    print(f"Is busy: {controller.is_autocad_busy()}")

    # Test 2: Get status
    print("\n--- Test 4.2: Controller Status ---")
    status = controller.get_status()
    print(f"State: {status['state']}")
    print(f"Timeout: {status['timeout']}s")
    print(f"Max retries: {status['max_retries']}")
    print(f"Entity baseline: {status['entity_baseline']}")

    # Test 3: Validation stats
    print("\n--- Test 4.3: Validation Stats ---")
    stats = status['validation_stats']
    for key, value in stats.items():
        print(f"  {key}: {value}")


def test_recovery_mechanism(controller):
    """Test recovery mechanism."""
    print("\n" + "=" * 60)
    print("Test 5: Recovery Mechanism")
    print("=" * 60)

    # Test 1: Ensure idle
    print("\n--- Test 5.1: Ensure Idle ---")
    result = controller.ensure_idle(max_retries=2)
    print(f"AutoCAD is idle: {result}")

    # Test 2: Recovery method
    print("\n--- Test 5.2: Recovery Method ---")
    print(f"Recover method exists: {hasattr(controller, 'recover')}")
    print(f"Recover method callable: {callable(controller.recover)}")

    # Test 3: Force reset
    print("\n--- Test 5.3: Force Reset ---")
    print(f"Force reset method exists: {hasattr(controller, 'force_reset')}")


def main():
    """Main test function."""
    print("=" * 60)
    print("AutoCAD MCP Server - Real AutoCAD Test")
    print("=" * 60)
    print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("This test verifies:")
    print("  1. Direct COM API drawing operations")
    print("  2. Automatic zoom extents after each drawing")
    print("  3. State management and recovery")
    print()

    # Test 1: Connection
    if not test_autocad_connection():
        print("\n" + "=" * 60)
        print("AutoCAD is not running or COM interface is not registered.")
        print("Please start AutoCAD and try again.")
        print("=" * 60)
        return

    # Create adapter and controller
    controller = AutoCADRuntimeController(timeout=5.0, max_retries=3)
    adapter = AutoCADAdapter()

    # Test 2: Drawing operations (with automatic zoom extents)
    test_draw_operations(adapter)

    # Test 3: Utility commands
    test_utility_commands(adapter, controller)

    # Test 4: State management
    test_state_management(controller)

    # Test 5: Recovery mechanism
    test_recovery_mechanism(controller)

    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print("All tests completed. Check results above for any failures.")
    print()
    print("Note: Direct COM API operations (draw_line, draw_circle, etc.)")
    print("      automatically zoom to extents after each drawing.")
    print("      SendCommand is NOT used for drawing operations.")
    print("=" * 60)


if __name__ == "__main__":
    main()
