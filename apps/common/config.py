PAGINATION_CONFIG = {
    "allowed_sizes": [15, 50, 75, 100],
    "change_query_param": "page-size",
}

API_RESPONSE_ACTION_CODES = {"display_error_1": "DISPLAY_ERROR_MESSAGES"}
_COMMON_MESSAGES = {"null_blank": "Please fill this field."}

CUSTOM_ERRORS_MESSAGES = {
    "Others": {
        "blank": _COMMON_MESSAGES["null_blank"],
        "null": _COMMON_MESSAGES["null_blank"],
    },
    "ManyRelatedField": {
        "empty": "Please select one or more options.",
    },
    "PrimaryKeyRelatedField": {
        "does_not_exist": "Please select a valid option.",
        "incorrect_type": "The given name/value is invalid.",
    },
}
