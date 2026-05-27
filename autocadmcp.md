# AutoCAD MCP Server - Production Rules & Guidelines

> **Document Version**: 1.0  
> **Last Updated**: 2026-05-01  
> **Purpose**: Production rules to ensure AI-controlled AutoCAD runs STABLE, NO HANGS, NO INFINITE LOOPS

---

## 1. CORE PRINCIPLES (NGUYÊN TẮC BẮT BUỘC)

### Rule 1.1: Direct COM API is MANDATORY for drawing operations

**Rule**: Never use `SendCommand` for drawing operations (LINE, CIRCLE, TEXT, etc.). Always use Direct COM API.

```python
# ✅ CORRECT - Direct COM API
adapter.draw_line(x1, y1, x2, y2, layer="Walls")
adapter.draw_circle(x, y, radius, layer="Columns")
adapter.draw_text(text, x, y, height=2.5, layer="Text")

# ❌ FORBIDDEN - SendCommand for drawing
acad.SendCommand("LINE 0,0 10,10\n")  # NEVER DO THIS
```

**Why**: SendCommand goes through AutoCAD's command line which has interactive state issues. The -2147418111 error ("Call was rejected by callee") occurs when AutoCAD is busy waiting for input.

---

### Rule 1.2: Validate by state change, NOT by response

**Rule**: Never trust command "success" without validating actual state change.

```python
# ✅ CORRECT - Validate entity count
before = adapter.get_entity_count()
adapter.draw_line(0, 0, 10, 10, layer="Walls")
after = adapter.get_entity_count()
assert after > before, "Entity count did not increase"

# ❌ FORBIDDEN - Trusting command response alone
result = controller.execute_with_validation(cmd)
if result.success:  # This may be wrong!
    proceed()       # Validate actual state change
```

**Why**: AutoCAD may report "success" while the command is still waiting for input. Entity count is the ground truth.

---

### Rule 1.3: Always check AutoCAD idle state before sending

**Rule**: Before any operation, verify AutoCAD is idle.

```python
# ✅ CORRECT
if not controller.is_autocad_idle():
    controller.recover()  # Send ESC, clear state

# ❌ FORBIDDEN
controller.execute_with_validation(cmd)  # No idle check!
```

**Why**: Sending commands while AutoCAD is busy causes -2147418111 errors.

---

## 2. COMMAND EXECUTION RULES

### Rule 2.1: Command must be COMPLETE before execution

**Rule**: A command is complete when it has all required inputs AND proper termination.

```python
# ✅ CORRECT - Complete TEXT command
TEXT\n10,10\n3.0\n0\nHello World\n

# ❌ FORBIDDEN - Incomplete TEXT command
TEXT\n10,10\n3.0\n0\n  # Missing text content and final newline!
```

**Why**: Incomplete commands leave AutoCAD waiting for input → hang state.

---

### Rule 2.2: Always terminate commands with newline

**Rule**: Every command must end with `\n` (newline character).

```python
# ✅ CORRECT
"LINE\n0,0\n10,10\n"  # Ends with newline
"TEXT\n5,5\n2.5\n0\nTest\n"  # Ends with newline

# ❌ FORBIDDEN
"LINE\n0,0\n10,10"  # Missing final newline
```

**Why**: Newline signals command completion to AutoCAD.

---

### Rule 2.3: Never use raw SendCommand

**Rule**: Always use Command Builder or Direct COM API.

```python
# ✅ CORRECT - Use Command Builder
from command_builder import build_line_command
cmd = build_line_command(Point(0, 0), Point(10, 10))
controller.execute_with_validation(cmd)

# ✅ CORRECT - Use Direct COM API
adapter.draw_line(0, 0, 10, 10, layer="Walls")

# ❌ FORBIDDEN
acad.SendCommand("LINE 0,0 10,10")  # Raw SendCommand
```

**Why**: Command Builder ensures proper formatting. Direct COM API bypasses command line entirely.

---

## 3. STATE MANAGEMENT RULES

### Rule 3.1: Idle detection is mandatory

**Rule**: AutoCAD is idle when:
- No command is executing
- No dialog boxes are open
- No input is waiting

```python
# ✅ CORRECT
def is_autocad_idle() -> bool:
    # Check command line state
    # Check for open dialogs
    # Check for waiting input
    return not is_busy() and not has_pending_input()

# ❌ FORBIDDEN
def is_autocad_idle() -> bool:
    return True  # Always return True - WRONG!
```

**Why**: Without proper idle detection, commands will fail.

---

### Rule 3.2: Recovery must be automatic on failure

**Rule**: On any command failure, automatically recover before retry.

