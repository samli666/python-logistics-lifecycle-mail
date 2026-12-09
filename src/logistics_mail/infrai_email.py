import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

from .models import EmailRequest


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: dict[str, Any], status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status
        self.detail = detail


class InfraiEmail:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]

    def send(self, request: EmailRequest, request_key: str) -> dict[str, Any]:
        payload = {"to": request.to, "subject": request.subject, "html": request.html}
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Idempotency-Key": request_key,
        }
        for attempt in range(3):
            http_request = urllib.request.Request(
                "https://api.infrai.cc/v1/email/send",
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            try:
                with urllib.request.urlopen(http_request, timeout=20) as response:
                    status = response.status
                    raw = response.read()
            except urllib.error.HTTPError as error:
                status = error.code
                raw = error.read()
            except urllib.error.URLError as error:
                if attempt == 2:
                    raise RuntimeError(f"email transport failed: {error.reason}") from error
                time.sleep(2**attempt)
                continue

            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                detail = envelope.get("error") or {"message": "email request rejected"}
                code = str(detail.get("code", "EMAIL_REQUEST_REJECTED"))
                if status == 429 and attempt < 2:
                    retry_after = detail.get("retry_after", 2**attempt)
                    time.sleep(float(retry_after))
                    continue
                raise InfraiError(code, detail, status)
            return envelope.get("data", {})
        raise RuntimeError("email request did not complete")


def send_shipment_update(event: Any, client: InfraiEmail) -> dict[str, Any]:
    from .templates import shipment_email

    subject, html = shipment_email(event)
    request = EmailRequest(to=event.recipient, subject=subject, html=html)
    return client.send(request, request_key=f"shipment:{event.shipment_id}:{event.kind}")

