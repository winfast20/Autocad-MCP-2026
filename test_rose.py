"""
Beautiful Rose Drawing Test

Draws a realistic rose with:
- 28 petals in golden angle spiral
- Natural petal shapes using Bezier curves
- Color gradient from dark red to light red
- Curved stem with leaves
- Professional layer setup
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')
sys.path.insert(0, 'skills')

import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from runtime_controller import get_runtime_controller, reset_runtime_controller
from flower import draw_rose


def setup_layers(adapter):
    """Setup standard layers for flower drawing."""
    print("[STEP 1] Setting up layers...")

    layers = [
        ("Flowers", "30", "Red-Orange", "Rose petals and stem"),
        ("Leaves", "3", "Green", "Leaf elements"),
        ("Text", "4", "Yellow", "Annotations"),
    ]

    for layer_name, color, color_name, description in layers:
        try:
            adapter.create_layer(layer_name, color=color)
            print(f"  [OK] Layer: {layer_name} ({color_name}) - {description}")
        except Exception as e:
            print(f"  [WARN] Layer {layer_name}: {e}")

    print()


def main():
    """Run beautiful rose drawing."""
    print("=" * 70)
    print("BEAUTIFUL ROSE DRAWING - REALISTIC 99%")
    print("=" * 70)
    print()
    print("Features:")
    print("  - 28 petals in golden angle spiral (137.5°)")
    print("  - Natural petal shapes using cubic Bezier curves")
    print("  - Color gradient: dark red (inner) -> light red (outer)")
    print("  - Curved S-curve stem")
    print("  - 6 leaves alternating sides")
    print("  - Layer: Flowers (Red-Orange)")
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

    # Setup layers
    setup_layers(adapter)

    # Draw rose
    print("[STEP 2] Drawing beautiful rose...")
    print()

    stats = draw_rose(adapter, x=5000, y=5000)

    print()
    print("[OK] Rose drawing complete!")
    print()
    print("Statistics:")
    print(f"  - Petals: {stats['petals']}")
    print(f"  - Leaves: {stats['leaves']}")
    print(f"  - Stem segments: {stats['stem_entities']}")
    print()

    # Zoom to extents
    print("[STEP 3] Zooming to extents...")
    adapter.zoom_extents()
    print("[OK] Done")

    print()
    print("=" * 70)
    print("ROSE DRAWING COMPLETE")
    print("=" * 70)
    print()
    print("Technical details:")
    print("  - Petal arrangement: Golden angle spiral (137.5°)")
    print("  - Petal shape: Cubic Bezier curves")
    print("  - Color gradient: 1 (dark red) -> 30 (light red)")
    print("  - Stem: S-curve with 20 segments")
    print("  - Leaves: 6 leaves with natural shape")
    print()
    print("Check AutoCAD to verify the beautiful rose!")
    print()

    return True


if __name__ == "__main__":
    main()
