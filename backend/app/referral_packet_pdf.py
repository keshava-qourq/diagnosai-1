"""Renders a referral packet to a small text PDF (Helvetica, A4), with no layout dependency."""

import textwrap

from app.referral_packet_models import PacketContent, PacketLine

SYNTHETIC_MARKER = (
    "SYNTHETIC PROOF-OF-CONCEPT DATA - NOT A CLINICAL DOCUMENT. "
    "No real patient information is shown."
)
CONSIDERATION_NOTE = (
    "This packet states a consideration with the reasons behind it. It is not a diagnosis "
    "and it does not order, prescribe, schedule or bill anything."
)

_PAGE_HEIGHT = 842
_TOP = 800
_BOTTOM = 50
_LEADING = 14
_WIDTH = 92


def _escape(text: str) -> str:
    safe = text.encode("latin-1", "replace").decode("latin-1")
    return safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _line_text(line: PacketLine) -> str:
    prefix = []
    if line.date:
        prefix.append(f"[{line.date}]")
    if line.source_tag:
        prefix.append(f"[{line.source_tag}]")
    return " ".join([*prefix, line.text])


def packet_lines(packet: PacketContent) -> list[tuple[str, bool]]:
    """Every printed row as (text, bold)."""
    rows: list[tuple[str, bool]] = []

    def add(text: str, bold: bool = False, indent: str = "") -> None:
        wrapped = textwrap.wrap(text, _WIDTH, subsequent_indent=indent) or [""]
        rows.extend((w, bold) for w in wrapped)

    add(SYNTHETIC_MARKER, True)
    add("Referral packet for specialist review", True)
    add(f"Patient: {packet.patient_id}")
    add(f"Condition pack: {packet.pack_name} version {packet.pack_version}")
    add(f"Generated: {packet.generated_at}")
    add(f"Tier considered: {packet.tier}", True)
    add(packet.statement)
    add(CONSIDERATION_NOTE)
    for section in packet.sections:
        rows.append(("", False))
        add(section.title, True)
        for line in section.lines:
            add("- " + _line_text(line), indent="  ")
    rows.append(("", False))
    add(SYNTHETIC_MARKER, True)
    return rows


def render_pdf(packet: PacketContent) -> bytes:
    """The packet as PDF bytes; the synthetic marker is on the first and the last row."""
    rows = packet_lines(packet)
    per_page = (_TOP - _BOTTOM) // _LEADING
    pages = [rows[i : i + per_page] for i in range(0, len(rows), per_page)] or [[]]
    objects: list[bytes] = []
    # 1 catalog, 2 pages, 3 regular font, 4 bold font, then a page and content per page.
    kids = " ".join(f"{5 + 2 * i} 0 R" for i in range(len(pages)))
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode())
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    for i, page in enumerate(pages):
        content_id = 6 + 2 * i
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 {_PAGE_HEIGHT}] "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_id} 0 R >>"
            ).encode()
        )
        ops = [f"BT {_LEADING} TL 40 {_TOP} Td"]
        for text, bold in page:
            ops.append(f"/{'F2' if bold else 'F1'} 10 Tf ({_escape(text)}) '")
        ops.append("ET")
        stream = "\n".join(ops).encode("latin-1")
        objects.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for n, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{n} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    ).encode()
    return bytes(out)
