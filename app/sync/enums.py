import enum


class CrdtDocType(str, enum.Enum):
    DIAGNOSIS_DRAFT = "diagnosis_draft"
    FOLLOW_UP_DRAFT = "follow_up_draft"
    REQUEST_DRAFT = "request_draft"
