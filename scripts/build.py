"""Build data/*.csv from the World Bank's Women, Business and the Law files (1.0 method) in archive/.
    python3 scripts/build.py        (standard library only)

scores.csv      one row per country and year: overall score and the eight topic scores
answers.csv     one row per country and year: the 35 yes-or-no answers and the days of leave
questions.csv   what each answer column asks, in the World Bank's words
totals.csv      how many countries answer yes to each question, by year
summary.csv     one row per country: 1970 score, latest score, change
changes.csv     answers that changed after the panel ends, and whether by new law or by correction

`year` is the year the laws describe, which is the World Bank's report year minus one.

Stops if a column or question changes, a country or year is missing or repeats, an answer is not Yes or No,
a score does not follow from its answers, or the World Bank's list of changes does not explain every difference.
"""
import csv, pathlib, re, xml.etree.ElementTree as ET, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST, COUNTRIES = 1970, 190
NOT_UN_MEMBERS = {"HKG", "PRI", "PSE", "TWN", "XKX"}
ISO = {"KSV": "XKX"}  # Kosovo has no official ISO code; XKX is the one the World Bank's own databases use
ID = ["Economy", "Economy Code", "ISO Code", "Region", "Income Group", "Report Year"]
TOPICS = {  # topic -> [(column, question in the panel's wording)]
    "mobility": [
        ("choose_where_to_live", "Can a woman choose where to live in the same way as a man?"),
        ("travel_outside_home", "Can a woman travel outside her home in the same way as a man?"),
        ("apply_for_passport", "Can a woman apply for a passport in the same way as a man?"),
        ("travel_abroad", "Can a woman travel outside the country in the same way as a man?")],
    "workplace": [
        ("get_a_job", "Can a woman get a job in the same way as a man?"),
        ("job_discrimination_banned", "Does the law prohibit discrimination in employment based on gender?"),
        ("sexual_harassment_law", "Is there legislation on sexual harassment in employment?"),
        ("sexual_harassment_penalties", "Are there criminal penalties or civil remedies for sexual harassment in employment?")],
    "pay": [
        ("equal_pay_law", "Does the law mandate equal remuneration for work of equal value?"),
        ("work_at_night", "Can a woman work at night in the same way as a man?"),
        ("work_in_dangerous_job", "Can a woman work in a job deemed dangerous in the same way as a man?"),
        ("work_in_industrial_job", "Can a woman work in an industrial job in the same way as a man?")],
    "marriage": [
        ("no_duty_to_obey_husband", "Is the law free of legal provisions that require a married woman to obey her husband?"),
        ("be_head_of_household", "Can a woman be head of household in the same way as a man?"),
        ("domestic_violence_law", "Is there legislation specifically addressing domestic violence?"),
        ("get_a_divorce", "Can a woman obtain a judgment of divorce in the same way as a man?"),
        ("remarry", "Does a woman have the same rights to remarry as a man?")],
    "parenthood": [
        ("maternity_leave_14_weeks", "Is paid leave of at least 14 weeks available to mothers?"),
        ("maternity_pay_by_government", "Does the government administer 100 percent of maternity leave benefits?"),
        ("paid_paternity_leave", "Is there paid leave available to fathers?"),
        ("paid_parental_leave", "Is there paid parental leave?"),
        ("pregnancy_dismissal_banned", "Is dismissal of pregnant workers prohibited?")],
    "entrepreneurship": [
        ("credit_discrimination_banned", "Does the law prohibit discrimination in access to credit based on gender?"),
        ("sign_a_contract", "Can a woman sign a contract in the same way as a man?"),
        ("register_a_business", "Can a woman register a business in the same way as a man?"),
        ("open_a_bank_account", "Can a woman open a bank account in the same way as a man?")],
    "assets": [
        ("own_property_equally", "Do women and men have equal ownership rights to immovable property?"),
        ("daughters_inherit_equally", "Do sons and daughters have equal rights to inherit assets from their parents?"),
        ("widows_inherit_equally", "Do male and female surviving spouses have equal rights to inherit assets?"),
        ("control_marital_assets_equally", "Does the law grant spouses equal administrative authority over assets during marriage?"),
        ("unpaid_work_valued", "Does the law provide for the valuation of nonmonetary contributions?")],
    "pension": [
        ("same_full_pension_age", "Is the age at which women and men can retire with full pension benefits the same?"),
        ("same_partial_pension_age", "Is the age at which women and men can retire with partial pension benefits the same?"),
        ("same_mandatory_retirement_age", "Is the mandatory retirement age for women and men the same?"),
        ("childcare_counts_for_pension", "Are periods of absence due to childcare accounted for in pension benefits?")],
}
DAYS = {"Length of paid maternity leave": "maternity_leave_days", "Length of paid paternity leave": "paternity_leave_days",
        "Shared days": "parental_leave_days_shared", "Days for the mother": "parental_leave_days_mother",
        "Days for the father": "parental_leave_days_father"}
