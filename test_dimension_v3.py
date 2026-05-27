"""
Test dimension - reset AutoCAD state first
"""
import win32com.client
import time

def reset_autocad_state(acad):
    """Send ESC to cancel any active command"""
    try:
        # Send ESC character to cancel any active command
        acad.ActiveDocument.SendCommand("\x1b")
        time.sleep(0.2)
        # Send newlines to clear any pending input
        acad.ActiveDocument.SendCommand("\n\n")
        time.sleep(0.3)
        print('AutoCAD state reset')
    except Exception as e:
        print(f'State reset error: {e}')

# Connect to AutoCAD
acad = win32com.client.Dispatch('AutoCAD.Application')
print(f'Connected to AutoCAD: {acad.Version}')

# Reset state first
reset_autocad_state(acad)

# Get active document
doc = acad.ActiveDocument
print(f'Active Document: {doc.Name}')

# Regenerate
try:
    doc.Regen()
    print('Regenerated')
except Exception as e:
    print(f'Regen error: {e}')

time.sleep(0.3)

# Test 1: Create a simple line
print('\n--- Test 1: Create Line ---')
try:
    line = doc.ModelSpace.AddLine((0, 0, 0), (100, 0, 0))
    print(f'SUCCESS: Line created - {line.ObjectID}')
except Exception as e:
    print(f'FAILED: {e}')

time.sleep(0.3)

# Test 2: Create dimension with explicit point objects
print('\n--- Test 2: Create Dimension ---')
try:
    # Create points first
    pt1 = doc.Utility.CreatePoint(0, 0, 0)
    pt2 = doc.Utility.CreatePoint(100, 0, 0)
    ptText = doc.Utility.CreatePoint(50, -10, 0)

    print(f'pt1 type: {type(pt1)}, value: {pt1}')
    print(f'pt2 type: {type(pt2)}, value: {pt2}')
    print(f'ptText type: {type(ptText)}, value: {ptText}')

    dim = doc.ModelSpace.AddDimAligned(pt1, pt2, ptText)
    print(f'SUCCESS: Dimension created - {dim.ObjectID}')
except Exception as e:
    print(f'FAILED: {e}')
    print(f'Error args: {e.args}')

time.sleep(0.3)

# Test 3: Create dimension using tuples directly
print('\n--- Test 3: Create Dimension (tuples) ---')
try:
    dim = doc.ModelSpace.AddDimAligned((0, 0, 0), (100, 0, 0), (50, -10, 0))
    print(f'SUCCESS: Dimension created (tuples) - {dim.ObjectID}')
except Exception as e:
    print(f'FAILED: {e}')
    print(f'Error args: {e.args}')

print('\n--- Done ---')
