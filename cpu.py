class CPU:
    def __init__(self, mem, start=0):
        self.mem = mem                # dışarıdan gelen bellek nesnesi
        self.registers = [0] * 16     # R0'dan RF'ye 16 yazmaç, hepsi 0x00 başlar
        self.pc = start & 0xFF        # başlangıç adresi (1 bayt sınırında: 00-FF)
        self.ir = 0                   # 2 baytlık komut yazmacı (başlangıçta 0)
        self.steps = 0                # çalıştırılan adım sayacı (1000 sınırı için)

        
