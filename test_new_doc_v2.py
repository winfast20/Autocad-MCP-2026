"""
Test dimension on a NEW clean document - fixed Regen call
"""
import sys
sys.path.insert(0, '.')

import win32com.client
import time

# Connect to AutoCAD
acad = win32com.client.Dispatch('AutoCAD.Application')
print(f'AutoCAD Version: {acad.Version}')

# Create a NEW document
doc = acad.Documents.Add()
print(f'New Document: {doc.Name}')

time.sleep(0.5)

# Regenerate with correct parameter (acAllViewers = 2)
try:
    doc.Regen(win32com.client.constants.acAllViewers)
    print('Regenerated')
except Exception as e:
    print(f'Regen error: {e}')

# Get the model space
ms = doc.ModelSpace

# Test 1: Create line
print('\n--- Test 1: Create Line ---')
try:
    line = ms.AddLine((0, 0, 0), (1000, 0, 0))
    print(f'SUCCESS: Line created - ID: {line.ObjectID}')
    print(f'Line is erased: {line.Erased}')
except Exception as e:
    print(f'FAILED: {e}')

time.sleep(0.3)

# Test 2: Create dimension using the line object
print('\n--- Test 2: Create Dimension using line object ---')
try:
    dim = ms.AddDimAligned(line, (500, -50, 0))
    print(f'SUCCESS: Dimension created - ID: {dim.ObjectID}')
    print(f'Dimension is erased: {dim.Erased}')
except Exception as e:
    print(f'FAILED: {e}')
    print(f'Error args: {e.args}')

time.sleep(0.3)

# Test 3: Create dimension using tuples (without line object)
print('\n--- Test 3: Create Dimension using tuples ---')
try:
    dim = ms.AddDimAligned((0, 0, 0), (1000, 0, 0), (500, -100, 0))
    print(f'SUCCESS: Dimension created (tuples) - ID: {dim.ObjectID}')
except Exception as e:
    print(f'FAILED: {e}')
    print(f'Error args: {e.args}')

print('\n--- Done ---')
