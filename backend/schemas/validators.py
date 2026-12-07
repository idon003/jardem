
def validate_phone_number(value):
    if not value.startswith("+") or not value[1:].isdigit():
        raise ValueError("Phone must use international format, e.g. +77001234567")
    if not 8 <= len(value[1:]) <= 15 or value[1] == "0":
        raise ValueError("Invalid international phone number")
    return value