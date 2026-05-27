"""
Test dimension creation with AutoCAD
"""
import win32com.client
import time

# Connect to AutoCAD
acad = win32com.client.Dispatch('AutoCAD.Application')
doc = acad.ActiveDocument
print(f'Document: {doc.Name}')

# Regenerate to ensure clean state
try:
    doc.Regen(win32com.client.constants.acAllViewers)
    print('Regenerated')
except Exception as e:
    print(f'Regen error: {e}')

time.sleep(0.5)

# Create a line
try:
    line = doc.ModelSpace.AddLine((0, 0, 0), (1000, 0, 0))
    print(f'Line created: {line.ObjectID}')
except Exception as e:
    print(f'Line error: {e}')
    exit(1)

time.sleep(0.3)

# Create dimension using the line object
try:
    dim = doc.ModelSpace.AddDimAligned(line, (500, -50, 0))
    print(f'Dimension created: {dim.ObjectID}')
    print('SUCCESS!')
except Exception as e:
    print(f'Dimension error: {e}')
    print(f'Error args: {e.args}')
