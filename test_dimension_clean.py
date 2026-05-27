"""
Test dimension creation with clean AutoCAD state
"""
import win32com.client
import time

try:
    # Get existing AutoCAD instance
    acad = win32com.client.Dispatch('AutoCAD.Application')
    print(f'Connected to AutoCAD: {acad.Version}')

    # Create a NEW document to ensure clean state
    doc = acad.Documents.Add()
    print(f'New document created: {doc.Name}')

    time.sleep(0.5)

    # Regenerate
    try:
        doc.Regen()
        print('Regenerated')
    except Exception as e:
        print(f'Regen error: {e}')

    time.sleep(0.3)

    # Create a line using APoint
    try:
        p1 = acad.Application.GetActiveDocument().Utility.CreatePoint(0, 0, 0)
        p2 = acad.Application.GetActiveDocument().Utility.CreatePoint(1000, 0, 0)
        line = doc.ModelSpace.AddLine(p1, p2)
        print(f'Line created: {line.ObjectID}')
    except Exception as e:
        print(f'Line error: {e}')
        print(f'Error args: {e.args}')
        # Try alternative approach with tuples
        try:
            line = doc.ModelSpace.AddLine((0, 0, 0), (1000, 0, 0))
            print(f'Line created (tuple): {line.ObjectID}')
        except Exception as e2:
            print(f'Line error (tuple): {e2}')
            exit(1)

    time.sleep(0.3)

    # Create dimension - try different approaches
    print('\n--- Testing dimension creation ---')

    # Approach 1: Using CreatePoint for all points
    try:
        p_start = doc.Utility.CreatePoint(0, 0, 0)
        p_end = doc.Utility.CreatePoint(1000, 0, 0)
        p_text = doc.Utility.CreatePoint(500, -50, 0)
        dim = doc.ModelSpace.AddDimAligned(p_start, p_end, p_text)
        print(f'SUCCESS! Dimension created: {dim.ObjectID}')
    except Exception as e:
        print(f'Approach 1 (CreatePoint) failed: {e}')
        print(f'Error args: {e.args}')

        # Approach 2: Using tuples directly
        try:
            dim = doc.ModelSpace.AddDimAligned((0, 0, 0), (1000, 0, 0), (500, -50, 0))
            print(f'SUCCESS! Dimension created (tuple): {dim.ObjectID}')
        except Exception as e2:
            print(f'Approach 2 (tuple) failed: {e2}')
            print(f'Error args: {e2.args}')

            # Approach 3: Using APoint from pyautocad
            try:
                from pyautocad import APoint
                dim = doc.ModelSpace.AddDimAligned(APoint(0, 0), APoint(1000, 0), APoint(500, -50))
                print(f'SUCCESS! Dimension created (APoint): {dim.ObjectID}')
            except Exception as e3:
                print(f'Approach 3 (APoint) failed: {e3}')
                print(f'Error args: {e3.args}')

except Exception as e:
    print(f'Error: {e}')
    print(f'Error args: {e.args}')
