"""AC-117 to AC-119: the packet PDF carries date, source tag, pack version and the marker."""

from app.referral_packet_models import PacketContent, PacketLine, PacketSection
from app.referral_packet_pdf import SYNTHETIC_MARKER, render_pdf


def _packet() -> PacketContent:
    return PacketContent(
        label="x",
        patient_id="synth-hero-01",
        tier="High",
        statement="A consideration, not a diagnosis.",
        pack_name="axspa",
        pack_version="1.2.3",
        generated_at="2026-12-05",
        sections=[
            PacketSection(
                title="Evidence for",
                lines=[PacketLine(text="HLA-B27 positive", date="2024-03-01", source_tag="Record")],
            )
        ],
    )


def test_ac118_prints_date_source_tag_pack_version_and_generation_date() -> None:
    pdf = render_pdf(_packet()).decode("latin-1")
    assert pdf.startswith("%PDF-")
    assert "[2024-03-01] [Record] HLA-B27 positive" in pdf
    assert "version 1.2.3" in pdf
    assert "Generated: 2026-12-05" in pdf


def test_ac119_carries_the_synthetic_marker() -> None:
    pdf = render_pdf(_packet()).decode("latin-1")
    assert "SYNTHETIC PROOF-OF-CONCEPT DATA" in pdf
    assert SYNTHETIC_MARKER.split(".")[0].replace("(", "") in pdf.replace("\\(", "(")


def test_ac117_states_a_consideration_not_a_diagnosis() -> None:
    pdf = render_pdf(_packet()).decode("latin-1")
    assert "not a diagnosis" in pdf
