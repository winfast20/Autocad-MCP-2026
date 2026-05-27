"""
Test AutoCAD - create fresh document
"""
import win32com.client
import time

acad = win32com.client.Dispatch('AutoCAD.Application')
print(f"AutoCAD Version: {acad.Version}")

# Create a NEW document
print("\nCreating new document...")
doc = acad.Documents.Add()
print(f"New Document: {doc.Name}")

time.sleep(1)

# Get model space
ms = doc.ModelSpace

# Test creating a line
print("\n--- Test Line ---")
try:
    line = ms.AddLine((0, 0, 0), (100, 0, 0))
    print(f"Line created: {line.ObjectID}")
    print(f"Line is erased: {line.Erased}")
except Exception as e:
    print(f"Line error: {e}")
    print(f"Error code: {e.args[-1]}")

# Test creating a circle
print("\n--- Test Circle ---")
try:
    circle = ms.AddCircle((50, 50, 0), 25)
    print(f"Circle created: {circle.ObjectID}")
except Exception as e:
    print(f"Circle error: {e}")

# Test creating dimension
print("\n--- Test Dimension ---")
try:
    if 'line' in locals() and not line.Erased:
        dim = ms.AddDimAligned(line, (50, -10, 0))
        print(f"Dimension created: {dim.ObjectID}")
except Exception as e:
    print(f"Dimension error: {e}")

print("\n--- Done ---")
