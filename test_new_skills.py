"""
Test all new skills with real AutoCAD
"""
import sys
sys.path.insert(0, 'src')

from src.autocad_adapter import AutoCADAdapter
from skills.drafting_techniques import (
    create_title_block,
    create_drawing_frame,
    create_revision_table,
    create_legend,
    create_schedule,
    create_electrical_schedule,
    create_pipe_schedule
)
from skills.real_world_architecture import (
    create_standard_room,
    create_house_layout_1_story,
    create_kitchen_layout,
    create_bathroom_layout
)
from skills.mep_installation import (
    install_pipe_with_supports,
    install_duct_with_hangers,
    install_cable_tray_with_brackets,
    install_equipment,
    install_conduit_with_clips,
    install_grounding_system
)
from skills.mep_fire_protection import (
    get_sprinkler_spacing,
    create_sprinkler_layout,
    place_fire_hydrant
)
from skills.mep_hvac import (
    create_duct,
    create_duct_run,
    place_vav_box,
    place_diffuser,
    place_fan,
    place_air_handler
)
from skills.mep_electrical import (
    create_cable_tray,
    create_tray_run,
    create_conduit,
    route_conduit,
    place_light_fixture,
    place_switch,
    place_outlet,
    place_power_panel
)
from skills.mep_dimensions import (
    dimension_line,
    dimension_horizontal,
    dimension_vertical,
    dimension_circle,
    dimension_rectangle
)

adapter = AutoCADAdapter()

print('=== NEW SKILLS REVIEW ===')
print()

# 1. Drafting Techniques
print('1. DRAFTING TECHNIQUES')
print('-' * 40)

# create_title_block
result = create_title_block(adapter, 0, 0)
print(f'  create_title_block: {result["success"]} - {result["entities_created"]} entities')

# create_drawing_frame
result = create_drawing_frame(adapter, 0, 0, 'A3')
print(f'  create_drawing_frame (A3): {result["success"]} - {result["entities_created"]} entities')

# create_revision_table
result = create_revision_table(adapter, 200, 0)
print(f'  create_revision_table: {result["success"]} - {result["entities_created"]} entities')

# create_legend
result = create_legend(adapter, 0, 50, [
    {'label': 'Wall', 'type': 'line'},
    {'label': 'Column', 'type': 'circle'},
    {'label': 'Door', 'type': 'rectangle'}
])
print(f'  create_legend: {result["success"]} - {result["entities_created"]} entities')

# create_electrical_schedule
circuits = [
    {'stt': 1, 'circuit': 'C1', 'device': 'Light', 'power': '60W', 'current': '0.25A', 'breaker': '10A'},
    {'stt': 2, 'circuit': 'C2', 'device': 'Outlet', 'power': '100W', 'current': '0.42A', 'breaker': '16A'}
]
result = create_electrical_schedule(adapter, 0, -100, circuits)
print(f'  create_electrical_schedule: {result["success"]} - {result["entities_created"]} entities')

# create_pipe_schedule
pipes = [
    {'stt': 1, 'location': 'Floor', 'diameter': '110mm', 'length': '5.0m', 'material': 'PVC'},
    {'stt': 2, 'location': 'Wall', 'diameter': '50mm', 'length': '3.0m', 'material': 'Cu'}
]
result = create_pipe_schedule(adapter, 0, -200, pipes)
print(f'  create_pipe_schedule: {result["success"]} - {result["entities_created"]} entities')

print()
print('2. REAL-WORLD ARCHITECTURE')
print('-' * 40)

# create_standard_room
result = create_standard_room(adapter, 100, 0, 5.0, 4.0, 'bedroom')
print(f'  create_standard_room: {result["success"]} - {result["entities_created"]} entities')

# create_kitchen_layout
result = create_kitchen_layout(adapter, 100, 100, 3.0, 2.5, 'L_shape')
print(f'  create_kitchen_layout: {result["success"]} - {result["entities_created"]} entities')

# create_bathroom_layout
result = create_bathroom_layout(adapter, 100, 200, 2.0, 1.8, 'standard')
print(f'  create_bathroom_layout: {result["success"]} - {result["entities_created"]} entities')

print()
print('3. MEP INSTALLATION')
print('-' * 40)

# install_pipe_with_supports
result = install_pipe_with_supports(adapter, 0, 200, 5000, 200, 110, 1000)
print(f'  install_pipe_with_supports: {result["success"]} - {result["num_supports"]} supports')

