"""
Test AutoCAD - check for running commands
"""
import win32com.client
import time

acad = win32com.client.Dispatch('AutoCAD.Application')
doc = acad.ActiveDocument

# Check if AutoCAD is busy
print(f"AutoCAD Busy: {acad.Busy}")
print(f"Document Active: {doc.Active}")

# Try to cancel any running command
try:
    # Send multiple ESC characters
    for i in range(5):
        doc.SendCommand("\x1b")
        time.sleep(0.1)
    print("Sent ESC commands")
except Exception as e:
    print(f"ESC error: {e}")

time.sleep(0.5)

# Try a simple command
try:
    doc.SendCommand("_.UNDO _ALL\n")
    print("UNDO command sent")
except Exception as e:
    print(f"UNDO error: {e}")

time.sleep(0.5)

# Get model space
ms = doc.ModelSpace

# Test creating a line
print("\n--- Test Line ---")
try:
    line = ms.AddLine((0, 0, 0), (100, 0, 0))
    print(f"Line: {line.ObjectID}")
except Exception as e:
    print(f"Line error: {e}")

# Test creating a circle
print("\n--- Test Circle ---")
try:
    circle = ms.AddCircle((50, 50, 0), 25)
    print(f"Circle: {circle.ObjectID}")
except Exception as e:
    print(f"Circle error: {e}")

# Test creating dimension
print("\n--- Test Dimension ---")
try:
    if 'line' in locals():
        dim = ms.AddDimAligned(line, (50, -10, 0))
        print(f"Dimension: {dim.ObjectID}")
except Exception as e:
    print(f"Dimension error: {e}")
