"""
Test AutoCAD with waiting for ready state
"""
import win32com.client
import time

def wait_for_autocad_ready(acad, timeout=30):
    """Wait for AutoCAD to be ready"""
    start = time.time()
    while time.time() - start < timeout:
        try:
            # Try to access a simple property
            _ = acad.Version
            # Try to send a simple command
            acad.ActiveDocument.SendCommand("\x1b")  # ESC
            time.sleep(0.2)
            acad.ActiveDocument.SendCommand("\n")
            return True
        except:
            time.sleep(0.5)
    return False

# Connect to AutoCAD
print("Connecting to AutoCAD...")
acad = win32com.client.Dispatch('AutoCAD.Application')
print(f"AutoCAD Version: {acad.Version}")

# Wait for ready
if wait_for_autocad_ready(acad, timeout=30):
    print("AutoCAD is ready!")
else:
    print("AutoCAD did not become ready in time")
    exit(1)

# Get document
doc = acad.ActiveDocument
ms = doc.ModelSpace

# Small delay
time.sleep(0.5)

# Test 1: Create line
print("\n--- Test 1: Create Line ---")
try:
    line = ms.AddLine((0, 0, 0), (100, 0, 0))
    print(f"SUCCESS: Line created - {line.ObjectID}")
except Exception as e:
    print(f"FAILED: {e}")

time.sleep(0.3)

# Test 2: Create dimension
print("\n--- Test 2: Create Dimension ---")
try:
    dim = ms.AddDimAligned(line, (50, -10, 0))
    print(f"SUCCESS: Dimension created - {dim.ObjectID}")
except Exception as e:
    print(f"FAILED: {e}")

print("\n--- Done ---")
