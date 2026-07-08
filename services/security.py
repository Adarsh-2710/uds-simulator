"""
Service 0x27 — SecurityAccess (ISO 14229-1 §10.2)

Two-step challenge/response authentication:
  Step 1 — Request Seed:  client sends [0x27, 0x01]
                           ECU responds  [0x67, 0x01, seed_hi, seed_lo]
  Step 2 — Send Key:      client sends [0x27, 0x02, key_hi, key_lo]
                           ECU validates and responds [0x67, 0x02]

Key algorithm (documented): key = seed XOR 0x5A (per byte)

Security access is only available in Extended or Programming session.
After 3 failed key attempts the ECU locks out further attempts.
"""

from uds_constants import (
    SID_SECURITY_ACCESS, POSITIVE_RESPONSE_OFFSET,
    NRC_SUBFUNCTION_NOT_SUPPORTED, NRC_INCORRECT_MSG_LENGTH,
    NRC_CONDITIONS_NOT_CORRECT, NRC_REQUEST_SEQUENCE_ERROR,
    NRC_INVALID_KEY, NRC_EXCEEDED_ATTEMPTS, NRC_SECURITY_ACCESS_DENIED,
)

SUBFUNC_REQUEST_SEED = 0x01
SUBFUNC_SEND_KEY     = 0x02


def handle_security_access(request, ecu):
    """
    Args:
        request: list of ints
        ecu: ECU instance

    Returns:
        (response_bytes, description_string)
    """
    if len(request) < 2:
        return _neg(NRC_INCORRECT_MSG_LENGTH), "NRC: incorrectMessageLength"

    if not ecu.is_extended_or_programming():
        return _neg(NRC_CONDITIONS_NOT_CORRECT), \
               "NRC: conditionsNotCorrect — switch to Extended Session first (0x10 0x03)"

    if ecu.failed_attempts >= ecu.MAX_ATTEMPTS:
        return _neg(NRC_EXCEEDED_ATTEMPTS), \
               f"NRC: exceededNumberOfAttempts — ECU locked after {ecu.MAX_ATTEMPTS} failures"

    subfunction = request[1]

    if subfunction == SUBFUNC_REQUEST_SEED:
        return _handle_request_seed(request, ecu)

    elif subfunction == SUBFUNC_SEND_KEY:
        return _handle_send_key(request, ecu)

    else:
        return _neg(NRC_SUBFUNCTION_NOT_SUPPORTED), \
               f"NRC: subFunctionNotSupported (0x{subfunction:02X}) — use 0x01 or 0x02"


def _handle_request_seed(request, ecu):
    if ecu.security_unlocked:
        # Already unlocked — return seed of 0x0000 per ISO spec
        response = [SID_SECURITY_ACCESS + POSITIVE_RESPONSE_OFFSET, 0x01, 0x00, 0x00]
        return response, "Already unlocked — seed: 0x0000 (no action needed)"

    seed = ecu.generate_seed()
    response = [SID_SECURITY_ACCESS + POSITIVE_RESPONSE_OFFSET, 0x01] + seed
    return response, \
           f"Seed: 0x{seed[0]:02X}{seed[1]:02X} — compute key = each byte XOR 0x5A"


def _handle_send_key(request, ecu):
    if len(request) != 4:
        return _neg(NRC_INCORRECT_MSG_LENGTH), \
               "NRC: incorrectMessageLength (expected [0x27, 0x02, key_hi, key_lo])"

    if ecu._seed is None:
        return _neg(NRC_REQUEST_SEQUENCE_ERROR), \
               "NRC: requestSequenceError — request seed first (0x27 0x01)"

    key_bytes = request[2:4]
    if ecu.validate_key(key_bytes):
        ecu.security_unlocked = True
        ecu.failed_attempts = 0
        ecu._seed = None
        response = [SID_SECURITY_ACCESS + POSITIVE_RESPONSE_OFFSET, 0x02]
        return response, "Security access GRANTED — ECU unlocked"
    else:
        ecu.failed_attempts += 1
        remaining = ecu.MAX_ATTEMPTS - ecu.failed_attempts
        return _neg(NRC_INVALID_KEY), \
               f"NRC: invalidKey — {remaining} attempt(s) remaining before lockout"


def _neg(nrc):
    return [0x7F, SID_SECURITY_ACCESS, nrc]
