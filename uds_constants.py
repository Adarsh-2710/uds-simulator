# UDS Service Identifiers (ISO 14229-1)
SID_SESSION_CONTROL     = 0x10
SID_READ_DATA_BY_ID     = 0x22
SID_SECURITY_ACCESS     = 0x27
SID_READ_DTC            = 0x19

# Positive Response offset
POSITIVE_RESPONSE_OFFSET = 0x40

# Session Types
SESSION_DEFAULT     = 0x01
SESSION_PROGRAMMING = 0x02
SESSION_EXTENDED    = 0x03

SESSION_NAMES = {
    SESSION_DEFAULT:     "Default Session",
    SESSION_PROGRAMMING: "Programming Session",
    SESSION_EXTENDED:    "Extended Diagnostic Session",
}

# Negative Response Code (NRC) values
NRC_GENERAL_REJECT                  = 0x10
NRC_SERVICE_NOT_SUPPORTED           = 0x11
NRC_SUBFUNCTION_NOT_SUPPORTED       = 0x12
NRC_INCORRECT_MSG_LENGTH            = 0x13
NRC_REQUEST_OUT_OF_RANGE            = 0x31
NRC_SECURITY_ACCESS_DENIED          = 0x33
NRC_INVALID_KEY                     = 0x35
NRC_EXCEEDED_ATTEMPTS               = 0x36
NRC_CONDITIONS_NOT_CORRECT          = 0x22
NRC_REQUEST_SEQUENCE_ERROR          = 0x24

NRC_NAMES = {
    NRC_GENERAL_REJECT:             "generalReject",
    NRC_SERVICE_NOT_SUPPORTED:      "serviceNotSupported",
    NRC_SUBFUNCTION_NOT_SUPPORTED:  "subFunctionNotSupported",
    NRC_INCORRECT_MSG_LENGTH:       "incorrectMessageLengthOrInvalidFormat",
    NRC_REQUEST_OUT_OF_RANGE:       "requestOutOfRange",
    NRC_SECURITY_ACCESS_DENIED:     "securityAccessDenied",
    NRC_INVALID_KEY:                "invalidKey",
    NRC_EXCEEDED_ATTEMPTS:          "exceededNumberOfAttempts",
    NRC_CONDITIONS_NOT_CORRECT:     "conditionsNotCorrect",
    NRC_REQUEST_SEQUENCE_ERROR:     "requestSequenceError",
}

# DTC Status Masks (ISO 14229-1 Table D.1)
DTC_STATUS_TEST_FAILED              = 0x01
DTC_STATUS_CONFIRMED                = 0x08
DTC_STATUS_WARNING_INDICATOR_ON     = 0x20

# Read DTC sub-functions
DTC_REPORT_BY_STATUS_MASK           = 0x02
DTC_REPORT_SUPPORTED_DTC            = 0x0A

DTC_SUBFUNCTION_NAMES = {
    DTC_REPORT_BY_STATUS_MASK:  "reportDTCByStatusMask",
    DTC_REPORT_SUPPORTED_DTC:   "reportSupportedDTC",
}
