# App webhook security

## Canonical signing format

Every app webhook delivery must include:

- `X-MinuteWay-App`: the app slug
- `X-MinuteWay-Event`: the event name
- `X-MinuteWay-Timestamp`: Unix timestamp as a decimal string
- `X-MinuteWay-Delivery-Id`: the stable delivery UUID
- `X-MinuteWay-Signature`: hexadecimal HMAC-SHA256

The raw request body is serialized JSON with sorted keys and compact separators.

The signed message is exactly:

```text
<X-MinuteWay-Timestamp>.<X-MinuteWay-Delivery-Id>.<raw request body>
```

The signature is:

```text
HMAC-SHA256(webhook_secret, signed_message)
```

The output is lowercase hexadecimal. Unsigned app webhook deliveries must never be sent.

## Receiver requirements

Receivers should:

1. Reject requests older than a short configured window.
2. Reject missing timestamp, delivery ID or signature headers.
3. Compute the signature over the exact raw body and compare it with constant-time equality.
4. Cache accepted delivery IDs for at least the replay window.
5. Return a successful response for an already-accepted delivery ID.
6. Rotate secrets through the installation configuration and disable delivery during rotation until the receiver is updated.

Retries preserve the original delivery ID and timestamp. Receiving systems must deduplicate by delivery ID, not payload text.
