class Memory:
    def __init__(self):
        # 256 hücreli bellek, başlangıçta hepsi 0
        self.memory = [0] * 256

    def read(self, address):
        # 256 dışına taşarsa başa sararak okur
        return self.memory[address % 256]

    def write(self, address, value):
        # Değer 8 bit (0-255) içine kırpılır ve sararak yazılır
        self.memory[address % 256] = value & 0xFF


def load_program(filename, mem):
    lines = []
    errors = []

    try:
        # Dosyayı satır satır okuyup sondaki \n karakterini atar
        with open(filename, "r", encoding="utf-8") as f:
            for satir in f:
                line = satir.rstrip("\n")
                lines.append(line)
    except OSError as e:
        return [f"Dosya hatasi: {e}"]

    for i, line in enumerate(lines, start=1):
        # ';' sonrası yorumu atar, boş satırı geçer
        clean_line = line.split(";")[0].strip()
        if not clean_line:
            continue
        if ":" not in clean_line:
            errors.append(f"Satir {i}: ':' yok")
            continue

        # İlk ':' noktasından bölüp iki tarafın boşluklarını temizler
        address, command = [p.strip() for p in clean_line.split(":", 1)]
        try:
            # Adres ve komutu hex (16 tabanı) sayıya çevirir
            addr = int(address, 16)
            cmd = int(command, 16)
        except ValueError:
            errors.append(f"Satir {i}: gecersiz hex")
            continue

        if len(address) != 2:
            errors.append(f"Satir {i}: adres 2 hane olmali")
            continue

        if len(command) == 4:
            # 2 baytlık komutu üst ve alt bayt olarak yazar
            mem.write(addr, (cmd >> 8) & 0xFF)
            mem.write(addr + 1, cmd & 0xFF)
        elif len(command) == 2:
            # 1 baytlık veriyi tek hücreye yazar
            mem.write(addr, cmd & 0xFF)
        else:
            errors.append(f"Satir {i}: komut 2 veya 4 hane olmali")

    return errors
