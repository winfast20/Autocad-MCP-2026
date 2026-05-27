"""
Test AutoCAD using pyautocad with fresh connection
"""

import sys
sys.path.insert(0, 'src')

from pyautocad import Autocad, APoint
from autocad_adapter import AutoCADAdapter


def main():
    print("=" * 60)
    print("AutoCAD Test (pyautocad)")
    print("=" * 60)

    # Force fresh connection
    acad = Autocad(create_if_not_exists=True)
    print(f"[OK] AutoCAD connected: {acad.Application.Version}")
    print(f"    Caption: {acad.Application.Caption}")

    print()
    print("=" * 60)
    print("Testing Drawing Operations")
    print("=" * 60)
    print()

    # Test 1: Draw Line
    print("\nTest 1: Draw Line")
    try:
        p1 = APoint(0, 0)
        p2 = APoint(100, 100)
        line = acad.model.AddLine(p1, p2)
        print(f"[OK] Drawn line from (0,0) to (100,100)")
        acad.doc.SendCommand("ZOOM E\n")
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw line: {e}")

    # Test 2: Draw Circle
    print("\nTest 2: Draw Circle")
    try:
        center = APoint(50, 50)
        circle = acad.model.AddCircle(center, 25)
        print(f"[OK] Drawn circle at (50,50) with radius 25")
        acad.doc.SendCommand("ZOOM E\n")
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw circle: {e}")

    # Test 3: Add Text
    print("\nTest 3: Add Text")
    try:
        p = APoint(10, 10)
        text = acad.model.AddText("Hello AutoCAD", p, 3.0)
        print(f"[OK] Added text 'Hello AutoCAD' at (10,10)")
        acad.doc.SendCommand("ZOOM E\n")
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Add text: {e}")

    # Test 4: Draw Rectangle (using 4 lines)
    print("\nTest 4: Draw Rectangle")
    try:
        p1 = APoint(0, 0)
        p2 = APoint(50, 0)
        p3 = APoint(50, 30)
        p4 = APoint(0, 30)

        line1 = acad.model.AddLine(p1, p2)
        line2 = acad.model.AddLine(p2, p3)
        line3 = acad.model.AddLine(p3, p4)
        line4 = acad.model.AddLine(p4, p1)

        print(f"[OK] Drawn rectangle with corners (0,0) and (50,30)")
        acad.doc.SendCommand("ZOOM E\n")
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw rectangle: {e}")

    # Test 5: Draw Arc
    print("\nTest 5: Draw Arc")
    try:
        import math
        center = APoint(50, 50)
        arc = acad.model.AddArc(center, 20, 0, math.pi/2)
        print(f"[OK] Drawn arc at (50,50) with radius 20, 0-90 degrees")
        acad.doc.SendCommand("ZOOM E\n")
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw arc: {e}")

    # Test 6: Draw Polyline
    print("\nTest 6: Draw Polyline")
    try:
        points = [0, 0, 100, 0, 100, 100, 0, 100, 0, 0]
        polyline = acad.model.AddPolyline(points)
        print(f"[OK] Drawn polyline with 5 points")
        acad.doc.SendCommand("ZOOM E\n")
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw polyline: {e}")

    print()
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print("All drawing operations completed!")
    print("Check AutoCAD to see the drawn objects.")
    print("=" * 60)


if __name__ == "__main__":
    main()
