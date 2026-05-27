"""
Minimal test - just create a line and dimension
"""
import win32com.client

acad = win32com.client.Dispatch('AutoCAD.Application')
doc = acad.ActiveDocument
ms = doc.ModelSpace

# Create line
line = ms.AddLine((0, 0, 0), (100, 0, 0))

# Create dimension
dim = ms.AddDimAligned(line, (50, -10, 0))

print(f'Line: {line.ObjectID}')
print(f'Dimension: {dim.ObjectID}')
