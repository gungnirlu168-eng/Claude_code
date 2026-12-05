"""Match a user's exported favourite lists (xlsx) against a list of sold stocks.

Only the Equity, COMPANY and Exchange columns are read. Quantities, costs and
other columns are never converted, printed or stored. Nothing is written.
Output lists matched holdings only.
"""
import argparse
import csv
import glob
import os
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
WANTED = ("Equity", "COMPANY", "Exchange")
ALIASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "aliases.tsv")
MAX_XML_BYTES = 20 * 1024 * 1024


def read_xml(book, name):
    if book.getinfo(name).file_size > MAX_XML_BYTES:
        raise ValueError(f"{name} is too large")
    return ET.fromstring(book.read(name))


def column(reference):
    return re.match(r"[A-Z]+", reference).group(0)


def read_holdings(path, extra=()):
    """Return [{equity, company, exchange, <extra>}] from the first sheet."""
    columns = WANTED + tuple(extra)
    with zipfile.ZipFile(path) as book:
        strings = []
        if "xl/sharedStrings.xml" in book.namelist():
            strings = [
                "".join(t.text or "" for t in item.iter(NS + "t"))
                for item in read_xml(book, "xl/sharedStrings.xml").iter(NS + "si")
            ]
        rows = list(read_xml(book, "xl/worksheets/sheet1.xml").iter(NS + "row"))

    def text(cell):
        if cell.get("t") == "inlineStr":
            return "".join(t.text or "" for t in cell.iter(NS + "t")).strip()
        value = cell.findtext(NS + "v") or ""
        if cell.get("t") == "s" and value:
            value = strings[int(value)]
        return value.strip()

    if not rows:
        raise ValueError("empty sheet")
    header = {text(c): column(c.get("r")) for c in rows[0].iter(NS + "c")}
    missing = [name for name in WANTED[:2] + tuple(extra) if name not in header]
    if missing:
        raise ValueError(f"missing columns: {', '.join(missing)}")
    wanted = {header[name]: name.lower() for name in columns if name in header}
    holdings = []
    for row in rows[1:]:
        record = {name.lower(): "" for name in columns}
        for cell in row.iter(NS + "c"):
            key = wanted.get(column(cell.get("r")))
            if key:
                record[key] = text(cell)
        if record["equity"] or record["company"]:
            holdings.append(record)
    return holdings


def normalize(value):
    value = unicodedata.normalize("NFKC", value).upper().replace("臺", "台")
    return re.sub(r"[\s\-_・]", "", value)


def holding_keys(holding):
    """Codes and names under which a holding may be mentioned."""
    keys = set()
    equity = normalize(holding["equity"])
    if equity:
        keys.add(equity)
        # 2881.TW / 8001.T / TYO:8001 / BRK/B
        keys.add(re.sub(r"\.(TW|TWO|T|JP|US)$", "", equity))
        keys.add(equity.split(":")[-1])
        keys.add(equity.replace("/", "."))
    if holding["company"]:
        keys.add(normalize(holding["company"]))
    return {k for k in keys if k}


def bucket(market):
    """TW numeric codes overlap JP ones, so TW is never matched across markets.

    JP and US share a bucket because Japanese companies trade as US ADRs.
    """
    market = market.upper()
    if "TW" in market:
        return "TW"
    if "JP" in market or "US" in market:
        return "JPUS"
    raise ValueError(f"cannot tell the market of: {market}")


def load_aliases(path):
    """Each line: bucket (TW or JPUS), then tab separated names of one company."""
    groups = []
    with open(path, encoding="utf-8") as source:
        for line in source:
            if line.strip() and not line.startswith("#"):
                kind, *names = line.rstrip("\n").split("\t")
                groups.append((kind, {normalize(x) for x in names if x.strip()}))
    return groups


def read_sells(path):
    """TSV with header: market, key, authors, dates, links. key may hold a|b."""
    with open(path, encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE))


def similar(first, second):
    """One name contains the other: long enough Chinese, or long Latin words."""
    short, long = sorted((first, second), key=len)
    if short.isdigit() or len(short) < (5 if short.isascii() else 2):
        return False
    return short in long


def match(holdings, sells, aliases, market):
    """Yield (holding, sell, how) with how = 'same', 'alias' or 'similar'."""
    kind = bucket(market)
    for holding in holdings:
        direct = holding_keys(holding)
        expanded = set(direct)
        for alias_kind, group in aliases:
            if alias_kind == kind and group & direct:
                expanded |= group
        for sell in sells:
            if bucket(sell["market"]) != kind:
                continue
            names = {normalize(x) for x in sell["key"].split("|") if x.strip()}
            if names & direct:
                yield holding, sell, "same"
            elif names & expanded:
                yield holding, sell, "alias"
            elif holding["company"] and any(similar(n, normalize(holding["company"])) for n in names):
                yield holding, sell, "similar"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--holdings-dir", required=True, help="folder with exported .xlsx files")
    parser.add_argument("--sells", required=True, help="tsv list of sold stocks")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    paths = sorted(glob.glob(os.path.join(args.holdings_dir, "*.xlsx")))
    paths = [p for p in paths if not os.path.basename(p).startswith("~$")]
    if not paths:
        print(f"REJECTED: no .xlsx in {args.holdings_dir}", file=sys.stderr)
        return 2
    try:
        sells, aliases = read_sells(args.sells), load_aliases(ALIASES)
        failed = False
        for path in paths:
            name = os.path.basename(path)
            found = re.search(r"\(([^)]+)\)", name)
            group = found.group(1) if found else name
            try:
                holdings = read_holdings(path)
            except (ValueError, KeyError, IndexError, zipfile.BadZipFile, ET.ParseError) as error:
                print(f"## {group}: 讀取失敗:{error}")
                failed = True
                continue
            hits = list(match(holdings, sells, aliases, group))
            matched = {(h["equity"], h["company"]) for h, _, how in hits if how != "similar"}
            print(f"## {group}: 共 {len(holdings)} 檔,命中 {len(matched)} 檔")
            notes = {"same": "", "alias": "(經對照表)", "similar": "(僅名稱相近,待確認)"}
            for holding, sell, how in hits:
                note = notes[how]
                print("\t".join([holding["equity"], holding["company"], f"{sell['market']}:{sell['key']}{note}",
                                 sell["authors"], sell["dates"], sell["links"]]))
    except (OSError, KeyError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