```python
# ✅ CORRECT
def execute_with_validation(cmd: str) -> ExecutionResult:
    if not is_autocad_idle():
        recover()  # Send ESC, clear state
    
    result = execute(cmd)
    
    if not result.success:
        recover()  # Recovery before retry
        return retry()
    
    return result

# ❌ FORBIDDEN
def execute_with_validation(cmd: str) -> ExecutionResult:
    result = execute(cmd)  # No recovery on failure!
    return result
```

**Why**: Recovery clears the error state so subsequent commands can succeed.

---

### Rule 3.3: Reset state on timeout

**Rule**: If a command times out, force reset.

```python
# ✅ CORRECT
try:
    result = execute_with_timeout(cmd, timeout=5.0)
except TimeoutError:
    controller.recover()  # Force reset
    raise CommandFailedError("Command timed out")

# ❌ FORBIDDEN
try:
    result = execute_with_timeout(cmd, timeout=5.0)
except TimeoutError:
    pass  # No reset - next command will fail!
```

**Why**: Timeout means AutoCAD is stuck. Without reset, the system is broken.

---

## 4. VALIDATION RULES

### Rule 4.1: Entity count must increase

**Rule**: After drawing operations, entity count must increase.

```python
# ✅ CORRECT
baseline = adapter.get_entity_count()
adapter.draw_line(0, 0, 10, 10, layer="Walls")
after = adapter.get_entity_count()
assert after > baseline, "Entity count did not increase after draw_line"

# ❌ FORBIDDEN
adapter.draw_line(0, 0, 10, 10, layer="Walls")
# No validation - what if it failed silently?
```

**Why**: Entity count is the ground truth that command succeeded.

---

### Rule 4.2: Command completion must be verified

**Rule**: Verify command completed before proceeding.

```python
# ✅ CORRECT
controller.execute_with_validation(cmd, validate_entity_increase=True)
# Waits, validates, and retries if needed

# ❌ FORBIDDEN
controller.execute(cmd)  # No validation!
# Proceed immediately - command may still be running!
```

**Why**: Proceeding before command completion causes race conditions.

---

### Rule 4.3: Validate result before updating context

**Rule**: Only update planner/runtime context after validation passes.

```python
# ✅ CORRECT
result = controller.execute_with_validation(cmd)
if result.success and result.entity_count_after > result.entity_count_before:
    planner.update_context(intent, result)  # Safe to update

# ❌ FORBIDDEN
planner.update_context(intent, result)  # Update before validation!
```

**Why**: Context should only reflect successful operations.

---

## 5. ERROR HANDLING & RECOVERY

### Rule 5.1: Retry limit is MAX 3 attempts

**Rule**: Never retry indefinitely. Maximum 3 attempts per command.

```python
# ✅ CORRECT
for attempt in range(3):
    result = execute_with_validation(cmd)
    if result.success:
        return result
    if attempt < 2:
        controller.recover()
raise MaxRetriesExceededError("Command failed after 3 retries")

# ❌ FORBIDDEN
while True:  # Infinite loop!
    result = execute_with_validation(cmd)
    if result.success:
        break
```

**Why**: Infinite retries waste resources and mask real problems.

---

### Rule 5.2: Recovery sequence is ESC + newline

**Rule**: Recovery must send ESC followed by newline to clear state.

```python
# ✅ CORRECT
def recover():
    acad.SendCommand("\x1b\n")  # ESC + newline
    time.sleep(0.5)  # Wait for state to clear

# ❌ FORBIDDEN
def recover():
    acad.SendCommand("\x1b")  # ESC only - incomplete!
```

**Why**: ESC cancels current command, newline confirms the cancellation.

---

### Rule 5.3: Don't retry if command is logically wrong

**Rule**: If validation shows command failed due to logic error, don't retry.

```python
# ✅ CORRECT
result = execute_with_validation(cmd)
if result.error_type == "INVALID_INPUT":
    raise InvalidCommandError("Command has invalid parameters - don't retry")

# ❌ FORBIDDEN
result = execute_with_validation(cmd)
if not result.success:
    controller.recover()  # Always retry, even on invalid input!
```

**Why**: Retrying a logically wrong command wastes time and may cause more errors.

---

## 6. AUTO FIX STRATEGY

### Rule 6.1: Detect error type before fixing

**Rule**: Classify error before applying fix.

```python
# ✅ CORRECT
def auto_fix(cmd: str, error: str) -> str:
    if "waiting for input" in error.lower():
        return cmd + "\n"  # Add missing newline
    elif "invalid point" in error.lower():
        return fix_invalid_points(cmd)  # Fix coordinates
    elif "layer not found" in error.lower():
        return ensure_layer_exists(cmd)  # Add layer creation
    else:
        raise CannotAutoFixError(f"Unknown error: {error}")

# ❌ FORBIDDEN
def auto_fix(cmd: str, error: str) -> str:
    return cmd + "\n"  # Always add newline - wrong for all errors!
```

