# UDS Diagnostic Simulator

A command-line simulator of a UDS-compliant ECU, built to the **ISO 14229-1** standard.
No hardware, no CAN bus, no dependencies — runs entirely in Python 3's standard library.

It exists to demonstrate the request/response mechanics, session handling, security
access, and error handling that a real automotive diagnostic stack implements —
without needing a vehicle, a CANoe license, or a physical ECU.

---

## What It Does

Simulates a vehicle ECU that responds to UDS diagnostic requests over a virtual
channel. You type hex byte requests at a prompt; the ECU responds with correctly
formatted UDS responses, enforcing session state, security lockouts, and negative
response codes exactly as ISO 14229-1 specifies.

---

## Supported Services

| SID  | Service Name               | Sub-functions / Notes                                |
|------|-----------------------------|-------------------------------------------------------|
| 0x10 | Diagnostic Session Control | Default (0x01), Programming (0x02), Extended (0x03)  |
| 0x22 | Read Data By Identifier    | 7 DIDs including VIN, ECU serial, live sensor data    |
| 0x27 | Security Access            | Seed/key challenge-response, lockout after 3 failures |
| 0x19 | Read DTC Information       | 0x02 reportByStatusMask, 0x0A reportSupported         |

> **Not implemented:** 0x11 (ECU Reset), 0x2E (Write Data By Identifier), 0x14 (Clear
> Diagnostics), and UDS-over-CAN transport (ISO-TP). This is a protocol-logic
> simulator, not a full ECU stack — see [Roadmap](#roadmap-not-yet-implemented).

---

## Request Lifecycle

Every request goes through the same pipeline, regardless of service:

```mermaid
flowchart TD
    A["User input<br/>e.g. 22 F1 90"] --> B["parse_input()<br/>hex string to byte list"]
    B --> C{"Valid hex?"}
    C -- No --> Z1["Print error,<br/>reprompt"]
    C -- Yes --> D["Look up SID in DISPATCHER"]
    D --> E{"SID known?"}
    E -- No --> F1["0x7F SID 0x11<br/>serviceNotSupported"]
    E -- Yes --> G["Service handler<br/>(session / read_data / security / dtc)"]
    G --> H{"Request valid for<br/>current ECU state?"}
    H -- No --> F2["0x7F SID NRC<br/>(length / session / sequence / etc.)"]
    H -- Yes --> I["Update ECU state<br/>(session, security, attempts)"]
    I --> J["Build positive response<br/>SID+0x40 ..."]
    F1 --> K["print_response()"]
    F2 --> K
    J --> K
    K --> L["print_ecu_status()"]
    L --> A
```

## ECU Session State Machine

Security access and the restricted "live data" DIDs are gated by which session the
ECU is in. Switching back to the Default session always re-locks security:

```mermaid
stateDiagram-v2
    [*] --> Default
    Default --> Programming: 10 02
    Default --> Extended: 10 03
    Programming --> Default: 10 01
    Extended --> Default: 10 01
    Programming --> Extended: 10 03
    Extended --> Programming: 10 02

    state Extended {
        [*] --> Locked
        Locked --> Locked: 27 02 (wrong key)
        Locked --> Unlocked: 27 02 (correct key)
        Unlocked --> Locked: back to Default
        Locked --> LockedOut: 3rd failed key
    }

    note right of Default
        Entering Default always
        resets security_unlocked = False
    end note
```

---

## Project Structure

```
uds-simulator/
├── main.py                 # CLI loop, hex parsing, request dispatch, output formatting
├── ecu.py                  # ECU state: session, security, DIDs, DTC memory
├── uds_constants.py        # SIDs, NRC codes, session types, DTC masks
├── services/
│   ├── __init__.py         # Re-exports the 4 service handlers
│   ├── session.py          # 0x10 Diagnostic Session Control
│   ├── read_data.py        # 0x22 Read Data By Identifier
│   ├── security.py         # 0x27 Security Access
│   └── dtc.py               # 0x19 Read DTC Information
└── README.md
```

**Design pattern:** `main.py` never contains protocol logic — it only parses input
and dispatches by SID via a lookup table. Each file under `services/` owns one SID's
request validation, NRC selection, and response formatting. `ecu.py` is the single
source of truth for ECU state, so handlers never mutate state directly — they call
methods like `ecu.set_session()` and `ecu.validate_key()`.

---

## Getting Started

**Requirements:** Python 3.7+ — no pip installs needed.

```bash
git clone https://github.com/<your-username>/uds-simulator
cd uds-simulator
python main.py
```

Type `help` at the prompt for the full command list, or `status` to see the ECU's
current session and lock state at any time.

---

## Example Session

A realistic diagnostic workflow — exactly what a tester would do connecting to a
vehicle ECU.

### 1. Read VIN (works in any session)
```
UDS> 22 F1 90
[+] Raw : 62 F1 90 31 48 47 42 ...
    Info: DID 0xF190 (VIN): 1HGBH41JXMN109186
```

### 2. Try reading live data — blocked in Default Session
```
UDS> 22 20 01
[-] NEGATIVE RESPONSE  [securityAccessDenied]
    Info: DID 0x2001 requires Extended Session
```

### 3. Switch to Extended Diagnostic Session
```
UDS> 10 03
[+] Raw : 50 03 00 19 01 F4
    Info: Switched to Extended Diagnostic Session (0x03)
```

### 4. Read live Battery Voltage
```
UDS> 22 20 01
[+] Raw : 62 20 01 0E 1A
    Info: DID 0x2001 (Battery Voltage): 36.10 V
```

### 5. Security Access — unlock ECU
```
UDS> 27 01
[+] Info: Seed: 0x3AB2 — compute key = each byte XOR 0x5A

    Key = (0x3A ^ 0x5A)(0xB2 ^ 0x5A) = 0x60 0xE8

UDS> 27 02 60 E8
[+] Info: Security access GRANTED — ECU unlocked
```

### 6. Read all DTCs from fault memory
```
UDS> 19 0A
[+] Info: reportSupportedDTC: 3 DTC(s) in fault memory
    Info:   C04200  [Lost Comm with BCM]         status=0x09
    Info:   C05100  [Lost Comm with ABS Module]  status=0x08
    Info:   B12000  [Battery Voltage Low]        status=0x29
```

---

## Security Access Algorithm

The seed/key algorithm is intentionally simple and fully documented (unlike
production ECUs):

```
key_byte = seed_byte XOR 0x5A
```

In a real ECU this would be a proprietary algorithm (often AES or a supplier-specific
mixing function) never disclosed outside the security team. The *structure* here —
request seed, compute key, send key, lock out after N failures — mirrors real UDS
implementations exactly; only the algorithm itself is simplified for a public repo.

---

## Error Handling

The simulator returns correct ISO 14229-1 Negative Response Codes (NRC) for all
error conditions:

| Scenario                          | NRC  | Name                        |
|-------------------------------------|------|------------------------------|
| Wrong session for DID             | 0x33 | securityAccessDenied        |
| Wrong byte count in request       | 0x13 | incorrectMessageLength      |
| Unknown DID                       | 0x31 | requestOutOfRange           |
| Send key before requesting seed   | 0x24 | requestSequenceError        |
| Wrong key provided                | 0x35 | invalidKey                  |
| 3 failed key attempts             | 0x36 | exceededNumberOfAttempts    |
| Service not implemented           | 0x11 | serviceNotSupported         |
| Security access outside Extended  | 0x22 | conditionsNotCorrect        |

---

## Roadmap (not yet implemented)

- [ ] 0x11 ECU Reset
- [ ] 0x2E Write Data By Identifier
- [ ] 0x14 / 0x04 Clear/Read DTC by group
- [ ] ISO-TP framing to simulate real CAN transport instead of a Python function call
- [ ] Automated test suite (`pytest`) covering each service's positive/negative paths

---

## Background

This project was built to demonstrate practical UDS protocol knowledge gained from
3+ years of automotive diagnostics development at a Tier 1 supplier, working on
diagnostic feature implementation and validation for production ECUs using C/C++,
CANoe, and Python-based test automation.

---

## License

MIT — see [LICENSE](LICENSE).
