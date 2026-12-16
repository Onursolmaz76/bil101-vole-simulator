import float8


class CPU:
    def __init__(self, bellek, start_addr=0):
        self.tasma = False
        self.bellek = bellek
        self.registers = [0] * 16
        self.pc = start_addr & 0xFF
        self.ir = 0
        self.steps = 0
        self.son_komut = ""
        self.son_efekt = ""
        self.son_addr = 0
        self.outputs = []

    def _to_signed8(self, value):
        val = value & 0xFF
        return val - 256 if val >= 0x80 else val

    def _format_float8(self, byte_val):
        val = float8.to_float(byte_val)
        return f"{val:g}"

    def step(self):
        if self.steps >= 1000:
            return "STEP LIMIT REACHED"

        addr = self.pc
        ilk = self.bellek.read(self.pc)
        ikinci = self.bellek.read((self.pc + 1) & 0xFF)
        self.ir = (ilk << 8) | ikinci
        self.pc = (self.pc + 2) & 0xFF
        self.steps += 1

        opcode = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        x = (self.ir >> 4) & 0xF
        y = self.ir & 0xF
        xy = (x << 4) | y

        self.tasma = False
        self.son_komut = self.disassemble(opcode, r, x, y)
        onceki = self.registers[:]
        self.son_addr = addr
        ekstra_efekt = []

        if opcode == 0xC:
            self.pc = addr
            self.son_efekt = ""
            return f"HALT at PC={addr:02X}"

        if opcode == 0x0:
            self.pc = addr
            self.son_efekt = ""
            return f"INVALID INSTRUCTION at PC={addr:02X}"

        if opcode == 0x1:
            self.registers[r] = self.bellek.read(xy)

        elif opcode == 0x2:
            self.registers[r] = xy

        elif opcode == 0x3:
            val = self.registers[r] & 0xFF
            self.bellek.write(xy, val)
            ekstra_efekt.append(f"[{xy:02X}]={val:02X}")

        elif opcode == 0xD:
            target_addr = self.registers[y]
            self.registers[r] = self.bellek.read(target_addr)

        elif opcode == 0xE:
            target_addr = self.registers[y]
            val = self.registers[r] & 0xFF
            self.bellek.write(target_addr, val)
            ekstra_efekt.append(f"[{target_addr:02X}]={val:02X}")

        elif opcode == 0xF:
            val = self.registers[r] & 0xFF
            if y == 0:
                rendered = f"{val:02X}"
            elif y == 1:
                rendered = str(self._to_signed8(val))
            elif y == 2:
                rendered = chr(val)
            elif y == 3:
                rendered = self._format_float8(val)
            else:
                self.pc = addr
                self.son_efekt = ""
                return f"INVALID INSTRUCTION at PC={addr:02X}"
            self.outputs.append(rendered)
            ekstra_efekt.append(f"output: {rendered}")

        elif opcode == 0x4:
            self.registers[y] = self.registers[x]

        elif opcode == 0x5:
            a = self.registers[x]
            b = self.registers[y]
            sonuc = (a + b) & 0xFF
            self.registers[r] = sonuc
            tasma = ((a >> 7) == (b >> 7)) and ((a >> 7) != (sonuc >> 7))
            self.tasma = tasma

        elif opcode == 0x7:
            self.registers[r] = self.registers[x] | self.registers[y]

        elif opcode == 0x8:
            self.registers[r] = self.registers[x] & self.registers[y]

        elif opcode == 0x9:
            self.registers[r] = self.registers[x] ^ self.registers[y]

        elif opcode == 0xA:
            deger = self.registers[r]
            for _ in range(y):
                dusen = deger & 1
                deger = (deger >> 1) | (dusen << 7)
            self.registers[r] = deger

        elif opcode == 0xB:
            if self.registers[r] == self.registers[0]:
                self.pc = xy

        elif opcode == 0x6:
            sonuc, overflow = float8.add(self.registers[x], self.registers[y])
            if overflow:
                self.pc = addr
                self.son_efekt = ""
                return f"FLOAT OVERFLOW at PC={addr:02X}"
            self.registers[r] = sonuc

        else:
            self.pc = addr
            self.son_efekt = ""
            return f"INVALID INSTRUCTION at PC={addr:02X}"

        degisenler = []
        for i in range(16):
            if self.registers[i] != onceki[i]:
                degisenler.append(f"R{i:X}={self.registers[i]:02X}")
        degisenler.extend(ekstra_efekt)
        self.son_efekt = ", ".join(degisenler)

        return None

    def run(self):
        while True:
            sonuc = self.step()
            if sonuc is not None:
                return sonuc

    def disassemble(self, opcode, r, x, y):
        xy = (x << 4) | y
        if opcode == 0x1:
            return f"LOAD R{r:X} <- [{xy:02X}]"
        if opcode == 0x2:
            return f"LOAD R{r:X} <- {xy:02X}"
        if opcode == 0x3:
            return f"STORE [{xy:02X}] <- R{r:X}"
        if opcode == 0x4:
            return f"MOVE R{y:X} <- R{x:X}"
        if opcode == 0x5:
            return f"ADD R{r:X} <- R{x:X} + R{y:X}"
        if opcode == 0x6:
            return f"FADD R{r:X} <- R{x:X} + R{y:X}"
        if opcode == 0x7:
            return f"OR R{r:X} <- R{x:X} | R{y:X}"
        if opcode == 0x8:
            return f"AND R{r:X} <- R{x:X} & R{y:X}"
        if opcode == 0x9:
            return f"XOR R{r:X} <- R{x:X} ^ R{y:X}"
        if opcode == 0xA:
            return f"ROT R{r:X} >> {y}"
        if opcode == 0xB:
            return f"JUMP {xy:02X} if R{r:X} == R0"
        if opcode == 0xC:
            return "HALT"
        if opcode == 0xD:
            return f"LOAD R{r:X} <- [R{y:X}]"
        if opcode == 0xE:
            return f"STORE [R{y:X}] <- R{r:X}"
        if opcode == 0xF:
            if y == 0:
                return f"OUT R{r:X} as hex"
            if y == 1:
                return f"OUT R{r:X} as signed"
            if y == 2:
                return f"OUT R{r:X} as char"
            if y == 3:
                return f"OUT R{r:X} as float"

        return "INVALID"