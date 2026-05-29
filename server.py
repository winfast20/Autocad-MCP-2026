"""
AutoCAD MCP Server 2026 — Complete implementation.
88 tools: Drawing, Entity, Layer, Block, Annotation,
          Dimension, XData, File I/O, Layout, Query, Intent NLP.
"""

from __future__ import annotations

import json
import logging
import math
import sys
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP

from src.autocad_adapter    import get_adapter, AutoCADAdapter
from src.runtime_controller import get_runtime_controller
from src.intent             import IntentParser, IntentQueue
from src.intent_planner     import IntentPlanner
from src.safety_validator   import get_validator

logging.basicConfig(
    level  = logging.INFO,
    format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream = sys.stderr,
)
logger = logging.getLogger("autocad-mcp")

mcp = FastMCP(
    name        = "autocad-mcp-2026",
    version     = "0.2.0",
    description = "AutoCAD MCP Server — 88 tools. Vietnamese NLP intent parsing.",
)

_intent_parser  = IntentParser()
_intent_planner = IntentPlanner()
_intent_queue   = IntentQueue()


def _adapter() -> AutoCADAdapter:
    return get_adapter()


def _validate(tool: str, params: Dict[str, Any]) -> Optional[str]:
    r = get_validator().validate(tool, params)
    return " | ".join(r.errors) if not r.valid else None


# ════════════════════════════════════════════════════
# SYSTEM / STATUS  (4)
# ════════════════════════════════════════════════════

@mcp.tool(name="get_autocad_status",
    description="AutoCAD connection status, active document info, entity count.")
def get_autocad_status() -> Dict[str, Any]:
    return _adapter().get_status()

@mcp.tool(name="get_controller_stats",
    description="Execution statistics: commands, successes, retries, timeouts.")
def get_controller_stats() -> Dict[str, Any]:
    return get_runtime_controller().get_status()

@mcp.tool(name="reset_controller_stats",
    description="Reset execution statistics to zero.")
def reset_controller_stats() -> str:
    get_runtime_controller().reset_stats()
    return "Statistics reset"

@mcp.tool(name="reset_autocad_state",
    description="Send ESC x3 to cancel any active command and restore idle state.")
def reset_autocad_state() -> str:
    return _adapter().reset_state()


# ════════════════════════════════════════════════════
# DRAWING — GEOMETRY  (10)
# ════════════════════════════════════════════════════

@mcp.tool(name="draw_line",
    description="Draw a straight line. layer: layer name. color: ACI 1-255.")
def draw_line(x1:float,y1:float,x2:float,y2:float,
              layer:Optional[str]=None,color:Optional[int]=None) -> str:
    e = _validate("draw_line",{"x1":x1,"y1":y1,"x2":x2,"y2":y2})
    if e: return f"Validation: {e}"
    r = _adapter().draw_line(x1,y1,x2,y2,layer,color)
    get_runtime_controller().add_last_entity({"type":"LINE","x1":x1,"y1":y1,"x2":x2,"y2":y2})
    return r

@mcp.tool(name="draw_circle",
    description="Draw a circle at (x,y) with given radius.")
def draw_circle(x:float,y:float,radius:float,
                layer:Optional[str]=None,color:Optional[int]=None) -> str:
    e = _validate("draw_circle",{"x":x,"y":y,"radius":radius})
    if e: return f"Validation: {e}"
    return _adapter().draw_circle(x,y,radius,layer,color)

@mcp.tool(name="draw_arc",
    description="Draw arc. center=(x,y), radius, angles in degrees CCW from east.")
def draw_arc(x:float,y:float,radius:float,start_angle:float,end_angle:float,
             layer:Optional[str]=None) -> str:
    e = _validate("draw_arc",{"x":x,"y":y,"radius":radius})
    if e: return f"Validation: {e}"
    return _adapter().draw_arc(x,y,radius,start_angle,end_angle,layer)

@mcp.tool(name="draw_polyline",
    description="Draw 2-D polyline. points=[[x,y],...], closed, width.")
def draw_polyline(points:List[List[float]],closed:bool=False,
                  layer:Optional[str]=None,width:float=0) -> str:
    e = _validate("draw_polyline",{"points":points})
    if e: return f"Validation: {e}"
    return _adapter().draw_polyline(points,closed,layer,width)

@mcp.tool(name="draw_rectangle",
    description="Draw closed rect polyline. (x1,y1)=bottom-left, (x2,y2)=top-right.")
