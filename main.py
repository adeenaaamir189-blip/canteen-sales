# Project 2: Canteen Sales Investigation

# ===== Stage 1: Clean text and numbers =====
WORDS = {"one": 1, "two": 2, "three": 3}


def clean_item(text):
    # small letters, no extra spaces
    return " ".join(text.lower().split())


def clean_quantity(text):
    text = text.strip().lower()
    if text in WORDS:
        return WORDS[text]
    return int(text)


def clean_price(text):
    text = text.lower().replace("rs.", "").strip()
    if text == "":
        return None      # blank: use the list price later
    return int(text)


print(clean_item("  CHAI "))
print(clean_quantity("two"))
print(clean_price("Rs. 120"))