"""
Service 0x22 — ReadDataByIdentifier (ISO 14229-1 §11.2)

Reads one or more data records from the ECU using 2-byte identifiers (DID).

Request format:  [0x22, DID_high, DID_low]
Response format: [0x62, DID_high, DID_low, <data bytes>]

Restricted DIDs (0x2001–0x2003) require Extended or Programming session.
"""

from uds_constants import (
    SID_READ_DATA_BY_ID, POSITIVE_RESPONSE_OFFSET,
    NRC_INCORRECT_MSG_LENGTH, NRC_REQUEST_OUT_OF_RANGE,
    NRC_SECURITY_ACCESS_DENIED,
)

# DIDs that require an elevated session
SESSION_RESTRICTED_DIDS = {0x2001, 0x2002, 0x2003}


def handle_read_data_by_id(request, ecu):
    """
    Args:
        request: list of ints, e.g. [0x22, 0xF1, 0x90]
        ecu: ECU instance

    Returns:
        (response_bytes, description_string)
    """
    if len(request) != 3:
        return _negative(SID_READ_DATA_BY_ID, NRC_INCORRECT_MSG_LENGTH), \
               "NRC: incorrectMessageLength (expected 3 bytes)"

    did = (request[1] << 8) | request[2]

    if did not in ecu.data_identifiers:
        return _negative(SID_READ_DATA_BY_ID, NRC_REQUEST_OUT_OF_RANGE), \
               f"NRC: requestOutOfRange — DID 0x{did:04X} not supported"

    if did in SESSION_RESTRICTED_DIDS and not ecu.is_extended_or_programming():
        return _negative(SID_READ_DATA_BY_ID, NRC_SECURITY_ACCESS_DENIED), \
               f"NRC: securityAccessDenied — DID 0x{did:04X} requires Extended Session"

    name, value_bytes = ecu.data_identifiers[did]
    response = [
        SID_READ_DATA_BY_ID + POSITIVE_RESPONSE_OFFSET,
        (did >> 8) & 0xFF,
        did & 0xFF,
    ] + list(value_bytes)

    display_value = _format_value(did, value_bytes)
    desc = f"DID 0x{did:04X} ({name}): {display_value}"
    return response, desc


def _format_value(did, data):
    """Human-readable formatting for known DIDs."""
    if did == 0xF190:
        return data.decode("ascii", errors="replace")
    if did == 0x2001:
        raw = (data[0] << 8 | data[1])
        return f"{raw / 100:.2f} V"
    if did == 0x2002:
        return f"{data[0]} °C"
    if did == 0x2003:
        return f"{(data[0] << 8 | data[1])} km/h"
    return data.hex(" ").upper()


def _negative(sid, nrc):
    return [0x7F, sid, nrc]