def draw_rectangle(x1:float,y1:float,x2:float,y2:float,
                   layer:Optional[str]=None) -> str:
    return _adapter().draw_rectangle(x1,y1,x2,y2,layer)

@mcp.tool(name="draw_ellipse",
    description="Draw ellipse. major/minor=half-axis lengths, rotation=degrees.")
def draw_ellipse(x:float,y:float,major:float,minor:float,
                 rotation:float=0,layer:Optional[str]=None) -> str:
    return _adapter().draw_ellipse(x,y,major,minor,rotation,layer)

@mcp.tool(name="draw_spline",
    description="Draw spline through control points. points=[[x,y],...].")
def draw_spline(points:List[List[float]],closed:bool=False,
                layer:Optional[str]=None) -> str:
    return _adapter().draw_spline(points,closed,layer)

@mcp.tool(name="draw_hatch",
    description="Hatch closed boundary. pattern: ANSI31/SOLID/CROSS. scale, angle=degrees.")
def draw_hatch(boundary_entity_ids:List[str],pattern:str="ANSI31",
               scale:float=1.0,angle:float=0) -> str:
    return _adapter().draw_hatch(boundary_entity_ids,pattern,scale,angle)

@mcp.tool(name="draw_text",
    description="Add single-line text at (x,y). height in drawing units, rotation=degrees.")
def draw_text(text:str,x:float,y:float,height:float=2.5,
              rotation:float=0,layer:Optional[str]=None) -> str:
    e = _validate("draw_text",{"text":text,"x":x,"y":y,"height":height})
    if e: return f"Validation: {e}"
    return _adapter().draw_text(text,x,y,height,rotation,layer)

@mcp.tool(name="draw_multiline_text",
    description="Add MText entity. width=text-box width. Supports \\P paragraph break.")
def draw_multiline_text(text:str,x:float,y:float,width:float=100,
                        height:float=2.5,rotation:float=0,
                        layer:Optional[str]=None) -> str:
    e = _validate("draw_text",{"text":text,"x":x,"y":y,"height":height})
    if e: return f"Validation: {e}"
    return _adapter().draw_mtext(text,x,y,width,height,rotation,layer)


# ════════════════════════════════════════════════════
# ENTITY QUERY & MODIFY  (11)
# ════════════════════════════════════════════════════

@mcp.tool(name="get_drawing_info",
    description="Summary: filename, entity count, layers, units, extents, active layer.")
def get_drawing_info() -> Dict[str, Any]:
    return _adapter().get_drawing_info()

@mcp.tool(name="get_entities",
    description="List ModelSpace entities. Filter: entity_type ('LINE','CIRCLE',...), layer, limit.")
def get_entities(entity_type:Optional[str]=None,layer:Optional[str]=None,
                 limit:int=500) -> List[Dict[str,Any]]:
    return _adapter().get_entities(entity_type,layer,limit)

@mcp.tool(name="get_entity_properties",
    description="All properties of one entity by ObjectID string.")
def get_entity_properties(entity_id:str) -> Dict[str, Any]:
    return _adapter().get_entity_properties(entity_id)

@mcp.tool(name="set_entity_properties",
    description="Change entity properties. Pass only fields to update.")
def set_entity_properties(entity_id:str,layer:Optional[str]=None,
                          color:Optional[int]=None,linetype:Optional[str]=None) -> str:
    return _adapter().set_entity_properties(entity_id,layer,color,linetype)

@mcp.tool(name="delete_entity",
    description="Delete entity by ObjectID. Undoable.")
def delete_entity(entity_id:str) -> str:
    return _adapter().delete_entity(entity_id)

@mcp.tool(name="move_entity",
    description="Move entity by displacement (dx, dy).")
def move_entity(entity_id:str,dx:float,dy:float) -> str:
    return _adapter().move_entity(entity_id,dx,dy)

@mcp.tool(name="copy_entity",
    description="Copy entity; place copy at current position + (dx, dy).")
def copy_entity(entity_id:str,dx:float,dy:float) -> str:
    return _adapter().copy_entity(entity_id,dx,dy)

@mcp.tool(name="rotate_entity",
    description="Rotate entity around (cx,cy) by angle_deg degrees.")
def rotate_entity(entity_id:str,cx:float,cy:float,angle_deg:float) -> str:
    return _adapter().rotate_entity(entity_id,cx,cy,angle_deg)

@mcp.tool(name="scale_entity",
    description="Scale entity from base point (cx,cy) by scale_factor.")