**Why**: Different errors need different fixes. Generic fixes may make things worse.

---

### Rule 6.2: Fix must be idempotent

**Rule**: Auto-fix should not change behavior if applied multiple times.

```python
# ✅ CORRECT
def ensure_layer_exists(cmd: str) -> str:
    if "LAYER" not in cmd:  # Only add if not present
        return f"LAYER\nSet\nWalls\n\n{cmd}"
    return cmd  # Already has layer - return unchanged

# ❌ FORBIDDEN
def ensure_layer_exists(cmd: str) -> str:
    return f"LAYER\nSet\nWalls\n\n{cmd}"  # Always add - creates duplicate!
```

**Why**: Idempotent fixes can be safely applied multiple times.

---

## 7. TOOL USAGE RULES (CHO AI)

### Rule 7.1: Use Direct COM API for primitives

**Rule**: For single drawing operations, use Direct COM API.

```python
# ✅ CORRECT
adapter.draw_line(x1, y1, x2, y2, layer="Walls")
adapter.draw_circle(x, y, radius, layer="Columns")
adapter.draw_text(text, x, y, height=2.5, layer="Text")

# ❌ FORBIDDEN
controller.execute_with_validation("LINE 0,0 10,10\n")
```

**Why**: Direct COM API is faster, more reliable, and doesn't use command line.

---

### Rule 7.2: Use Command Builder for complex sequences

**Rule**: For multi-step operations, use Command Builder.

```python
# ✅ CORRECT
from command_builder import build_polyline_command
points = [(0, 0), (10, 0), (10, 10), (0, 10)]
cmd = build_polyline_command(points, closed=True)
controller.execute_with_validation(cmd)

# ❌ FORBIDDEN
# Building polyline manually with multiple LINE commands
# (should use PLINE command or draw_polyline)
```

**Why**: Command Builder handles complex sequences correctly.

---

### Rule 7.3: Don't call tools without required data

**Rule**: Validate all parameters before calling tools.

```python
# ✅ CORRECT
if x1 is None or y1 is None or x2 is None or y2 is None:
    raise MissingParameterError("Line coordinates are required")

adapter.draw_line(x1, y1, x2, y2, layer="Walls")

# ❌ FORBIDDEN
adapter.draw_line(x1, y1, x2, y2, layer="Walls")  # What if x1 is None?
```

**Why**: Calling tools with missing parameters causes errors.

---

## 8. INTENT & PLANNER RULES

### Rule 8.1: Complex tasks MUST use planner

**Rule**: Multi-step operations must go through IntentPlanner.

```python
# ✅ CORRECT
intent = parser.parse("vẽ phòng 6x5")
plan = planner.generate_plan(intent)
for step in plan.steps:
    if step.com_api_func:
        step.com_api_func()

# ❌ FORBIDDEN
# Directly calling adapter methods for room creation
# (should use planner for multi-step operations)
```

**Why**: Planner handles multi-step operations with proper state management.

---

### Rule 8.2: Each step must be executable independently

**Rule**: Plan steps should be self-contained and valid.

```python
# ✅ CORRECT
plan.steps = [
    Step(step_id="wall_1", com_api_func=lambda: adapter.draw_line(...)),
    Step(step_id="wall_2", com_api_func=lambda: adapter.draw_line(...)),
    # Each step can execute independently
]

# ❌ FORBIDDEN
plan.steps = [
    Step(step_id="room", com_api_func=lambda: create_room_with_missing_params()),
    # Step depends on external state or has missing parameters
]
```

**Why**: Independent steps can be retried individually.

---

### Rule 8.3: Context must be updated after validation

**Rule**: Update planner context only after step validation passes.

```python
# ✅ CORRECT
for step in plan.steps:
    result = execute_step(step)
    if result.success:
        planner.update_context(intent, result)  # Update after success

# ❌ FORBIDDEN
for step in plan.steps:
    planner.update_context(intent, {})  # Update before execution!
    execute_step(step)
```

**Why**: Context should reflect actual state, not intended state.

---

## 9. ANTI-PATTERNS (RẤT QUAN TRỌNG)

### Anti-Pattern 9.1: Sending incomplete TEXT command

```python
# ❌ FORBIDDEN
acad.SendCommand("TEXT\n5,5\n2.5\n0\n")  # Missing text content!
# AutoCAD waits for text input forever

# ✅ CORRECT
acad.SendCommand("TEXT\n5,5\n2.5\n0\nHello World\n")
# OR better:
adapter.draw_text("Hello World", 5, 5, height=2.5, layer="Text")
```

---

### Anti-Pattern 9.2: Sending LINE without complete coordinates

