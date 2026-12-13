# bil101-vole-simulator

**İstanbul Sağlık ve Teknoloji Üniversitesi — Mühendislik Fakültesi**  
**Bilgisayar Mühendisliği Bölümü | BIL101 Bilgisayar Mühendisliğine Giriş**  
**2026–2027 Güz Dönemi Projesi: Vole Makinesi Simülatörü**

J. Glenn Brookshear (*Computer Science: An Overview*, 12. Global Baskı) Ek C bölümündeki Vole makine dili komutlarına (`1`–`C`) ek olarak `D`, `E` ve `F` komutlarını destekleyen Python simülatörüdür.

---

## Sabit Proje Yapısı ve Ekip Rolleri

Her üye kendi modülünden bireysel olarak sorumludur ve kendi adına commit atar:

| Rol | Sorumlu Üye | Dosyalar | Sorumluluk Kapsamı |
| :--- | :--- | :--- | :--- |
| **Rol A — Bellek ve Yükleyici** | *Ad Soyad* | `memory.py`, `vole.py` | 256 hücreli bellek, hata mesajlarıyla dosya okuma, `--start XY`, çıktı sıralaması (`OUTPUT`, `TRACE`, `FINAL STATE`) ve `1`, `2`, `3`, `D`, `E`, `F` işlem kodları |
| **Rol B — CPU Çekirdeği** | *Ad Soyad* | `cpu.py` | 16 yazmaç (`R0`–`RF`), `PC`/`IR`, getir-çöz-yürüt döngüsü, ters çevirici (disassembler), izleme satırları, `4`, `5`, `7`, `8`, `9`, `A`, `B`, `C` işlem kodları, `INVALID INSTRUCTION` ve 1000 adım sınırı (`STEP LIMIT REACHED`) |
| **Rol C — Kayan Nokta ve Test** | *Ad Soyad* | `float8.py`, `tests/` | 8-bit kayan nokta kodlama/çözme (1 işaret, 3 üs excess-4, 4 mantis), `6` işlem kodu, `FLOAT OVERFLOW`, en az 6 elle hesaplanmış test programı ve otomatik test çalıştırıcı |

---

## Kurulum ve Çalıştırma

Harici kütüphane gerektirmez (standart Python 3).

```bash
python vole.py program.txt [--trace] [--start XY]