QUESTIONS = [(t, c, q) for t, qs in TOPICS.items() for c, q in qs]
COLUMN = {q: c for _, c, q in QUESTIONS}
INDEX = re.compile(r"WBL (1\.0 )?INDEX")


def stop(msg):
    raise SystemExit(f"build: {msg}")


def wording(s):
    """The 2026 file words six questions slightly differently; use the panel's wording."""
    return " ".join(s.split()).replace("100%", "100 percent").replace("men and women", "women and men")


def sheets(path):
    """{sheet name: [row as {column number: text}]} from an xlsx file."""
    m = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

    def number(ref):
        n = 0
        for ch in re.match(r"[A-Z]+", ref)[0]:
            n = n * 26 + ord(ch) - 64
        return n - 1

    with zipfile.ZipFile(path) as z:
        strings = ["".join(t.text or "" for t in si.iter(m + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        target = {r.get("Id"): r.get("Target").lstrip("/") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        out = {}
        for s in ET.fromstring(z.read("xl/workbook.xml")).find(m + "sheets"):
            if s.get("name") not in WANTED and not re.fullmatch(r"WBL (Panel )?20\d\d( 1\.0)?", s.get("name")):
                continue
            t = target[s.get(rid)]
            rows = []
            for r in ET.fromstring(z.read(t if t.startswith("xl/") else "xl/" + t)).iter(m + "row"):
                row = {}
                for c in r.iter(m + "c"):
                    v = c.find(m + "v")
                    if v is not None:
                        row[number(c.get("r"))] = strings[int(v.text)] if c.get("t") == "s" else v.text
                if row:
                    rows.append(row)
            out[s.get("name")] = rows
        return out


WANTED = {"Data Changes"}
data, names, group = {}, {}, {}  # (iso3, year) -> row; iso3 -> name; iso3 -> (region, income group)


def read(rows, label):
    head = [wording(rows[0].get(i, "")) for i in range(max(rows[0]) + 1)]
    expected = ID + ["INDEX"]
    for topic, qs in TOPICS.items():
        expected.append(topic.upper())
        for c, q in qs:
            expected.append(q)
            expected += {"maternity_leave_14_weeks": ["Length of paid maternity leave"],
                         "paid_paternity_leave": ["Length of paid paternity leave"],
                         "paid_parental_leave": ["Shared days", "Days for the mother", "Days for the father"]}.get(c, [])
    if not INDEX.fullmatch(head[6]) or head[:6] + ["INDEX"] + head[7:] != expected:
        stop(f"{label}: columns or questions changed: {[h for h in head if h not in expected]}")
    years = set()
    for r in rows[1:]:
        if len(r) != len(expected):
            stop(f"{label}: empty cell in {r}")
        d = {expected[i]: r[i].strip() for i in r}
        iso, year = ISO.get(d["ISO Code"], d["ISO Code"]), int(d["Report Year"]) - 1
        if (iso, year) in data:
            stop(f"{label}: repeated {iso} {year}")
        row = {"score": float(d["INDEX"])}
        for topic, qs in TOPICS.items():
            for c, q in qs:
                if d[q] not in ("Yes", "No"):
                    stop(f"{label}: {iso} {year}: {q} is {d[q]!r}")
                row[c] = d[q] == "Yes"
            row[topic] = float(d[topic.upper()])
            if abs(row[topic] - 100 * sum(row[c] for c, _ in qs) / len(qs)) > 1e-6:
                stop(f"{label}: {iso} {year}: {topic} score does not follow from the answers")
        if abs(row["score"] - sum(row[t] for t in TOPICS) / len(TOPICS)) > 1e-6:
            stop(f"{label}: {iso} {year}: overall score is not the mean of the topics")
        for h, c in DAYS.items():
            row[c] = int(d[h])
            if not 0 <= row[c] < 2000:
                stop(f"{label}: {iso} {year}: {h} is {d[h]}")
        data[iso, year] = row
        names[iso], group[iso] = d["Economy"], (d["Region"], d["Income Group"])  # the latest file wins
        years.add(year)
    for y in years:
        if sum(k[1] == y for k in data) != COUNTRIES:
            stop(f"{label}: {y} does not have {COUNTRIES} countries")
    return years


book = sheets(ROOT / "archive" / "panel.xlsx")
panel_name = next((n for n in book if n.startswith("WBL Panel")), None) or stop("no panel sheet")
panel_years = read(book[panel_name], "panel")
if sorted(panel_years) != list(range(FIRST, max(panel_years) + 1)):
    stop("the panel has a gap or does not start in 1970")

changes, before = [], max(panel_years)
for path in sorted((ROOT / "archive").glob("report-year-*.xlsx")):
    old_names = {n: iso for iso, n in names.items()}
    book = sheets(path)
    sheet = next((n for n in book if n.endswith("1.0")), None) or stop(f"{path.name}: no 1.0 sheet")
    after = read(book[sheet], path.name)
    if len(after) != 1 or min(after) <= before or f"report-year-{min(after) + 1}" != path.stem:
        stop(f"{path.name}: unexpected years {after}")
    after = min(after)
    iso_of = old_names | {n: i for i, n in names.items()}
    if len(names) != COUNTRIES:
        stop(f"{path.name}: the list of countries changed")
    listed = {}
    rows = book["Data Changes"]
    if [rows[0].get(i) for i in range(7)] != ["Economy", "Topic", "Question", "Category", "Change Type", "Original Value", "New Value"]:
        stop(f"{path.name}: the list of changes has new columns")
    for r in rows[1:]:
        if r[3] not in ("Reform", "Revision"):
            stop(f"{path.name}: unknown kind of change {r}")
        listed[iso_of[r[0]], COLUMN[wording(r[2])]] = (r[5], r[6], r[3])
    found = {(i, c): ("Yes" if data[i, before][c] else "No", "Yes" if data[i, after][c] else "No")
             for i in names for _, c, _ in QUESTIONS if data[i, before][c] != data[i, after][c]}
    if found != {k: v[:2] for k, v in listed.items()} or len(listed) != len(rows) - 1:
        stop(f"{path.name}: the World Bank's list of changes does not match the differences between {before} and {after}")
    for t, c, q in QUESTIONS:
        for i in sorted(names, key=names.get):
            if (i, c) in listed:
                a, b, kind = listed[i, c]
                changes.append([names[i], i, before, after, t, c, q, a.lower() == "yes", b.lower() == "yes",
                                {"Reform": "new law", "Revision": "correction"}[kind]])
    before = after

if len(names) != COUNTRIES or not NOT_UN_MEMBERS <= set(names):
    stop("the list of countries changed")
isos = sorted(names, key=names.get)
years = sorted({y for _, y in data})
latest = years[-1]


def fmt(v):
    return ("true" if v else "false") if isinstance(v, bool) else f"{v:g}" if isinstance(v, float) else v


def write(name, header, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows([fmt(v) for v in r] for r in rows)
    print(f"data/{name}: {len(rows)} rows")


columns = [c for _, c, _ in QUESTIONS]
write("summary.csv", ["country", "iso3", "region", "income_group", "un_member", "score_1970", "latest_score", "change_since_1970", "latest_yes_answers"],
      [[names[i], i, *("" if g in ("N/A", "Not classified") else g for g in group[i]), i not in NOT_UN_MEMBERS,
        data[i, FIRST]["score"], data[i, latest]["score"], data[i, latest]["score"] - data[i, FIRST]["score"],
        sum(data[i, latest][c] for c in columns)] for i in isos])
write("scores.csv", ["country", "iso3", "year", "score", *TOPICS],
      [[names[i], i, y, data[i, y]["score"], *(data[i, y][t] for t in TOPICS)] for i in isos for y in years])
write("answers.csv", ["country", "iso3", "year", *columns, *DAYS.values()],
      [[names[i], i, y, *(data[i, y][c] for c in columns), *(data[i, y][c] for c in DAYS.values())] for i in isos for y in years])
write("questions.csv", ["question_id", "topic", "question"], [[c, t, q] for t, c, q in QUESTIONS])
totals = []
for y in years:
    for t, c, q in QUESTIONS:
        n = sum(data[i, y][c] for i in isos)
        totals.append([y, c, t, q, n, COUNTRIES - n])
write("totals.csv", ["year", "question_id", "topic", "question", "countries_yes", "countries_no"], totals)
write("changes.csv", ["country", "iso3", "from_year", "to_year", "topic", "question_id", "question", "old_answer", "new_answer", "reason"], changes)
print(f"{len(names)} countries, {years[0]}-{latest}, missing years: {sorted(set(range(years[0], latest + 1)) - set(years))}")