```python
# ❌ FORBIDDEN
acad.SendCommand("LINE\n0,0\n")  # Missing second point!
# AutoCAD waits for second point

# ✅ CORRECT
acad.SendCommand("LINE\n0,0\n10,10\n")
# OR better:
adapter.draw_line(0, 0, 10, 10, layer="Walls")
```

---

### Anti-Pattern 9.3: Sending commands without idle check

```python
# ❌ FORBIDDEN
acad.SendCommand("LINE 0,0 10,10\n")
acad.SendCommand("CIRCLE 5,5 2\n")  # May fail if first command not done!
# Race condition!

# ✅ CORRECT
acad.SendCommand("LINE 0,0 10,10\n")
wait_for_idle()  # Wait for completion
acad.SendCommand("CIRCLE 5,5 2\n")
# OR better:
adapter.draw_line(0, 0, 10, 10, layer="Walls")
adapter.draw_circle(5, 5, 2, layer="Walls")
```

---

### Anti-Pattern 9.4: Infinite retry loop

```python
# ❌ FORBIDDEN
while True:
    result = execute(cmd)
    if result.success:
        break
    time.sleep(1)
# Infinite loop if command is fundamentally broken!

# ✅ CORRECT
for attempt in range(3):
    result = execute(cmd)
    if result.success:
        break
    if attempt < 2:
        recover()
else:
    raise MaxRetriesExceededError()
```

---

### Anti-Pattern 9.5: Trusting command response without validation

```python
# ❌ FORBIDDEN
result = controller.execute(cmd)
if result.success:  # May be wrong!
    proceed()       # Validate actual state change!

# ✅ CORRECT
baseline = adapter.get_entity_count()
result = controller.execute(cmd)
after = adapter.get_entity_count()
assert after > baseline, "Entity count did not increase"
```

---

## 10. DEBUGGING CHECKLIST

When AutoCAD behaves unexpectedly, check:

### 10.1: Is AutoCAD waiting for input?

```python
# Check command line state
if acad.CommandLineVisible and not acad.GetInput():
    # AutoCAD is waiting for input
    acad.SendCommand("\x1b\n")  # Cancel current command
```

### 10.2: Does entity count increase?

```python
before = adapter.get_entity_count()
adapter.draw_line(0, 0, 10, 10, layer="Walls")
after = adapter.get_entity_count()
print(f"Entities: {before} -> {after}")
```

### 10.3: Is command complete?

```python
# Check for pending input
if acad.GetInput() is None:
    # Command is waiting for input
    pass
```

### 10.4: Is there an infinite retry loop?

```python
# Add retry counter
retry_count = 0
while retry_count < 3:
    result = execute(cmd)
    if result.success:
        break
    retry_count += 1
else:
    raise MaxRetriesExceededError()
```

---

## 11. BEST PRACTICES (THỰC CHIẾN)

### 11.1: Log every operation

```python
# ✅ CORRECT
logger.info(f"Executing: {cmd}")
logger.info(f"Entity count before: {before}")
result = execute(cmd)
logger.info(f"Entity count after: {after}")
logger.info(f"Result: {result.success}")
```

### 11.2: Use Direct COM API for primitives

```python
# ✅ CORRECT
adapter.draw_line(x1, y1, x2, y2, layer="Walls")
adapter.draw_circle(x, y, radius, layer="Columns")
adapter.draw_text(text, x, y, height=2.5, layer="Text")
```

### 11.3: Use planner for complex workflows

```python
# ✅ CORRECT
intent = parser.parse("vẽ phòng 6x5")
plan = planner.generate_plan(intent)
for step in plan.steps:
    if step.com_api_func:
        step.com_api_func()
```

### 11.4: Validate after every operation

```python
# ✅ CORRECT
baseline = adapter.get_entity_count()
adapter.draw_line(0, 0, 10, 10, layer="Walls")
after = adapter.get_entity_count()
assert after > baseline, "Entity count did not increase"
```

### 11.5: Recover on any failure

```python
# ✅ CORRECT
try:
    result = execute(cmd)
except Exception as e:
    controller.recover()
    raise
```

---

## 12. COMMAND REFERENCE

### 12.1: Complete Command Format

```
COMMAND\n
Parameter1\n
Parameter2\n
...
ParameterN\n
```

### 12.2: Common Commands

| Command | Format | Notes |
|---------|--------|-------|
| LINE | `LINE\nx1,y1\nx2,y2\n` | Requires 2 points |
| CIRCLE | `CIRCLE\nx,y\nradius\n` | Requires center and radius |
| TEXT | `TEXT\nx,y\nheight\nrotation\ntext\n` | Requires all parameters |
| RECTANGLE | `RECTANGLE\nx1,y1\nx2,y2\n` | Requires 2 corners |
| PLINE | `PLINE\nx1,y1\nx2,y2\n...\nc\n` | Use 'c' to close |

