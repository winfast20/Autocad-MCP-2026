"""
Test dimension - check if AutoCAD is responsive
"""
import win32com.client
import time

# Check if AutoCAD is running
try:
    acad = win32com.client.Dispatch('AutoCAD.Application')
    print(f'AutoCAD Version: {acad.Version}')
    print(f'Active Document: {acad.ActiveDocument.Name}')
    print(f'Documents Count: {acad.Documents.Count}')

    # Try a simple command to check if AutoCAD is responsive
    acad.ActiveDocument.Utility.Prompt("\nTesting AutoCAD response...\n")
    print('AutoCAD is responsive')

    # Get document properly
    doc = acad.ActiveDocument
    print(f'Document type: {type(doc)}')

    # Test basic operation
    try:
        # Use ModelSpace directly
        ms = doc.ModelSpace
        print(f'ModelSpace type: {type(ms)}')

        # Create point using Utility
        pt = doc.Utility.GetPoint(None, "Click to create line start: ")
        print(f'User clicked at: {pt}')

    except Exception as e:
        print(f'Operation error: {e}')
        print(f'Error args: {e.args}')

except Exception as e:
    print(f'Connection error: {e}')
    print('Trying to create new AutoCAD instance...')
    try:
        acad = win32com.client.DispatchEx('AutoCAD.Application')
        print(f'Created new instance: {acad.Version}')
    except Exception as e2:
        print(f'Failed to create instance: {e2}')
