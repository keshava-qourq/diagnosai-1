"""The referral packet as assembled content: titled sections of dated, source-tagged lines."""

from pydantic import BaseModel


class PacketLine(BaseModel):
    """One printed line: its text, and the date and source tag that locate the record."""

    text: str
    date: str | None = None
    source_tag: str | None = None


class PacketSection(BaseModel):
    title: str
    lines: list[PacketLine] = []


class PacketContent(BaseModel):
    label: str
    patient_id: str
    tier: str
    statement: str
    pack_name: str
    pack_version: str
    generated_at: str
    sections: list[PacketSection]
