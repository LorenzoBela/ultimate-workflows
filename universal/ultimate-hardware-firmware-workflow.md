---
name: ultimate-hardware-firmware-workflow
description: "Design and review electronics and firmware: PCB and power protection, signal integrity, interrupts/DMA/RTOS, watchdogs, secure OTA and recovery. Verify on the target hardware; host tests do not prove physical behavior."
argument-hint: "[schematic | pcb-layout | firmware-arch | --ota | --watchdog]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Hardware and firmware

## Depth

- **Quick (default):** one circuit block, one driver or one ISR/timing issue. Check ratings or timing against the target and run the matching host test.
- **Full:** new board, power architecture, update/boot design or safety-relevant control. Establish the design basis, cover every area below and plan target and bench verification.

## Design basis

Identify the MCU/board revision, SDK, compiler/ABI, clock and memory map, peripheral ownership, ISR priorities, timing budgets and safe states. Also capture supply and transient environment, applicable standard edition and severity, ambient conditions, load states, cell chemistry and part, I/O exposure, harness and bus topology, enclosure and stackup. Record nominal, worst-case and fault conditions. If vehicle class, source impedance or cell chemistry is unknown, record the gap and plan the verification before choosing protection or charging parts. Use vendor-supported definitions; verify init order, pin polarity, boot defaults and power transitions on the target.

## Schematic and PCB

- **Power input.** Derive reverse-polarity, cranking, surge and brownout needs from the source and test profile. Compare clamping, series protection and hold-up by worst-case energy, tolerance, recovery and safe operating area. Check protected-node peaks at actual pulse current and temperature against downstream ratings, including repeated pulses and failure behavior. Pick part numbers after these checks.
- **Charging and backup.** Map the exact cell and chemistry to charger, protection thresholds, hot/cold inhibit, load sharing and thermal derating. Evaluate peak and sleep current, aging and restart thresholds. Verify safe behavior when the sensor, battery or main source is absent or faulted.
- **External interfaces.** Select protection from exposure, bandwidth and signal integrity. Place return paths and clamps to control surge current. Set CAN termination from actual endpoints. Check relay suppression against switch limits and required release time.
- **RF, switching and layout.** Follow the module reference design and the real stackup. Keep return paths unbroken (for example a controlled-impedance RF trace over an unbroken ground plane) and separate noisy current loops from RF/analog paths. Place decoupling per the component reference layout. Check antenna isolation and matching on the assembled device. Check via, copper and enclosure assumptions against thermal and mechanical limits.
- **Power gating and sleep.** Use load switches, high-side gating or supported sleep states to meet a measured sleep-current budget. Account for switch leakage and GPIO back-powering.
- **Manufacturing.** Verify footprints against selected parts, alternates and availability. Plan test access, programming/fixture points, assembly tolerances, stencil/reflow guidance and inspection criteria with the fabricator.

## Firmware

- **Interrupts and concurrency.** Keep interrupt work bounded. Use an SDK-supported ISR queue or notification within its documented priority limits. A single-producer/single-consumer queue is valid only with exactly one producer and one consumer, explicit ordering and lock-free operation verified on the actual ABI. If atomics may lock, use a supported ISR primitive or measure a bounded critical section. `volatile` is for register access, not synchronization.
- **Timing.** In cooperative loops, use monotonic deadlines and unsigned wrap-safe timer math; validate across wraparound and sleep. RTOS tasks may use bounded blocking waits that yield. Keep network retries bounded and independent of time-critical control.
- **DMA and memory.** Check coherency, cache-line alignment, sharing, buffer lifetime and ownership; apply maintenance at the target's ownership transitions. Use static allocation or bounded pools on hard real-time paths. Where SDK or network libraries need dynamic allocation, document lifetime, failure handling and fragmentation, and derive stack, queue and heap limits from measured peaks.
- **Wire inputs.** Check buffer and field bounds before decoding, decode explicit endianness, validate ranges and check integrity/authentication. Do not treat native struct layout as a wire format. Use a length-aware parser for ASCII. Test malformed and truncated frames.
- **State and recovery.** Define state transitions, deadlines and fault outputs. Configure the watchdog for the SDK and feed it only after meaningful progress; yielding and feeding are separate requirements. Validate stack/frame availability before reading fault context; avoid unsafe logging or flash writes in a fault handler. Define what resets, brownouts and interrupted updates do to actuator state and persistent data.
- **Drivers.** Verify device configuration, electrical assumptions, timeouts and error paths. Add thermal cutoffs (for example an NTC) and a safe low-power state where the design needs them.

## Secure OTA update

- Discover the real partition table and flash constraints. On targets with A/B images, write the inactive slot, never a hardcoded partition or the active image. Constrained targets need a documented equivalent recovery design.
- Verify a cryptographic signature with the configured trusted key. A digest alone is not a signature. Also verify target identity, image bounds and security version.
- Select the new image only after full validation. On first boot run bounded health checks, then mark the image valid explicitly; on failure use the platform's rollback path. In ESP-IDF this means `esp_ota_get_next_update_partition(NULL)`, `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE` and `esp_ota_mark_app_valid_cancel_rollback()`.
- Coordinate anti-rollback and security-version policy with recoverability; an image below the floor is not a usable fallback. Provision, rotate and revoke signing keys through an authorized release process. Never put private keys in logs or examples.

## Verify

- Host tests: parsers, state transitions, queue logic. Use ERC/DRC, BOM and footprint review for boards, and calculations for ratings.
- Target and bench: measure ISR and task latency, starvation, stack high-water, memory and queue pressure, peripheral timing, pulse/crank/thermal behavior, signal integrity and EMC as applicable. Exercise full/empty queues, malformed input, stuck peripherals, watchdog starvation, brownout and power loss during persistence or update.
- OTA cases: corrupted, unsigned and wrong-target images; active-slot protection; interrupted download; power loss while selecting an image; reset before health acknowledgement; successful confirmation; which image boots after each.
- Record board revision, test levels, observed margins, exceptions and recovery. Mark unavailable target evidence explicitly. Prototype readiness, physical qualification and formal certification are separate states. Audit and unit-check playbooks: [audit-playbooks.md](resources/ultimate-hardware-firmware-workflow/audit-playbooks.md).

## Stop

Ask before: flashing or powering real hardware, changing fuses/secure-boot/flash-encryption settings (irreversible), ordering or releasing a board, or any push/deploy/spend. Done when requirements trace to part ratings and tests, target evidence is recorded and remaining gates are listed.

## Handoffs

**Electrical, PCB and firmware engineer.** Own ratings, topology, ISR/DMA timing, update validation, boot selection and safe device behavior.

- [ultimate-iot-software-workflow](../ultimate-iot-software-workflow/SKILL.md): cloud backend, broker and twin/command lifecycle.
- [ultimate-security-workflow](../ultimate-security-workflow/SKILL.md): key handling, secure boot and flash-encryption review.
- [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md): host test design.

Return results and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Trace a power requirement to the actual part, derated limits, worst-case calculation and bench method. On target, interrupt an update at download, boot selection and first boot before confirmation. Record which image boots, how anti-rollback affects recovery and whether the device reaches its safe state. Keep qualification pending without measurements.
