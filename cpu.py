class CPU:
    def __init__(self, bellek, start_addr=0):
        self.bellek = bellek               # dışarıdan gelen bellek nesnesi
        self.registers = [0] * 16          # R0'dan RF'ye 16 yazmaç, hepsi 0x00 başlar
        self.pc = start_addr & 0xFF        # başlangıç adresi (1 bayt sınırında: 00-FF)
        self.ir = 0                        # 2 baytlık komut yazmacı (başlangıçta 0)
        self.steps = 0                     # çalıştırılan adım sayacı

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

        if opcode == 0xC:
            self.pc = addr
            return f"HALT at PC={addr:02X}"
        if opcode == 0x0:
            self.pc = addr
            return f"INVALID INSTRUCTION at PC={addr:02X}"
        if opcode == 0x4:
            self.registers[y] = self.registers[x]
        if opcode == 0x7:
            self.registers[r] = self.registers[x] | self.registers[y]
        if opcode == 0x8:
            self.registers[r] = self.registers[x] & self.registers[y]
        if opcode == 0x9:
            self.registers[r] = self.registers[x] ^ self.registers[y]
        if opcode == 0x5:
            self.registers[r] = ( self.registers[x] + self.registers[y] ) & 0xFF


            

        return None
