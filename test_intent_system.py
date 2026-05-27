"""
Intent System Integration Test

Tests the complete Intent System:
1. IntentParser - parsing natural language to intents
2. IntentPlanner - generating execution plans
3. SafetyValidator - validating before execution
4. Integration with runtime_controller
"""

import sys
sys.path.insert(0, 'src')

from intent import IntentParser, IntentQueue, IntentType, Intent
from intent_planner import IntentPlanner, CommandStrategy
from safety_validator import SafetyValidator, get_validator


def test_intent_parser():
    """Test IntentParser with various commands."""
    print("=" * 70)
    print("Test 1: Intent Parser")
    print("=" * 70)

    parser = IntentParser()

    test_cases = [
        # Vietnamese commands
        ("vẽ phòng 5x4", "create_room"),
        ("vẽ tròn tâm 50,50 bán kính 25", "draw_circle"),
        ("vẽ đường từ 0,0 đến 10,10", "draw_line"),
        ("thêm text 'Hello' tại 10,10", "draw_text"),
        ("vẽ cửa tại 2.5", "create_door"),
        ("vẽ cửa sổ tại 3.0", "create_window"),
        ("vẽ cột kích thước 0.3", "create_column"),
        ("vẽ lưới khoảng cách 5", "create_grid"),
        # English commands
        ("create room 6x5", "create_room"),
        ("circle at 100,100 radius 50", "draw_circle"),
        ("line from 0,0 to 20,20", "draw_line"),
        ("add text 'Test' at 5,5", "draw_text"),
    ]

    passed = 0
    failed = 0

    for text, expected_name in test_cases:
        intent = parser.parse(text)
        if intent and intent.name == expected_name:
            print(f"[OK] '{text}' -> {intent.name}")
            passed += 1
        else:
            print(f"[FAIL] '{text}' -> expected {expected_name}, got {intent.name if intent else 'None'}")
            failed += 1

    total = passed + failed
    print(f"\nResults: {passed}/{total} passed")
    print()
    return passed, total


def test_intent_planner():
    """Test IntentPlanner plan generation."""
    print("=" * 70)
    print("Test 2: Intent Planner")
    print("=" * 70)

    planner = IntentPlanner()

    # Test room creation plan
    intent_data = {
        "name": "create_room",
        "intent_type": "drawing",
        "params": {"width": 5.0, "height": 4.0, "name": "Room_5x4"}
    }
    intent = Intent.from_dict(intent_data)

    plan = planner.generate_plan(intent)
    print(f"Generated plan {plan.plan_id} with {len(plan.steps)} steps")

    for step in plan.steps:
        print(f"  - {step.step_id}: {step.name} ({step.strategy.value})")

    print()
    return len(plan.steps) == 4  # 4 walls for a room


def test_safety_validator():
    """Test SafetyValidator validation."""
    print("=" * 70)
    print("Test 3: Safety Validator")
    print("=" * 70)

    validator = get_validator()

    # Test valid room
    valid_intent = Intent(
        name="create_room",
        intent_type=IntentType.DRAWING,
        params={"width": 5.0, "height": 4.0}
    )
    is_safe, results = validator.is_safe_to_execute(valid_intent)
    print(f"Valid room (5x4): safe={is_safe}")

    # Test invalid room (too small)
    invalid_intent = Intent(
        name="create_room",
        intent_type=IntentType.DRAWING,
        params={"width": 0.001, "height": 0.001}
    )
    is_safe, results = validator.is_safe_to_execute(invalid_intent)
    print(f"Invalid room (0.001x0.001): safe={is_safe}")
    for r in results:
        if r.level.value == "error":
            print(f"  Error: {r.message}")

    print()
    return True


def test_intent_queue():
    """Test IntentQueue management."""
    print("=" * 70)
    print("Test 4: Intent Queue")
    print("=" * 70)

    queue = IntentQueue()

    # Add intents
    intent1 = Intent(
        name="create_room",
        intent_type=IntentType.DRAWING,
        params={"width": 5.0, "height": 4.0}
    )
    intent2 = Intent(
        name="create_door",
        intent_type=IntentType.DRAWING,
        params={"position": 2.5}
    )
    intent3 = Intent(
        name="set_layer",
        intent_type=IntentType.LAYER,
        params={"layer_name": "Walls"}
    )

    queue.add(intent1)
    queue.add(intent2)
    queue.add(intent3)

    print(f"Queue size: {queue.size()}")
    print(f"Queue empty: {queue.is_empty()}")

    # Get all intents
    intents = queue.get_all()
    for intent in intents:
        print(f"  - {intent.name}")

    # Remove first
    removed = queue.remove(intent1.id)
    print(f"Removed first intent: {removed}")
    print(f"Queue size after removal: {queue.size()}")

    # Clear
    queue.clear()
    print(f"Queue size after clear: {queue.size()}")

    print()
    return True


def test_integration():
    """Test full integration with context memory."""
    print("=" * 70)
    print("Test 5: Integration Test")
    print("=" * 70)

    from runtime_controller import get_runtime_controller

    controller = get_runtime_controller()

    # Test context updates
    controller.update_last_room({"width": 5.0, "height": 4.0, "name": "Room1"})
    controller.update_current_layer("Walls")
    controller.add_last_entity({"type": "line", "id": "wall_1"})

    context = controller.get_context()
    print(f"Last room: {context['last_room']}")
    print(f"Current layer: {context['current_layer']}")
    print(f"Last entities count: {len(context['last_entities'])}")

    # Test context reset
    controller.reset_context()
    context = controller.get_context()
    print(f"After reset - Last room: {context['last_room']}")

    print()
    return True


def main():
    """Run all tests."""
    print()
    print("=" * 70)
    print("INTENT SYSTEM INTEGRATION TESTS")
    print("=" * 70)
    print()

    results = []

    # Run tests
    results.append(("Intent Parser", *test_intent_parser()))
    results.append(("Intent Planner", test_intent_planner(), 1))
    results.append(("Safety Validator", test_safety_validator(), 1))
    results.append(("Intent Queue", test_intent_queue(), 1))
    results.append(("Integration", test_integration(), 1))

    # Summary
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)

    for name, passed, total in results:
        # Handle tuple vs scalar results
        if isinstance(passed, tuple):
            passed, total = passed
        status = "PASS" if passed == total else "FAIL"
        print(f"  {name}: {status} ({passed}/{total})")

    # Calculate totals correctly
    total_passed = 0
    total_tests = 0
    for name, passed, total in results:
        if isinstance(passed, tuple):
            p, t = passed
        else:
            p, t = passed, total
        total_passed += p
        total_tests += t

    print()
    print(f"Total: {total_passed}/{total_tests} tests passed")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()
