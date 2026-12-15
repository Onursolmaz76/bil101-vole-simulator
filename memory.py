def is_hex(text):
    if len(text) == 0:
        return False

    chars = "0123456789abcdefABCDEF"
    for ch in text:
        if ch not in chars:
            return False
    return True


class Memory:
    def __init__(self):
        self.cells = [0] * 256
        self.initial = [0] * 256
        self.changed = []

    def read(self, address):
        return self.cells[address % 256]

    def write(self, address, value, track=True):
        addr = address % 256
        self.cells[addr] = value & 0xFF
        if track and addr not in self.changed:
            self.changed.append(addr)

    def read_word(self, address):
        return (self.read(address) << 8) | self.read(address + 1)

    def snapshot(self):
        self.initial = self.cells[:]

    def get_changed(self):
        result = []
        for addr in sorted(self.changed):
            if self.cells[addr] != self.initial[addr]:
                result.append((addr, self.initial[addr], self.cells[addr]))
        return result


def load_program(filename, mem):
    errors = []
    entries = []

    try:
        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except OSError as e:
        return [f"  File error: {e}"]

    for line_no, raw_line in enumerate(lines, start=1):
        code = raw_line.rstrip("\r\n").split(";", 1)[0].strip()

        if not code:
            continue

        if ":" not in code:
            errors.append(f"  Line {line_no}: missing ':' in '{code}'")
            continue

        addr_str, val_str = [p.strip() for p in code.split(":", 1)]

        if len(addr_str) != 2 or not is_hex(addr_str):
            errors.append(f"  Line {line_no}: invalid hex address '{addr_str}'")
            continue

        if len(val_str) not in (2, 4) or not is_hex(val_str):
            errors.append(f"  Line {line_no}: invalid hex value '{val_str}'")
            continue

        addr = int(addr_str, 16)
        if len(val_str) == 4 and addr == 0xFF:
            errors.append(f"  Line {line_no}: 4-hex value overflows memory at FF")
            continue

        entries.append((addr, val_str))

    if errors:
        return errors

    for addr, val_str in entries:
        if len(val_str) == 4:
            a = int(val_str[:2], 16)
            b = int(val_str[2:], 16)
            mem.write(addr, a, track=False)
            mem.write(addr + 1, b, track=False)
        else:
            mem.write(addr, int(val_str, 16), track=False)

    return []