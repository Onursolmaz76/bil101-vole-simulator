import argparse
import sys

from cpu import CPU
from memory import Memory, is_hex, load_program


def format_registers(registers):
    row1 = " ".join(f"R{i:X}={registers[i]:02X}" for i in range(8))
    row2 = " ".join(f"R{i:X}={registers[i]:02X}" for i in range(8, 16))
    return [f"  {row1}", f"  {row2}"]


def format_changed_memory(mem):
    changed = mem.get_changed()
    if not changed:
        return "  Changed memory: none"
    parts = [f"[{addr:02X}]={new:02X}" for addr, _old, new in changed]
    return f"  Changed memory: {', '.join(parts)}"


def main():
    parser = argparse.ArgumentParser(description="Vole Simulator")
    parser.add_argument("file", help="path to the program file to load")
    parser.add_argument("--trace", action="store_true", help="run simulation step by step")
    parser.add_argument("--start", default="00", help="starting PC address in 2 hex digits (default: 00)")

    args = parser.parse_args()

    start_str = args.start.strip()
    if len(start_str) != 2 or not is_hex(start_str):
        print(f"Error: invalid --start address '{args.start}' (expected 2 hex digits)", file=sys.stderr)
        sys.exit(1)

    start_address = int(start_str, 16)

    mem = Memory()
    errors = load_program(args.file, mem)
    if errors:
        print("LOAD ERRORS:")
        for err in errors:
            print(f"  {err}")
        print(f"{len(errors)} error(s) found. Program not run.")
        sys.exit(1)

    cpu = CPU(mem, start_addr=start_address)
    trace_rows = []

    if args.trace:
        while True:
            stop_reason = cpu.step()
            if stop_reason == "STEP LIMIT REACHED":
                break
            efekt = cpu.son_efekt
            if cpu.tasma:
                efekt = f"{efekt}, OVERFLOW" if efekt else "OVERFLOW"
            trace_rows.append((
                str(cpu.steps),
                f"{cpu.son_addr:02X}",
                f"{cpu.ir:04X}",
                cpu.son_komut,
                efekt,
            ))
            if stop_reason is not None:
                break
    else:
        stop_reason = cpu.run()

    print("OUTPUT:")
    for out_line in cpu.outputs:
        print(f"  {out_line}")

    if args.trace:
        print("TRACE:")
        print("  STEP PC IR    INSTRUCTION            EFFECT")
        for step_no, pc_str, ir_str, inst_str, eff_str in trace_rows:
            print(f"  {step_no:>4} {pc_str} {ir_str}  {inst_str:<22} {eff_str}".rstrip())

    print("FINAL STATE:")
    print(f"  {stop_reason} after {cpu.steps} steps")
    for reg_line in format_registers(cpu.registers):
        print(reg_line)
    print(format_changed_memory(mem))


if __name__ == "__main__":
    main()