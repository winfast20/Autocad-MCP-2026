"""
Floor Plan Test - 2 Rooms with Door

Tests the complete floor plan creation:
- Room 1: 5000x4000
- Room 2: 3000x4000
- Door between rooms
- Room labels
- Dimensions
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')

import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from runtime_controller import get_runtime_controller, reset_runtime_controller
from intent import IntentParser
from intent_planner import IntentPlanner
from safety_validator import get_validator


def setup_layers(adapter):
    """Setup standard layers."""
    print("[STEP 1] Setting up standard layers...")

    layers = [
        ("Walls", "1", "Red"),
        ("Text", "4", "Yellow"),
        ("Dimensions", "5", "Cyan"),
    ]

    for layer_name, color, color_name in layers:
        try:
            adapter.create_layer(layer_name, color=color)
            print(f"  [OK] Layer created: {layer_name} ({color_name})")
        except Exception as e:
            print(f"  [WARN] Layer {layer_name} may already exist: {e}")

    print()


def draw_room(adapter, x, y, width, height, layer="Walls", name=""):
    """Draw a room with 4 walls."""
    print(f"  Drawing room at ({x}, {y}), size {width}x{height}")

    # Wall 1: Bottom
    result = adapter.draw_line(x, y, x + width, y, layer=layer)
    print(f"    Wall 1 (bottom): {result}")

    # Wall 2: Right
    result = adapter.draw_line(x + width, y, x + width, y + height, layer=layer)
    print(f"    Wall 2 (right): {result}")

    # Wall 3: Top
    result = adapter.draw_line(x, y + height, x + width, y + height, layer=layer)
    print(f"    Wall 3 (top): {result}")

    # Wall 4: Left
    result = adapter.draw_line(x, y, x, y + height, layer=layer)
    print(f"    Wall 4 (left): {result}")

    # Add label if provided
    if name:
        label_result = adapter.draw_text(
            name, x + width / 2, y - 3, height=3.0, layer="Text"
        )
        print(f"    Label: {label_result}")

    print()


def draw_door_gap(adapter, x, y, width, layer="Walls"):
    """Create door gap by drawing wall segments."""
    door_width = 900  # 900mm standard door width

    # Left segment
    result = adapter.draw_line(x, y, x + (width - door_width) / 2, y, layer=layer)
    print(f"    Door left segment: {result}")

    # Right segment
    result = adapter.draw_line(
        x + (width - door_width) / 2 + door_width, y,
        x + width, y, layer=layer
    )
    print(f"    Door right segment: {result}")


def add_dimension_horizontal(adapter, x1, y1, x2, y2, offset=5, layer="Dimensions"):
    """Add horizontal dimension."""
    length = abs(x2 - x1)
    mid_x = (x1 + x2) / 2
    dim_y = min(y1, y2) - offset

    # Dimension line
    result = adapter.draw_line(x1, dim_y, x2, dim_y, layer=layer)

    # Extension lines
    result = adapter.draw_line(x1, y1, x1, dim_y, layer=layer)
    result = adapter.draw_line(x2, y2, x2, dim_y, layer=layer)

    # Dimension text
    result = adapter.draw_text(f"{length}", mid_x, dim_y - 3, height=2.5, layer=layer)

    return result


def add_dimension_vertical(adapter, x1, y1, x2, y2, offset=5, layer="Dimensions"):
    """Add vertical dimension."""
    length = abs(y2 - y1)
    mid_y = (y1 + y2) / 2
    dim_x = min(x1, x2) - offset

    # Dimension line
    result = adapter.draw_line(dim_x, y1, dim_x, y2, layer=layer)

    # Extension lines
    result = adapter.draw_line(x1, y1, dim_x, y1, layer=layer)
    result = adapter.draw_line(x2, y2, dim_x, y2, layer=layer)

    # Dimension text
    result = adapter.draw_text(f"{length}", dim_x - 3, mid_y, height=2.5, layer=layer, rotation=90)

    return result


def main():
    """Run floor plan creation."""
    print("=" * 70)
    print("FLOOR PLAN TEST - 2 ROOMS WITH DOOR")
    print("=" * 70)
    print()

    # Reset and connect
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

    print()

    # =========================================================================
    # STEP 1: Setup layers
    # =========================================================================
    setup_layers(adapter)

    # =========================================================================
    # STEP 2: Draw Room 1 (5000x4000) at origin
    # =========================================================================
    print("[STEP 2] Drawing Room 1 (5000x4000)...")
    draw_room(adapter, x=0, y=0, width=5000, height=4000, layer="Walls", name="PHONG 1 - 5000x4000")

    # =========================================================================
    # STEP 3: Draw Room 2 (3000x4000) adjacent to Room 1
    # =========================================================================
    print("[STEP 3] Drawing Room 2 (3000x4000)...")
    # Room 2 starts where Room 1 ends (x=5000)
    draw_room(adapter, x=5000, y=0, width=3000, height=4000, layer="Walls", name="PHONG 2 - 3000x4000")

    # =========================================================================
    # STEP 4: Add door between rooms
    # =========================================================================
    print("[STEP 4] Adding door between rooms...")
    # Door in Room 1's right wall (at x=5000, y=0 to y=4000)
    # We need to remove a segment from Room 2's left wall
    draw_door_gap(adapter, x=5000, y=0, width=3000, layer="Walls")
    print()

    # =========================================================================
    # STEP 5: Add dimensions
    # =========================================================================
    print("[STEP 5] Adding dimensions...")

    # Total width dimension
    result = add_dimension_horizontal(
        adapter, x1=0, y1=-10, x2=8000, y2=-10, offset=5, layer="Dimensions"
    )
    print(f"  Total width: {result}")

    # Room 1 width dimension
    result = add_dimension_horizontal(
        adapter, x1=0, y1=4100, x2=5000, y2=4100, offset=5, layer="Dimensions"
    )
    print(f"  Room 1 width: {result}")

    # Room 2 width dimension
    result = add_dimension_horizontal(
        adapter, x1=5000, y1=4100, x2=8000, y2=4100, offset=5, layer="Dimensions"
    )
    print(f"  Room 2 width: {result}")

    # Height dimension
    result = add_dimension_vertical(
        adapter, x1=-10, y1=0, x2=-10, y2=4000, offset=5, layer="Dimensions"
    )
    print(f"  Height: {result}")

    print()

    # =========================================================================
    # STEP 6: Zoom extents
    # =========================================================================
    print("[STEP 6] Zooming to extents...")
    adapter.zoom_extents()
    print("[OK] Done")

    print()
    print("=" * 70)
    print("FLOOR PLAN COMPLETE")
    print("=" * 70)
    print()
    print("Summary:")
    print("  - Room 1: 5000x4000 at (0, 0)")
    print("  - Room 2: 3000x4000 at (5000, 0)")
    print("  - Door: 900mm between rooms")
    print("  - Dimensions: Total width, room widths, height")
    print()
    print("Check AutoCAD to verify the floor plan.")
    print()

    return True


if __name__ == "__main__":
    main()
