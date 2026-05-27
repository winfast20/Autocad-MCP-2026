"""
Pre-Draw Review System

Reviews drawing plans before executing on AutoCAD.
Provides detailed review report and fix suggestions.

Usage:
    1. Create a DrawPlan with all items
    2. Run validator to check for issues
    3. Review report and apply fixes
    4. Only then execute on AutoCAD
"""

import sys
sys.path.insert(0, 'src')

import time
from pre_draw_validator import PreDrawValidator, DrawPlan, IssueLevel, get_validator


def create_floor_plan_review():
    """Create a floor plan review with intentional issues to demonstrate validation."""
    print("=" * 70)
    print("PRE-DRAW REVIEW SYSTEM DEMO")
    print("=" * 70)
    print()

    validator = get_validator()

    # Create a drawing plan with items
    plan = DrawPlan(plan_id="floor_plan_v1")

    # Room 1 - with label position issue (label inside room)
    plan.items.append({
        "type": "room",
        "x": 0, "y": 0,
        "width": 5000, "height": 4000,
        "name": "PHONG KHACH",
        "label_x": 2500,  # This is inside the room!
        "label_y": 2000,  # This is INSIDE the room - ISSUE!
    })

    # Room 2
    plan.items.append({
        "type": "room",
        "x": 5000, "y": 0,
        "width": 3000, "height": 4000,
        "name": "PHONG NGU",
        "label_x": 6500,
        "label_y": -500,  # Good position - below room
    })

    # Text items - with potential overlap
    plan.items.append({
        "type": "text",
        "text": "PHONG KHACH",
        "x": 2500, "y": 2000,  # Inside room - overlap with room label
        "height": 300,
    })

    plan.items.append({
        "type": "text",
        "text": "20.00 m²",
        "x": 2500, "y": 2000,  # EXACT same position - OVERLAP!
        "height": 250,
    })

    # Grid system - with coverage issue
    plan.items.append({
        "type": "grid",
        "origin_x": -2000, "origin_y": -2000,
        "spacing_x": 2000, "spacing_y": 2000,
        "num_x": 4, "num_y": 4,
        "drawing_width": 8000, "drawing_height": 4000,
    })

    # Dimensions
    plan.items.append({
        "type": "dimension",
        "x1": 0, "y1": -1000,
        "x2": 8000, "y2": -1000,
        "offset": 500,
    })

    # Validate the plan
    print("[STEP 1] Validating drawing plan...")
    validated_plan = validator.validate_plan(plan)

    # Generate review report
    print()
    print("[STEP 2] Generating review report...")
    report = validator.generate_review_report(validated_plan)
    print(report)

    # Summary
    print()
    print("=" * 70)
    print("REVIEW SUMMARY")
    print("=" * 70)
    print()

    if not validated_plan.is_valid:
        print("[CRITICAL] Plan has critical issues - DO NOT DRAW YET!")
        print()
        print("Issues to fix:")
        for issue in validated_plan.issues:
            if issue.level == IssueLevel.CRITICAL:
                print(f"  1. {issue.message}")
                print(f"     Fix: {issue.fix_suggestion}")
                print()
    else:
        print("[OK] Plan passed validation - ready to draw")

    print()
    print("Review checklist:")
    print("  [ ] All text outside rooms")
    print("  [ ] No text overlap")
    print("  [ ] Grid covers entire area")
    print("  [ ] Dimensions have valid points")
    print("  [ ] Door/window sizes are valid")
    print()

    return validated_plan.is_valid


def create_fixed_floor_plan_review():
    """Create a FIXED floor plan review - all issues resolved."""
    print("=" * 70)
    print("FIXED FLOOR PLAN REVIEW")
    print("=" * 70)
    print()

    validator = get_validator()

    # FIXED plan - all issues resolved
    plan = DrawPlan(plan_id="floor_plan_v2_fixed")

    # Room 1 - FIXED: label below room
    plan.items.append({
        "type": "room",
        "x": 0, "y": 0,
        "width": 5000, "height": 4000,
        "name": "PHONG KHACH",
        "label_x": 2500,
        "label_y": -500,  # FIXED: Below room
    })

    # Room 2
    plan.items.append({
        "type": "room",
        "x": 5000, "y": 0,
        "width": 3000, "height": 4000,
        "name": "PHONG NGU",
        "label_x": 6500,
        "label_y": -500,
    })

    # Text items - FIXED: no overlap
    plan.items.append({
        "type": "text",
        "text": "PHONG KHACH",
        "x": 2500, "y": -500,  # FIXED: Same y as room label
        "height": 300,
    })

    plan.items.append({
        "type": "text",
        "text": "20.00 m²",
        "x": 2500, "y": -850,  # FIXED: Different y position
        "height": 250,
    })

    # Grid system - FIXED: covers entire area
    plan.items.append({
        "type": "grid",
        "origin_x": -2000, "origin_y": -2000,
        "spacing_x": 2000, "spacing_y": 2000,
        "num_x": 5, "num_y": 4,  # FIXED: Increased num_x
        "drawing_width": 8000, "drawing_height": 4000,
    })

    # Dimensions
    plan.items.append({
        "type": "dimension",
        "x1": 0, "y1": -1000,
        "x2": 8000, "y2": -1000,
        "offset": 500,
    })

    # Validate the FIXED plan
    print("[STEP 1] Validating FIXED drawing plan...")
    validated_plan = validator.validate_plan(plan)

    # Generate review report
    print()
    print("[STEP 2] Generating review report...")
    report = validator.generate_review_report(validated_plan)
    print(report)

    print()
    print("=" * 70)
    print("FIXED PLAN SUMMARY")
    print("=" * 70)
    print()

    if validated_plan.is_valid:
        print("[OK] FIXED plan passed validation - ready to draw!")
        print()
        print("Fixes applied:")
        print("  1. Room labels moved below rooms (label_y = -500)")
        print("  2. Text overlap resolved (different y positions)")
        print("  3. Grid coverage fixed (num_x = 5)")
        print()
        print("You can now safely execute this plan on AutoCAD.")
    else:
        print("[CRITICAL] Fixed plan still has issues!")

    print()

    return validated_plan.is_valid


def main():
    """Run pre-draw review demos."""
    print()
    print("PRE-DRAW REVIEW SYSTEM")
    print("Validates plans BEFORE executing on AutoCAD")
    print()

    # Demo 1: Plan with issues
    print()
    print("=" * 70)
    print("DEMO 1: PLAN WITH ISSUES")
    print("=" * 70)
    print()
    print("This plan has intentional issues to demonstrate validation:")
    print("  - Label inside room (PHONG KHACH)")
    print("  - Text overlap (20.00 m² on top of label)")
    print("  - Grid may not cover entire area")
    print()

    create_floor_plan_review()

    # Demo 2: Fixed plan
    print()
    print("=" * 70)
    print("DEMO 2: FIXED PLAN")
    print("=" * 70)
    print()

    create_fixed_floor_plan_review()


if __name__ == "__main__":
    main()
