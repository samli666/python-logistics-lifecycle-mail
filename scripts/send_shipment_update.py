import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from logistics_mail.infrai_email import InfraiEmail, send_shipment_update
from logistics_mail.models import ProofOfDelivery, ShipmentEvent


event = ShipmentEvent(
    shipment_id=os.environ.get("SHIPMENT_ID", "SHP-2048"),
    recipient=os.environ["DEMO_EMAIL_TO"],
    kind="delivered",
    location="Shanghai",
    proof=ProofOfDelivery(file_name="pod-SHP-2048.jpg", captured_by="driver-17"),
)
result = send_shipment_update(event, InfraiEmail())
print(json.dumps({"message_id": result.get("message_id"), "shipment_id": event.shipment_id}))

