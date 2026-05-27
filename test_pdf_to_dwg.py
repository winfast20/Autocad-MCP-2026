"""
PDF to DWG Conversion Test

Tests PDF to DWG conversion functionality.
Demonstrates single file and batch conversion.
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')
sys.path.insert(0, 'skills')

import os
import time
from autocad_adapter import AutoCADAdapter, reset_adapter
from pdf_to_dwg import PDFConverter, ImportOptions, convert_pdf_to_dwg, batch_convert_pdfs


def test_single_conversion():
    """Test single PDF to DWG conversion."""
    print("=" * 70)
    print("PDF TO DWG - SINGLE FILE CONVERSION")
    print("=" * 70)
    print()

    # Reset and connect
    reset_adapter()
    adapter = AutoCADAdapter()

    time.sleep(1)

    # Connect to AutoCAD
    acad = None
    for attempt in range(2):
        try:
            acad = adapter.acad
            print(f"[OK] AutoCAD connected: {acad.Application.Version}")
            break
        except Exception as e:
            print(f"[WARN] Connection attempt {attempt + 1} failed: {e}")
            time.sleep(2)

    if acad is None:
        print("[FAIL] Could not connect to AutoCAD")
        return False

    print()

    # Create converter
    converter = PDFConverter(adapter)

    # Example PDF path - replace with your actual PDF path
    # For testing, we'll show the command that would be used
    print("[INFO] Example PDF to DWG conversion")
    print()

    # Show available options
    print("Import Options:")
    print("  - scale: 1.0 (default)")
    print("  - position_x: 0.0")
    print("  - position_y: 0.0")
    print("  - import_layers: True")
    print("  - import_layouts: True")
    print()

    # Example usage
    print("Example usage:")
    print()
    print("  # Single file conversion")
    print("  result = converter.convert_single(")
    print("      pdf_path='C:/path/to/file.pdf',")
    print("      dwg_path='C:/path/to/output.dwg',")
    print("      options=ImportOptions(scale=1.0)")
    print("  )")
    print()
    print("  # With custom options")
    print("  options = ImportOptions(")
    print("      scale=0.5,")
    print("      position_x=100,")
    print("      position_y=100,")
    print("      import_layers=True")
    print("  )")
    print()

    # Quick test - show what command would be executed
    print("[INFO] Command that would be executed:")
    print()
    print("  -PDFIMPORT \"C:\\path\\to\\file.pdf\" 1.0 0,0,0 0")
    print("  Y  (import layers)")
    print("  Y  (import layouts)")
    print()

    return True


def test_batch_conversion():
    """Test batch PDF to DWG conversion."""
    print("=" * 70)
    print("PDF TO DWG - BATCH CONVERSION")
    print("=" * 70)
    print()

    print("Batch conversion example:")
    print()
    print("  pdf_paths = [")
    print("      'C:/drawings/plan1.pdf',")
    print("      'C:/drawings/plan2.pdf',")
    print("      'C:/drawings/plan3.pdf'")
    print("  ]")
    print()
    print("  results = batch_convert_pdfs(")
    print("      pdf_paths=pdf_paths,")
    print("      output_dir='C:/output',")
    print("      scale=1.0")
    print("  )")
    print()
    print("  for result in results:")
    print("      if result['success']:")
    print("          print(f\"Converted: {result['dwg_path']}\")")
    print("      else:")
    print("          print(f\"Failed: {result['error']}\")")
    print()

    return True


def main():
    """Run PDF to DWG conversion tests."""
    print()
    print("PDF TO DWG CONVERSION MODULE")
    print("Converts PDF files to DWG format using AutoCAD")
    print()

    # Test 1: Single conversion
    print("=" * 70)
    print("DEMO 1: SINGLE FILE CONVERSION")
    print("=" * 70)
    print()
    test_single_conversion()

    # Test 2: Batch conversion
    print("=" * 70)
    print("DEMO 2: BATCH CONVERSION")
    print("=" * 70)
    print()
    test_batch_conversion()

    # Summary
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    print("Available functions:")
    print()
    print("  1. convert_single(pdf_path, dwg_path, options)")
    print("     - Convert a single PDF file to DWG")
    print()
    print("  2. convert_batch(pdf_paths, output_dir, options)")
    print("     - Convert multiple PDF files to DWG")
    print()
    print("  3. convert_pdf_to_dwg(pdf_path, dwg_path, scale, position)")
    print("     - Quick conversion function")
    print()
    print("  4. batch_convert_pdfs(pdf_paths, output_dir, scale)")
    print("     - Quick batch conversion function")
    print()
    print("Usage notes:")
    print("  - Replace PDF paths with actual file paths on your system")
    print("  - AutoCAD must be running and accessible")
    print("  - DWG files will be saved to the specified location")
    print()
    print("Check the code for detailed usage examples.")
    print()


if __name__ == "__main__":
    main()
