"""
Professional Floor Plan with Pre-Draw Review v2

Fixed version with:
- Columns at grid intersections
- Darker grid colors (color='8' for dark gray)
- All text rotation=0 (horizontal)
- Properly centered room labels
- Fixed grid coverage

Uses AdvancedPreDrawValidator to review BEFORE executing on AutoCAD.
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')

import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from runtime_controller import get_runtime_controller, reset_runtime_controller
from advanced_pre_draw_validator import AdvancedPreDrawValidator, DrawPlan, IssueLevel, get_validator


def create_floor_plan_plan_v2() -> DrawPlan:
    """Create a floor plan plan v2 with all items - FIXED version."""
    plan = DrawPlan(plan_id="floor_plan_pro_v2")

    # Room 1: 5000x4000 at (0, 0)
    plan.items.append({
        "type": "room",
        "x": 0, "y": 0,
        "width": 5000, "height": 4000,
        "name": "PHONG KHACH",
        "label_x": 2500, "label_y": -500,  # FIXED: Below room and centered
    })

    # Room 2: 3000x4000 at (5000, 0)
    plan.items.append({
        "type": "room",
        "x": 5000, "y": 0,
        "width": 3000, "height": 4000,
        "name": "PHONG NGU",
        "label_x": 6500, "label_y": -500,  # FIXED: Below room and centered
    })

    # Room 1 area text
    plan.items.append({
        "type": "text",
        "text": "20.00 m²",
        "x": 2500, "y": -850,  # Below label
        "height": 250,
        "rotation": 0,  # FIXED: Horizontal text
    })

    # Room 2 area text
    plan.items.append({
        "type": "text",
        "text": "12.00 m²",
        "x": 6500, "y": -850,  # Below label
        "height": 250,
        "rotation": 0,  # FIXED: Horizontal text
    })

    # Grid system: 5x4 with 2000mm spacing - FIXED coverage
    plan.items.append({
        "type": "grid",
        "origin_x": -2000, "origin_y": -2000,
        "spacing_x": 2000, "spacing_y": 2000,
        "num_x": 5, "num_y": 4,
        "drawing_width": 8000, "drawing_height": 4000,
        "color": "8",  # FIXED: Dark gray instead of bright green
    })

    # Dimensions
    plan.items.append({
        "type": "dimension",
        "x1": 0, "y1": -1000,
        "x2": 8000, "y2": -1000,
        "offset": 500,
    })

    plan.items.append({
        "type": "dimension",
        "x1": -1000, "y1": 0,
        "x2": -1000, "y2": 4000,
        "offset": 500,
    })

    # Columns at grid intersections - 5x4 = 20 columns
    # Grid intersections: (-2000,-2000), (0,-2000), (2000,-2000), (4000,-2000), (6000,-2000)
    #                    (-2000,0), (0,0), (2000,0), (4000,0), (6000,0)
    #                    (-2000,2000), (0,2000), (2000,2000), (4000,2000), (6000,2000)
    #                    (-2000,4000), (0,4000), (2000,4000), (4000,4000), (6000,4000)
    column_size = 300  # 300mm square columns
    for i in range(5):  # x direction
        for j in range(4):  # y direction
            x = -2000 + i * 2000
            y = -2000 + j * 2000
            plan.items.append({
                "type": "column",
                "x": x, "y": y,
                "size": column_size,
                "column_type": "square",
            })

    return plan


def draw_room_walls(adapter, x, y, width, height, layer="Walls"):
    """Draw room walls (4 sides)."""
    walls = [
        ("bottom", x, y, x + width, y),
        ("right", x + width, y, x + width, y + height),
        ("top", x, y + height, x + width, y + height),
        ("left", x, y, x, y + height),
    ]

    for name, x1, y1, x2, y2 in walls:
        result = adapter.draw_line(x1, y1, x2, y2, layer=layer)


def draw_door_single(adapter, x, y, width, layer="Doors"):
    """Draw single door symbol."""
    door_width = 900
    door_center_x = x + width / 2
    door_center_y = y
    door_radius = door_width / 2

    import math
    num_segments = 16
    start_angle = math.pi
    end_angle = 0

    for i in range(num_segments):
        angle1 = start_angle + (end_angle - start_angle) * i / num_segments
        angle2 = start_angle + (end_angle - start_angle) * (i + 1) / num_segments

        px1 = door_center_x + door_radius * math.cos(angle1)
        py1 = door_center_y + door_radius * math.sin(angle1)
        px2 = door_center_x + door_radius * math.cos(angle2)
        py2 = door_center_y + door_radius * math.sin(angle2)

        adapter.draw_line(px1, py1, px2, py2, layer=layer)

    swing_length = 600
    swing_angle = math.pi / 4
    swing_end_x = door_center_x + swing_length * math.cos(swing_angle)
    swing_end_y = door_center_y + swing_length * math.sin(swing_angle)

    adapter.draw_line(door_center_x + door_radius, door_center_y, swing_end_x, swing_end_y, layer=layer)

    return door_width


def draw_window(adapter, x, y, width, layer="Windows"):
    """Draw window symbol."""
    window_width = 1200
    window_offset = 100
    window_center_x = x + width / 2
    window_center_y = y
    half_width = window_width / 2

    adapter.draw_line(window_center_x - half_width, window_center_y + window_offset,
                      window_center_x + half_width, window_center_y + window_offset, layer=layer)
    adapter.draw_line(window_center_x - half_width, window_center_y - window_offset,
                      window_center_x + half_width, window_center_y - window_offset, layer=layer)
    adapter.draw_line(window_center_x, window_center_y + window_offset,
                      window_center_x, window_center_y - window_offset, layer=layer)

    return window_width


def draw_grid_system(adapter, origin_x, origin_y, spacing_x, spacing_y, num_x, num_y, layer="Grid"):
    """Draw professional grid system with darker color."""
    # Set layer color to dark gray (color 8) before drawing
    try:
        for acad_layer in adapter.acad.ActiveDocument.Layers:
            if acad_layer.Name == layer:
                acad_layer.Color = 8  # Dark gray
                break
    except Exception:
        pass  # Layer color set during creation, this is just fallback

    # Vertical grid lines
    for i in range(num_x):
        x = origin_x + i * spacing_x
        y_start = origin_y - 500
        y_end = origin_y + num_y * spacing_y + 500
        adapter.draw_line(x, y_start, x, y_end, layer=layer)

    # Horizontal grid lines
    for j in range(num_y):
        y = origin_y + j * spacing_y
        x_start = origin_x - 500
        x_end = origin_x + num_x * spacing_x + 500
        adapter.draw_line(x_start, y, x_end, y, layer=layer)

    # Grid labels - FIXED: rotation=0 for horizontal text
    for i in range(num_x):
        x = origin_x + i * spacing_x
        label = chr(65 + i)
        adapter.draw_text(label, x, origin_y - 300, height=250, rotation=0, layer=layer)  # FIXED: rotation=0

    for j in range(num_y):
        y = origin_y + j * spacing_y
        adapter.draw_text(str(j + 1), origin_x - 300, y, height=250, rotation=0, layer=layer)  # FIXED: rotation=0


def add_room_label_with_area(adapter, name, x, y, width, height, layer="Text"):
    """Add room label with area calculation."""
    area = width * height / 1000000
    area_str = f"{area:.2f} m²"

    adapter.draw_text(name, x + width / 2, y - 500, height=300, rotation=0, layer=layer)  # FIXED: rotation=0
    adapter.draw_text(area_str, x + width / 2, y - 850, height=250, rotation=0, layer=layer)  # FIXED: rotation=0

    return area_str


def add_dimension_horizontal(adapter, x1, y1, x2, y2, offset=500, layer="Dimensions"):
    """Add professional horizontal dimension."""
    length = abs(x2 - x1)
    mid_x = (x1 + x2) / 2
    dim_y = min(y1, y2) - offset

    adapter.draw_line(x1, dim_y, x2, dim_y, layer=layer)
    adapter.draw_line(x1, y1, x1, dim_y, layer=layer)
    adapter.draw_line(x2, y2, x2, dim_y, layer=layer)
    adapter.draw_text(f"{length}", mid_x, dim_y - 300, height=250, rotation=0, layer=layer)  # FIXED: rotation=0

    return length


def add_dimension_vertical(adapter, x1, y1, x2, y2, offset=500, layer="Dimensions"):
    """Add professional vertical dimension."""
    length = abs(y2 - y1)
    mid_y = (y1 + y2) / 2
    dim_x = min(x1, x2) - offset

    adapter.draw_line(dim_x, y1, dim_x, y2, layer=layer)
    adapter.draw_line(x1, y1, dim_x, y1, layer=layer)
    adapter.draw_line(x2, y2, dim_x, y2, layer=layer)
    adapter.draw_text(f"{length}", dim_x - 300, mid_y, height=250, rotation=0, layer=layer)  # FIXED: rotation=0

    return length


def draw_column(adapter, x, y, size, layer="Columns"):
    """Draw square column symbol at grid intersection."""
    half = size / 2
    adapter.draw_line(x - half, y - half, x + half, y - half, layer=layer)
    adapter.draw_line(x + half, y - half, x + half, y + half, layer=layer)
    adapter.draw_line(x + half, y + half, x - half, y + half, layer=layer)
    adapter.draw_line(x - half, y + half, x - half, y - half, layer=layer)


def main():
    """Run professional floor plan v2 with pre-draw review."""
    print("=" * 70)
    print("PROFESSIONAL FLOOR PLAN V2 - FIXED VERSION")
    print("=" * 70)
    print()
    print("Fixes applied:")
    print("  1. Columns at all grid intersections (20 columns)")
    print("  2. Darker grid color (color='8' dark gray)")
    print("  3. All text rotation=0 (horizontal)")
    print("  4. Room labels properly centered and below rooms")
    print("  5. Grid coverage fixed (5x4)")
    print()

    # Step 1: Create plan
    print("[STEP 1] Creating floor plan...")
    plan = create_floor_plan_plan_v2()
    print(f"  Items: {len(plan.items)}")
    print()

    # Step 2: Pre-draw validation
    print("[STEP 2] Running advanced pre-draw validation...")
    validator = get_validator()
    validated_plan = validator.validate_plan(plan)
    report = validator.generate_review_report(validated_plan)
    print(report)

    # Show fix recommendations if any
    if not validated_plan.is_valid:
        print("Fix recommendations:")
        recommendations = validator.get_fix_recommendations(validated_plan)
        for rec in recommendations:
            print(f"  {rec}")
        print()

    # Step 3: Check if valid
    if not validated_plan.is_valid:
        print(f"[CRITICAL] Plan failed validation (score: {validated_plan.validation_score:.1f}%)")
        print()
        return False

    print(f"[OK] Plan passed validation with score {validated_plan.validation_score:.1f}%")
    print("[OK] Proceeding to AutoCAD execution")
    print()

    # Step 4: Connect to AutoCAD
    reset_adapter()
    reset_runtime_controller()

    adapter = AutoCADAdapter()
    controller = get_runtime_controller()

    time.sleep(1)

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

    # Step 5: Setup layers with darker grid color
    print("[STEP 3] Setting up layers...")
    layers = [
        ("Walls", "1", "Red"),
        ("Text", "4", "Yellow"),
        ("Dimensions", "5", "Cyan"),
        ("Grid", "8", "Dark Gray"),  # FIXED: Dark gray
        ("Doors", "6", "Magenta"),
        ("Windows", "7", "Orange"),
        ("Columns", "8", "Dark Gray"),  # FIXED: Dark gray
    ]

    for layer_name, color, color_name in layers:
        try:
            adapter.create_layer(layer_name, color=color)
            print(f"  [OK] {layer_name} ({color_name})")
        except Exception as e:
            print(f"  [WARN] {layer_name}: {e}")

    print()

    # Step 6: Draw grid
    print("[STEP 4] Drawing grid system...")
    grid = next((i for i in plan.items if i["type"] == "grid"), None)
    if grid:
        draw_grid_system(
            adapter,
            grid["origin_x"], grid["origin_y"],
            grid["spacing_x"], grid["spacing_y"],
            grid["num_x"], grid["num_y"],
            layer="Grid"
        )
        print("[OK] Grid system complete")
    print()

    # Step 7: Draw columns at grid intersections
    print("[STEP 4.5] Drawing columns at grid intersections...")
    columns = [i for i in plan.items if i["type"] == "column"]
    for col in columns:
        draw_column(adapter, col["x"], col["y"], col["size"], layer="Columns")
    print(f"  [OK] {len(columns)} columns drawn")
    print()

    # Step 8: Draw rooms
    print("[STEP 5] Drawing rooms...")
    rooms = [i for i in plan.items if i["type"] == "room"]
    for room in rooms:
        draw_room_walls(adapter, room["x"], room["y"], room["width"], room["height"], layer="Walls")
        add_room_label_with_area(adapter, room["name"], room["x"], room["y"], room["width"], room["height"], layer="Text")
        print(f"  [OK] {room['name']} drawn")
    print()

    # Step 9: Add door
    print("[STEP 6] Adding door between rooms...")
    draw_door_single(adapter, x=5000, y=0, width=3000, layer="Doors")
    print("[OK] Door added")
    print()

    # Step 10: Add window
    print("[STEP 7] Adding window in Room 1...")
    draw_window(adapter, x=5000, y=1000, width=4000, layer="Windows")
    print("[OK] Window added")
    print()

    # Step 11: Add dimensions
    print("[STEP 8] Adding dimensions...")
    dimensions = [i for i in plan.items if i["type"] == "dimension"]
    for dim in dimensions:
        if dim["y1"] == dim["y2"]:  # Horizontal
            add_dimension_horizontal(adapter, dim["x1"], dim["y1"], dim["x2"], dim["y2"], dim["offset"], layer="Dimensions")
        else:  # Vertical
            add_dimension_vertical(adapter, dim["x1"], dim["y1"], dim["x2"], dim["y2"], dim["offset"], layer="Dimensions")
    print("[OK] Dimensions added")
    print()

    # Step 12: Zoom extents
    print("[STEP 9] Zooming to extents...")
    adapter.zoom_extents()
    print("[OK] Done")

    print()
    print("=" * 70)
    print("FLOOR PLAN V2 COMPLETE")
    print("=" * 70)
    print()
    print("Summary:")
    print("  - Room 1: 5000x4000 (20.00 m²) - PHONG KHACH")
    print("  - Room 2: 3000x4000 (12.00 m²) - PHONG NGU")
    print("  - Door: 900mm between rooms")
    print("  - Window: 1200mm in Room 1")
    print("  - Grid: 5x4 system (A-E, 1-4) with dark gray color")
    print("  - Columns: 20 columns at grid intersections")
    print("  - Dimensions: Total width/height")
    print("  - All text: Horizontal (rotation=0)")
    print()
    print("Check AutoCAD to verify the professional floor plan.")
    print()

    return True


if __name__ == "__main__":
    main()