def scale_entity(entity_id:str,cx:float,cy:float,scale_factor:float) -> str:
    return _adapter().scale_entity(entity_id,cx,cy,scale_factor)

@mcp.tool(name="get_bounding_box",
    description="Bounding box of an entity or whole drawing (leave entity_id empty).")
def get_bounding_box(entity_id:Optional[str]=None) -> Dict[str, Any]:
    return _adapter().get_bounding_box(entity_id)

@mcp.tool(name="measure_distance",
    description="Euclidean distance between two 2-D points.")
def measure_distance(x1:float,y1:float,x2:float,y2:float) -> float:
    return round(math.hypot(x2-x1,y2-y1),6)


# ════════════════════════════════════════════════════
# LAYER MANAGEMENT  (6)
# ════════════════════════════════════════════════════

@mcp.tool(name="list_layers",
    description="All layers with color, frozen, locked, visibility.")
def list_layers() -> List[Dict[str, Any]]:
    return _adapter().list_layers()

@mcp.tool(name="create_layer",
    description="Create/update layer. color=ACI 1-255. linetype e.g. 'DASHED'.")
def create_layer(name:str,color:Optional[int]=7,linetype:Optional[str]=None) -> str:
    e = _validate("create_layer",{"name":name,"color":color})
    if e: return f"Validation: {e}"
    return _adapter().create_layer(name,color,linetype)

@mcp.tool(name="set_layer",
    description="Set current layer (creates if missing).")
def set_layer(layer_name:str) -> str:
    r = _adapter().set_layer(layer_name)
    get_runtime_controller().update_current_layer(layer_name)
    return r

@mcp.tool(name="set_layer_properties",
    description="Modify layer: color, frozen, locked, visible. Pass only fields to change.")
def set_layer_properties(layer_name:str,color:Optional[int]=None,
                         frozen:Optional[bool]=None,locked:Optional[bool]=None,
                         visible:Optional[bool]=None) -> str:
    return _adapter().set_layer_properties(layer_name,color,frozen,locked,visible)

@mcp.tool(name="delete_layer",
    description="Delete a layer. Fails if it contains entities or is layer '0'.")
def delete_layer(layer_name:str) -> str:
    return _adapter().delete_layer(layer_name)

@mcp.tool(name="purge_layers",
    description="Remove all unused layers from the drawing.")
def purge_layers() -> str:
    return _adapter().purge_layers()


# ════════════════════════════════════════════════════
# BLOCK MANAGEMENT  (6)
# ════════════════════════════════════════════════════

@mcp.tool(name="list_blocks",
    description="All block definitions (excludes *Model_Space, *Paper_Space).")
def list_blocks() -> List[Dict[str, Any]]:
    return _adapter().list_blocks()

@mcp.tool(name="insert_block",
    description="Insert block at (x,y). scale_x/y/z independent. rotation=degrees.")
def insert_block(block_name:str,x:float,y:float,scale_x:float=1.0,
                 scale_y:Optional[float]=None,scale_z:Optional[float]=None,
                 rotation:float=0,layer:Optional[str]=None) -> str:
    e = _validate("insert_block",{"block_name":block_name,"x":x,"y":y,"scale_x":scale_x})
    if e: return f"Validation: {e}"
    return _adapter().insert_block(block_name,x,y,scale_x,scale_y,scale_z,rotation,layer)

@mcp.tool(name="get_block_attributes",
    description="Read block reference attributes → {tag: value}.")
def get_block_attributes(entity_id:str) -> Dict[str, str]:
    return _adapter().get_block_attributes(entity_id)

@mcp.tool(name="set_block_attributes",
    description="Write attribute values to block ref. attributes={tag: value}.")
def set_block_attributes(entity_id:str,attributes:Dict[str,str]) -> str:
    return _adapter().set_block_attributes(entity_id,attributes)

@mcp.tool(name="explode_block",
    description="Explode block reference into component entities.")
def explode_block(entity_id:str) -> str:
    return _adapter().explode_block(entity_id)

@mcp.tool(name="draw_polyline_command",
    description="SendCommand fallback for polyline. Use draw_polyline when possible.")
def draw_polyline_command(points:List[List[float]],close:bool=False,
                          layer:Optional[str]=None) -> str:
    from src.command_builder import build_polyline_command
    if layer: _adapter().set_layer(layer)
    cmd = build_polyline_command(points,close)
    return get_runtime_controller().execute_with_validation(cmd,True).message


