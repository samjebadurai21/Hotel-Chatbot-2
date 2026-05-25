#!/usr/bin/env python3
"""Reindex the hotel's PDF into the persistent FAISS vectorstore.

Usage:
  python reindex.py [--pdf PATH] [--force]

Options:
  --pdf PATH   Path to the hotel PDF (overrides DOCUMENT_PATH in .env)
  --force      Remove existing vectorstore and rebuild from scratch
"""
import argparse
import shutil
import sys
from pathlib import Path

from app.config import settings
from app.rag.hotel_rag import HotelRAG


def main():
    parser = argparse.ArgumentParser(description="Rebuild the FAISS vectorstore from the hotel PDF")
    parser.add_argument("--pdf", help="Path to hotel PDF (overrides settings.DOCUMENT_PATH)")
    parser.add_argument("--force", action="store_true", help="Remove existing vectorstore and force rebuild")
    args = parser.parse_args()

    pdf_path = args.pdf or settings.DOCUMENT_PATH
    pdf_file = Path(pdf_path)

    if not pdf_file.exists():
        print(f"Error: PDF not found at {pdf_path}")
        sys.exit(2)

    rag = HotelRAG()

    if args.force:
        vector_dir = Path(settings.VECTORSTORE_PATH)
        if vector_dir.exists():
            print(f"Removing existing vectorstore at {vector_dir} ...")
            try:
                shutil.rmtree(vector_dir)
            except Exception as exc:
                print(f"Failed to remove vectorstore: {exc}")
                sys.exit(3)

    print(f"Building/loading vectorstore for: {pdf_path}")
    success = rag.load_or_build_vector_store(str(pdf_file))

    if not success:
        print("Failed to build or load vectorstore. See logs for details.")
        sys.exit(1)

    print(f"Success: indexed {len(rag.documents)} chunks into {settings.VECTORSTORE_PATH}")
    sys.exit(0)


if __name__ == "__main__":
    main()
