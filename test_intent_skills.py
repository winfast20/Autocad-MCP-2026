"""
Intent System with Skills Integration Test

Tests the complete flow: Natural Language -> Intent -> Skill Execution
"""

import sys
import io

# Set UTF-8 encoding for console output on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, 'src')

import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from runtime_controller import get_runtime_controller, reset_runtime_controller
from intent import IntentParser
from intent_planner import IntentPlanner
from safety_validator import get_validator


def test_intent_to_skill_flow():
    """Test complete flow from natural language to skill execution."""
    print("=" * 70)
    print("TEST: Intent to Skill Flow")
    print("=" * 70)

    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
    controller = get_runtime_controller()
    parser = IntentParser()
    planner = IntentPlanner()
    validator = get_validator()

    time.sleep(1)

    # Connect to AutoCAD
    acad = None
    for attempt in range(2):
        try:
            acad = adapter.acad
            print(f"[OK] AutoCAD connected: {acad.Application.Version}")
            break
        except Exception as e:
            print(f"[WARN] Connection attempt {attempt + 1} failed: {e}")
            time.sleep(2)

    if acad is None:
        print("[FAIL] Could not connect to AutoCAD")
        return False

    # Create layers
    try:
        adapter.create_layer("Walls", color="1")
        adapter.create_layer("Text", color="4")
        print("[OK] Layers created")
    except Exception as e:
        print(f"[WARN] Layer creation failed: {e}")

    print()

    # Test cases: natural language -> expected intent
    test_cases = [
        ("vẽ phòng 5x4", "create_room", "Room 5x4"),
        ("vẽ cột kích thước 0.3 tại vị trí x=5 y=5", "create_column", "Column 0.3"),
        ("vẽ line từ 0,0 đến 8,8", "draw_line", "Line 0,0 to 8,8"),
    ]

    all_passed = True

    for i, (text, expected_intent, description) in enumerate(test_cases):
        print(f"Test {i+1}: {description}")
        print(f"  Input: {text}")

        # Parse intent
        intent = parser.parse(text)
        if not intent:
            print(f"  [FAIL] Failed to parse intent")
            all_passed = False
            continue

        print(f"  Parsed: {intent.name}")

        # Validate
        is_safe, results = validator.is_safe_to_execute(intent)
        if not is_safe:
            print(f"  [FAIL] Safety validation failed")
            all_passed = False
            continue

        # Generate plan
        plan = planner.generate_plan(intent)
        print(f"  Plan steps: {len(plan.steps)}")

        # Execute using Direct COM API
        success = True
        for step in plan.steps:
            if step.com_api_func:
                try:
                    step.com_api_func()
                    print(f"  [OK] Executed: {step.step_id}")
                    time.sleep(0.5)
                except Exception as e:
                    print(f"  [FAIL] Execution error: {e}")
                    success = False
                    all_passed = False
            else:
                result = controller.execute_with_validation(step.command)
                if result.success:
                    print(f"  [OK] Executed: {step.step_id}")
                else:
                    print(f"  [FAIL] Execution failed: {result.message}")
                    success = False
                    all_passed = False

        print()

    # Zoom to extents
    adapter.zoom_extents()
    print("[OK] Zoomed to extents")

    print()
    print("=" * 70)
    if all_passed:
        print("INTENT TO SKILL FLOW TEST PASSED")
    else:
        print("INTENT TO SKILL FLOW TEST FAILED")
    print("=" * 70)
    print()

    return all_passed


def main():
    """Run integration test."""
    print()
    print("=" * 70)
    print("INTENT SYSTEM WITH SKILLS INTEGRATION TEST")
    print("=" * 70)
    print()
    print("This test verifies the complete flow:")
    print("  Natural Language -> Intent -> Plan -> Direct COM API -> AutoCAD")
    print()

    result = test_intent_to_skill_flow()

    if result:
        print("All tests passed! Check AutoCAD for the created geometry.")
    else:
        print("Some tests failed.")


if __name__ == "__main__":
    main()
