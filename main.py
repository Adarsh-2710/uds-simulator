BANNER = r"""
  ============================================================
   UDS Diagnostic Simulator  --  ISO 14229-1
   Type 'help' for commands, 'exit' to quit.
  ============================================================
"""

HELP_TEXT = """
  Commands:
    help              Show this help text
    status            Show current ECU session/security state
    reset             Reset the ECU to its default power-on state
    exit / quit / q   Exit the simulator

  UDS Requests (hex bytes separated by spaces):
    10 01             Diagnostic Session Control -> Default Session
    10 02             Diagnostic Session Control -> Programming Session
    10 03             Diagnostic Session Control -> Extended Session
    22 F1 90          Read Data By Identifier     -> VIN
    22 F1 8C          Read Data By Identifier     -> ECU Serial Number
    22 F1 87          Read Data By Identifier     -> Part Number
    22 F1 97          Read Data By Identifier     -> System Name
    22 20 01          Read Data By Identifier     -> Battery Voltage  (Extended session)
    22 20 02          Read Data By Identifier     -> Engine Temp      (Extended session)
    22 20 03          Read Data By Identifier     -> Vehicle Speed    (Extended session)
    27 01             Security Access             -> Request Seed
    27 02 <hi> <lo>   Security Access             -> Send Key
    19 0A             Read DTC Information        -> reportSupportedDTC
    19 02 <mask>      Read DTC Information        -> reportDTCByStatusMask
"""

import sys
from ecu import ECU
from uds_constants import (
    SID_SESSION_CONTROL, SID_READ_DATA_BY_ID,
    SID_SECURITY_ACCESS, SID_READ_DTC,
    SESSION_NAMES, NRC_NAMES,
    POSITIVE_RESPONSE_OFFSET,
)
from services import (
    handle_session_control,
    handle_read_data_by_id,
    handle_security_access,
    handle_read_dtc,
)

DISPATCHER = {
    SID_SESSION_CONTROL:  handle_session_control,
    SID_READ_DATA_BY_ID:  handle_read_data_by_id,
    SID_SECURITY_ACCESS:  handle_security_access,
    SID_READ_DTC:         handle_read_dtc,
}


def parse_input(raw):
    """Parse a hex string like '22 F1 90' into a list of ints."""
    parts = raw.strip().split()
    return [int(p, 16) for p in parts]


def format_response(response):
    """Format response bytes as a clean hex string."""
    return " ".join(f"{b:02X}" for b in response)


def classify_response(response):
    """Return 'positive', 'negative', or 'unknown'."""
    if not response:
        return "unknown"
    if response[0] == 0x7F:
        return "negative"
    if response[0] >= POSITIVE_RESPONSE_OFFSET:
        return "positive"
    return "unknown"


def print_ecu_status(ecu):
    session_name = SESSION_NAMES.get(ecu.session, f"0x{ecu.session:02X}")
    lock_status  = "UNLOCKED" if ecu.security_unlocked else "locked"
    print(f"  [ECU]  session={session_name}  security={lock_status}")


def print_response(response, description):
    kind = classify_response(response)
    hex_str = format_response(response)

    if kind == "positive":
        prefix = "[+]"
    elif kind == "negative":
        prefix = "[-]"
        nrc = response[2] if len(response) >= 3 else None
        nrc_name = NRC_NAMES.get(nrc, f"0x{nrc:02X}" if nrc else "?")
        print(f"\n  {prefix} NEGATIVE RESPONSE  [{nrc_name}]")
        print(f"      Raw : {hex_str}")
        print(f"      Info: {description}\n")
        return
    else:
        prefix = "[?]"

    print(f"\n  {prefix} POSITIVE RESPONSE")
    print(f"      Raw : {hex_str}")
    # Multi-line descriptions (e.g. DTC list) get indented properly
    for line in description.split("\n"):
        print(f"      Info: {line}")
    print()


def run():
    print(BANNER)
    ecu = ECU()
    print_ecu_status(ecu)
    print()

    while True:
        try:
            raw = input("  UDS> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Exiting simulator.")
            sys.exit(0)

        if not raw:
            continue

        if raw.lower() in ("exit", "quit", "q"):
            print("  Exiting simulator.")
            break

        if raw.lower() == "help":
            print(HELP_TEXT)
            print_ecu_status(ecu)
            continue

        if raw.lower() == "status":
            print_ecu_status(ecu)
            continue

        if raw.lower() == "reset":
            ecu = ECU()
            print("  ECU reset to default state.")
            print_ecu_status(ecu)
            continue

        try:
            request = parse_input(raw)
        except ValueError:
            print("  [!] Invalid input — enter hex bytes separated by spaces, e.g. '22 F1 90'")
            continue

        if not request:
            continue

        sid = request[0]
        handler = DISPATCHER.get(sid)

        if handler is None:
            response = [0x7F, sid, 0x11]  # serviceNotSupported
            description = f"Service 0x{sid:02X} not supported by this simulator"
        else:
            response, description = handler(request, ecu)

        print_response(response, description)
        print_ecu_status(ecu)


if __name__ == "__main__":
    run()
