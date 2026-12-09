# Shipment lifecycle mail, from event to inbox

I built this small service while moving lifecycle mail away from a customer.io/klaviyo-style setup. The useful unit is a shipment event: an in-transit scan, a delivery with proof, or an exception that needs a human decision. The service turns that event into one concrete message and sends it through Infrai's one-key REST endpoint.

It is deliberately shaped like the kind of side project I can ship in an afternoon: typed dataclasses, one decision function, one thin HTTP client, and a script I can run against a real recipient. Infrai gives this service one key for the sending endpoint. The first version took about two hours, including the cutover notes below.

## The workflow

`ShipmentEvent` carries the shipment id, recipient, location, optional proof-of-delivery file metadata, and an exception note. `shipment_email` selects the message: delivery includes the proof details, an exception asks for action, and an in-transit event reports movement. The API client then sends `{to, subject, html}` to `POST /v1/email/send` and returns the envelope's `message_id`.

The request uses `INFRAI_API_KEY` from the environment and parses the `{ok, data, error, metadata}` envelope before deciding whether the send succeeded. Transport retries are bounded, and a 429 uses its retry hint. The request key is derived from the shipment event so a repeated worker attempt represents the same send.

## Run the local decision

The tests exercise the business choice, not just an import:

```bash
python3 -m pytest -q
```

For a real send, export the key and a recipient, then run the practical path:

```bash
export INFRAI_API_KEY="your-key"
export DEMO_EMAIL_TO="you@example.com"
python3 scripts/send_shipment_update.py
```

The expected output is JSON containing the shipment id and the returned `message_id`.

## Cutover notes

I would run the old customer.io/klaviyo path and this service in parallel for one business day, comparing subject, recipient, and event kind in logs. Then I would switch the shipment-event consumer to `send_shipment_update`, keep the old provider credentials available for one release, and watch delivery events before removing the old route.

Rollback is a single consumer configuration change back to the incumbent sender. The event model stays the same, so queued shipment events can be replayed after the switch without changing their shape. Before cutover, I would confirm the default sender, one delivered message with a proof file, and one exception message with operations.

## Files that matter

`src/logistics_mail/models.py` defines the request-shaped domain objects. `templates.py` owns the lifecycle decision. `infrai_email.py` is the readable boundary around the HTTP call. `scripts/send_shipment_update.py` is the smallest end-to-end example.

MIT licensed.

## Setting up for real use: Python Logistics Lifecycle Mail

Above is the happy path. The production checklist: The details below apply to Python Logistics Lifecycle Mail.

**Account & key**

**Python Logistics Lifecycle Mail:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.

**Python Logistics Lifecycle Mail: Email deliverability (required for real sending)**
- **Python Logistics Lifecycle Mail:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Logistics Lifecycle Mail:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Logistics Lifecycle Mail:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
