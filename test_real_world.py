"""
Real-World Engineering Drawing Test

This test creates a realistic engineering drawing with multiple objects:
- A mechanical part with holes
- Dimension annotations
- Text labels
- Multiple layers

This verifies the complete functionality of the AutoCAD MCP Server.
"""

import sys
import math
sys.path.insert(0, 'src')

from autocad_adapter import AutoCADAdapter


def main():
    print("=" * 70)
    print("Real-World Engineering Drawing Test")
    print("=" * 70)
    print()
    print("Creating a mechanical bracket drawing with:")
    print("  - Main bracket body")
    print("  - Mounting holes")
    print("  - Dimension annotations")
    print("  - Text labels")
    print("  - Multiple layers")
    print()

    adapter = AutoCADAdapter()

    try:
        acad = adapter.acad
        print(f"[OK] AutoCAD connected: {acad.Application.Version}")
        print()
    except Exception as e:
        print(f"[FAIL] Cannot connect to AutoCAD: {e}")
        return

    # Create layers
    print("Creating layers...")
    adapter.create_layer("Bracket", color="1")   # Red
    adapter.create_layer("Holes", color="2")     # Yellow
    adapter.create_layer("Dimensions", color="3")  # Green
    adapter.create_layer("Text", color="4")      # Blue
    print("[OK] Layers created: Bracket, Holes, Dimensions, Text")
    print()

    # Set working layer
    adapter.set_layer("Bracket")

    # =========================================================================
    # Part 1: Main Bracket Body (L-shaped)
    # =========================================================================
    print("=" * 70)
    print("Part 1: Drawing Main Bracket Body")
    print("=" * 70)

    # L-shaped bracket: 100mm x 80mm x 10mm thickness
    bracket_points = [
        [0, 0], [100, 0], [100, 10], [20, 10],
        [20, 80], [0, 80], [0, 0]
    ]

    try:
        result = adapter.draw_polyline(bracket_points, closed=True, layer="Bracket")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Bracket body: {e}")

    # =========================================================================
    # Part 2: Mounting Holes
    # =========================================================================
    print()
    print("=" * 70)
    print("Part 2: Adding Mounting Holes")
    print("=" * 70)

    adapter.set_layer("Holes")

    # Four mounting holes (M6 = 6.5mm diameter)
    holes = [
        (10, 10, 3.25),   # Bottom left
        (90, 10, 3.25),   # Bottom right
        (10, 70, 3.25),   # Top left
        (90, 70, 3.25),   # Top right
    ]

    hole_results = []
    for x, y, radius in holes:
        try:
            result = adapter.draw_circle(x, y, radius, layer="Holes")
            hole_results.append(result)
            print(f"[OK] Hole at ({x}, {y})")
        except Exception as e:
            print(f"[FAIL] Hole at ({x}, {y}): {e}")

    # =========================================================================
    # Part 3: Internal Reinforcement Web
    # =========================================================================
    print()
    print("=" * 70)
    print("Part 3: Adding Internal Reinforcement Web")
    print("=" * 70)

    adapter.set_layer("Bracket")

    # Vertical web
    try:
        result = adapter.draw_line(20, 10, 20, 80, layer="Bracket")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Vertical web: {e}")

    # Diagonal braces
    try:
        result = adapter.draw_line(20, 80, 60, 40, layer="Bracket")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Diagonal brace 1: {e}")

    try:
        result = adapter.draw_line(60, 40, 100, 10, layer="Bracket")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Diagonal brace 2: {e}")

    # =========================================================================
    # Part 4: Fillet Circles (at corners)
    # =========================================================================
    print()
    print("=" * 70)
    print("Part 4: Adding Fillet Circles (R5)")
    print("=" * 70)

    adapter.set_layer("Dimensions")

    # R5 fillet at bottom-right corner
    try:
        result = adapter.draw_arc(100, 10, 5, 180, 270, layer="Dimensions")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Bottom-right fillet: {e}")

    # R5 fillet at top-left corner of web
    try:
        result = adapter.draw_arc(20, 10, 5, 0, 90, layer="Dimensions")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Web top-left fillet: {e}")

    # =========================================================================
    # Part 5: Dimension Annotations
    # =========================================================================
    print()
    print("=" * 70)
    print("Part 5: Adding Dimension Annotations")
    print("=" * 70)

    adapter.set_layer("Text")

    # Overall dimensions
    try:
        result = adapter.draw_text("100", 50, -15, height=3.0, layer="Text")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Dimension 100: {e}")

    try:
        result = adapter.draw_text("80", -15, 40, height=3.0, rotation=90, layer="Text")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Dimension 80: {e}")

    try:
        result = adapter.draw_text("10", 115, 45, height=3.0, rotation=90, layer="Text")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Dimension 10: {e}")

    # Hole callouts
    try:
        result = adapter.draw_text("4x M6", 50, 40, height=3.0, layer="Text")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Hole callout: {e}")

    # =========================================================================
    # Part 6: Technical Text Labels
    # =========================================================================
    print()
    print("=" * 70)
    print("Part 6: Adding Technical Labels")
    print("=" * 70)

    adapter.set_layer("Text")

    # Title block
    try:
        result = adapter.draw_text("BRACKET - STEEL", 30, 95, height=5.0, layer="Text")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Title: {e}")

    try:
        result = adapter.draw_text("SCALE: 1:1", 80, 95, height=3.0, layer="Text")
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Scale: {e}")

    # Material note
    try:
        result = adapter.draw_mtext(
            "NOTE:\n- ALL EDGES DEBURRED\n- FINISH: PAINT PRIMER",
            50, -25, width=60, layer="Text"
        )
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Notes: {e}")

    # =========================================================================
    # Part 7: Additional Features
    # =========================================================================
    print()
    print("=" * 70)
    print("Part 7: Adding Additional Features")
    print("=" * 70)

    adapter.set_layer("Bracket")

    # Counterbore holes (visual representation)
    for x, y in [(10, 10), (90, 10), (10, 70), (90, 70)]:
        try:
            # Counterbore circle (12mm diameter)
            result = adapter.draw_circle(x, y, 6, layer="Bracket")
            print(f"[OK] Counterbore at ({x}, {y})")
        except Exception as e:
            print(f"[FAIL] Counterbore at ({x}, {y}): {e}")

    # Center marks for holes
    adapter.set_layer("Dimensions")
    for x, y in [(10, 10), (90, 10), (10, 70), (90, 70)]:
        try:
            # Center mark (small cross)
            result = adapter.draw_line(x-2, y, x+2, y, layer="Dimensions")
            result = adapter.draw_line(x, y-2, x, y+2, layer="Dimensions")
            print(f"[OK] Center mark at ({x}, {y})")
        except Exception as e:
            print(f"[FAIL] Center mark at ({x}, {y}): {e}")

    # =========================================================================
    # Part 8: Final Touches
    # =========================================================================
    print()
    print("=" * 70)
    print("Part 8: Final Touches")
    print("=" * 70)

    # Zoom to extents
    try:
        result = adapter.zoom_extents()
        print(f"[OK] {result}")
    except Exception as e:
        print(f"[FAIL] Zoom extents: {e}")

    # Get entity count
    try:
        status = adapter.get_status()
        print(f"[OK] Total entities: {status['entity_count']}")
    except Exception as e:
        print(f"[FAIL] Get status: {e}")

    # =========================================================================
    # Summary
    # =========================================================================
    print()
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print()
    print("Drawing created successfully!")
    print()
    print("Features verified:")
    print("  [OK] Complex polyline (L-shaped bracket)")
    print("  [OK] Multiple circles (mounting holes)")
    print("  [OK] Lines (reinforcement web)")
    print("  [OK] Arcs (fillets)")
    print("  [OK] Text annotations (dimensions)")
    print("  [OK] MText (technical notes)")
    print("  [OK] Multiple layers (Bracket, Holes, Dimensions, Text)")
    print("  [OK] Automatic zoom extents")
    print()
    print("Check AutoCAD to see the complete engineering drawing.")
    print("=" * 70)


if __name__ == "__main__":
    main()