### 12.3: Command Termination

- Every command must end with `\n`
- Some commands require multiple `\n` for confirmation
- Always verify command completion

---

## 13. ERROR CODE REFERENCE

| Error Code | Meaning | Solution |
|------------|---------|----------|
| -2147418111 | Call was rejected by callee | AutoCAD is busy - wait or recover |
| -2147352567 | Invalid input | Check command parameters |
| -2147024891 | Access denied | Check AutoCAD permissions |
| -2147221005 | Invalid class string | Check AutoCAD installation |

---

## 14. PRODUCTION CHECKLIST

Before deploying to production:

- [ ] All drawing operations use Direct COM API
- [ ] Idle state is checked before every command
- [ ] Entity count is validated after drawing operations
- [ ] Recovery mechanism is implemented
- [ ] Retry limit is set to 3 attempts maximum
- [ ] Logging is enabled for all operations
- [ ] Error handling covers all edge cases
- [ ] Tests pass with real AutoCAD

---

## 15. BACKGROUND EXECUTION RULES (MỚI - TIÊN QUYẾT)

### Rule 15.1: REPORT ALL BACKGROUND EXECUTION

**Rule**: Khi chạy code nền (long-running, background tasks), BẮT BUỘC phải thông báo cho user.

```markdown
# ✅ CORRECT - Report trước khi chạy
> [INFO] Đang chạy background task: "vẽ khung tên A3"...
> [INFO] Task đang chạy nền - bạn có thể làm việc khác
> [INFO] Kết quả: Hoàn thành - 19 entities được tạo

# ❌ FORBIDDEN - Không báo cáo
[Chạy task trong im lặng - user không biết gì đang xảy ra]
```

**Why**: User cần biết hệ thống đang làm gì, đặc biệt khi task kéo dài.

---

### Rule 15.2: REPORT KẾT QUẢ NGAY SAU KHI XONG

**Rule**: Khi background task hoàn thành, report kết quả NGAY LẬP TỨC.

```python
# ✅ CORRECT
def run_background_task(task_name: str, func: Callable):
    print(f"[INFO] Starting background task: {task_name}")
    try:
        result = func()
        print(f"[INFO] Task '{task_name}' completed successfully")
        print(f"[INFO] Result: {result}")
        return result
    except Exception as e:
        print(f"[ERROR] Task '{task_name}' failed: {e}")
        raise

# ❌ FORBIDDEN
def run_background_task(task_name: str, func: Callable):
    return func()  # No status updates!
```

**Why**: User waiting for result - must be notified when done.

---

### Rule 15.3: PROGRESS UPDATES CHO TASK DÀI

**Rule**: Với task > 5 giây, report progress định kỳ.

```python
# ✅ CORRECT
print("[INFO] Creating 100 columns...")
for i in range(100):
    create_column(...)
    if (i + 1) % 20 == 0:
        print(f"[INFO] Progress: {i+1}/100 columns created")
print("[INFO] All 100 columns created")

# ❌ FORBIDDEN
for i in range(100):
    create_column(...)  # No progress update for 100 items
# User waits 30 seconds with no feedback
```

**Why**: Progress updates prevent user anxiety and show system is working.

---

### Rule 15.4: CANCELLATION HANDLING

**Rule**: Cung cấp cách để user cancel background task.

```python
# ✅ CORRECT
class BackgroundTask:
    def __init__(self):
        self.cancelled = False
    
    def run(self):
        for item in items:
            if self.cancelled:
                print("[INFO] Task cancelled by user")
                return
            process(item)
    
    def cancel(self):
        self.cancelled = True

# ❌ FORBIDDEN
def run_task():
    for item in items:
        process(item)  # Cannot be cancelled!
```

**Why**: User should be able to stop long-running tasks.

---

## 16. QUICK REFERENCE

### For AI Operators

| Scenario | Action |
|----------|--------|
| AutoCAD seems stuck | Send ESC + newline, wait 0.5s |
| Command fails | Check entity count, recover, retry (max 3) |
| Multiple commands | Use planner, not direct SendCommand |
| Drawing operation | Use Direct COM API, not SendCommand |
| Command incomplete | Add missing parameters, ensure final newline |
| Running background task | **REPORT START + REPORT RESULT** |

### For Developers

| Task | Recommended Approach |
|------|---------------------|
| Single line | `adapter.draw_line()` |
| Single circle | `adapter.draw_circle()` |
| Single text | `adapter.draw_text()` |
| Room creation | Use `skills.room.create_room()` |
| Grid layout | Use `skills.structural.create_grid()` |
| Complex workflow | Use IntentPlanner |
| Long-running task | **REPORT PROGRESS + REPORT RESULT** |

---

## 17. PROFESSIONAL DRAWING STANDARDS (TIÊU CHUẨN VẼ CHUYÊN NGHIỆP)

