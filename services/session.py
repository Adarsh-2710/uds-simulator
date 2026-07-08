"""
Service 0x10 — Diagnostic Session Control (ISO 14229-1 §9.2)

Allows the client to switch the ECU between diagnostic sessions:
  0x01 — defaultSession
  0x02 — programmingSession
  0x03 — extendedDiagnosticSession

Response format (positive):
  [0x50, sessionType, P2_high, P2_low, P2Ex_high, P2Ex_low]
"""

from uds_constants import (
    SID_SESSION_CONTROL, POSITIVE_RESPONSE_OFFSET,
    SESSION_NAMES,
    NRC_SUBFUNCTION_NOT_SUPPORTED, NRC_INCORRECT_MSG_LENGTH,
)


def handle_session_control(request, ecu):
    """
    Args:
        request: list of ints, e.g. [0x10, 0x03]
        ecu: ECU instance

    Returns:
        (response_bytes, description_string)
    """
    if len(request) != 2:
        return _negative(SID_SESSION_CONTROL, NRC_INCORRECT_MSG_LENGTH), \
               "NRC: incorrectMessageLength"

    session_type = request[1]

    if session_type not in SESSION_NAMES:
        return _negative(SID_SESSION_CONTROL, NRC_SUBFUNCTION_NOT_SUPPORTED), \
               f"NRC: subFunctionNotSupported (0x{session_type:02X})"

    ecu.set_session(session_type)

    # P2 = 25ms, P2* = 5000ms — standard timing params returned in response
    response = [
        SID_SESSION_CONTROL + POSITIVE_RESPONSE_OFFSET,
        session_type,
        0x00, 0x19,   # P2  = 25ms  (0x0019)
        0x01, 0xF4,   # P2* = 500ms (0x01F4)
    ]
    desc = f"Switched to {SESSION_NAMES[session_type]} (0x{session_type:02X})"
    return response, desc


def _negative(sid, nrc):
    return [0x7F, sid, nrc]