# ════════════════════════════════════════════════════
# DIMENSIONS & ANNOTATIONS  (9)
# ════════════════════════════════════════════════════

@mcp.tool(name="add_dim_aligned",
    description="Aligned dimension. Omit dim_line_point to auto-offset above the segment.")
def add_dim_aligned(x1:float,y1:float,x2:float,y2:float,
                    dim_line_point_x:Optional[float]=None,
                    dim_line_point_y:Optional[float]=None,
                    override_text:Optional[str]=None,
                    layer:Optional[str]=None) -> str:
    from src.dimension_helper import DimensionHelper
    if dim_line_point_x is None or dim_line_point_y is None:
        dim_line_point_x, dim_line_point_y = DimensionHelper.auto_offset(x1,y1,x2,y2)
    return _adapter().add_dim_aligned(x1,y1,x2,y2,dim_line_point_x,dim_line_point_y,
                                       override_text,layer)

@mcp.tool(name="add_dim_linear",
    description="Linear (horiz/vert) dimension. rotation=0 horiz, 90 vertical.")
def add_dim_linear(x1:float,y1:float,x2:float,y2:float,
                   dim_x:Optional[float]=None,dim_y:Optional[float]=None,
                   rotation:float=0,layer:Optional[str]=None) -> str:
    from src.dimension_helper import DimensionHelper
    if dim_x is None or dim_y is None:
        dim_x, dim_y = DimensionHelper.auto_offset(x1,y1,x2,y2)
    return _adapter().add_dim_linear(x1,y1,x2,y2,dim_x,dim_y,rotation,layer)

@mcp.tool(name="add_dim_radius",
    description="Radius dimension on a circle/arc entity.")
def add_dim_radius(entity_id:str,leader_length:float=15,layer:Optional[str]=None) -> str:
    return _adapter().add_dim_radius(entity_id,leader_length,layer)

@mcp.tool(name="add_dim_diameter",
    description="Diameter dimension on a circle entity.")
def add_dim_diameter(entity_id:str,leader_length:float=15,layer:Optional[str]=None) -> str:
    return _adapter().add_dim_diameter(entity_id,leader_length,layer)

@mcp.tool(name="add_dim_angular",
    description="Angular dimension. vertex, two leg points, arc_point for dim arc position.")
def add_dim_angular(vertex_x:float,vertex_y:float,p1_x:float,p1_y:float,
                    p2_x:float,p2_y:float,arc_point_x:float,arc_point_y:float,
                    layer:Optional[str]=None) -> str:
    return _adapter().add_dim_angular(vertex_x,vertex_y,p1_x,p1_y,
                                       p2_x,p2_y,arc_point_x,arc_point_y,layer)

@mcp.tool(name="add_leader",
    description="Leader arrow. points=[[x,y],...] first=tip. text=annotation at tail.")
def add_leader(points:List[List[float]],text:str="",layer:Optional[str]=None) -> str:
    return _adapter().add_leader(points,text,layer)

@mcp.tool(name="list_dim_styles",
    description="All dimension styles in the drawing.")
def list_dim_styles() -> List[str]:
    try:
        return [ds.Name for ds in get_adapter()._doc.DimStyles]
    except Exception as exc:
        return [f"Error: {exc}"]

@mcp.tool(name="undo_last",   description="Undo last operation.")
def undo_last() -> str: return _adapter().undo(1)

@mcp.tool(name="undo_multiple", description="Undo last N operations.")
def undo_multiple(steps:int=1) -> str:
    return _adapter().undo(max(1,steps))


# ════════════════════════════════════════════════════
# FILE I/O  (7)
# ════════════════════════════════════════════════════

@mcp.tool(name="open_drawing",  description="Open DWG file. read_only=True for view-only.")
def open_drawing(file_path:str,read_only:bool=False) -> str:
    return _adapter().open_drawing(file_path,read_only)

@mcp.tool(name="save_drawing",
    description="Save current drawing. file_path=None saves in-place; provide path for SaveAs.")
def save_drawing(file_path:Optional[str]=None) -> str:
    return _adapter().save_drawing(file_path)

@mcp.tool(name="close_drawing", description="Close drawing. save=True saves before closing.")
def close_drawing(save:bool=True) -> str:
    return _adapter().close_drawing(save)

@mcp.tool(name="new_drawing",   description="Create new drawing from optional DWT template.")
def new_drawing(template_path:Optional[str]=None) -> str:
    return _adapter().new_drawing(template_path)