### Rule 17.1: Text Rotation MUST Be Horizontal

**Rule**: Tất cả text trên bản vẽ, đặc biệt grid labels và dimension text, PHẢI có rotation=0 (horizontal).

```python
# ✅ CORRECT - Horizontal text
adapter.draw_text("PHONG KHACH", x, y, height=300, rotation=0, layer="Text")
adapter.draw_text("A", x, y, height=250, rotation=0, layer="Grid")  # Grid label
adapter.draw_text("10000", x, y, height=250, rotation=0, layer="Dimensions")  # Dimension text

# ❌ FORBIDDEN - Rotated text
adapter.draw_text("PHONG KHACH", x, y, height=300, rotation=90, layer="Text")  # Vertical!
adapter.draw_text("A", x, y, height=250, rotation=90, layer="Grid")  # Slanted!
```

**Why**: Text rotation 90 độ hoặc slanted gây khó đọc trên bản vẽ kỹ thuật. Grid labels và dimension text PHẢI luôn horizontal.

**Validation**: AdvancedPreDrawValidator sẽ ERROR nếu text rotation != 0 và text_type là "grid_label" hoặc "dimension_text".

---

### Rule 17.2: Grid Labels MUST Be Horizontal

**Rule**: Grid labels (A, B, C... và 1, 2, 3...) PHẢI có rotation=0.

```python
# ✅ CORRECT
for i in range(num_x):
    x = origin_x + i * spacing_x
    label = chr(65 + i)
    adapter.draw_text(label, x, origin_y - 300, height=250, rotation=0, layer="Grid")

for j in range(num_y):
    y = origin_y + j * spacing_y
    adapter.draw_text(str(j + 1), origin_x - 300, y, height=250, rotation=0, layer="Grid")

# ❌ FORBIDDEN
adapter.draw_text("A", x, y, height=250, rotation=90, layer="Grid")  # Vertical labels!
```

**Why**: Grid labels phải dễ đọc từ trái sang phải. Vertical labels gây nhầm lẫn khi tra cứu trục.

---

### Rule 17.3: Dimension Text MUST Be Horizontal

**Rule**: Dimension text (con số kích thước) PHẢI có rotation=0.

```python
# ✅ CORRECT
adapter.draw_text(f"{length}", mid_x, dim_y - 300, height=250, rotation=0, layer="Dimensions")

# ❌ FORBIDDEN
adapter.draw_text(f"{length}", mid_x, dim_y - 300, height=250, rotation=90, layer="Dimensions")
```

**Why**: Dimension text phải đọc được từ trái sang phải, không xoay theo dimension line.

---

### Rule 17.4: Grid Color Should Be Darker

**Rule**: Grid lines nên dùng màu tối (color='8' - dark gray) thay vì màu sáng.

```python
# ✅ CORRECT - Dark gray grid
adapter.create_layer("Grid", color="8")  # Dark gray
adapter.draw_line(x1, y1, x2, y2, layer="Grid")

# ❌ FORBIDDEN - Bright colors
adapter.create_layer("Grid", color="3")  # Green - too bright
adapter.create_layer("Grid", color="2")  # Red - too bright
```

**Why**: Grid lines sáng (green/red) gây chói mắt và làm bản vẽ trông không chuyên nghiệp. Dark gray (color='8') là tiêu chuẩn CAD.

**Validation**: AdvancedPreDrawValidator sẽ WARNING nếu grid color là "3" (green) hoặc "2" (red).

---

### Rule 17.5: Room Labels Must Be Below and Centered

**Rule**: Room labels phải nằm BELOW room và horizontally centered.

```python
# ✅ CORRECT
room_x, room_y = 0, 0
room_width, room_height = 5000, 4000

# Label below room (y < room bottom)
adapter.draw_text("PHONG KHACH", room_x + room_width/2, room_y - 500, height=300, rotation=0, layer="Text")

# ❌ FORBIDDEN - Label inside or above room
adapter.draw_text("PHONG KHACH", room_x + room_width/2, room_y + 1000, height=300, layer="Text")  # Inside!
adapter.draw_text("PHONG KHACH", room_x + room_width/2, room_y + 500, height=300, layer="Text")   # Above!
```

**Why**: Labels bên trong hoặc trên room gây khó đọc và chồng chéo với walls.

**Validation**: AdvancedPreDrawValidator sẽ ERROR nếu label_y >= room bottom.

---

### Rule 17.6: Text Overlap is ZERO TOLERANCE

**Rule**: Không cho phép text chồng lên nhau.

