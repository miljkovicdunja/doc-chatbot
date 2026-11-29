import os
import subprocess
import tempfile
import pymupdf

from pathlib import Path


def read_pdf(data: bytes, name: str) -> list[dict]:
    pages = []
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        for number, page in enumerate(doc, start=1):
            text = page.get_text().strip()
            if text:
                pages.append({"document": name, "page": number, "text": text})
    return pages

# Converting docx to pdf because docx doesn't store page numbers
def docx_to_pdf(data: bytes) -> bytes:
    soffice = os.getenv("SOFFICE_PATH", "soffice")
    with tempfile.TemporaryDirectory() as tmp:
        source=Path(tmp) / "input.docx"
        source.write_bytes(data)
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, str(source)],
            check=True,
            capture_output=True,
            timeout=120,
        )
        return (Path(tmp)/"input.pdf").read_bytes()


def read_doc(data: bytes, name: str) -> list[dict]:
    extension= name.lower().rsplit(".", 1)[-1]
    if extension == "pdf":
        return read_pdf(data, name)
    elif extension == "docx":
        return read_pdf(docx_to_pdf(data), name)
    else:
        raise ValueError(f"Unsupported file type: {extension}")
    
# Overlapping to save context of a sentence if it's split between two chunks
def chunk(pages: list[dict], size: int=150, overlap: int=50) -> list[dict]:
    chunks=[]
    step=size-overlap
    for page in pages:
        words=page["text"].split()
        for start in range(0,len(words), step):
            chunks.append({
                "document": page["document"],
                "page": page["page"],
                "text": " ".join(words[start:start+size])
            })
            if start+size >= len(words):
                break
    return chunks