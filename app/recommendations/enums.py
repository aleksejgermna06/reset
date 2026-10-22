import enum


class RecItemType(str, enum.Enum):
    PLANT = "plant"
    TREATMENT = "treatment"
    EXPERT = "expert"
    CHECKLIST = "checklist"


class RecAlgorithm(str, enum.Enum):
    CONTENT_BASED = "cb"
    USER_CF = "user_cf"
    ITEM_CF = "item_cf"
    HYBRID = "hybrid"


class ABVariant(str, enum.Enum):
    CB = "cb"
    CF = "cf"
    HYBRID = "hybrid"
