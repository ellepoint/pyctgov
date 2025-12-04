from enum import StrEnum, auto


class StudyStatus(StrEnum):
    ACTIVE_NOT_RECRUITING = auto()
    COMPLETED = auto()
    ENROLLING_BY_INVITATION = auto()
    NOT_YET_RECRUITING = auto()
    RECRUITING = auto()
    SUSPENDED = auto()
    TERMINATED = auto()
    WITHDRAWN = auto()
    AVAILABLE = auto()
    NO_LONGER_AVAILABLE = auto()
    TEMPORARILY_NOT_AVAILABLE = auto()
    APPROVED_FOR_MARKETING = auto()
    WITHELD = auto()
    UNKNOWN = auto()


class StudyType(StrEnum):
    INTERVENTIONAL = auto()
    OBSERVATIONAL = auto()
    EXPANDED_ACCESS = auto()


class StudyPhase(StrEnum):
    NA = auto()
    EARLY_PHASE1 = auto()
    PHASE1 = auto()
    PHASE2 = auto()
    PHASE3 = auto()
    PHASE4 = auto()


class StandardAge(StrEnum):
    CHILD = auto()
    ADULT = auto()
    OLDER_ADULT = auto()


class ResponseFormat(StrEnum):
    JSON = "json"
    CSV = "csv"
    JSON_ZIP = "json.zip"
    FHIR = "fhir.json"
    RIS = "ris"
