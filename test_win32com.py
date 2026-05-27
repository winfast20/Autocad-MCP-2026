"""
Test AutoCAD using win32com directly
"""

import sys
import win32com.client


def main():
    print("=" * 60)
    print("AutoCAD COM Test (win32com)")
    print("=" * 60)

    try:
        # Try to get running AutoCAD instance
        acad = win32com.client.Dispatch("AutoCAD.Application")
        print(f"[OK] AutoCAD connected: {acad.Version}")
        print(f"    Caption: {acad.Caption}")
        print(f"    Path: {acad.Path}")
    except Exception as e:
        error_code = str(e)
        print(f"[FAIL] Cannot connect to AutoCAD: {e}")

        if "-2147221164" in error_code:
            print("\n[ERROR] Class not registered - AutoCAD COM interface issue")
            print("\nTo fix this:")
            print("1. Close AutoCAD completely")
            print("2. Open Command Prompt as Administrator")
            print("3. Run: regsvr32 acad.exe")
            print("4. Restart AutoCAD")
            print("\nOr try repairing AutoCAD installation:")
            print("  - Windows Settings -> Apps -> AutoCAD 2022 -> Modify -> Repair")
        elif "-2147418111" in error_code:
            print("\n[ERROR] Call was rejected by callee - AutoCAD is busy")
            print("  - Make sure AutoCAD is not waiting for input")
            print("  - Press ESC in AutoCAD to cancel any active command")
        return

    print()
    print("=" * 60)
    print("Testing Drawing Operations")
    print("=" * 60)
    print()

    # Get model space
    try:
        model_space = acad.ActiveDocument.ModelSpace
        print("[OK] Got ModelSpace")
    except Exception as e:
        print(f"[FAIL] Cannot get ModelSpace: {e}")
        return

    # Test 1: Draw Line
    print("\nTest 1: Draw Line")
    try:
        line = model_space.AddLine([0, 0, 0], [100, 100, 0])
        print(f"[OK] Drawn line from (0,0) to (100,100)")
        acad.ZoomExtents()
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw line: {e}")

    # Test 2: Draw Circle
    print("\nTest 2: Draw Circle")
    try:
        circle = model_space.AddCircle([50, 50, 0], 25)
        print(f"[OK] Drawn circle at (50,50) with radius 25")
        acad.ZoomExtents()
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw circle: {e}")

    # Test 3: Add Text
    print("\nTest 3: Add Text")
    try:
        text = model_space.AddText("Hello AutoCAD", [10, 10, 0], 3.0)
        print(f"[OK] Added text 'Hello AutoCAD' at (10,10)")
        acad.ZoomExtents()
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Add text: {e}")

    # Test 4: Draw Rectangle (using 4 lines)
    print("\nTest 4: Draw Rectangle")
    try:
        p1 = [0, 0, 0]
        p2 = [50, 0, 0]
        p3 = [50, 30, 0]
        p4 = [0, 30, 0]

        line1 = model_space.AddLine(p1, p2)
        line2 = model_space.AddLine(p2, p3)
        line3 = model_space.AddLine(p3, p4)
        line4 = model_space.AddLine(p4, p1)

        print(f"[OK] Drawn rectangle with corners (0,0) and (50,30)")
        acad.ZoomExtents()
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw rectangle: {e}")

    # Test 5: Draw Arc
    print("\nTest 5: Draw Arc")
    try:
        import math
        arc = model_space.AddArc([50, 50, 0], 20, 0, math.pi/2)
        print(f"[OK] Drawn arc at (50,50) with radius 20, 0-90 degrees")
        acad.ZoomExtents()
        print("    -> Zoomed to extents")
    except Exception as e:
        print(f"[FAIL] Draw arc: {e}")

    print()
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print("All drawing operations completed!")
    print("Check AutoCAD to see the drawn objects.")
    print("=" * 60)


if __name__ == "__main__":
    main()
