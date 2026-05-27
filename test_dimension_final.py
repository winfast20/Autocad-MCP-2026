"""
Test AutoCAD dimension creation
"""
import sys
sys.path.insert(0, 'src')

from pyautocad import Autocad, APoint
import time


def main():
    print("=" * 60)
    print("AutoCAD Dimension Test")
    print("=" * 60)

    # Connect to AutoCAD
    acad = Autocad(create_if_not_exists=True)
    print(f"[OK] AutoCAD connected: {acad.Application.Version}")
    print(f"    Document: {acad.ActiveDocument.Name}")

    time.sleep(0.5)

    print()
    print("=" * 60)
    print("Testing Dimension Operations")
    print("=" * 60)
    print()

    # Test 1: Create line then dimension
    print("\nTest 1: Aligned Dimension (line + dim)")
    try:
        p1 = APoint(0, 0)
        p2 = APoint(200, 0)
        line = acad.model.AddLine(p1, p2)
        dim_text = APoint(100, -20)
        dim = acad.model.AddDimAligned(line, dim_text)
        print(f"[OK] Aligned dimension created")
        print(f"    Line: {line.ObjectID}")
        print(f"    Dimension: {dim.ObjectID}")
        acad.doc.SendCommand("ZOOM E\n")
    except Exception as e:
        print(f"[FAIL] Aligned dimension: {e}")
        print(f"    Args: {e.args}")

    time.sleep(0.5)

    # Test 2: Dimension with tuples directly
    print("\nTest 2: Aligned Dimension (tuples)")
    try:
        dim = acad.model.AddDimAligned((0, 100, 0), (150, 100, 0), (75, 80, 0))
        print(f"[OK] Aligned dimension (tuples) created: {dim.ObjectID}")
    except Exception as e:
        print(f"[FAIL] Aligned dimension (tuples): {e}")

    time.sleep(0.5)

    # Test 3: Radial dimension
    print("\nTest 3: Radial Dimension")
    try:
        center = APoint(100, 100)
        point_on_circle = APoint(150, 100)
        leader = 30
        dim = acad.model.AddDimRadial(center, point_on_circle, leader)
        print(f"[OK] Radial dimension created: {dim.ObjectID}")
    except Exception as e:
        print(f"[FAIL] Radial dimension: {e}")

    time.sleep(0.5)

    # Test 4: Diameter dimension
    print("\nTest 4: Diameter Dimension")
    try:
        center = APoint(100, 150)
        point_on_circle = APoint(150, 150)
        leader = 40
        dim = acad.model.AddDimDiametric(center, point_on_circle, leader)
        print(f"[OK] Diameter dimension created: {dim.ObjectID}")
    except Exception as e:
        print(f"[FAIL] Diameter dimension: {e}")

    time.sleep(0.5)

    # Test 5: Angular dimension
    print("\nTest 5: Angular Dimension")
    try:
        vertex = APoint(0, 0)
        point1 = APoint(100, 0)
        point2 = APoint(0, 100)
        dim_text = APoint(50, 50)
        dim = acad.model.AddDimAngular(vertex, point1, point2, dim_text)
        print(f"[OK] Angular dimension created: {dim.ObjectID}")
    except Exception as e:
        print(f"[FAIL] Angular dimension: {e}")

    time.sleep(0.5)

    # Test 6: Ordinate dimension
    print("\nTest 6: Ordinate Dimension")
    try:
        point = APoint(50, 50)
        leader = APoint(50, 0)
        dim = acad.model.AddDimOrdinate(point, leader, False)  # X ordinate
        print(f"[OK] Ordinate dimension created: {dim.ObjectID}")
    except Exception as e:
        print(f"[FAIL] Ordinate dimension: {e}")

    print()
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print("Check AutoCAD to see the dimensions.")
    print("=" * 60)


if __name__ == "__main__":
    main()
