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

# ===== Stage 2: Dates and price list =====
def clean_date(text):
    # turns DD/MM/YYYY into YYYY-MM-DD
    text = text.strip()
    if "/" in text:
        parts = text.split("/")
        return parts[2] + "-" + parts[1].zfill(2) + "-" + parts[0].zfill(2)
    return text


def get_list_price(price_list, item, date):
    # price_list: {item: [(start_date, price), ...]}
    best_start = ""
    best_price = None
    for start, price in price_list[clean_item(item)]:
        start = clean_date(start)
        if start <= clean_date(date) and start > best_start:
            best_start = start
            best_price = price
    return best_price


# sample prices, made up for testing only
sample = {"tea": [("2026-11-01", 50), ("2026-11-10", 70)]}

print(clean_date("05/11/2026"))
print(get_list_price(sample, " TEA ", "09/11/2026"))
print(get_list_price(sample, "tea", "2026-11-10"))