---
name: ultimate-iot-software-workflow
description: "Design and review IoT cloud backends: device identity, broker topic namespaces and ACLs, telemetry ingestion, device twin state and command lifecycle. Use for IoT backend or telemetry pipeline work."
argument-hint: "[mqtt-topic | device-twin | telemetry-pipeline | --mtls | --timeseries]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# IoT cloud and software backend

## Depth

- **Quick (default):** one topic, ACL, payload schema or twin field. Change it, run its negative case.
- **Full:** new backend, identity model or ingestion pipeline. Cover every area below, then the failure drills.

## Rules by condition

- When choosing device authentication, use per-device identity. Prefer hardware-protected mTLS where the platform supports it. Where it does not, document provisioning, rotation, revocation and the compensating controls.
- When choosing how ingestion is decoupled from storage, pick direct bounded writes, a durable queue or a broker-based stream from throughput, loss tolerance and operating cost. Do not add infrastructure without an observed need.
- When choosing a payload format (Protobuf, CBOR, JSON), decide from measured bandwidth, CPU, schema evolution and interoperability. Pin schema and codec versions and keep decoding backward compatible.
- When a control command is issued, write the "desired" twin state in the cloud. The device confirms by publishing its "reported" state.
- When a command triggers a critical physical action (lock, kill switch, actuator), record it in an append-only audit store before transmission, and require independent local interlocks and a safe-state policy. The audit log is evidence, not a safety mechanism.
- When storage syntax, compression or schema migration is involved, use the deployed database's own documentation and version. Do not copy example DDL between engines.

## Topics and ACLs

- Telemetry: `tenants/{tenantId}/devices/{deviceId}/telemetry`
- Commands: `tenants/{tenantId}/devices/{deviceId}/commands/{commandId}`
- Devices publish only inside their own device namespace.

Bind authenticated device identity to tenant/device topic authorization for both publish and subscribe; a valid certificate alone is insufficient. Provision unique identities, rotate before expiry, support revocation and decommissioning, and audit lifecycle changes without logging private keys. Verify wildcard ACL behavior, retained-message permissions and session takeover.

## Device twin

```typescript
interface DeviceTwin {
  deviceId: string;
  desired: { lockState: 'LOCKED' | 'UNLOCKED'; reportingIntervalSeconds: number };
  reported: { lockState: 'LOCKED' | 'UNLOCKED'; reportingIntervalSeconds: number; lastSeenAt: string };
  version: number;
}
```

Twin updates use scoped versions/ETags and optimistic concurrency. Commands carry tenant/device/action, command ID or idempotency key, issue and expiry time, expected state/version and correlation ID. The device reports acceptance, execution or rejection with observed state. The cloud reconciles bounded retries and stale acknowledgements, rejects expired or replayed commands and stale writes, and defines offline desired-state behavior deliberately.

## Telemetry ingestion

Envelopes carry tenant/device identity, a stable event ID or sequence/boot epoch, event time, ingest time, schema version and payload bounds. Use tenant-aware storage keys and indexes, deduplication and an explicit late/out-of-order/clock-skew policy. Specify acknowledgement/commit ordering, bounded buffers/backpressure, dead-letter retention and replay rules. Transport QoS alone does not give exactly-once database effects.

## Verify

In a disposable environment, exercise: cross-tenant publish/subscribe, credential expiry and revocation, duplicate and out-of-order telemetry, conflicting twin writes, expired/replayed commands, broker and database outages, queue overflow and restart replay. Record actual persisted side effects and recovery latency against a declared budget. Never run tests against production brokers or live device fleets.

Staged firmware rollout (OTA) promotion needs health/error criteria, abort thresholds and signed, compatible firmware.

## Stop

Ask before: changing production broker ACLs or certificates, commanding real devices, starting a rollout, or any push/deploy/spend. Done when negative cases pass, persisted effects match expectations and unresolved risks are listed.

## Handoffs

**Connected device backend engineer.** Own broker identity, telemetry and command lifecycle.

- [ultimate-security-workflow](../ultimate-security-workflow/SKILL.md): ACL, mTLS and secret hardening. For broker/RPC audit playbooks see [PROTOCOLS-RPC-AND-MESSAGING.md](../security-audit/PROTOCOLS-RPC-AND-MESSAGING.md).
- [ultimate-data-workflow](../ultimate-data-workflow/SKILL.md): pipeline, batching and dead-letter design.
- [ultimate-hardware-firmware-workflow](../ultimate-hardware-firmware-workflow/SKILL.md): device-side firmware, OTA and watchdogs.
- [ultimate-observability-workflow](../ultimate-observability-workflow/SKILL.md): ingest lag metrics, correlation IDs, redacted logs.

Return results and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Use distinct device and tenant credentials. Attempt cross-tenant pub/sub, replay a telemetry event, and submit an expired command. Verify broker rejection, one stored event and no execution of the expired command.
