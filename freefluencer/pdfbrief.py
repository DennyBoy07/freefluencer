"""Freefluencer — PDF brief text extraction, standard library only.

The original accepts an uploaded PDF brief. The stdlib has no PDF parser,
so this is a small extractor for the PDFs that briefs actually are:
text-based PDFs with FlateDecode (zlib) streams and Tj/TJ text operators.
No third-party dependency is needed.

Limits (stated honestly): text-based PDFs only. Scanned/image PDFs need
OCR, and PDFs with custom encodings may extract imperfectly. For those,
install `pypdf` — `providers.pdf_to_text` remains the BYOK slot.
"""
from __future__ import annotations

import re
import zlib

_STREAM_RE = re.compile(rb"stream\r?\n(.*?)endstream", re.DOTALL)
# (literal string) Tj   and   [(...) -123 (...) ] TJ
_LITERAL_RE = re.compile(rb"\((?:\\.|[^()\\])*\)\s*Tj")
_ARRAY_RE = re.compile(rb"\[(?:[^\[\]])*\]\s*TJ", re.DOTALL)
_STRING_IN_ARRAY_RE = re.compile(rb"\((?:\\.|[^()\\])*\)")
_HEX_RE = re.compile(rb"<([0-9a-fA-F\s]+)>\s*Tj")


def _unescape(data: bytes) -> str:
    out = bytearray()
    i = 0
    while i < len(data):
        ch = data[i]
        if ch == 0x5C and i + 1 < len(data):  # backslash escape
            nxt = data[i + 1]
            mapping = {0x6E: 10, 0x72: 13, 0x74: 9, 0x62: 8, 0x66: 12,
                       0x28: 40, 0x29: 41, 0x5C: 92}
            if nxt in mapping:
                out.append(mapping[nxt])
                i += 2
            elif 48 <= nxt <= 55:  # octal escape, up to 3 digits
                digits = data[i + 1:i + 4]
                j = 0
                while j < len(digits) and 48 <= digits[j] <= 55:
                    j += 1
                out.append(int(digits[:j], 8) & 0xFF)
                i += 1 + j
            else:
                out.append(nxt)
                i += 2
        else:
            out.append(ch)
            i += 1
    # WinAnsi/Latin-1 covers the text in typical brief PDFs.
    return bytes(out).decode("latin-1", errors="replace")


def _extract_from_stream(stream: bytes) -> list:
    texts = []
    # Try FlateDecode first (most PDFs), fall back to raw bytes.
    try:
        decoded = zlib.decompress(stream)
    except zlib.error:
        decoded = stream
    for m in _LITERAL_RE.finditer(decoded):
        raw = m.group(0)
        inner = raw[1:raw.rfind(b")")]
        texts.append(_unescape(inner))
    for m in _ARRAY_RE.finditer(decoded):
        for s in _STRING_IN_ARRAY_RE.finditer(m.group(0)):
            inner = s.group(0)[1:-1]
            texts.append(_unescape(inner))
    for m in _HEX_RE.finditer(decoded):
        hexpart = re.sub(rb"\s+", b"", m.group(1))
        try:
            texts.append(bytes.fromhex(hexpart.decode("ascii")).decode("latin-1"))
        except (ValueError, UnicodeDecodeError):
            continue
    return texts


def extract_text_from_pdf_bytes(data: bytes) -> str:
    """Extract the readable text from PDF bytes (text-based PDFs)."""
    if not data.startswith(b"%PDF"):
        raise ValueError("not a PDF file (missing %PDF header)")
    parts = []
    for m in _STREAM_RE.finditer(data):
        parts.extend(_extract_from_stream(m.group(1)))
    text = " ".join(p for p in parts if p.strip())
    return re.sub(r"\s+", " ", text).strip()


def extract_text_from_pdf(path: str) -> str:
    """Extract text from a PDF brief file."""
    with open(path, "rb") as fh:
        return extract_text_from_pdf_bytes(fh.read())


def make_minimal_pdf(text: str) -> bytes:
    """Build a tiny text-based PDF (used by tests and the demo).

    One page, one FlateDecode content stream, Helvetica text.
    """
    content = f"BT /F1 14 Tf 50 750 Td ({text}) Tj ET".encode("latin-1")
    compressed = zlib.compress(content)
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(compressed)).encode() + b" /Filter /FlateDecode >>\n"
        b"stream\n" + compressed + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref_pos = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n").encode()
    return bytes(out)
