# Fatal Syntax 🎮⚡

**Fatal Syntax** adalah game tarung (fighting game) bertema cyberpunk dan hacker yang dibuat menggunakan **Python** dan **Pygame**. Game ini mendukung mode bermain **Player vs AI** (melawan AI cerdas bernama Syntax Error) maupun mode **Player vs Player** (tarung lokal 2-pemain menggunakan satu keyboard) dalam arena digital futuristik dengan visual beresolusi tinggi, efek partikel debu/glitch, efek audio yang imersif, serta pengaturan resolusi dan audio terintegrasi.

---

## 🚀 Cara Menjalankan Game

### 1. Jalankan Langsung (Rilis Executable)
Jika Anda ingin langsung bermain menggunakan versi kompilasi `.exe` tanpa membuka folder internal build:
* Cukup klik **Shortcut** yang sudah dibuat di folder utama proyek ini. Pintasan tersebut akan langsung menjalankan game di latar belakang tanpa Anda perlu masuk ke direktori `dist/Fatal Syntax/`.

### 2. Jalankan dari Source Code (Python)
Jika ingin memodifikasi atau menjalankannya melalui Python interpreter:
1. Pastikan Anda telah menginstal dependensi:
   ```bash
   pip install pygame pillow
   ```
2. Jalankan berkas utama:
   ```bash
   python main.py
   ```
   * *Catatan: Jika aset visual atau suara belum lengkap di folder `assets/`, program akan otomatis memanggil generator aset (`asset_generator.py`) untuk memproduksi aset game saat pertama kali dijalankan.*

---

## 🎮 Kontrol Game

Game ini dapat dimainkan secara solo melawan AI atau berdua (Local Multiplayer) menggunakan satu keyboard:

### Player 1 (Sisi Kiri Keyboard)
* **Gerakan:**
  * `A` - Bergerak ke Kiri
  * `D` - Bergerak ke Kanan
  * `W` - Melompat (Jump)
  * `S` - Menunduk (Crouch)
* **Serangan:**
  * `J` - Light Attack (Serangan Cepat)
  * `K` - Heavy Attack (Serangan Berat / Shuriken)

### Player 2 (Sisi Kanan Keyboard)
* **Gerakan:**
  * `←` (Panah Kiri) - Bergerak ke Kiri
  * `→` (Panah Kanan) - Bergerak ke Kanan
  * `↑` (Panah Atas) - Melompat (Jump)
  * `↓` (Panah Bawah) - Menunduk (Crouch)
* **Serangan:**
  * `U` - Light Attack (Serangan Cepat)
  * `I` - Heavy Attack (Serangan Berat / Shuriken)

### Kontrol Menu & Sistem
* `ESC` - Membuka Menu Pause (Resume, Restart/Retry, Settings, Main Menu, Exit)
* *Catatan: Tombol keyboard `R` dinonaktifkan dari fungsi restart langsung demi mencegah ketidaksengajaan saat bertarung.*

---

## 🧠 Fitur & Mekanik AI Musuh (Syntax Error)

Kecerdasan buatan (AI) musuh telah diprogram secara reaktif untuk memberikan tantangan yang dinamis namun tetap adil:
* **Penghindaran Proyektil/Serangan Berat:** Bot memiliki waktu reaksi alami manusia (peluang respon per frame 8%). Saat mendeteksi tebasan berat atau shuriken datang, ia akan menunduk dan menahannya hingga shuriken benar-benar melewati badannya.
* **Cooldown Reaksi:** Untuk memastikan game tetap dapat dimenangkan, kemampuan menghindar bot dibatasi dengan *cooldown* selama **5 detik** setelah ia berhasil menunduk.
* **Ranged Zoning:** Bot tidak melakukan spam shuriken terus-menerus, melainkan menyerang secara berkala (rata-rata 1.5 - 2 detik sekali).
* **Anti-Air:** Bot akan melompat secara cerdas untuk mencegat Anda jika Anda terlalu sering menyerang dari udara.

---

## 📁 Struktur Proyek

* `main.py` — Alur game utama, inisialisasi window, dan logika CPU AI.
* `fighter.py` — Definisi kelas petarung (gerakan, serangan, status, hitbox, dan hurtbox).
* `ui.py` — Pengaturan antarmuka pengguna (Menu Utama, Pilihan Karakter, Pause, Pengaturan Audio/Resolusi).
* `stage.py` — Rendering arena pertarungan dan latar belakang paralaks.
* `particles.py` — Sistem efek partikel visual (debu langkah kaki, percikan hit/block).
* `audio.py` — Pengatur volume suara latar (BGM) dan efek suara (SFX).
* `config.py` — Konstanta game (kesehatan, kecepatan, gravitasi, dimensi window).
* `asset_generator.py` — Skrip pembangkit otomatis aset gambar/suara bila berkas hilang.
