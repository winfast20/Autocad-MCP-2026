"""
Example: Convert PDF to DWG

Hướng dẫn cách sử dụng PDF to DWG converter
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, 'src')
sys.path.insert(0, 'skills')

from autocad_adapter import AutoCADAdapter, reset_adapter
from pdf_to_dwg import PDFConverter, ImportOptions, convert_pdf_to_dwg


def example_single_conversion():
    """Ví dụ 1: Chuyển đổi 1 file PDF"""
    print("=" * 70)
    print("VÍ DỤ 1: CHUYỂN ĐỔI 1 FILE PDF")
    print("=" * 70)
    print()

    # 1. Reset và kết nối AutoCAD
    reset_adapter()
    adapter = AutoCADAdapter()

    # 2. Tạo converter
    converter = PDFConverter(adapter)

    # 3. CẤP PHÉP cho người dùng chọn file PDF
    # (AutoCAD sẽ mở dialog chọn file khi chạy lệnh)
    print("HƯỚNG DẪN:")
    print("1. Mở AutoCAD")
    print("2. Đảm bảo AutoCAD đang chạy")
    print("3. Chạy lệnh: -PDFIMPORT")
    print("4. Chọn file PDF cần chuyển đổi")
    print("5. Đặt vị trí và scale")
    print()

    # Hoặc dùng hàm có sẵn (tự động chạy)
    # result = convert_pdf_to_dwg(
    #     pdf_path='C:/path/to/your/file.pdf',
    #     dwg_path='C:/path/to/output.dwg',
    #     scale=1.0
    # )
    # print(f"Result: {result}")


def example_with_custom_options():
    """Ví dụ 2: Chuyển đổi với tùy chọn"""
    print("=" * 70)
    print("VÍ DỤ 2: CHUYỂN ĐỔI VỚI TÙY CHỌN")
    print("=" * 70)
    print()

    print("Các tùy chọn có thể thiết lập:")
    print("  - scale: Tỷ lệ import (mặc định 1.0)")
    print("  - position_x, position_y: Vị trí đặt PDF")
    print("  - import_layers: Có giữ layers không (True/False)")
    print("  - import_layouts: Có giữ layouts không (True/False)")
    print()

    print("Ví dụ code:")
    print()
    print("  options = ImportOptions(")
    print("      scale=0.5,")
    print("      position_x=100,")
    print("      position_y=100,")
    print("      import_layers=True")
    print("  )")
    print("  result = converter.convert_single(pdf_path, dwg_path, options)")
    print()


def example_batch_conversion():
    """Ví dụ 3: Chuyển đổi hàng loạt"""
    print("=" * 70)
    print("VÍ DỤ 3: CHUYỂN ĐỔI HÀNG LOẠT")
    print("=" * 70)
    print()

    print("Để convert nhiều file PDF cùng lúc:")
    print()
    print("  from skills import batch_convert_pdfs")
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
    print("          print(f\"Đã convert: {result['dwg_path']}\")")
    print("      else:")
    print("          print(f\"Lỗi: {result['error']}\")")
    print()


def main():
    """Chạy các ví dụ"""
    print()
    print("PDF TO DWG CONVERTER - HƯỚNG DẪN SỬ DỤNG")
    print("=" * 70)
    print()

    example_single_conversion()
    example_with_custom_options()
    example_batch_conversion()

    print("=" * 70)
    print("TÓM TẮT")
    print("=" * 70)
    print()
    print("Để chuyển đổi PDF sang DWG:")
    print()
    print("1. Cách nhanh (gọi từ Python):")
    print("   from skills import convert_pdf_to_dwg")
    print("   result = convert_pdf_to_dwg(")
    print("       pdf_path='C:/your/file.pdf',")
    print("       dwg_path='C:/output.dwg',")
    print("       scale=1.0")
    print("   )")
    print()
    print("2. Cách thủ công (trực tiếp trong AutoCAD):")
    print("   - Mở AutoCAD")
    print("   - Gõ lệnh: -PDFIMPORT")
    print("   - Chọn file PDF")
    print("   - Đặt vị trí và scale")
    print()


if __name__ == "__main__":
    main()
