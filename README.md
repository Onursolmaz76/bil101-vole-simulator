# bil101-vole-simulator

**İstanbul Sağlık ve Teknoloji Üniversitesi — Mühendislik Fakültesi**  
**Bilgisayar Mühendisliği Bölümü | BIL101 Bilgisayar Mühendisliğine Giriş**  
**2026–2027 Güz Dönemi Projesi: Vole Makinesi Simülatörü**

J. Glenn Brookshear (*Computer Science: An Overview*, 12. Global Baskı) Ek C bölümündeki Vole makine dili komutlarına (`1`–`C`) ek olarak `D`, `E` ve `F` komutlarını destekleyen Python simülatörüdür.

---

## Ekip ve Roller

Her üye kendi modülünden bireysel olarak sorumludur ve kendi adına commit atar.

| Rol | Sorumlu Üye | Dosyalar | Sorumluluk Kapsamı |
| :--- | :--- | :--- | :--- |
| **A — Bellek ve Yükleyici** | *Onur Solmaz* | `memory.py`, `vole.py` | 256 hücreli bellek, hata mesajlarıyla dosya okuma, `--start XY`, çıktı sıralaması (`OUTPUT`, `TRACE`, `FINAL STATE`), `1`, `2`, `3`, `D`, `E`, `F` işlem kodları |
| **B — CPU Çekirdeği** | *Emirhan Çağlar Kurt* | `cpu.py` | 16 yazmaç, `PC`/`IR`, getir-çöz-yürüt döngüsü, ters çevirici, izleme satırları, `4`, `5`, `7`, `8`, `9`, `A`, `B`, `C` işlem kodları, `INVALID INSTRUCTION`, `STEP LIMIT REACHED` |
| **C — Kayan Nokta ve Test** | *Ayberkhan Yüksel* | `float8.py`, `tests/` | 8 bitlik kayan nokta kodlama/çözme, `6` işlem kodu, `FLOAT OVERFLOW`, elle hesaplanmış testler, otomatik test çalıştırıcı |

---

## Kurulum ve Çalıştırma

Harici kütüphane gerektirmez (standart Python 3).

```bash
python vole.py program.txt [--trace] [--start XY]
```

| Seçenek | Açıklama |
| :--- | :--- |
| `--trace` | Her adım için adım no, PC, IR, ters çevrilmiş komut ve değişenleri yazdırır |
| `--start XY` | Çalıştırmayı `00` yerine `XY` adresinden başlatır (onaltılık) |

Çıktı sırası: `OUTPUT` → `TRACE` (yalnızca `--trace` ile) → `FINAL STATE`.

---

## Program Dosyası Biçimi

Her satırda bir kayıt: `ADRES: DEĞER ; isteğe bağlı açıklama`

- 4 basamaklı değer iki hücreyi doldurur (komut), 2 basamaklı değer bir hücreyi doldurur (veri).
- Geçersiz satır varsa tüm hatalı satırlar satır numaralarıyla listelenir ve program çalıştırılmaz.

```text
; 5 ile 7'yi toplar, toplamı 80 adresine yazar
00: 2005 ; R0 <- 05
02: 2107 ; R1 <- 07
04: 5201 ; R2 <- R0 + R1
06: 3280 ; [80] <- R2
08: F201 ; R2'yi işaretli onluk yazdır
0A: C000
```

---

## Makine Özeti

- 16 yazmaç (`R0`–`RF`), her biri 1 bayt
- 256 hücreli bellek (`00`–`FF`), her hücre 1 bayt
- `PC` (1 bayt), `IR` (2 bayt); her komut 2 bayt

---

## Desteklenen Komut Kümesi

`1`–`C` arası komutlar Brookshear Ek C'den gelir; **D**, **E** ve **F** komutları bu projeye özeldir:

| İşlem kodu | İşlenen | Ne yapar |
| :-: | :-: | :--- |
| 1 | `RXY` | R yazmacına XY bellek hücresindeki değeri yükle (LOAD) |
| 2 | `RXY` | R yazmacına XY sayısını yükle (LOAD) |
| 3 | `RXY` | R yazmacını XY bellek hücresine kaydet (STORE) |
| 4 | `0RS` | R yazmacını S yazmacına kopyala (MOVE) |
| 5 | `RST` | S + T'yi ikiye tümleyen tam sayılar olarak topla (ADD); sonucu R'ye yaz |
| 6 | `RST` | S + T'yi 8 bitlik kayan noktalı sayılar olarak topla (ADD); sonucu R'ye yaz |
| 7 | `RST` | S ve T'nin OR işlemi, sonuç R'ye |
| 8 | `RST` | S ve T'nin AND işlemi, sonuç R'ye |
| 9 | `RST` | S ve T'nin XOR işlemi, sonuç R'ye |
| A | `R0X` | R yazmacını X kez birer bit sağa döndür (ROTATE) |
| B | `RXY` | R, R0'a eşitse XY adresine atla (JUMP) (B0XY her zaman atlar) |
| C | `000` | DUR (HALT) |
| **D** | **`R0S`** | **R'ye, adresi S yazmacında bulunan bellek hücresindeki değeri yükle (LOAD)** |
| **E** | **`R0S`** | **R'yi, adresi S yazmacında bulunan bellek hücresine kaydet (STORE)** |
| **F** | **`R0X`** | **R yazmacını yazdır (OUTPUT). X=0: iki onaltılık basamak, X=1: işaretli onluk sayı, X=2: ASCII karakter, X=3: kayan noktalı değer** |

---

## Önemli Tasarım Kuralları

- Program ve veri **aynı bellekte** durur; komutlar her adımda bellekten okunur (kendi kendini değiştiren kod çalışır).
- Her adım: (a) `PC`, `PC+1` → `IR`; (b) `PC += 2`; (c) komutu yürüt; atlamada `PC` yerine `XY` yazılır.
- `PC` 1 bayttır ve `FE + 2 = 00` şeklinde sarar.
- Program durduğunda `PC` sıfırlanmaz; son durum durduğu komutun adresini bildirir.
- `C` her zaman durdurur; `0` işlem kodu `INVALID INSTRUCTION at PC=XY` ile durur.
- Tam sayı taşması trace'te bildirilir ama program durmaz.
- Kayan nokta: kesme (yuvarlama yok), normalleştirme; üs > 3 → `FLOAT OVERFLOW`, üs < −4 → 0.
- 1000 adımdan sonra `STEP LIMIT REACHED`.

---

## Dosya Yapısı

```text
memory.py          bellek, yükleyici, dosya okuma
cpu.py             yazmaçlar, komut döngüsü, komutlar, ters çevirici
float8.py          8 bitlik kayan nokta
vole.py            komut satırı, çıktı
tests/
  run_tests.py     otomatik test çalıştırıcı
  *.txt            test programları (; ARGS: --trace / --start XY desteğiyle)
  *.expected       elle hesaplanmış beklenen çıktılar
```

---

## Testler

Tüm testleri otomatik çalıştırmak için:

```bash
python tests/run_tests.py
```

`run_tests.py`, `tests/` klasöründeki 12 test programını (`a1_indirect`–`a3_bad_file`, `b1_loop`–`b5_invalid`, `c1_float`–`c2_float_overflow`, `example`, `example_add`) varsa `; ARGS:` bayraklarıyla çalıştırıp `.expected` dosyalarıyla karşılaştırır. Tüm beklenen çıktılar **elle hesaplanmıştır**.

## Teslim Bağlantıları

- Rapor: *(bağlantı)*
- Ekip videosu: *(bağlantı)*
- Katkı günlüğü: *(bağlantı)*
