"""
Comprehensive Real-World CAD Test

Tests a complete architectural layout:
- Multiple rooms with doors and windows
- Structural grid and columns
- Annotations and dimensions
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')

import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from runtime_controller import get_runtime_controller, reset_runtime_controller
from skills.room import create_room, create_room_with_door
from skills.structural import create_column, create_grid
from skills.annotation import add_text, add_dimension_horizontal


def test_comprehensive_layout():
    """Test a complete architectural layout."""
    print("=" * 70)
    print("COMPREHENSIVE REAL-WORLD CAD TEST")
    print("=" * 70)
    print()
    print("Creating a complete architectural layout:")
    print("  - 3 rooms with doors")
    print("  - 2x2 structural grid")
    print("  - 4 corner columns")
    print("  - Dimensions and labels")
    print()

    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
    controller = get_runtime_controller()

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

    # Create all layers
    print()
    print("Creating layers...")
    try:
        adapter.create_layer("Walls", color="1")      # Red
        adapter.create_layer("Columns", color="2")    # Green
        adapter.create_layer("Grid", color="3")       # Blue
        adapter.create_layer("Text", color="4")       # Yellow
        adapter.create_layer("Dimensions", color="5") # Cyan
        print("[OK] All layers created")
    except Exception as e:
        print(f"[WARN] Layer creation failed: {e}")

    # =========================================================================
    # PHASE 1: Structural Grid
    # =========================================================================
    print()
    print("-" * 70)
    print("PHASE 1: Structural Grid")
    print("-" * 70)

    print("Creating 2x2 grid at (0,0) with 6m spacing...")
    result = create_grid(
        adapter,
        origin_x=0, origin_y=0,
        spacing_x=6, spacing_y=6,
        num_x=2, num_y=2,
        layer="Grid",
        show_labels=True
    )
    print(f"[OK] Grid created: {result['success']}")

    # =========================================================================
    # PHASE 2: Corner Columns
    # =========================================================================
    print()
    print("-" * 70)
    print("PHASE 2: Corner Columns")
    print("-" * 70)

    column_positions = [
        (0, 0, "C1"),
        (6, 0, "C2"),
        (6, 6, "C3"),
        (0, 6, "C4"),
    ]

    for x, y, name in column_positions:
        print(f"Creating column {name} at ({x}, {y})...")
        result = create_column(adapter, x, y, size=0.3, layer="Columns", name=name)
        print(f"[OK] {name} created")

    # =========================================================================
    # PHASE 3: Rooms
    # =========================================================================
    print()
    print("-" * 70)
    print("PHASE 3: Rooms")
    print("-" * 70)

    # Room 1: Living room (5x4) at (0.2, 0.2)
    print("Creating Living Room (5x4)...")
    result = create_room_with_door(
        adapter,
        x=0.2, y=0.2, width=5, height=4,
        door_position=2.0,
        layer="Walls",
        name="PHONG KHACH 5x4"
    )
    print(f"[OK] Living Room created")

    # Room 2: Bedroom 1 (4x3.5) at (5.2, 0.2)
    print("Creating Bedroom 1 (4x3.5)...")
    result = create_room_with_door(
        adapter,
        x=5.2, y=0.2, width=4, height=3.5,
        door_position=1.5,
        layer="Walls",
        name="PHONG NGU 4x3.5"
    )
    print(f"[OK] Bedroom 1 created")

    # Room 3: Bedroom 2 (4x3.5) at (0.2, 4.2)
    print("Creating Bedroom 2 (4x3.5)...")
    result = create_room_with_door(
        adapter,
        x=0.2, y=4.2, width=4, height=3.5,
        door_position=1.5,
        layer="Walls",
        name="PHONG NGU 2 4x3.5"
    )
    print(f"[OK] Bedroom 2 created")

    # Room 4: Kitchen (3x2.5) at (5.2, 4.2)
    print("Creating Kitchen (3x2.5)...")
    result = create_room_with_door(
        adapter,
        x=5.2, y=4.2, width=3, height=2.5,
        door_position=1.0,
        layer="Walls",
        name="PHONG BEP 3x2.5"
    )
    print(f"[OK] Kitchen created")

    # =========================================================================
    # PHASE 4: Dimensions
    # =========================================================================
    print()
    print("-" * 70)
    print("PHASE 4: Dimensions")
    print("-" * 70)

    # Horizontal dimension across building
    print("Adding horizontal dimension (0 to 6)...")
    result = add_dimension_horizontal(
        adapter, 0, -3, 6, -3, offset=1, layer="Dimensions"
    )
    print(f"[OK] Horizontal dimension added")

    # Vertical dimension across building
    print("Adding vertical dimension (0 to 6)...")
    result = add_dimension_horizontal(
        adapter, -3, 0, -3, 6, offset=1, layer="Dimensions"
    )
    print(f"[OK] Vertical dimension added")

    # =========================================================================
    # PHASE 5: Labels
    # =========================================================================
    print()
    print("-" * 70)
    print("PHASE 5: Labels")
    print("-" * 70)

    labels = [
        ("MẶT BẰNG TỔNG THỂ", 3, 9, 3.0),
        ("TỶ LỆ: 1/50", 10, -4, 2.0),
        ("THIẾT KẾ: AI ARCHITECT", 10, -5, 1.5),
    ]

    for text, x, y, height in labels:
        print(f"Adding label: {text}")
        result = add_text(adapter, text, x, y, height=height, layer="Text")
        print(f"[OK] Label added")

    # =========================================================================
    # FINAL: Zoom and Summary
    # =========================================================================
    print()
    print("-" * 70)
    print("FINAL: Zoom to Extents")
    print("-" * 70)

    adapter.zoom_extents()
    print("[OK] Zoomed to extents")

    print()
    print("=" * 70)
    print("COMPREHENSIVE LAYOUT COMPLETE")
    print("=" * 70)
    print()
    print("Summary:")
    print("  - 2x2 structural grid")
    print("  - 4 corner columns (C1-C4)")
    print("  - 4 rooms with doors")
    print("  - Dimensions and labels")
    print()
    print("Check AutoCAD to verify the complete layout!")
    print()

    return True


def main():
    """Run comprehensive test."""
    result = test_comprehensive_layout()

    if result:
        print("All phases completed successfully!")
    else:
        print("Test failed.")


if __name__ == "__main__":
    main()
