from dataclasses import dataclass
from typing import Literal


EventKind = Literal["in_transit", "delivered", "exception"]


@dataclass(frozen=True)
class ProofOfDelivery:
    file_name: str
    captured_by: str


@dataclass(frozen=True)
class ShipmentEvent:
    shipment_id: str
    recipient: str
    kind: EventKind
    location: str
    proof: ProofOfDelivery | None = None
    exception_note: str | None = None


@dataclass(frozen=True)
class EmailRequest:
    to: str
    subject: str
    html: str

