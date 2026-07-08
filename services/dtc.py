"""
Service 0x19 — ReadDTCInformation (ISO 14229-1 §11.3)

Reports Diagnostic Trouble Codes stored in ECU fault memory.

Supported sub-functions:
  0x02 — reportDTCByStatusMask  : returns all DTCs matching a status bitmask
  0x0A — reportSupportedDTC     : returns all DTCs regardless of status

Request (0x02): [0x19, 0x02, statusMask]
Request (0x0A): [0x19, 0x0A]

Response: [0x59, subfunction, dtcStatusAvailabilityMask,
           DTC1_b0, DTC1_b1, DTC1_b2, DTC1_statusByte, ...]
"""

from uds_constants import (
    SID_READ_DTC, POSITIVE_RESPONSE_OFFSET,
    NRC_SUBFUNCTION_NOT_SUPPORTED, NRC_INCORRECT_MSG_LENGTH,
    DTC_REPORT_BY_STATUS_MASK, DTC_REPORT_SUPPORTED_DTC,
    DTC_SUBFUNCTION_NAMES,
)

DTC_STATUS_AVAILABILITY_MASK = 0x39  # bits supported by this ECU


def handle_read_dtc(request, ecu):
    """
    Args:
        request: list of ints
        ecu: ECU instance

    Returns:
        (response_bytes, description_string)
    """
    if len(request) < 2:
        return _neg(NRC_INCORRECT_MSG_LENGTH), "NRC: incorrectMessageLength"

    subfunction = request[1]

    if subfunction == DTC_REPORT_BY_STATUS_MASK:
        return _report_by_status_mask(request, ecu)

    elif subfunction == DTC_REPORT_SUPPORTED_DTC:
        return _report_supported_dtc(ecu)

    else:
        return _neg(NRC_SUBFUNCTION_NOT_SUPPORTED), \
               f"NRC: subFunctionNotSupported (0x{subfunction:02X}) — use 0x02 or 0x0A"


def _report_by_status_mask(request, ecu):
    if len(request) != 3:
        return _neg(NRC_INCORRECT_MSG_LENGTH), \
               "NRC: incorrectMessageLength (expected [0x19, 0x02, statusMask])"

    mask = request[2]
    matched = {
        code: (desc, status)
        for code, (desc, status) in ecu.dtc_memory.items()
        if status & mask
    }

    response = [
        SID_READ_DTC + POSITIVE_RESPONSE_OFFSET,
        DTC_REPORT_BY_STATUS_MASK,
        DTC_STATUS_AVAILABILITY_MASK,
    ]
    for code, (_, status) in matched.items():
        response += list(code) + [status]

    if not matched:
        desc = f"reportDTCByStatusMask (mask=0x{mask:02X}): no matching DTCs"
    else:
        lines = [f"reportDTCByStatusMask (mask=0x{mask:02X}): {len(matched)} DTC(s) found"]
        for code, (name, status) in matched.items():
            lines.append(f"  {code.hex().upper()}  [{name}]  status=0x{status:02X}")
        desc = "\n".join(lines)

    return response, desc


def _report_supported_dtc(ecu):
    response = [
        SID_READ_DTC + POSITIVE_RESPONSE_OFFSET,
        DTC_REPORT_SUPPORTED_DTC,
        DTC_STATUS_AVAILABILITY_MASK,
    ]
    for code, (_, status) in ecu.dtc_memory.items():
        response += list(code) + [status]

    lines = [f"reportSupportedDTC: {len(ecu.dtc_memory)} DTC(s) in fault memory"]
    for code, (name, status) in ecu.dtc_memory.items():
        lines.append(f"  {code.hex().upper()}  [{name}]  status=0x{status:02X}")
    return response, "\n".join(lines)


def _neg(nrc):
    return [0x7F, SID_READ_DTC, nrc]
