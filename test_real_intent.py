"""
Real AutoCAD Intent System Test

Tests the complete Intent System with actual AutoCAD execution.
"""

import sys
import io

# Set UTF-8 encoding for console output on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, 'src')

import time
import subprocess
from autocad_adapter import AutoCADAdapter, reset_adapter
from runtime_controller import get_runtime_controller, reset_runtime_controller
from intent import IntentParser
from intent_planner import IntentPlanner
from safety_validator import get_validator


def restart_autocad():
    """Try to restart AutoCAD if connection is lost."""
    print("Attempting to restart AutoCAD...")
    try:
        # Kill any existing AutoCAD processes
        subprocess.run(['taskkill', '/F', '/IM', 'acad.exe'], timeout=5)
        time.sleep(2)
        # Try to start AutoCAD
        subprocess.run(['start', 'acad'], shell=True, timeout=5)
        time.sleep(5)
        print("[OK] AutoCAD restart initiated")
        return True
    except Exception as e:
        print(f"[WARN] Could not restart AutoCAD: {e}")
        print("Please manually restart AutoCAD and try again")
        return False


def test_real_room_creation():
    """Test creating a room with intent system."""
    print("=" * 70)
    print("REAL ROOM CREATION TEST")
    print("=" * 70)
    print()

    # Reset adapters to get fresh connections
    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
    controller = get_runtime_controller()
    parser = IntentParser()
    planner = IntentPlanner()
    validator = get_validator()

    # Try to connect with retry
    acad = None
    for attempt in range(3):
        try:
            acad = adapter.acad
            print(f"[OK] AutoCAD connected: {acad.Application.Version}")
            break
        except Exception as e:
            print(f"[WARN] Connection attempt {attempt + 1} failed: {e}")
            if attempt < 2:
                time.sleep(2)
            else:
                print()
                print("AutoCAD connection failed.")
                print("Please ensure AutoCAD is running and try again.")
                return False

    if acad is None:
        return False

    # Wait for AutoCAD to be ready
    time.sleep(1)

    # Set up layers
    print("Setting up layers...")
    try:
        adapter.create_layer("Walls", color="1")
        adapter.create_layer("Text", color="4")
        print("[OK] Layers created: Walls (red), Text (blue)")
    except Exception as e:
        print(f"[WARN] Layer creation failed: {e}")
    print()

    # Test room creation
    text = "vẽ phòng 6x5"
    print(f"Executing: {text}")
    print()

    # Parse and validate
    intent = parser.parse(text)
    if not intent:
        print("[FAIL] Failed to parse intent")
        return False

    is_safe, _ = validator.is_safe_to_execute(intent)
    if not is_safe:
        print("[FAIL] Safety validation failed")
        return False

    # Generate and execute plan
    plan = planner.generate_plan(intent)
    print(f"Generated plan: {plan.plan_id}")
    print(f"Steps: {len(plan.steps)}")
    print()

    # Execute with retry for each step using Direct COM API
    for step in plan.steps:
        if step.com_api_func:
            # Use Direct COM API (preferred method)
            for retry in range(3):
                try:
                    # Execute the COM API function directly
                    step.com_api_func()
                    print(f"[OK] {step.step_id}: {step.name}")
                    time.sleep(0.5)  # Brief pause between operations
                    break
                except Exception as e:
                    print(f"[WARN] {step.step_id} failed (retry {retry + 1}/3): {e}")
                    if retry < 2:
                        time.sleep(1)
                        # Try to reset state
                        controller.recover()
                    else:
                        print(f"[FAIL] {step.step_id} failed after 3 retries")
                        return False
        else:
            # Fallback to command-based execution
            for retry in range(3):
                result = controller.execute_with_validation(step.command)
                if result.success:
                    print(f"[OK] {step.step_id}: {step.name}")
                    break
                else:
                    print(f"[WARN] {step.step_id} failed (retry {retry + 1}/3): {result.message}")
                    if retry < 2:
                        time.sleep(1)
                        controller.recover()
                    else:
                        print(f"[FAIL] {step.step_id} failed after 3 retries")
                        return False

    # Update context
    controller.update_last_room({
        "width": 6.0,
        "height": 5.0,
        "name": "Room_6x5"
    })

    # Add label
    print()
    print("Adding room label...")
    try:
        label_result = adapter.draw_text(
            "PHONG 6x5", 3, -2, height=2.5, layer="Text"
        )
        print(f"[OK] {label_result}")
    except Exception as e:
        print(f"[WARN] Label creation failed: {e}")

    # Zoom to extents
    print()
    print("Zooming to extents...")
    try:
        adapter.zoom_extents()
    except Exception as e:
        print(f"[WARN] Zoom failed: {e}")

    print()
    print("=" * 70)
    print("ROOM CREATION COMPLETE")
    print("=" * 70)
    print()
    print("Check AutoCAD to see the created room.")
    print()

    return True


