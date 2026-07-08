from uds_constants import SESSION_DEFAULT

class ECU:
    def __init__(self):
        self.session = SESSION_DEFAULT
        self.security_unlocked = False
        self._seed = None
        self.failed_attempts = 0
        self.MAX_ATTEMPTS = 3

        # Data Identifiers (DID): 2-byte ID -> (name, value bytes)
        # Simulates typical ECU data readable via 0x22
        self.data_identifiers = {
            0xF190: ("VIN",                  b"1HGBH41JXMN109186"),   # 17-byte VIN
            0xF18C: ("ECU Serial Number",    b"ECU-2024-00142"),
            0xF187: ("Part Number",          b"8P0-906-264-B"),
            0xF197: ("System Name",          b"BCM_DIAG_SIM_V1"),
            0x2001: ("Battery Voltage",      b"\x0E\x1A"),             # 14.26V encoded
            0x2002: ("Engine Temp",          b"\x6E"),                 # 110 decimal = 110°C
            0x2003: ("Vehicle Speed",        b"\x00\x3C"),             # 60 km/h
        }

        # DTC fault memory: code (3 bytes) -> (description, status byte)
        self.dtc_memory = {
            bytes([0xC0, 0x42, 0x00]): ("Lost Comm with BCM",         0x09),  # confirmed + failed
            bytes([0xC0, 0x51, 0x00]): ("Lost Comm with ABS Module",  0x08),  # confirmed
            bytes([0xB1, 0x20, 0x00]): ("Battery Voltage Low",        0x29),  # confirmed + warning
        }

    def set_session(self, session_type):
        self.session = session_type
        # Switching to default session resets security
        if session_type == SESSION_DEFAULT:
            self.security_unlocked = False
            self._seed = None

    def generate_seed(self):
        """Generate a pseudo-random 2-byte seed for Security Access."""
        import time
        raw = int(time.time() * 1000) & 0xFFFF
        self._seed = [(raw >> 8) & 0xFF, raw & 0xFF]
        return self._seed

    def validate_key(self, key_bytes):
        if self._seed is None:
            return False
        expected = bytes([b ^ 0x5A for b in self._seed])
        return bytes(key_bytes) == expected

    def is_extended_or_programming(self):
        from uds_constants import SESSION_EXTENDED, SESSION_PROGRAMMING
        return self.session in (SESSION_EXTENDED, SESSION_PROGRAMMING)
