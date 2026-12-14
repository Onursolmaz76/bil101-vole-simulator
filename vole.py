import argparse
import sys

parser = argparse.ArgumentParser(description="Vole Simulator")
parser.add_argument("file", help="path to the program file to load")
parser.add_argument("--trace", action="store_true", help="run simulation step by step")
parser.add_argument("--start", default="00", help="starting PC address in 2 hex digits (default: 00)")

args = parser.parse_args()

start_str = args.start.strip()
if len(start_str) != 2 or not all(c in "0123456789abcdefABCDEF" for c in start_str):
    print(f"Error: invalid --start address '{args.start}' (expected 2 hex digits)", file=sys.stderr)
    sys.exit(1)

start_address = int(start_str, 16)