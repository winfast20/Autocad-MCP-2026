"""
Simple test using pyautocad adapter
"""
import sys
sys.path.insert(0, '.')

from src.autocad_adapter import AutoCADAdapter
import time

print('Creating AutoCAD adapter...')
adapter = AutoCADAdapter()

print(f'AutoCAD Version: {adapter.acad.Application.Version}')
print(f'Active Document: {adapter.acad.ActiveDocument.Name}')

time.sleep(0.5)

# Test 1: Draw a simple line
print('\n--- Test 1: Draw Line ---')
try:
    result = adapter.draw_line(0, 0, 100, 0, layer="TestLayer")
    print(f'SUCCESS: {result}')
except Exception as e:
    print(f'FAILED: {e}')

time.sleep(0.3)

# Test 2: Draw another line
print('\n--- Test 2: Draw Second Line ---')
try:
    result = adapter.draw_line(0, 10, 100, 10, layer="TestLayer")
    print(f'SUCCESS: {result}')
except Exception as e:
    print(f'FAILED: {e}')

time.sleep(0.3)

# Test 3: Create dimension using adapter
print('\n--- Test 3: Create Dimension ---')
try:
    from skills.mep_dimensions import dimension_line
    result = dimension_line(adapter, 0, 0, 100, 0, offset=20)
    print(f'SUCCESS: {result}')
except Exception as e:
    print(f'FAILED: {e}')
    import traceback
    traceback.print_exc()

print('\n--- Done ---')