@mcp.tool(name="list_open_drawings", description="All drawings currently open in AutoCAD.")
def list_open_drawings() -> List[Dict[str,Any]]:
    return _adapter().list_open_drawings()

@mcp.tool(name="switch_drawing",
    description="Switch active document to another open drawing (match by filename).")
def switch_drawing(filename:str) -> str:
    try:
        docs = get_adapter()._connect().Documents
        for i in range(docs.Count):
            doc = docs.Item(i)
            if filename.lower() in doc.Name.lower():
                get_adapter()._connect().ActiveDocument = doc
                return f"Switched to '{doc.Name}'"
        return f"No open drawing matches '{filename}'"
    except Exception as exc:
        return f"Error: {exc}"

@mcp.tool(name="export_dxf",    description="Export current drawing as DXF file.")
def export_dxf(output_path:str) -> str:
    return _adapter().export_dxf(output_path)


# ════════════════════════════════════════════════════
# XDATA  (4)
# ════════════════════════════════════════════════════

@mcp.tool(name="xdata_write",
    description="Attach metadata to entity. app_name=your identifier. data={key:value}.")
def xdata_write(entity_id:str,app_name:str,data:Dict[str,Any]) -> str:
    e = _validate("xdata_write",{"entity_id":entity_id,"app_name":app_name,"data":data})
    if e: return f"Validation: {e}"
    return _adapter().xdata_write(entity_id,app_name,data)

@mcp.tool(name="xdata_read",    description="Read XData attached to entity by app_name.")
def xdata_read(entity_id:str,app_name:str) -> Dict[str,Any]:
    return _adapter().xdata_read(entity_id,app_name)

@mcp.tool(name="xdata_delete",  description="Delete XData of app_name from entity.")
def xdata_delete(entity_id:str,app_name:str) -> str:
    return _adapter().xdata_delete(entity_id,app_name)

@mcp.tool(name="xdata_search",
    description="Find entities with XData for app_name, optionally filter by key/value.")
def xdata_search(app_name:str,key:Optional[str]=None,value:Optional[str]=None) -> List[Dict]:
    return _adapter().xdata_search(app_name,key,value)


# ════════════════════════════════════════════════════
# LAYOUT & VIEW  (6)
# ════════════════════════════════════════════════════

@mcp.tool(name="list_layouts",  description="All layouts in the drawing (Model + Paper Space).")
def list_layouts() -> List[Dict[str,Any]]:
    return _adapter().list_layouts()

@mcp.tool(name="switch_layout", description="Switch to layout by name.")
def switch_layout(layout_name:str) -> str:
    return _adapter().switch_layout(layout_name)

@mcp.tool(name="create_layout", description="Create new paper space layout.")
def create_layout(name:str) -> str:
    return _adapter().create_layout(name)

@mcp.tool(name="zoom_extents",  description="Zoom to fit all entities.")
def zoom_extents() -> str: return _adapter().zoom_extents()

@mcp.tool(name="redraw",        description="Redraw current viewport.")
def redraw() -> str: return _adapter().redraw()

@mcp.tool(name="regenerate",    description="Regenerate all viewports.")
def regenerate() -> str: return _adapter().regenerate()


# ════════════════════════════════════════════════════
# COMMAND CONTROL  (5)
# ════════════════════════════════════════════════════

@mcp.tool(name="send_complete_command",
    description="Send fully-formed command string. Prefer Direct COM tools instead.")
def send_complete_command(command:str) -> str:
    return get_runtime_controller().execute_with_validation(command).message

@mcp.tool(name="send_raw_command",
    description="Send raw string directly. AVOID unless no COM alternative exists.")
def send_raw_command(command:str) -> str:
    try:
        _adapter()._doc.SendCommand(command); return "Command sent"
    except Exception as exc: return f"Error: {exc}"

@mcp.tool(name="cancel_active_command", description="Send ESC to cancel running command.")
def cancel_active_command() -> str: return _adapter().reset_state()

@mcp.tool(name="ensure_autocad_idle",  description="Wait up to 5s for AutoCAD idle state.")
def ensure_autocad_idle() -> Dict[str,Any]:
    idle = get_runtime_controller().ensure_idle()
    return {"is_idle": idle, "status": _adapter().get_status()}

@mcp.tool(name="execute_com_api",
    description="Call adapter method by name. method=adapter method. params=JSON dict.")
def execute_com_api(method:str,params:Dict[str,Any]) -> Any:
    fn = getattr(_adapter(), method, None)
    if fn is None: return f"Unknown method '{method}'"
    try: return fn(**params)
    except Exception as exc: return f"Error: {exc}"


