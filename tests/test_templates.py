import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from logistics_mail.models import ProofOfDelivery, ShipmentEvent
from logistics_mail.templates import shipment_email


def test_exception_event_gets_action_message_without_delivery_proof():
    event = ShipmentEvent(
        shipment_id="SHP-7",
        recipient="ops@example.com",
        kind="exception",
        location="Ningbo",
        exception_note="Address needs confirmation.",
    )

    subject, html = shipment_email(event)

    assert subject == "Action needed for shipment SHP-7"
    assert "Address needs confirmation." in html
    assert "Proof of delivery" not in html


def test_delivery_event_includes_proof_metadata():
    event = ShipmentEvent(
        shipment_id="SHP-8",
        recipient="ops@example.com",
        kind="delivered",
        location="Suzhou",
        proof=ProofOfDelivery("pod.jpg", "driver-2"),
    )

    _, html = shipment_email(event)

    assert "pod.jpg" in html
    assert "driver-2" in html

