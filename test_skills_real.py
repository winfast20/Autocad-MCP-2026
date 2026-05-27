"""
Real AutoCAD Skills Test

Tests all CAD skills with actual AutoCAD execution using Direct COM API.
"""

import sys
sys.path.insert(0, 'src')

import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from runtime_controller import reset_runtime_controller

# Import skills
from skills.room import create_room, create_room_with_door, create_room_with_window
from skills.structural import create_column, create_grid
from skills.annotation import add_text, add_dimension_horizontal


def test_room_skill():
    """Test room creation skill."""
    print("=" * 70)
    print("TEST: Room Skill")
    print("=" * 70)

    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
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
        adapter.create_layer("Grid", color="3")
        print("[OK] Layers created")
    except Exception as e:
        print(f"[WARN] Layer creation failed: {e}")

    print()

    # Test 1: Basic room
    print("Test 1: Create room 6x5 at (0,0)")
    result = create_room(adapter, 0, 0, 6, 5, layer="Walls", name="PHONG 6x5")
    print(f"  Result: {result['success']}")
    print(f"  Entities: {len(result.get('entities_created', []))}")
    print()

    # Test 2: Room with door
    print("Test 2: Create room 5x4 with door at 2.0")
    result = create_room_with_door(adapter, 7, 0, 5, 4, door_position=2.0, layer="Walls", name="PHONG CO CUA")
    print(f"  Result: {result['success']}")
    print(f"  Entities: {len(result.get('entities_created', []))}")
    print()

    # Test 3: Room with window
    print("Test 3: Create room 4x4 with window at 1.5")
    result = create_room_with_window(adapter, 0, 7, 4, 4, window_position=1.5, layer="Walls", name="PHONG CO CUA SO")
    print(f"  Result: {result['success']}")
    print(f"  Entities: {len(result.get('entities_created', []))}")
    print()

    # Zoom to extents
    adapter.zoom_extents()
    print("[OK] Zoomed to extents")

    print()
    print("=" * 70)
    print("ROOM SKILL TEST COMPLETE")
    print("=" * 70)
    print()

    return True


def test_structural_skill():
    """Test structural elements skill."""
    print("=" * 70)
    print("TEST: Structural Skill")
    print("=" * 70)

    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
    time.sleep(1)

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

    # Create layers
    try:
        adapter.create_layer("Columns", color="2")
        adapter.create_layer("Grid", color="3")
        print("[OK] Layers created")
    except Exception as e:
        print(f"[WARN] Layer creation failed: {e}")

    print()

    # Test 1: Single column
    print("Test 1: Create column at (5, 5) size 0.3")
    result = create_column(adapter, 5, 5, size=0.3, layer="Columns", name="COT 1")
    print(f"  Result: {result['success']}")
    print()

    # Test 2: Grid layout
    print("Test 2: Create 3x3 grid at (0,0) spacing 5")
    result = create_grid(adapter, 0, 0, spacing_x=5, spacing_y=5, num_x=3, num_y=3, layer="Grid", show_labels=True)
    print(f"  Result: {result['success']}")
    print(f"  Grid lines: {len(result.get('entities_created', []))}")
    print()

    # Zoom to extents
    adapter.zoom_extents()
    print("[OK] Zoomed to extents")

    print()
    print("=" * 70)
    print("STRUCTURAL SKILL TEST COMPLETE")
    print("=" * 70)
    print()

    return True


def test_annotation_skill():
    """Test annotation skill."""
    print("=" * 70)
    print("TEST: Annotation Skill")
    print("=" * 70)

    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
    time.sleep(1)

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

    # Create layers
    try:
        adapter.create_layer("Text", color="4")
        adapter.create_layer("Dimensions", color="5")
        print("[OK] Layers created")
    except Exception as e:
        print(f"[WARN] Layer creation failed: {e}")

    print()

    # Test 1: Simple text
    print("Test 1: Add text 'TEST ANNOTATION' at (5, 5)")
    result = add_text(adapter, "TEST ANNOTATION", 5, 5, height=2.5, layer="Text")
    print(f"  Result: {result['success']}")
    print()

    # Test 2: Dimension
    print("Test 2: Add horizontal dimension from (0,0) to (10,0)")
    result = add_dimension_horizontal(adapter, 0, 0, 10, 0, offset=2, layer="Dimensions")
    print(f"  Result: {result['success']}")
    print(f"  Entities: {len(result.get('entities_created', []))}")
    print()

    # Zoom to extents
    adapter.zoom_extents()
    print("[OK] Zoomed to extents")

    print()
    print("=" * 70)
    print("ANNOTATION SKILL TEST COMPLETE")
    print("=" * 70)
    print()

    return True


def main():
    """Run all skill tests."""
    print()
    print("=" * 70)
    print("REAL AUTOCAD SKILLS TEST")
    print("=" * 70)
    print()
    print("Note: This test requires AutoCAD to be running.")
    print()

    results = []

    # Test room skill
    results.append(test_room_skill())

    # Test structural skill
    results.append(test_structural_skill())

    # Test annotation skill
    results.append(test_annotation_skill())

    # Summary
    print()
    print("=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)
    print(f"Tests passed: {sum(results)}/{len(results)}")
    print()

    if all(results):
        print("All skills tested successfully!")
        print("Check AutoCAD to see the created geometry.")
    else:
        print("Some tests failed.")


if __name__ == "__main__":
    main()
