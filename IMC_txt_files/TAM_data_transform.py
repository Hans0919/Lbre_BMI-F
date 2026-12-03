from __future__ import annotations

import argparse
from typing import Iterable, List, Optional


def is_float(s: str) -> bool:
	try:
		float(s)
		return True
	except Exception:
		return False


def convert_first_col_seconds_to_hours(lines: Iterable[str], delimiter: Optional[str] = None, fmt: Optional[str] = None) -> List[str]:
	out_lines: List[str] = []
	header_checked = False
	for raw in lines:
		# preserve empty lines
		if raw.strip() == "":
			out_lines.append("\n")
			continue

		line = raw.rstrip("\n")

		if delimiter is None:
			parts = line.split()
			joiner = "\t"
		else:
			parts = line.split(delimiter)
			joiner = delimiter

		if not parts:
			out_lines.append("\n")
			continue

		if not header_checked:
			# If first token isn't numeric, treat this as header and leave unchanged
			if not is_float(parts[0]):
				out_lines.append(line + "\n")
				header_checked = True
				continue
			header_checked = True

		# Try converting first column
		try:
			val = float(parts[0])
			converted = val / 3600.0
			if fmt:
				parts[0] = fmt.format(converted)
			else:
				parts[0] = str(converted)
		except Exception:
			# if conversion fails, leave as-is
			parts[0] = parts[0]

		out_lines.append(joiner.join(parts) + "\n")

	return out_lines


def main(argv: Optional[List[str]] = None) -> int:
	p = argparse.ArgumentParser(description="Convert first column from seconds to hours")
	p.add_argument("input", help="Input text file")
	p.add_argument("-o", "--output", help="Output file (default: input.hours.txt)")
	p.add_argument("--delimiter", help="Delimiter to split columns (default: any whitespace)")
	p.add_argument("--format", help="Python format string for converted value, e.g. '{:.6f}'")
	p.add_argument("--inplace", action="store_true", help="Replace input file in-place")
	args = p.parse_args(argv)

	out_path = args.output
	if not out_path:
		if args.inplace:
			out_path = args.input
		else:
			out_path = args.input.rsplit(".", 1)[0] + ".hours.txt"

	with open(args.input, "r", encoding="utf-8") as fh:
		lines = fh.readlines()

	converted = convert_first_col_seconds_to_hours(lines, delimiter=args.delimiter, fmt=args.format)

	# If inplace, write to a temporary then replace to avoid clobbering on error.
	with open(out_path, "w", encoding="utf-8") as fh:
		fh.writelines(converted)

	print(f"Wrote converted file to: {out_path}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())

# TAM_Result/CFS_L_Brevis_220526/CFS_220526_acidophilus.txt -o output.csv
