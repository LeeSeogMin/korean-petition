#!/usr/bin/env python3
"""
Repro 04: DOCX format checker

원본 스크립트: phase8_conversion/check_format.py
"""

import argparse
import sys
from pathlib import Path

from docx import Document  # type: ignore


class FormatChecker:
    def __init__(self, docx_path: str):
        self.docx_path = docx_path
        self.doc = Document(docx_path)
        self.warnings: list[str] = []
        self.issues: list[str] = []

    def check_page_size(self) -> None:
        section = self.doc.sections[0]
        width = section.page_width.inches
        height = section.page_height.inches

        is_a4 = abs(width - 8.27) < 0.1 and abs(height - 11.69) < 0.1
        is_letter = abs(width - 8.5) < 0.1 and abs(height - 11) < 0.1

        if not (is_a4 or is_letter):
            self.warnings.append(f"페이지 크기가 표준이 아닙니다: {width:.2f} x {height:.2f} inches")
        else:
            page_type = "A4" if is_a4 else "Letter"
            print(f"✅ 페이지 크기: {page_type}")

    def check_margins(self) -> None:
        section = self.doc.sections[0]
        margins = {
            "top": section.top_margin.inches,
            "bottom": section.bottom_margin.inches,
            "left": section.left_margin.inches,
            "right": section.right_margin.inches,
        }

        print(
            f'✅ 여백: Top={margins["top"]:.2f}", Bottom={margins["bottom"]:.2f}", '
            f'Left={margins["left"]:.2f}", Right={margins["right"]:.2f}"'
        )

        for margin_name, margin_value in margins.items():
            if margin_value < 0.5:
                self.warnings.append(f"{margin_name.capitalize()} 여백이 너무 작습니다: {margin_value:.2f} inches")

    def check_figures_and_tables(self) -> None:
        figure_count = 0
        table_count = 0

        for para in self.doc.paragraphs:
            text = para.text.lower()
            if "figure" in text or "그림" in text:
                figure_count += 1
            if "table" in text or "표" in text:
                table_count += 1

        print(f"✅ 그림 언급: {figure_count}회")
        print(f"✅ 표 언급: {table_count}회")

        if figure_count == 0:
            self.warnings.append("그림이 언급되지 않았습니다.")
        if table_count == 0:
            self.warnings.append("표가 언급되지 않았습니다.")

    def check_references(self) -> None:
        has_references = False
        for para in self.doc.paragraphs:
            text = para.text.lower()
            if "references" in text or "참고문헌" in text:
                has_references = True
                break
        if has_references:
            print("✅ 참고문헌 섹션 존재")
        else:
            self.warnings.append("참고문헌 섹션을 찾을 수 없습니다.")

    def check_sections(self) -> None:
        required_sections = ["abstract", "introduction", "method", "result", "discussion", "conclusion"]
        all_text = "\n".join([para.text.lower() for para in self.doc.paragraphs])
        found_sections = [s for s in required_sections if s in all_text]
        print(f"✅ 발견된 섹션: {', '.join(found_sections)}")

        missing_sections = sorted(set(required_sections) - set(found_sections))
        if missing_sections:
            self.warnings.append(f"누락된 섹션: {', '.join(missing_sections)}")

    def run_all_checks(self) -> bool:
        print(f"\n📄 문서 검증 중: {self.docx_path}\n")
        print("=" * 60)
        self.check_page_size()
        self.check_margins()
        self.check_figures_and_tables()
        self.check_references()
        self.check_sections()
        print("=" * 60)

        if self.warnings:
            print(f"\n⚠️  {len(self.warnings)}개의 경고:")
            for i, warning in enumerate(self.warnings, 1):
                print(f"  {i}. {warning}")
        else:
            print("\n✅ 경고 없음")

        if self.issues:
            print(f"\n❌ {len(self.issues)}개의 오류:")
            for i, issue in enumerate(self.issues, 1):
                print(f"  {i}. {issue}")
            return False

        print("\n✅ 오류 없음")
        return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Word 문서 형식 검증")
    parser.add_argument("docx_file", help="검증할 Word 문서 경로")
    args = parser.parse_args()

    if not Path(args.docx_file).exists():
        print(f"Error: 파일을 찾을 수 없습니다: {args.docx_file}")
        sys.exit(1)

    success = FormatChecker(args.docx_file).run_all_checks()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

