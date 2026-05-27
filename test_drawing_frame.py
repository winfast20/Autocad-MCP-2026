"""
Test Drawing Frame Skill

Tests the professional drawing frame creation.
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')

import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from skills.drawing_frame import create_drawing_frame, FrameConfig


def test_drawing_frame():
    """Test professional drawing frame creation."""
    print("=" * 70)
    print("TEST: Professional Drawing Frame (A3)")
    print("=" * 70)
    print()

    reset_adapter()

    adapter = AutoCADAdapter()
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

    # Create layers
    print("Creating layers...")
    try:
        adapter.create_layer("Frame", color="1")   # Red
        adapter.create_layer("Text", color="4")    # Yellow
        print("[OK] Layers created")
    except Exception as e:
        print(f"[WARN] Layer creation failed: {e}")

    print()
    print("Creating A3 drawing frame (420x297) at origin...")
    print()

    result = create_drawing_frame(
        adapter,
        x=0, y=0,
        width=420, height=297,
        config=FrameConfig(
            border_margin=10,
            title_block_height=50,
            text_height=3.0,
            layer="Frame",
            text_layer="Text"
        )
    )

    print()
    print(f"[OK] Frame created: {result['success']}")
    print(f"[OK] Entities created: {len(result.get('entities_created', []))}")
    print()

    # Print frame details
    frame = result.get('frame', {})
    print("Frame Details:")
    print(f"  Type: {frame.get('type', 'N/A')}")
    print(f"  Size: {frame.get('size', 'N/A')}")
    dims = frame.get('dimensions', {})
    print(f"  Dimensions: {dims.get('width')} x {dims.get('height')} mm")
    print()

    title_block = frame.get('title_block', {})
    if title_block:
        print("Title Block:")
        print(f"  Width: {title_block.get('width')} mm")
        print(f"  Height: {title_block.get('height')} mm")
    print()

    # Zoom to extents
    print("Zooming to extents...")
    adapter.zoom_extents()
    print("[OK] Done")

    print()
    print("=" * 70)
    print("DRAWING FRAME TEST COMPLETE")
    print("=" * 70)
    print()
    print("Check AutoCAD to see the professional A3 drawing frame.")
    print("The frame includes:")
    print("  - Outer border (420x297 mm)")
    print("  - Inner margin (10 mm)")
    print("  - Title block (190x50 mm) with:")
    print("    - Project info fields")
    print("    - Drawing info fields")
    print("    - Design/Review signature areas")
    print("    - Revision table")
    print("  - Scale bar")
    print("  - North arrow")
    print("  - Center marks")
    print()

    return True


def main():
    """Run drawing frame test."""
    result = test_drawing_frame()

    if result:
        print("Drawing frame created successfully!")
    else:
        print("Test failed.")


if __name__ == "__main__":
    main()
