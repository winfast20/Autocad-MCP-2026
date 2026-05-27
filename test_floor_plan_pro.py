"""
Professional Floor Plan Test - 2 Rooms with Door, Window, Grid

Tests professional floor plan creation with:
- 2 rooms (5000x4000, 3000x4000)
- Door opening between rooms
- Window in Room 1
- Room labels with area
- Professional grid system (grid lines with labels)
- Dimensions
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')

import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from runtime_controller import get_runtime_controller, reset_runtime_controller


def setup_layers(adapter):
    """Setup standard layers for professional drawing."""
    print("[STEP 1] Setting up standard layers...")

    layers = [
        ("Walls", "1", "Red", "Wall lines"),
        ("Text", "4", "Yellow", "All text annotations"),
        ("Dimensions", "5", "Cyan", "Dimension lines and text"),
        ("Grid", "3", "Green", "Grid lines"),
        ("Doors", "6", "Magenta", "Door symbols"),
        ("Windows", "7", "Orange", "Window symbols"),
    ]

    for layer_name, color, color_name, description in layers:
        try:
            adapter.create_layer(layer_name, color=color)
            print(f"  [OK] Layer: {layer_name} ({color_name}) - {description}")
        except Exception as e:
            print(f"  [WARN] Layer {layer_name}: {e}")

    print()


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
        print(f"    Wall {name}: ({x1},{y1}) -> ({x2},{y2})")


def draw_door_single(adapter, x, y, width, layer="Doors"):
    """Draw single door symbol (arc opening)."""
    door_width = 900  # 900mm standard door width
    door_radius = door_width / 2

    # Door center position
    door_center_x = x + width / 2
    door_center_y = y

    # Draw door arc (opening)
    # AutoCAD doesn't have direct arc API, use polyline approximation
    import math
    num_segments = 16
    start_angle = math.pi  # Left side
    end_angle = 0  # Right side

    # Draw door arc using small lines
    for i in range(num_segments):
        angle1 = start_angle + (end_angle - start_angle) * i / num_segments
        angle2 = start_angle + (end_angle - start_angle) * (i + 1) / num_segments

        px1 = door_center_x + door_radius * math.cos(angle1)
        py1 = door_center_y + door_radius * math.sin(angle1)
        px2 = door_center_x + door_radius * math.cos(angle2)
        py2 = door_center_y + door_radius * math.sin(angle2)

        result = adapter.draw_line(px1, py1, px2, py2, layer=layer)

    # Door swing indicator (small line)
    swing_length = 600
    swing_angle = math.pi / 4  # 45 degrees
    swing_end_x = door_center_x + swing_length * math.cos(swing_angle)
    swing_end_y = door_center_y + swing_length * math.sin(swing_angle)

    result = adapter.draw_line(door_center_x + door_radius, door_center_y, swing_end_x, swing_end_y, layer=layer)

    return door_width


def draw_window(adapter, x, y, width, layer="Windows"):
    """Draw window symbol (double line with hatch)."""
    window_width = 1200  # 1200mm standard window width
    window_offset = 100  # Distance from wall

    # Window center position
    window_center_x = x + width / 2
    window_center_y = y

    # Draw two parallel lines for window
    half_width = window_width / 2

    # Top line
    result = adapter.draw_line(
        window_center_x - half_width, window_center_y + window_offset,
        window_center_x + half_width, window_center_y + window_offset,
        layer=layer
    )

    # Bottom line
    result = adapter.draw_line(
        window_center_x - half_width, window_center_y - window_offset,
        window_center_x + half_width, window_center_y - window_offset,
        layer=layer
    )

    # Small cross lines in middle
    result = adapter.draw_line(
        window_center_x, window_center_y + window_offset,
        window_center_x, window_center_y - window_offset,
        layer=layer
    )

    return window_width


def draw_grid_system(adapter, origin_x, origin_y, spacing_x, spacing_y, num_x, num_y, layer="Grid"):
    """Draw professional grid system with labels."""
    print(f"  Drawing grid: {num_x}x{num_y} at spacing {spacing_x}x{spacing_y}")

    # Draw vertical grid lines
    for i in range(num_x):
        x = origin_x + i * spacing_x
        # Extend beyond drawing area
        y_start = origin_y - 500
        y_end = origin_y + num_y * spacing_y + 500

        result = adapter.draw_line(x, y_start, x, y_end, layer=layer)
        print(f"    Grid V{i+1} at x={x}")

    # Draw horizontal grid lines
    for j in range(num_y):
        y = origin_y + j * spacing_y
        # Extend beyond drawing area
        x_start = origin_x - 500
        x_end = origin_x + num_x * spacing_x + 500

        result = adapter.draw_line(x_start, y, x_end, y, layer=layer)
        print(f"    Grid H{j+1} at y={y}")

    # Add grid labels
    # Vertical labels (A, B, C, ...)
    for i in range(num_x):
        x = origin_x + i * spacing_x
        label = chr(65 + i)  # A, B, C, ...
        result = adapter.draw_text(
            label, x, origin_y - 300, height=250, rotation=90, layer=layer
        )

    # Horizontal labels (1, 2, 3, ...)
    for j in range(num_y):
        y = origin_y + j * spacing_y
        result = adapter.draw_text(
            str(j + 1), origin_x - 300, y, height=250, layer=layer
        )

    print(f"  [OK] Grid system complete: {num_x * num_y} grid intersections")


def add_room_label_with_area(adapter, name, x, y, width, height, layer="Text"):
    """Add room label with area calculation."""
    area = width * height / 1000000  # Convert mm² to m²
    area_str = f"{area:.2f} m²"

    # Room name
    result = adapter.draw_text(
        name, x + width / 2, y - 500, height=300, layer=layer
    )

    # Area
    result = adapter.draw_text(
        area_str, x + width / 2, y - 850, height=250, layer=layer
    )

    return area_str


def add_dimension_horizontal(adapter, x1, y1, x2, y2, offset=500, layer="Dimensions"):
    """Add professional horizontal dimension."""
    length = abs(x2 - x1)
    mid_x = (x1 + x2) / 2
    dim_y = min(y1, y2) - offset

    # Dimension line
    result = adapter.draw_line(x1, dim_y, x2, dim_y, layer=layer)

    # Extension lines
    result = adapter.draw_line(x1, y1, x1, dim_y, layer=layer)
    result = adapter.draw_line(x2, y2, x2, dim_y, layer=layer)

    # Dimension text
    result = adapter.draw_text(f"{length}", mid_x, dim_y - 300, height=250, layer=layer)

    return length


def add_dimension_vertical(adapter, x1, y1, x2, y2, offset=500, layer="Dimensions"):
    """Add professional vertical dimension."""
    length = abs(y2 - y1)
    mid_y = (y1 + y2) / 2
    dim_x = min(x1, x2) - offset

    # Dimension line
    result = adapter.draw_line(dim_x, y1, dim_x, y2, layer=layer)

    # Extension lines
    result = adapter.draw_line(x1, y1, dim_x, y1, layer=layer)
    result = adapter.draw_line(x2, y2, dim_x, y2, layer=layer)

    # Dimension text (vertical)
    result = adapter.draw_text(f"{length}", dim_x - 300, mid_y, height=250, rotation=90, layer=layer)

    return length


def main():
    """Run professional floor plan creation."""
    print("=" * 70)
    print("PROFESSIONAL FLOOR PLAN - 2 ROOMS WITH DOOR, WINDOW, GRID")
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
    # STEP 2: Draw professional grid system
    # =========================================================================
    print("[STEP 2] Drawing professional grid system...")
    # Grid: 4x4 with 2000mm spacing, centered around the building
    draw_grid_system(
        adapter,
        origin_x=-2000, origin_y=-2000,
        spacing_x=2000, spacing_y=2000,
        num_x=4, num_y=4,
        layer="Grid"
    )
    print()

    # =========================================================================
    # STEP 3: Draw Room 1 (5000x4000)
    # =========================================================================
    print("[STEP 3] Drawing Room 1 (5000x4000)...")
    draw_room_walls(adapter, x=0, y=0, width=5000, height=4000, layer="Walls")

    # Add window in Room 1 (right wall)
    print("  Adding window in Room 1...")
    draw_window(adapter, x=5000, y=1000, width=4000, layer="Windows")
    print()

    # Add label with area
    print("  Adding room label...")
    area1 = add_room_label_with_area(
        adapter, "PHONG KHACH", 0, 0, 5000, 4000, layer="Text"
    )
    print(f"    Area: {area1}")
    print()

    # =========================================================================
    # STEP 4: Draw Room 2 (3000x4000)
    # =========================================================================
    print("[STEP 4] Drawing Room 2 (3000x4000)...")
    draw_room_walls(adapter, x=5000, y=0, width=3000, height=4000, layer="Walls")

    # Add label with area
    print("  Adding room label...")
    area2 = add_room_label_with_area(
        adapter, "PHONG NGU", 5000, 0, 3000, 4000, layer="Text"
    )
    print(f"    Area: {area2}")
    print()

    # =========================================================================
    # STEP 5: Add door between rooms
    # =========================================================================
    print("[STEP 5] Adding door between rooms...")
    door_width = draw_door_single(adapter, x=5000, y=0, width=3000, layer="Doors")
    print(f"  Door width: {door_width}mm")
    print()

    # =========================================================================
    # STEP 6: Add dimensions
    # =========================================================================
    print("[STEP 6] Adding dimensions...")

    # Total building width
    total_width = add_dimension_horizontal(
        adapter, x1=0, y1=-1000, x2=8000, y2=-1000, offset=500, layer="Dimensions"
    )
    print(f"  Total width: {total_width}mm")

    # Total building height
    total_height = add_dimension_vertical(
        adapter, x1=-1000, y1=0, x2=-1000, y2=4000, offset=500, layer="Dimensions"
    )
    print(f"  Total height: {total_height}mm")

    # Room division line
    room_div = add_dimension_vertical(
        adapter, x1=5000, y1=-500, x2=5000, y2=4500, offset=500, layer="Dimensions"
    )
    print(f"  Room division: {room_div}mm")

    print()

    # =========================================================================
    # STEP 7: Add title block
    # =========================================================================
    print("[STEP 7] Adding title block...")
    title_x, title_y = 6500, -500
    title_w, title_h = 1400, 500

    # Title block border
    adapter.draw_line(title_x, title_y, title_x + title_w, title_y, layer="Walls")
    adapter.draw_line(title_x + title_w, title_y, title_x + title_w, title_y + title_h, layer="Walls")
    adapter.draw_line(title_x + title_w, title_y + title_h, title_x, title_y + title_h, layer="Walls")
    adapter.draw_line(title_x, title_y + title_h, title_x, title_y, layer="Walls")

    # Title block content
    adapter.draw_text("MẶT BẰNG BỐ TRÍ", title_x + 100, title_y + 450, height=300, layer="Text")
    adapter.draw_text("TỶ LỆ: 1/50", title_x + 100, title_y + 350, height=250, layer="Text")
    adapter.draw_text("DIỆN TÍCH:", title_x + 100, title_y + 250, height=250, layer="Text")
    adapter.draw_text(f"PHONG 1: {area1}", title_x + 100, title_y + 180, height=220, layer="Text")
    adapter.draw_text(f"PHONG 2: {area2}", title_x + 100, title_y + 120, height=220, layer="Text")
    adapter.draw_text("TỔNG:", title_x + 100, title_y + 50, height=250, layer="Text")
    total_area = float(area1.replace(" m²", "")) + float(area2.replace(" m²", ""))
    adapter.draw_text(f"{total_area:.2f} m²", title_x + 400, title_y + 50, height=250, layer="Text")

    print("  [OK] Title block added")
    print()

    # =========================================================================
    # STEP 8: Zoom extents
    # =========================================================================
    print("[STEP 8] Zooming to extents...")
    adapter.zoom_extents()
    print("[OK] Done")

    print()
    print("=" * 70)
    print("PROFESSIONAL FLOOR PLAN COMPLETE")
    print("=" * 70)
    print()
    print("Summary:")
    print("  Layers: Walls, Text, Dimensions, Grid, Doors, Windows")
    print("  Room 1: 5000x4000 (20.00 m²) - PHONG KHACH with window")
    print("  Room 2: 3000x4000 (12.00 m²) - PHONG NGU")
    print("  Door: 900mm single door between rooms")
    print("  Grid: 4x4 system with A-D, 1-4 labels")
    print("  Dimensions: Total width/height, room division")
    print("  Title block: With area calculations")
    print()
    print("Check AutoCAD to verify the professional floor plan.")
    print()

    return True


if __name__ == "__main__":
    main()