# install_duct_with_hangers
result = install_duct_with_hangers(adapter, 0, 300, 4000, 300, 400, 300, 200)
print(f'  install_duct_with_hangers: {result["success"]} - {result["num_hangers"]} hangers')

# install_cable_tray_with_brackets
result = install_cable_tray_with_brackets(adapter, 0, 400, 3000, 400, 150, 800)
print(f'  install_cable_tray_with_brackets: {result["success"]} - {result["num_brackets"]} brackets')

# install_equipment
result = install_equipment(adapter, 500, 500, 'Panel', (300, 500))
print(f'  install_equipment: {result["success"]} - {result["equipment_type"]}')

# install_conduit_with_clips
result = install_conduit_with_clips(adapter, 0, 600, 2000, 600, 50, 500)
print(f'  install_conduit_with_clips: {result["success"]} - {result["num_clips"]} clips')

# install_grounding_system
result = install_grounding_system(adapter, [(100, 100), (200, 200)], 500, 500)
print(f'  install_grounding_system: {result["success"]} - {result["num_equipment"]} equipment')

print()
print('4. FIRE PROTECTION')
print('-' * 40)

# get_sprinkler_spacing
spacing = get_sprinkler_spacing('light_hazard')
print(f'  get_sprinkler_spacing: {spacing}m')

# place_fire_hydrant
result = place_fire_hydrant(adapter, 100, 100, 'wall_mounted')
print(f'  place_fire_hydrant: {result["success"]}')

print()
print('5. HVAC')
print('-' * 40)

# create_duct
result = create_duct(adapter, 0, 700, 3000, 700, 400, 200)
print(f'  create_duct: {result["success"]} - {result["duct_length"]}mm')

# place_vav_box
result = place_vav_box(adapter, 500, 700)
print(f'  place_vav_box: {result["success"]}')

# place_diffuser
result = place_diffuser(adapter, 600, 700)
print(f'  place_diffuser: {result["success"]}')

# place_fan
result = place_fan(adapter, 700, 700, 'centrifugal', (200, 200))
print(f'  place_fan: {result["success"]} - {result["fan_type"]}')

# place_air_handler
result = place_air_handler(adapter, 800, 700, (400, 300))
print(f'  place_air_handler: {result["success"]}')

print()
print('6. ELECTRICAL')
print('-' * 40)

# create_cable_tray
result = create_cable_tray(adapter, 0, 900, 2000, 900, 100)
print(f'  create_cable_tray: {result["success"]} - {result["tray_length"]}mm')

# place_light_fixture
result = place_light_fixture(adapter, 500, 900, 'recessed', (100, 100))
print(f'  place_light_fixture: {result["success"]} - {result["fixture_type"]}')

# place_switch
result = place_switch(adapter, 600, 900, 'single_pole')
print(f'  place_switch: {result["success"]}')

# place_outlet
result = place_outlet(adapter, 700, 900, 'duplex')
print(f'  place_outlet: {result["success"]}')

# place_power_panel
result = place_power_panel(adapter, 800, 900, 'main_panel', (400, 500))
print(f'  place_power_panel: {result["success"]}')

print()
print('7. DIMENSIONS')
print('-' * 40)

# dimension_line
result = dimension_line(adapter, 0, 1000, 1000, 1000, 50)
print(f'  dimension_line: {result["success"]} - {result["length"]}mm')

# dimension_horizontal
result = dimension_horizontal(adapter, 0, 1100, 1000, 1100, 1200)
print(f'  dimension_horizontal: {result["success"]} - {result["length"]}mm')

# dimension_vertical
result = dimension_vertical(adapter, 1100, 1000, 2000, 1200)
print(f'  dimension_vertical: {result["success"]} - {result["length"]}mm')

# dimension_circle
result = dimension_circle(adapter, 500, 1000, 100, 150)
print(f'  dimension_circle: {result["success"]} - {result["diameter"]}mm')

# dimension_rectangle
result = dimension_rectangle(adapter, 0, 1300, 500, 1500, 100)
print(f'  dimension_rectangle: {result["success"]} - {len(result["dimensions"])} dimensions')

print()
print('=== ALL TESTS COMPLETED ===')
print(f'Total entities in drawing: {adapter.acad.ActiveDocument.ModelSpace.Count}')
adapter.zoom_extents()
print('Zoomed to extents - check AutoCAD!')
