class Memory:
    def __init__(self):
        self.cells = [0] * 256
        self.changed = set()

    def read(self, address):
        return self.cells[address % 256]

    def write(self, address, value, track=True):
        self.cells[address % 256] = value & 0xFF
        if track:
            self.changed.add(address % 256)
            
    def read_word(self, address):
        return (self.read(address) << 8) | self.read(address + 1)


def load_program(filename, mem):
    errors = []
    entries = []

    try:
        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()

    except OSError as e:
        return [f"  File error: {e}"]

    for line_no, raw_line in enumerate(lines, start=1):

        raw_clean = raw_line.rstrip("\r\n")
        code = raw_clean.split(";", 1)[0].strip()

        if not code:
            continue

        if ":" not in code:
            errors.append(f"  Line {line_no}: missing ':' in '{code}'")
            continue

        addr_str, val_str = [p.strip() for p in code.split(":", 1)]
        
        if len(addr_str) != 2 or len(val_str) not in (2, 4):
            errors.append(f"  Line {line_no}: invalid hex value '{code}'")
            continue

        try:
            addr = int(addr_str, 16)
            val = int(val_str, 16)
        except ValueError:
            errors.append(f"  Line {line_no}: invalid hex value '{code}'")
            continue

        entries.append((addr, val_str, val))

    if errors:
        return errors

    for addr, val_str, val in entries:
        if len(val_str) == 4:
            a = int(val_str[:2], 16)
            b = int(val_str[2:], 16)
            mem.write(addr, a, track=False)
            mem.write(addr + 1, b, track=False)
        else:
            mem.write(addr, val & 0xFF, track=False)

    return []