```python
# ✅ CORRECT - Proper spacing
adapter.draw_text("PHONG KHACH", 2500, -500, height=300, rotation=0, layer="Text")
adapter.draw_text("20.00 m²", 2500, -850, height=250, rotation=0, layer="Text")  # Below label

# ❌ FORBIDDEN - Overlapping text
adapter.draw_text("PHONG KHACH", 2500, 2000, height=300, layer="Text")
adapter.draw_text("20.00 m²", 2500, 2000, height=250, layer="Text")  # EXACT same position!
```

**Why**: Text overlap làm bản vẽ khó đọc và không chuyên nghiệp.

**Validation**: AdvancedPreDrawValidator sẽ ERROR với ZERO TOLERANCE overlap detection.

---

### Rule 17.7: Columns at Grid Intersections

**Rule**: Columns nên được đặt tại các giao điểm của grid.

```python
# ✅ CORRECT - Column at grid intersection
for i in range(num_x):
    for j in range(num_y):
        x = origin_x + i * spacing_x
        y = origin_y + j * spacing_y
        draw_column(adapter, x, y, size=300, layer="Columns")

# ❌ FORBIDDEN - Random column placement
draw_column(adapter, 1234, 5678, size=300, layer="Columns")  # Not at grid!
```

**Why**: Columns tại grid intersections đảm bảo cấu trúc hợp lý và dễ tra cứu.

---

## 18. VALIDATION SUMMARY

### AdvancedPreDrawValidator Checks

| Check | Level | Severity Score | Fix Required |
|-------|-------|----------------|--------------|
| Room dimensions invalid | CRITICAL | 100 | MUST FIX |
| Empty text content | CRITICAL | 100 | MUST FIX |
| Dimension zero length | CRITICAL | 100 | MUST FIX |
| Grid spacing invalid | CRITICAL | 100 | MUST FIX |
| Door exceeds wall width | CRITICAL | 100 | MUST FIX |
| Window exceeds wall width | CRITICAL | 100 | MUST FIX |
| Label inside/above room | ERROR | 80 | MUST FIX |
| Text overlap detected | ERROR | 85 | MUST FIX |
| Text height too small | ERROR | 60 | MUST FIX |
| Grid coverage insufficient | ERROR | 60 | MUST FIX |
| Text rotation not horizontal | ERROR | 70-75 | MUST FIX |
| Grid color too bright | WARNING | 20 | SHOULD FIX |
| Wall diagonal | WARNING | 40 | SHOULD FIX |

### Validation Score Calculation

```
Start at 100%
Deduct: -25 per CRITICAL issue
Deduct: -10 per ERROR issue  
Deduct: -2 per WARNING issue
Minimum: 0%, Maximum: 100%

PASS threshold: >= 95%
```

---

## 19. CODE REVIEW PRINCIPLES TRƯỚC KHI VẼ (NGHIÊM NGẶT)

### Rule 19.1: Pre-Draw Validation is MANDATORY

**Rule**: BẮT BUỘC phải chạy pre-draw validator trước khi vẽ bất kỳ bản vẽ nào.

```python
# ✅ CORRECT - Pre-draw validation
plan = create_floor_plan_plan()
validator = get_validator()
validated_plan = validator.validate_plan(plan)

if not validated_plan.is_valid:
    print("Plan has issues - review report:")
    print(validator.generate_review_report(validated_plan))
    return False  # DO NOT DRAW!

adapter.draw_line(...)  # Only draw after validation passes

# ❌ FORBIDDEN - No validation
plan = create_floor_plan_plan()
adapter.draw_line(...)  # Draw directly - DANGEROUS!
```

**Why**: Pre-draw validation catches issues BEFORE executing on AutoCAD, preventing errors and wasted time.

---

### Rule 19.2: Validation Score Must Be >= 95%

**Rule**: Plan chỉ được vẽ nếu validation score >= 95%.

```python
# ✅ CORRECT
validated_plan = validator.validate_plan(plan)
if validated_plan.validation_score < 95:
    print(f"[CRITICAL] Score {validated_plan.validation_score:.1f}% < 95%")
    print(validator.generate_review_report(validated_plan))
    return False  # DO NOT DRAW!

# ❌ FORBIDDEN
validated_plan = validator.validate_plan(plan)
if not validated_plan.is_valid:  # Only check is_valid
    # Missing score check!
```

**Why**: Score >= 95% ensures all critical and error issues are fixed.

---

### Rule 19.3: Review Report Must Be Read Before Drawing

**Rule**: Luôn đọc review report để hiểu các issues và fix suggestions.

```python
# ✅ CORRECT
validated_plan = validator.validate_plan(plan)
report = validator.generate_review_report(validated_plan)
print(report)

if not validated_plan.is_valid:
    recommendations = validator.get_fix_recommendations(validated_plan)
    for rec in recommendations:
        print(f"  Fix: {rec}")
    return False

# ❌ FORBIDDEN
validated_plan = validator.validate_plan(plan)
# Ignore report - just proceed
```

