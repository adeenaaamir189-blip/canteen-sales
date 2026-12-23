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


# ===== Stage 3: Remove bad rows =====
def clean_rows(sales, price_list):
    accepted = []
    rejected = []
    duplicates = []
    seen = set()
    unique = []

    # step 1: clean every row and separate duplicates
    for bill, date, cashier, item, qty, price in sales:
        bill = bill.strip()
        date = clean_date(date)
        cashier = cashier.strip().upper()
        item = clean_item(item)
        qty = clean_quantity(qty)
        price = clean_price(price)
        if price is None:
            price = get_list_price(price_list, item, date)
        row = (bill, date, cashier, item, qty, price)
        if row in seen:
            duplicates.append(row)
        else:
            seen.add(row)
            unique.append(row)

    # step 2: remember which bill sold which item
    sold = set()
    for row in unique:
        if row[4] > 0:
            sold.add((row[0], row[3]))

    # step 3: accept or reject
    for row in unique:
        if row[4] == 0:
            rejected.append((row, "quantity is zero"))
        elif row[4] < 0 and (row[0], row[3]) not in sold:
            rejected.append((row, "refund without a sale"))
        else:
            accepted.append(row)

    return accepted, rejected, duplicates


# sample data, made up for testing only
sample_prices = {"tea": [("2026-11-01", 50)]}
sample_sales = [
    ("1", "2026-11-05", "C1", "tea", "2", "50"),
    ("1", "05/11/2026", "c1", " TEA ", "two", "Rs. 50"),
    ("2", "2026-11-05", "C2", "tea", "1", ""),
    ("3", "2026-11-05", "C1", "tea", "0", "50"),
    ("1", "2026-11-05", "C1", "tea", "-1", "50"),
    ("4", "2026-11-05", "C2", "tea", "-1", "50"),
]

accepted, rejected, duplicates = clean_rows(sample_sales, sample_prices)
print("Total:", len(sample_sales))
print("Accepted:", len(accepted))
print("Rejected:", len(rejected))
print("Duplicates:", len(duplicates))
for row, reason in rejected:
    print(row[0], reason)
    
# ===== Stage 4: Sales analysis =====
def analyse(accepted):
    total = 0
    daily = {}
    item_sales = {}
    for bill, date, cashier, item, qty, price in accepted:
        amount = qty * price      # refunds are negative
        total += amount
        daily[date] = daily.get(date, 0) + amount
        item_sales[item] = item_sales.get(item, 0) + amount
    return total, daily, item_sales


# one extra made-up row, so there are two days to compare
demo = accepted + [("5", "2026-11-06", "C1", "tea", 4, 50)]
total, daily, item_sales = analyse(demo)

best_day = max(daily, key=daily.get)
worst_day = min(daily, key=daily.get)

print("Net revenue:", total)
print("Daily sales:", daily)
print("Item sales:", item_sales)
print("Best day:", best_day, daily[best_day])
print("Worst day:", worst_day, daily[worst_day])

# ===== Stage 5: Sets and sorting =====
def best_pair(accepted):
    bills = {}                      # bill id -> set of items
    for row in accepted:
        if row[4] > 0:
            if row[0] not in bills:
                bills[row[0]] = set()
            bills[row[0]].add(row[3])

    pairs = {}
    for names in bills.values():
        for a in names:
            for b in names:
                if a < b:           # count each pair only once
                    pairs[(a, b)] = pairs.get((a, b), 0) + 1

    best = max(pairs, key=pairs.get)
    return best, pairs[best]


def rank_items(accepted):
    totals = {}
    for row in accepted:
        totals[row[3]] = totals.get(row[3], 0) + row[4]
    ranking = list(totals.items())
    # bubble sort, biggest quantity first
    for i in range(len(ranking)):
        for j in range(len(ranking) - 1 - i):
            if ranking[j][1] < ranking[j + 1][1]:
                ranking[j], ranking[j + 1] = ranking[j + 1], ranking[j]
    return ranking


