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
| **A — Bellek ve Yükleyici** | *Ad Soyad* | `memory.py`, `vole.py` | 256 hücreli bellek, hata mesajlarıyla dosya okuma, `--start XY`, çıktı sıralaması (`OUTPUT`, `TRACE`, `FINAL STATE`), `1`, `2`, `3`, `D`, `E`, `F` işlem kodları |
| **B — CPU Çekirdeği** | *Ad Soyad* | `cpu.py` | 16 yazmaç, `PC`/`IR`, getir-çöz-yürüt döngüsü, ters çevirici, izleme satırları, `4`, `5`, `7`, `8`, `9`, `A`, `B`, `C` işlem kodları, `INVALID INSTRUCTION`, `STEP LIMIT REACHED` |
| **C — Kayan Nokta ve Test** | *Ad Soyad* | `float8.py`, `tests/` | 8 bitlik kayan nokta kodlama/çözme, `6` işlem kodu, `FLOAT OVERFLOW`, elle hesaplanmış testler, otomatik test çalıştırıcı |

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

| Kod | İşlenen | Açıklama |
| :-: | :-: | :--- |
| 1 | `RXY` | R <- bellek[XY] |
| 2 | `RXY` | R <- XY sayısı |
| 3 | `RXY` | bellek[XY] <- R |
| 4 | `0RS` | R yazmacını S'ye kopyala |
| 5 | `RST` | R <- S + T (ikiye tümleyen) |
| 6 | `RST` | R <- S + T (8 bit kayan nokta) |
| 7 | `RST` | R <- S OR T |
| 8 | `RST` | R <- S AND T |
| 9 | `RST` | R <- S XOR T |
| A | `R0X` | R yazmacını X kez sağa döndür |
| B | `RXY` | R == R0 ise XY'ye atla |
| C | `000` | DUR |
| D | `R0S` | R <- bellek[S yazmacındaki adres] |
| E | `R0S` | bellek[S yazmacındaki adres] <- R |
| F | `R0X` | Yazdır (X=0 hex, 1 işaretli onluk, 2 ASCII, 3 kayan nokta) |

---

## Önemli Tasarım Kuralları

- Program ve veri **aynı bellekte** durur; komutlar her adımda bellekten okunur (kendi kendini değiştiren kod çalışır).
- Her adım: (a) `PC`, `PC+1` → `IR`; (b) `PC += 2`; (c) komutu yürüt. Atlamada `PC` yerine `XY` yazılır.
- `PC` 1 bayttır, `FE + 2 = 00`.
- Program durduğunda `PC` sıfırlanmaz; son durum durduğu komutun adresini bildirir.
- `C` her zaman durdurur; `0` işlem kodu `INVALID INSTRUCTION at PC=XY` ile durur.
- Tam sayı taşması trace'te bildirilir ama program durmaz.
- Kayan nokta: kesme (yuvarlama yok), normalleştirme; üs > 3 → `FLOAT OVERFLOW`, üs < −4 → 0.
- 1000 adımdan sonra `STEP LIMIT REACHED`.

---

## Dosya Yapısı

```text
memory.py    bellek, yükleyici, dosya okuma
cpu.py       yazmaçlar, komut döngüsü, komutlar, ters çevirici
float8.py    8 bitlik kayan nokta
vole.py      komut satırı, çıktı
tests/       test programları, elle hesaplanmış beklenen çıktılar, test çalıştırıcı
```

---

## Testler

```bash
python tests/run_tests.py
```

*(Çalıştırıcının gerçek adını yazın.)* Her testin beklenen çıktısı **elle hesaplanmıştır**.

---

## Teslim Bağlantıları

- Rapor: *(bağlantı)*
- Ekip videosu: *(bağlantı)*
- Katkı günlüğü: *(bağlantı)*
