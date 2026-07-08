
  ============================================================
   UDS Diagnostic Simulator  --  ISO 14229-1
   Type 'help' for commands, 'exit' to quit.
  ============================================================

  [ECU]  session=Default Session  security=locked

  UDS> 10 03

  [+] POSITIVE RESPONSE
      Raw : 50 03 00 19 01 F4
      Info: Switched to Extended Diagnostic Session (0x03)

  [ECU]  session=Extended Diagnostic Session  security=locked
  UDS> 10 04

  [-] NEGATIVE RESPONSE  [subFunctionNotSupported]
      Raw : 7F 10 12
      Info: NRC: subFunctionNotSupported (0x04)

  [ECU]  session=Extended Diagnostic Session  security=locked
  UDS> 22 F1 90

  [+] POSITIVE RESPONSE
      Raw : 62 F1 90 31 48 47 42 48 34 31 4A 58 4D 4E 31 30 39 31 38 36
      Info: DID 0xF190 (VIN): 1HGBH41JXMN109186

  [ECU]  session=Extended Diagnostic Session  security=locked
  UDS> 22 F1 FF

  [-] NEGATIVE RESPONSE  [requestOutOfRange]
      Raw : 7F 22 31
      Info: NRC: requestOutOfRange — DID 0xF1FF not supported

  [ECU]  session=Extended Diagnostic Session  security=locked
  UDS> 27 01

  [+] POSITIVE RESPONSE
      Raw : 67 01 AB 50
      Info: Seed: 0xAB50 — compute key = each byte XOR 0x5A

  [ECU]  session=Extended Diagnostic Session  security=locked
  UDS> 27 02 F1 A0

  [-] NEGATIVE RESPONSE  [invalidKey]
      Raw : 7F 27 35
      Info: NRC: invalidKey — 2 attempt(s) remaining before lockout

  [ECU]  session=Extended Diagnostic Session  security=locked
  UDS> 27 02 F1 0A

  [+] POSITIVE RESPONSE
      Raw : 67 02
      Info: Security access GRANTED — ECU unlocked

  [ECU]  session=Extended Diagnostic Session  security=UNLOCKED
  UDS> 19

  [-] NEGATIVE RESPONSE  [incorrectMessageLengthOrInvalidFormat]
      Raw : 7F 19 13
      Info: NRC: incorrectMessageLength

  [ECU]  session=Extended Diagnostic Session  security=UNLOCKED
  UDS> 19 02

  [-] NEGATIVE RESPONSE  [incorrectMessageLengthOrInvalidFormat]
      Raw : 7F 19 13
      Info: NRC: incorrectMessageLength (expected [0x19, 0x02, statusMask])

  [ECU]  session=Extended Diagnostic Session  security=UNLOCKED
  UDS> 19 0A

  [+] POSITIVE RESPONSE
      Raw : 59 0A 39 C0 42 00 09 C0 51 00 08 B1 20 00 29
      Info: reportSupportedDTC: 3 DTC(s) in fault memory
      Info:   C04200  [Lost Comm with BCM]  status=0x09
      Info:   C05100  [Lost Comm with ABS Module]  status=0x08
      Info:   B12000  [Battery Voltage Low]  status=0x29

  [ECU]  session=Extended Diagnostic Session  security=UNLOCKED
  UDS> 19 02 FF

  [+] POSITIVE RESPONSE
      Raw : 59 02 39 C0 42 00 09 C0 51 00 08 B1 20 00 29
      Info: reportDTCByStatusMask (mask=0xFF): 3 DTC(s) found
      Info:   C04200  [Lost Comm with BCM]  status=0x09
      Info:   C05100  [Lost Comm with ABS Module]  status=0x08
      Info:   B12000  [Battery Voltage Low]  status=0x29

  [ECU]  session=Extended Diagnostic Session  security=UNLOCKED