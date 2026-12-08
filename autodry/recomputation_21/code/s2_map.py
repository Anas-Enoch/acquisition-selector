"""Map Data_File_S2.xlsx: sheet names, dimensions, headers, first rows; write each sheet to CSV. Run with python3 -I."""
import sys, csv, re, time, openpyxl
src, out = sys.argv[1], sys.argv[2]
t0 = time.time()
wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
for ws in wb.worksheets:
    name = re.sub(r"[^A-Za-z0-9]+", "_", ws.title).strip("_")
    n = 0
    with open(f"{out}/{name}.csv", "w", newline="") as f:
        w = csv.writer(f)
        for row in ws.iter_rows(values_only=True):
            if n < 4: print(("HDR " if n == 0 else "    "), [str(c)[:22] if c is not None else None for c in row[:28]])
            w.writerow(["" if c is None else c for c in row]); n += 1
    print(f"SHEET {ws.title!r} -> {name}.csv rows={n} ({time.time()-t0:.0f}s)\n", flush=True)
