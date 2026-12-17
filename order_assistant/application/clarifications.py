from order_assistant.domain import GroundingIssueCode


MISSING_FIELD_QUESTIONS = {
    "model": "Which product model do you need?",
    "quantity": "How many units do you need?",
    "primary_brand": "Which brand do you prefer?",
    "max_unit_price": "What is the maximum unit price?",
    "delivery_deadline": "What is the delivery deadline?",
}

QUESTION_BY_CODE = {
    GroundingIssueCode.MISSING_MODEL: "Please specify the exact product model.",
    GroundingIssueCode.UNGROUNDED_MODEL: "Please specify the exact product model.",
    GroundingIssueCode.MISSING_QUANTITY: "Please specify the required quantity.",
    GroundingIssueCode.UNGROUNDED_QUANTITY: "Please specify the required quantity.",
    GroundingIssueCode.MISSING_PRIMARY_BRAND: (
        "Please select a supported brand (SKF, FAG or NSK)."
    ),
    GroundingIssueCode.UNGROUNDED_PRIMARY_BRAND: (
        "Please select a supported brand (SKF, FAG or NSK)."
    ),
    GroundingIssueCode.UNSUPPORTED_BRAND: (
        "Please select a supported brand (SKF, FAG or NSK)."
    ),
    GroundingIssueCode.MISSING_PRICE: "Please specify the maximum unit price.",
    GroundingIssueCode.UNGROUNDED_PRICE: (
        "Please specify the maximum unit price."
    ),
    GroundingIssueCode.MISSING_DELIVERY_DEADLINE: (
        "Please specify the exact delivery date and time."
    ),
    GroundingIssueCode.AMBIGUOUS_DELIVERY_DEADLINE: (
        "Please specify the exact delivery date and time."
    ),
}

GROUNDING_QUESTION_ALIASES = {
    "model": {QUESTION_BY_CODE[GroundingIssueCode.MISSING_MODEL]},
    "quantity": {QUESTION_BY_CODE[GroundingIssueCode.MISSING_QUANTITY]},
    "primary_brand": {
        QUESTION_BY_CODE[GroundingIssueCode.MISSING_PRIMARY_BRAND]
    },
    "max_unit_price": {QUESTION_BY_CODE[GroundingIssueCode.MISSING_PRICE]},
    "delivery_deadline": {
        QUESTION_BY_CODE[GroundingIssueCode.MISSING_DELIVERY_DEADLINE]
    },
}