**Why**: Review report contains specific fix suggestions for each issue.

---

### Rule 19.4: Fix All CRITICAL and ERROR Issues

**Rule**: BẮT BUỘC fix tất cả CRITICAL và ERROR issues trước khi vẽ.

```python
# ✅ CORRECT
validated_plan = validator.validate_plan(plan)

critical = [i for i in validated_plan.issues if i.level == IssueLevel.CRITICAL]
errors = [i for i in validated_plan.issues if i.level == IssueLevel.ERROR]

if critical or errors:
    print(f"[CRITICAL] {len(critical)} critical and {len(errors)} error issues found")
    print("Must fix before drawing!")
    return False

# ❌ FORBIDDEN
validated_plan = validator.validate_plan(plan)
if validated_plan.validation_score >= 95:  # Only check score
    proceed()  # May still have critical issues!
```

**Why**: CRITICAL and ERROR issues will cause failures in AutoCAD.

---

### Rule 19.5: Use AdvancedPreDrawValidator for Professional Drawings

**Rule**: Luôn dùng AdvancedPreDrawValidator (không phải PreDrawValidator) cho bản vẽ chuyên nghiệp.

```python
# ✅ CORRECT
from advanced_pre_draw_validator import AdvancedPreDrawValidator, get_validator

validator = get_validator()
validated_plan = validator.validate_plan(plan)

# ❌ FORBIDDEN - Basic validator missing critical checks
from pre_draw_validator import PreDrawValidator, get_validator

validator = get_validator()
validated_plan = validator.validate_plan(plan)  # Missing text rotation checks!
```

**Why**: AdvancedPreDrawValidator includes:
- Text rotation validation (horizontal only)
- Grid text rotation validation
- Dimension text rotation validation
- Grid color validation
- Severity scoring system

---

### Rule 19.6: Validate Before Each Major Operation

**Rule**: Validate plan trước khi thực hiện từng major operation.

```python
# ✅ CORRECT
# Validate grid
grid_plan = DrawPlan(plan_id="grid_only")
grid_plan.items.append(grid_item)
validated_grid = validator.validate_plan(grid_plan)
if not validated_grid.is_valid:
    return False
draw_grid(...)

# Validate rooms
room_plan = DrawPlan(plan_id="rooms_only")
room_plan.items.extend(rooms)
validated_rooms = validator.validate_plan(room_plan)
if not validated_rooms.is_valid:
    return False
draw_rooms(...)

# ❌ FORBIDDEN
draw_grid(...)
draw_rooms(...)
# No validation between operations
```

**Why**: Isolating validation helps identify which operation caused issues.

---

### Rule 19.7: Auto-Fix Strategy

**Rule**: Auto-fix issues khi có fix_suggestion available.

```python
# ✅ CORRECT
validated_plan = validator.validate_plan(plan)

for issue in validated_plan.issues:
    if issue.fix_suggestion:
        print(f"[AUTO-FIX] {issue.category}: {issue.fix_suggestion}")
        apply_fix(issue)  # Apply the suggested fix

# Re-validate after fixes
validated_plan = validator.validate_plan(plan)

# ❌ FORBIDDEN
validated_plan = validator.validate_plan(plan)
# Just report issues, don't try to fix
```

**Why**: Auto-fix saves time and ensures fixes are applied correctly.

---

## 20. QUICK REFERENCE

### Code Review Checklist Before Drawing

| Check | Status | Action |
|-------|--------|--------|
| Pre-draw validator run | [ ] | MUST run |
| Validation score >= 95% | [ ] | MUST pass |
| All CRITICAL issues fixed | [ ] | MUST fix |
| All ERROR issues fixed | [ ] | MUST fix |
| Review report read | [ ] | MUST read |
| Fix suggestions applied | [ ] | SHOULD apply |

### Common Validation Failures

| Issue | Severity | Fix |
|-------|----------|-----|
| Label inside room | ERROR | Move label_y below room |
| Text overlap | ERROR | Move text to different position |
| Text rotation != 0 | ERROR | Set rotation=0 |
| Grid color bright | WARNING | Use color='8' |
| Grid coverage insufficient | ERROR | Increase num_x/num_y |

---

**Document End**

> This document is a living specification. Update it when new rules are discovered.
>
> **LAST UPDATE**: 2026-05-01 - Added Rule 15 (Background Execution Rules)  
> **LAST UPDATE**: 2026-05-01 - Added Section 17 (Professional Drawing Standards)  
> **LAST UPDATE**: 2026-05-01 - Added text rotation and grid color standards  
> **LAST UPDATE**: 2026-05-01 - Added Section 19 (Code Review Principles)  
> **LAST UPDATE**: 2026-05-01 - Added Section 20 (Quick Reference)
