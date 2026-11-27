# Pencatat gangguan Wi-Fi PTS Kost

Proyek ET4132 untuk penghuni PTS Kost, Cisitu. Situs mengecek akses web dari perangkat penghuni. Pencatat Windows menyediakan riwayat dan pengukuran tambahan untuk tim proyek.

## Cek dari browser

Buka [Cek Wi-Fi PTS Kost](https://wifi-logger-kos.vercel.app) dari HP atau laptop yang tersambung ke Wi-Fi kos. Matikan data seluler sementara di HP. Pemeriksaan otomatis mencoba dua layanan HTTPS. Tombol **Cek ulang** mengulangi pengukuran dan **Salin hasil** menyiapkan ringkasan untuk petugas.

Browser menguji jalur aktif perangkat, sehingga hasil VPN dan data seluler dapat berbeda dari akses Wi-Fi kos langsung. Pemeriksaan web tidak bisa membaca SSID, mengirim ping ke router, atau menentukan penyebab gangguan ISP. Layanan pembanding adalah DNS publik Cloudflare melalui HTTPS. Responsnya menunjukkan keterjangkauan layanan itu dari browser, bukan hasil tes resolver bawaan perangkat.

Buka situs sekali saat internet tersedia. Setelah halaman menyatakan siap dipakai offline, browser dapat menampilkan ulang halaman dan panduan dari cache. Permintaan pengukuran tetap menuju jaringan. Situs tidak menyimpan laporan penghuni ke server.

## Pencatat Windows untuk tim proyek

1. Pasang Python 3.11 atau lebih baru dengan Python Launcher, lalu ekstrak ZIP proyek.
2. Sambungkan laptop ke internet dan klik dua kali **Mulai.cmd**. Aplikasi memasang dependensi pada pemakaian pertama.
3. Sambungkan laptop ke Wi-Fi PTS Kost, lalu buka [dashboard lokal](http://127.0.0.1:8501) di laptop yang sama. Dashboard terbuka otomatis saat aplikasi siap.
4. Selama memantau, biarkan laptop menyala dan jendela terminal terbuka. Tekan **Ctrl+C** untuk berhenti.

Sesudah terpasang, dashboard tetap dapat dibuka saat internet kos putus. Simpan alamat lokal di bookmark. Catat keluhan dari bilah samping untuk mencocokkan jam, lantai, perangkat, gejala, dan dampak. Unduh ringkasan dari tab **Laporan** untuk petugas.

## Cara membaca hasil

| Status | Yang bisa dilakukan |
| --- | --- |
| Akses web tersedia | Coba situs yang bermasalah di HP dengan data seluler dimatikan sementara. |
| Tes internet memakai jalur lain | Cek VPN. Jika VPN wajib aktif, bandingkan dengan HP pada Wi-Fi kos tanpa data seluler dan tanpa VPN. |
| Jalur aktif bukan gateway kos | Cek pilihan Wi-Fi dan VPN. Jika diizinkan, gunakan jalur Wi-Fi kos untuk pengujian. |
| Laptop belum punya jalur internet | Sambungkan kembali laptop dan bandingkan dengan HP. |
| Wi-Fi mungkin meminta masuk | Buka opsi masuk dari pengaturan Wi-Fi jika muncul. Pastikan halaman itu milik jaringan kos. |
| Alamat situs gagal ditemukan | Coba dua situs dan bandingkan dengan HP. Kirim hasil DNS jika masalah muncul di keduanya. |
| Akses ke jaringan kos perlu diperiksa | Sambungkan ulang Wi-Fi. Jika beberapa perangkat gagal di tempat yang sama, hubungi petugas untuk memeriksa router atau access point. |
| Jalur internet dari kos perlu diperiksa | Bandingkan dengan penghuni lain. Minta petugas mengecek lampu WAN/Internet sebelum melapor ke ISP. |
| Pemantauan terjeda | Buka kembali pencatat. Durasi tanpa sampel dihitung terpisah dari gangguan akses. |

## Jalankan dari VS Code

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe mulai.py
```

`mulai.py` membuka dashboard dan pencatat dalam satu langkah. Untuk debugging, `monitor.py` dan `app.py` juga bisa dijalankan di dua terminal. Gunakan `python -m streamlit run app.py --server.address 127.0.0.1` dengan Python dari lingkungan yang sama.

| Berkas | Peran |
| --- | --- |
| `monitor.py` | Cek rute ke IP publik, ping, TCP, dan jadwal pengukuran |
| `web_probes.py` | DNS Windows, probe HTTP untuk indikasi login, dan dua uji HTTPS |
| `diagnostics.py` | Mengubah kombinasi bukti menjadi indikasi dan langkah pemeriksaan |
| `database.py`, `incidents.py` | Simpan sampel di SQLite dan susun riwayat kejadian |
| `app.py` | Status, keluhan, grafik, dan laporan lokal |
| `web/` | Pemeriksaan browser, panduan penghuni, dan cache halaman offline di Vercel |

Gateway bawaan `172.16.10.1`. Untuk pengembangan di jaringan lain, atur `WIFI_LOG_ROUTER` ke gateway IPv4 jaringan uji. Database default ada di `data/wifi_log.db`. Jika memindahkan database versi repo ini, tutup pencatat dahulu dan simpan cadangan. Skema memperbarui kolom probe saat aplikasi dibuka. Saat rute target berbeda karena VPN atau koneksi lain, dashboard tetap menampilkan hasil tes laptop dan respons router bila bisa diukur. Sampel tersebut dipisahkan dari perhitungan gangguan Wi-Fi kos. Data pencatat dan keluhan disimpan di laptop.

## Dasar diagnosis

Satu siklus biasanya dimulai setiap lima detik. Ping digunakan sebagai pengukuran respons IP. Dua pemeriksaan HTTPS menguji akses web dan memeriksa sertifikat. Untuk indikasi login, pencatat meminta isi standar Microsoft Connect Test lewat HTTP dan mencatat perubahan isi atau pengalihan tanpa mengikutinya. Proxy atau penyaringan juga dapat mengubah isi probe. Konfirmasi login melalui pengaturan Wi-Fi.

Riwayat mencatat gangguan akses yang terlihat dari laptop pemantau setelah 60 detik pengamatan beruntun. Pemulihan memerlukan dua sampel yang menunjukkan akses kembali. Jeda antarsampel di atas 15 detik dipisahkan. Hasil dari jaringan lain atau pengukuran bermasalah tidak dimasukkan sebagai gangguan kos. Untuk menentukan penyebab pada router, modem, atau ISP, petugas memerlukan bukti tambahan seperti pembanding perangkat, indikator perangkat, atau tiket ISP.

Lihat [catatan pengujian dan panduan Wireshark](UJI-LAPANGAN.md).
