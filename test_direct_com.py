"""
Direct COM API Test - Tests AutoCAD drawing without command line

This test uses ONLY direct COM API methods (no SendCommand).
"""

import sys
sys.path.insert(0, 'src')

from autocad_adapter import AutoCADAdapter


def main():
    print("=" * 60)
    print("Direct COM API Test")
    print("=" * 60)
    print("Testing AutoCAD drawing with direct COM API only")
    print("No command line used - no risk of hanging commands")
    print()

    adapter = AutoCADAdapter()

    try:
        acad = adapter.acad
        print(f"[OK] AutoCAD connected: {acad.Application.Version}")
    except Exception as e:
        print(f"[FAIL] Cannot connect to AutoCAD: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure AutoCAD is running")
        print("2. If you see 'Class not registered' error:")
        print("   - Close AutoCAD")
        print("   - Run as Administrator: regsvr32 acad.exe")
        print("   - Restart AutoCAD")
        return

    print()
    print("=" * 60)
    print("Drawing Tests (with automatic zoom extents)")
    print("=" * 60)
    print()

    # Test 1: Draw Line
    print("Test 1: Draw Line")
    try:
        result = adapter.draw_line(0, 0, 100, 100)
        print(f"[OK] {result}")
        print("    -> AutoCAD should have zoomed to extents")
    except Exception as e:
        print(f"[FAIL] {e}")

    # Test 2: Draw Circle
    print("\nTest 2: Draw Circle")
    try:
        result = adapter.draw_circle(50, 50, 25)
        print(f"[OK] {result}")
        print("    -> AutoCAD should have zoomed to extents")
    except Exception as e:
        print(f"[FAIL] {e}")

    # Test 3: Draw Text
    print("\nTest 3: Draw Text")
    try:
        result = adapter.draw_text("Hello AutoCAD", 10, 10, height=3.0)
        print(f"[OK] {result}")
        print("    -> AutoCAD should have zoomed to extents")
    except Exception as e:
        print(f"[FAIL] {e}")

    # Test 4: Draw Rectangle
    print("\nTest 4: Draw Rectangle")
    try:
        result = adapter.draw_rectangle(0, 0, 50, 30)
        print(f"[OK] {result}")
        print("    -> AutoCAD should have zoomed to extents")
    except Exception as e:
        print(f"[FAIL] {e}")

    # Test 5: Draw Arc
    print("\nTest 5: Draw Arc")
    try:
        result = adapter.draw_arc(50, 50, 20, 0, 90)
        print(f"[OK] {result}")
        print("    -> AutoCAD should have zoomed to extents")
    except Exception as e:
        print(f"[FAIL] {e}")

    # Test 6: Draw MText
    print("\nTest 6: Draw Multiline Text")
    try:
        result = adapter.draw_mtext("This is MText", 20, 20, width=100)
        print(f"[OK] {result}")
        print("    -> AutoCAD should have zoomed to extents")
    except Exception as e:
        print(f"[FAIL] {e}")

    # Test 7: Draw Ellipse
    print("\nTest 7: Draw Ellipse")
    try:
        result = adapter.draw_ellipse(100, 100, 40, 20, rotation=45)
        print(f"[OK] {result}")
        print("    -> AutoCAD should have zoomed to extents")
    except Exception as e:
        print(f"[FAIL] {e}")

    # Test 8: Draw Polyline
    print("\nTest 8: Draw Polyline")
    try:
        points = [[0, 0], [100, 0], [100, 100], [0, 100]]
        result = adapter.draw_polyline(points, closed=True)
        print(f"[OK] {result}")
        print("    -> AutoCAD should have zoomed to extents")
    except Exception as e:
        print(f"[FAIL] {e}")

    print()
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print("All drawing operations use Direct COM API")
    print("Each operation automatically calls zoom_extents()")
    print()
    print("If you see all [OK] messages, the system is working!")
    print("=" * 60)


if __name__ == "__main__":
    main()
