from .models import ShipmentEvent


def shipment_email(event: ShipmentEvent) -> tuple[str, str]:
    """Choose the lifecycle message and return its subject and HTML body."""
    if event.kind == "delivered":
        proof = event.proof
        proof_line = (
            f"Proof of delivery: {proof.file_name} (captured by {proof.captured_by})."
            if proof
            else "The delivery was recorded without an attached proof file."
        )
        return (
            f"Shipment {event.shipment_id} was delivered",
            f"<p>Your shipment <strong>{event.shipment_id}</strong> arrived in "
            f"{event.location}.</p><p>{proof_line}</p>",
        )
    if event.kind == "exception":
        note = event.exception_note or "The carrier needs an updated delivery plan."
        return (
            f"Action needed for shipment {event.shipment_id}",
            f"<p>Shipment <strong>{event.shipment_id}</strong> needs attention near "
            f"{event.location}.</p><p>{note}</p>",
        )
    return (
        f"Shipment {event.shipment_id} is on the way",
        f"<p>Shipment <strong>{event.shipment_id}</strong> is moving through "
        f"{event.location}.</p>",
    )

