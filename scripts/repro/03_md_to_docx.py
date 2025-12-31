#!/usr/bin/env python3
"""
Repro 03: Markdown -> DOCX (Pandoc wrapper)

원본 스크립트: phase8_conversion/md_to_docx.py
GitHub 공개용 재현 패키지에서 scripts/ 아래에서 실행하기 쉽게 복제한 버전입니다.
"""

import argparse
import os
import sys
from pathlib import Path

try:
    import pypandoc
except ImportError:
    print("Error: pypandoc이 설치되지 않았습니다.")
    print("설치 명령어: pip install pypandoc")
    sys.exit(1)


def check_pandoc_installed() -> bool:
    try:
        pypandoc.get_pandoc_version()
        return True
    except OSError:
        print("Error: Pandoc이 설치되지 않았습니다.")
        print("설치 명령어 (macOS): brew install pandoc")
        print("설치 명령어 (Linux): sudo apt-get install pandoc")
        print("설치 명령어 (Windows): choco install pandoc")
        return False


def convert_md_to_docx(
    input_file: str,
    output_file: str | None = None,
    bibliography: str | None = None,
    template: str | None = None,
    use_citeproc: bool = True,
    add_toc: bool = False,
    number_sections: bool = False,
) -> str:
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"입력 파일을 찾을 수 없습니다: {input_file}")

    if output_file is None:
        output_file = str(Path(input_file).with_suffix(".docx"))

    extra_args: list[str] = []

    if bibliography:
        if not os.path.exists(bibliography):
            print(f"Warning: 참고문헌 파일을 찾을 수 없습니다: {bibliography}")
        else:
            extra_args.extend(["--bibliography", bibliography])
            if use_citeproc:
                extra_args.append("--citeproc")

    if template:
        if not os.path.exists(template):
            print(f"Warning: 템플릿 파일을 찾을 수 없습니다: {template}")
        else:
            extra_args.extend(["--reference-doc", template])

    if add_toc:
        extra_args.append("--toc")
    if number_sections:
        extra_args.append("--number-sections")

    print(f"변환 중: {input_file} → {output_file}")
    print(f"Pandoc 옵션: {' '.join(extra_args)}")

    pypandoc.convert_file(
        input_file,
        "docx",
        format="markdown",
        outputfile=str(output_file),
        extra_args=extra_args,
    )

    print(f"✅ 변환 완료: {output_file}")
    print(f"파일 크기: {os.path.getsize(output_file) / 1024:.2f} KB")
    return str(output_file)


def main() -> None:
    parser = argparse.ArgumentParser(description="Markdown을 MS Word로 변환")
    parser.add_argument("input_file", help="입력 Markdown 파일 경로")
    parser.add_argument("-o", "--output", help="출력 DOCX 파일 경로 (기본: input_name.docx)")
    parser.add_argument("-b", "--bibliography", help="BibTeX 참고문헌 파일 경로")
    parser.add_argument("-t", "--template", help="Word 템플릿 파일 경로")
    parser.add_argument("--no-citeproc", action="store_true", help="인용 처리 비활성화")
    parser.add_argument("--toc", action="store_true", help="목차 생성")
    parser.add_argument("--number-sections", action="store_true", help="섹션 번호 자동 생성")
    args = parser.parse_args()

    if not check_pandoc_installed():
        sys.exit(1)

    convert_md_to_docx(
        input_file=args.input_file,
        output_file=args.output,
        bibliography=args.bibliography,
        template=args.template,
        use_citeproc=not args.no_citeproc,
        add_toc=args.toc,
        number_sections=args.number_sections,
    )


if __name__ == "__main__":
    main()

