import argparse
from pathlib import Path

from pypdf import PdfReader

from services.rag_api.indexer import DocumentChunk, index_documents


def extract_text(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    return "\n".join(pages)


def main() -> None:
    parser = argparse.ArgumentParser(description="Index guideline PDFs into Qdrant")
    parser.add_argument("--source", required=True, help="Source label for citations")
    parser.add_argument("paths", nargs="+", help="PDF file paths")
    args = parser.parse_args()

    docs = []
    for path_str in args.paths:
        path = Path(path_str)
        if not path.exists():
            raise SystemExit(f"File not found: {path}")
        text = extract_text(path)
        if not text.strip():
            continue
        docs.append(DocumentChunk(source=args.source, content=text))

    if not docs:
        raise SystemExit("No content extracted")

    inserted = index_documents(docs)
    print(f"Indexed {inserted} chunks")


if __name__ == "__main__":
    main()
