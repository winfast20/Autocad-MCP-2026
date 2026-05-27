"""
Test AutoCAD AddDimAligned signature
"""
import sys
sys.path.insert(0, 'src')

from pyautocad import Autocad, APoint
import time


def main():
    acad = Autocad(create_if_not_exists=True)
    print(f"AutoCAD: {acad.Application.Version}")

    # Test with different approaches
    print("\n--- Test 1: Using CreatePoint ---")
    try:
        p1 = acad.ActiveDocument.Utility.CreatePoint(0, 0, 0)
        p2 = acad.ActiveDocument.Utility.CreatePoint(100, 0, 0)
        pText = acad.ActiveDocument.Utility.CreatePoint(50, -10, 0)
        dim = acad.model.AddDimAligned(p1, p2, pText)
        print(f"OK: {dim.ObjectID}")
    except Exception as e:
        print(f"FAIL: {e}")

    print("\n--- Test 2: Using APoint ---")
    try:
        p1 = APoint(0, 0)
        p2 = APoint(100, 0)
        pText = APoint(50, -10)
        dim = acad.model.AddDimAligned(p1, p2, pText)
        print(f"OK: {dim.ObjectID}")
    except Exception as e:
        print(f"FAIL: {e}")

    print("\n--- Test 3: Using tuples (3D) ---")
    try:
        dim = acad.model.AddDimAligned((0, 0, 0), (100, 0, 0), (50, -10, 0))
        print(f"OK: {dim.ObjectID}")
    except Exception as e:
        print(f"FAIL: {e}")

    print("\n--- Test 4: Using tuples (2D) ---")
    try:
        dim = acad.model.AddDimAligned((0, 0), (100, 0), (50, -10))
        print(f"OK: {dim.ObjectID}")
    except Exception as e:
        print(f"FAIL: {e}")

    print("\n--- Test 5: Using line object + point ---")
    try:
        line = acad.model.AddLine((0, 0, 0), (100, 0, 0))
        time.sleep(0.2)
        dim = acad.model.AddDimAligned(line, (50, -10, 0))
        print(f"OK: {dim.ObjectID}")
    except Exception as e:
        print(f"FAIL: {e}")

    print("\n--- Test 6: Using line object + APoint ---")
    try:
        line = acad.model.AddLine((0, 0, 0), (100, 0, 0))
        time.sleep(0.2)
        dim = acad.model.AddDimAligned(line, APoint(50, -10))
        print(f"OK: {dim.ObjectID}")
    except Exception as e:
        print(f"FAIL: {e}")


if __name__ == "__main__":
    main()
