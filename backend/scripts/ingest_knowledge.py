"""Operator-only knowledge ingestion. New and updated sources are pending review by default."""
import argparse
import asyncio
import hashlib
import re
from datetime import date, datetime, timezone
from pathlib import Path
import sys
from uuid import UUID

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select, delete
from app.db.session import SessionFactory
from app.models.knowledge import KnowledgeChunk, KnowledgeDocument
from app.config import settings
from app.services.embedding_service import embed_documents

def extract(path: Path) -> tuple[str, list[tuple[int | None, str]]]:
    if path.suffix.lower() in {".md", ".txt"}:
        text = path.read_text(encoding="utf-8")
        return text, [(None, text)]
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(path)
        pages = [(i + 1, page.extract_text() or "") for i, page in enumerate(reader.pages)]
        return "\n\n".join(text for _, text in pages), pages
    raise ValueError("Only PDF, Markdown, and plain text files are accepted")

def passages(pages: list[tuple[int | None, str]], limit: int = 1400):
    chunks = []
    for page, text in pages:
        paragraphs = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        current = ""
        for paragraph in paragraphs:
            pieces = [paragraph[i:i + limit] for i in range(0, len(paragraph), limit)] if len(paragraph) > limit else [paragraph]
            for piece in pieces:
                if current and len(current) + len(piece) + 1 > limit:
                    chunks.append((page, current)); current = ""
                current = f"{current}\n{piece}".strip()
        if current: chunks.append((page, current))
    return chunks

async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path, nargs="?")
    parser.add_argument("--title")
    parser.add_argument("--source-url")
    parser.add_argument("--organization")
    parser.add_argument("--language", default="und")
    parser.add_argument("--publication-date", type=date.fromisoformat)
    parser.add_argument("--approve", action="store_true", help="Operator attests source was reviewed and approved")
    parser.add_argument("--status", choices=("pending", "approved", "rejected", "archived"), default="pending")
    parser.add_argument("--remove-document", type=UUID, help="Remove a document and its chunks by database ID")
    args = parser.parse_args()
    if args.remove_document:
        async with SessionFactory() as session:
            doc = await session.get(KnowledgeDocument, args.remove_document)
            if doc is None: raise SystemExit("Document not found")
            await session.delete(doc)
            await session.commit()
            print(f"Removed document {args.remove_document}")
        return
    if not args.file or not args.title:
        parser.error("file and --title are required unless --remove-document is used")
    if not args.file.is_file() or args.file.stat().st_size > 10 * 1024 * 1024:
        raise SystemExit("Input must be a file no larger than 10 MiB")
    raw, pages = extract(args.file)
    content = "\n".join(text for _, text in pages).strip()
    if not content: raise SystemExit("No extractable text found")
    if not settings.rag_enabled: raise SystemExit("Set RAG_ENABLED=true before indexing documents")
    chunks = passages(pages)
    vectors = embed_documents([text for _, text in chunks])
    checksum = hashlib.sha256(args.file.read_bytes()).hexdigest()
    async with SessionFactory() as session:
        doc = await session.scalar(select(KnowledgeDocument).where(KnowledgeDocument.checksum == checksum))
        if doc:
            await session.execute(delete(KnowledgeChunk).where(KnowledgeChunk.document_id == doc.id))
        else:
            doc = KnowledgeDocument(title=args.title, source_type=args.file.suffix.lower()[1:], checksum=checksum,
                review_status="pending", visibility="doctor")
            session.add(doc)
        doc.title, doc.source_url, doc.organization = args.title, args.source_url, args.organization
        doc.publication_date, doc.language = args.publication_date, args.language
        status = "approved" if args.approve else args.status
        doc.review_status = status
        doc.reviewed_by = "operator-cli" if status != "pending" else None
        doc.reviewed_at = datetime.now(timezone.utc) if status != "pending" else None
        await session.flush()
        for i, ((page, text), vector) in enumerate(zip(chunks, vectors)):
            session.add(KnowledgeChunk(document_id=doc.id, chunk_index=i, content=text,
                embedding=vector, page_number=page, token_count=max(1, len(text.split())),
                embedding_model_version=settings.rag_embedding_version))
        await session.commit()
        print(f"Indexed {len(chunks)} passages; status={doc.review_status}; document={doc.id}")

if __name__ == "__main__": asyncio.run(main())