# made-up rows for testing only
demo5 = [
    ("1", "2026-11-05", "C1", "chai", 1, 60),
    ("1", "2026-11-05", "C1", "samosa", 2, 40),
    ("2", "2026-11-05", "C2", "chai", 2, 60),
    ("2", "2026-11-05", "C2", "samosa", 3, 40),
    ("2", "2026-11-05", "C2", "juice", 1, 120),
    ("3", "2026-11-06", "C1", "juice", 1, 120),
]
print("Bought together:", best_pair(demo5))
print("Ranking:", rank_items(demo5))


# ===== Stage 6: Investigation =====
def investigate(accepted, price_list):
    totals = {}      # cashier -> under-charged amount
    proof = {}       # cashier -> bill ids
    for bill, date, cashier, item, qty, price in accepted:
        if qty <= 0:
            continue
        correct = get_list_price(price_list, item, date)  # price on that date
        if price < correct:
            totals[cashier] = totals.get(cashier, 0) + (correct - price) * qty
            if cashier not in proof:
                proof[cashier] = []
            if bill not in proof[cashier]:
                proof[cashier].append(bill)

    if len(totals) == 0:
        print("No under-charging found.")
        return
    suspect = max(totals, key=totals.get)
    print("Suspicious cashier:", suspect)
    print("Under-charged amount: Rs.", totals[suspect])
    print("Proof bills:", proof[suspect][:3])


# made-up rows for testing only: tea goes from 50 to 70 on 10 November
prices6 = {"tea": [("2026-11-01", 50), ("2026-11-10", 70)]}
demo6 = [
    ("1", "2026-11-05", "C1", "tea", 2, 50),
    ("2", "2026-11-09", "C2", "tea", 1, 30),
    ("3", "2026-11-10", "C2", "tea", 2, 50),
    ("4", "2026-11-11", "C2", "tea", 1, 50),
]
investigate(demo6, prices6)

# ===== Stage 7: Test cases for cleaning functions =====
def check(name, result, expected):
    if result == expected:
        print("PASS -", name)
    else:
        print("FAIL -", name, "got", result)


check("1. item capitals and spaces", clean_item("  CHAI "), "chai")
check("2. item inner spaces", clean_item("Club   Sandwich"), "club sandwich")
check("3. quantity as word", clean_quantity(" Three "), 3)
check("4. quantity as number", clean_quantity("2"), 2)
check("5. negative quantity", clean_quantity("-1"), -1)
check("6. price with Rs.", clean_price("Rs. 120"), 120)
check("7. plain price", clean_price("120"), 120)
check("8. blank price", clean_price(""), None)
check("9. date with slashes", clean_date("05/11/2026"), "2026-11-05")
check("10. date already correct", clean_date("2026-11-05"), "2026-11-05")

# ===== Real results from my data file =====
from data_024 import sales, prices

price_list = {}
for item, price, start in prices:
    name = clean_item(item)
    if name not in price_list:
        price_list[name] = []
    price_list[name].append((start, clean_price(price)))

print("\n===== REAL RESULTS =====")
accepted, rejected, duplicates = clean_rows(sales, price_list)
print("Total:", len(sales), "Accepted:", len(accepted),
      "Rejected:", len(rejected), "Duplicates:", len(duplicates))
print("Check:", len(sales) == len(accepted) + len(rejected) + len(duplicates))

total, daily, item_sales = analyse(accepted)
best_day = max(daily, key=daily.get)
worst_day = min(daily, key=daily.get)
print("Net revenue:", total)
print("Daily sales:", daily)
print("Item sales:", item_sales)
print("Best day:", best_day, daily[best_day])
print("Worst day:", worst_day, daily[worst_day])
print("Bought together:", best_pair(accepted))
print("Ranking:", rank_items(accepted))
investigate(accepted, price_list)