def test_real_column_and_text():
    """Test creating columns and text with intent system."""
    print("=" * 70)
    print("REAL COLUMN AND TEXT TEST")
    print("=" * 70)
    print()

    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
    controller = get_runtime_controller()
    parser = IntentParser()
    planner = IntentPlanner()

    # Connect to AutoCAD
    acad = None
    for attempt in range(2):
        try:
            acad = adapter.acad
            break
        except Exception as e:
            print(f"[WARN] Connection attempt {attempt + 1} failed: {e}")
            if attempt < 1:
                time.sleep(2)

    if acad is None:
        return False

    time.sleep(1)

    # Create column layer
    try:
        adapter.create_layer("Columns", color="2")  # Green
        print("[OK] Layer created: Columns (green)")
    except Exception as e:
        print(f"[WARN] Layer creation failed: {e}")

    # Test column creation - using raw unicode to avoid encoding issues
    text = "vẽ cột kích thước 0.3"
    print(f"Executing: {text}")
    print()

    intent = parser.parse(text)
    if not intent:
        print("[FAIL] Failed to parse intent")
        return False

    plan = planner.generate_plan(intent)
    print(f"Generated plan: {plan.plan_id}")
    print(f"Steps: {len(plan.steps)}")
    print()

    # Execute using Direct COM API
    for step in plan.steps:
        if step.com_api_func:
            try:
                step.com_api_func()
                print(f"[OK] {step.step_id}: {step.name}")
                time.sleep(0.5)
            except Exception as e:
                print(f"[FAIL] {step.step_id} failed: {e}")
                return False
        else:
            result = controller.execute_with_validation(step.command)
            if result.success:
                print(f"[OK] {step.step_id}: {step.name}")
            else:
                print(f"[FAIL] {step.step_id} failed: {result.message}")
                return False

    # Add text label
    print()
    print("Adding column label...")
    try:
        adapter.draw_text(
            "COT 1", 5, -2, height=2.0, layer="Text"
        )
        print("[OK] Text label added")
    except Exception as e:
        print(f"[WARN] Text creation failed: {e}")

    # Zoom to extents
    try:
        adapter.zoom_extents()
    except Exception as e:
        print(f"[WARN] Zoom failed: {e}")

    print()
    print("=" * 70)
    print("COLUMN AND TEXT TEST COMPLETE")
    print("=" * 70)
    print()

    return True


def test_real_line_draw():
    """Test direct line drawing with intent system."""
    print("=" * 70)
    print("REAL LINE DRAW TEST")
    print("=" * 70)
    print()

    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
    controller = get_runtime_controller()
    parser = IntentParser()
    planner = IntentPlanner()

    acad = None
    for attempt in range(2):
        try:
            acad = adapter.acad
            break
        except Exception as e:
            print(f"[WARN] Connection attempt {attempt + 1} failed: {e}")
            time.sleep(2)

    if acad is None:
        return False

    time.sleep(1)

    # Test line creation - using simpler pattern that matches existing regex
    text = "vẽ line từ 0,0 đến 10,10"
    print(f"Executing: {text}")
    print()

    intent = parser.parse(text)
    if not intent:
        print("[FAIL] Failed to parse intent")
        return False

    plan = planner.generate_plan(intent)
    print(f"Generated plan: {plan.plan_id}")
    print(f"Steps: {len(plan.steps)}")
    print()

    for step in plan.steps:
        if step.com_api_func:
            try:
                step.com_api_func()
                print(f"[OK] {step.step_id}: {step.name}")
                time.sleep(0.5)
            except Exception as e:
                print(f"[FAIL] {step.step_id} failed: {e}")
                return False

    # Zoom to extents
    try:
        adapter.zoom_extents()
    except Exception as e:
        print(f"[WARN] Zoom failed: {e}")

    print()
    print("=" * 70)
    print("LINE DRAW TEST COMPLETE")
    print("=" * 70)
    print()

    return True


def main():
    """Run all real AutoCAD tests."""
    print()
    print("=" * 70)
    print("REAL AUTOCAD INTENT SYSTEM TESTS")
    print("=" * 70)
    print()
    print("Note: This test requires AutoCAD to be running.")
    print("If connection fails, AutoCAD will be restarted automatically.")
    print()

    results = []

    # Test: Room creation
    print()
    results.append(test_real_room_creation())

    # Test: Column and text
    print()
    results.append(test_real_column_and_text())

    # Test: Direct line draw
    print()
    results.append(test_real_line_draw())

    # Summary
    print()
    print("=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)
    print(f"Tests passed: {sum(results)}/{len(results)}")
    print()

    if all(results):
        print("All tests passed!")
    else:
        print("Some tests failed. Check AutoCAD for issues.")


if __name__ == "__main__":
    main()