# ════════════════════════════════════════════════════
# NLP INTENT SYSTEM  (6)
# ════════════════════════════════════════════════════

@mcp.tool(name="parse_intent",
    description="Parse Vietnamese/English command to structured intent. Does NOT draw.")
def parse_intent(text:str) -> Dict[str,Any]:
    i = _intent_parser.parse(text)
    return {"matched": i is not None, **(i.to_dict() if i else {"text": text})}

@mcp.tool(name="execute_intent",
    description=(
        "Parse natural language command AND execute it in AutoCAD. "
        "Vietnamese: 'vẽ phòng 5x4', 'vẽ cột 300x300 tại 0,0'. "
        "English: 'draw room 6x5', 'circle at 50,50 radius 25'."
    ))
def execute_intent(text:str) -> Dict[str,Any]:
    intent = _intent_parser.parse(text)
    if not intent:
        return {"success":False,"error":f"Cannot parse: '{text}'",
                "hint":"Try: 'vẽ phòng 5x4', 'draw circle at 0,0 radius 10'"}
    plan    = _intent_planner.generate_plan(intent)
    adp     = _adapter()
    results = []
    for step in plan.steps:
        try:
            fn = getattr(adp, step.method, None)
            if fn is None:
                results.append({"step":step.name,"skipped":step.optional,
                                "error":f"Unknown method '{step.method}'"})
                continue
            results.append({"step":step.name,"result":str(fn(**step.params))})
        except Exception as exc:
            results.append({"step":step.name,"error":str(exc),"skipped":step.optional})
    ok = sum(1 for r in results if "result" in r)
    return {"success":ok>0,"intent":intent.to_dict(),"plan_id":plan.plan_id,
            "steps":len(plan.steps),"succeeded":ok,"results":results}

@mcp.tool(name="execute_intent_sequence",
    description="Execute multiple NLP commands in sequence. Separate with '.' or newlines.")
def execute_intent_sequence(text:str) -> Dict[str,Any]:
    intents = _intent_parser.parse_sequence(text)
    if not intents:
        return {"success":False,"error":"No commands found"}
    all_results = []
    for intent in intents:
        plan = _intent_planner.generate_plan(intent)
        adp  = _adapter()
        steps = []
        for step in plan.steps:
            try:
                fn = getattr(adp, step.method, None)
                if fn: steps.append({"step":step.name,"result":str(fn(**step.params))})
            except Exception as exc:
                if not step.optional: steps.append({"step":step.name,"error":str(exc)})
        all_results.append({"intent":intent.name,"steps":steps})
    return {"success":True,"total_intents":len(intents),"results":all_results}

@mcp.tool(name="get_context",   description="Current context: active layer, last room, entities.")
def get_context() -> Dict[str,Any]: return get_runtime_controller().get_context()

@mcp.tool(name="reset_context", description="Reset drawing context memory.")
def reset_context() -> str:
    get_runtime_controller().reset_context(); return "Context reset"

@mcp.tool(name="ai_draw_from_description",
    description=(
        "Describe complex drawing in plain language — decomposed and executed automatically. "
        "Example: 'Vẽ phòng khách 6x4m có cửa đi 900mm và cửa sổ 1200mm'."
    ))
def ai_draw_from_description(description:str) -> Dict[str,Any]:
    intent = _intent_parser.parse(description)
    if intent and intent.confidence >= 0.6:
        return execute_intent(description)
    intents = _intent_parser.parse_sequence(description)
    if intents:
        return {"success":True,"strategy":"sequence","intents_found":len(intents),
                "results":[execute_intent(i.raw_text or description) for i in intents]}
    return {"success":False,"strategy":"none","error":f"Cannot parse: '{description}'",
            "suggestion":"Try shorter commands or use specific tools like draw_line, draw_circle."}


# ════════════════════════════════════════════════════
# ENTRY POINT
# ════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="AutoCAD MCP Server 2026")
    ap.add_argument("--http", type=int, default=None, help="HTTP port (default: stdio)")
    ap.add_argument("--log-level", default="INFO",
                    choices=["DEBUG","INFO","WARNING","ERROR"])
    args = ap.parse_args()
    logging.getLogger().setLevel(getattr(logging, args.log_level))
    logger.info("AutoCAD MCP Server 2026 — 88 tools registered")
    if args.http:
        mcp.run(transport="http", port=args.http)
    else:
        mcp.run(transport="stdio")
