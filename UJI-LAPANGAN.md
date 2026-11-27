# Pengujian lapangan

## Catatan 27 November 2026

Pada sekitar pukul 16.00 WIB, TShark di adaptor Wi-Fi menangkap ICMP Echo Request ke gateway PTS Kost dan Echo Reply sekitar 1,75 ms kemudian. Pada pemeriksaan rute Windows, tujuan 1.1.1.1 dan 8.8.8.8 memakai rute VPN 0.0.0.0/1 meski default gateway Wi-Fi tetap 172.16.10.1. Hasil ping publik saat itu tidak dapat dijadikan bukti akses internet langsung melalui kos.

Pencatat kini memeriksa rute terpanjang yang cocok dengan masing-masing target publik. Bila rute memakai gateway lain, dashboard meminta penghuni memeriksa sambungan atau VPN. Pemeriksaan tersebut mencakup target IP yang dikonfigurasi. Pada VPN dengan rute per situs, periksa juga jalur untuk server DNS dan situs uji sebelum menyimpulkan.

## Ulangi saat ada keluhan

1. Jalankan pencatat. Buka Wireshark di laptop pemantau dan pilih adaptor Wi-Fi yang dipakai. Rekam selama 10–20 detik. Hindari merekam selama mengisi kredensial atau membuka layanan pribadi.
2. Gunakan filter tampilan `icmp && ip.addr == 172.16.10.1`. Cocokkan request dan reply pada waktu sampel. Balasan membuktikan gateway menjawab ping dari laptop itu.
3. Gunakan `(ip.addr == 1.1.1.1 || ip.addr == 8.8.8.8) && (icmp || tcp.port == 443)` untuk memeriksa probe IP publik. Untuk tes TCP, periksa pasangan SYN dan SYN-ACK. Jika paket tidak terlihat di adaptor Wi-Fi, cek rute dengan `route print -4`.
4. Gunakan `dns.qry.name == "www.gstatic.com" || dns.qry.name == "one.one.one.one"` untuk mencari jawaban DNS. Cache Windows atau DNS terenkripsi dapat membuat transaksi DNS biasa tidak terlihat di tangkapan.
5. Untuk indikasi halaman masuk, cari `http.request.uri == "/connecttest.txt"` lalu periksa respons HTTP dari aliran yang sama. Pengalihan atau isi berubah perlu dikonfirmasi melalui opsi masuk di pengaturan Wi-Fi. Uji pemulihan setelah penghuni masuk melalui halaman resmi.
6. Catat jam, hasil dashboard, dan apakah HP di Wi-Fi yang sama mengalami gejala serupa. Bagikan ringkasan status dan waktu. Simpan file tangkapan secara lokal karena dapat memuat alamat dan lalu lintas perangkat.

Referensi untuk probe HTTP dan filter Wireshark ada di [Microsoft Learn](https://learn.microsoft.com/en-us/windows-server/networking/ncsi/ncsi-overview) dan [Wireshark User’s Guide](https://www.wireshark.org/docs/wsug_html_chunked/).

## Skenario yang perlu dicatat saat pilot

| Skenario | Bukti yang dicari |
| --- | --- |
| Wi-Fi berjalan | Salah satu HTTPS lulus dan situs bisa dibuka di HP |
| Halaman masuk muncul | Probe HTTP dialihkan/diubah, kedua HTTPS gagal, dan pengaturan Wi-Fi menampilkan opsi masuk |
| DNS bermasalah | Kedua nama uji gagal, sementara target IP masih merespons |
| Jalur keluar bermasalah | Gateway menjawab, target publik gagal, dan perangkat pembanding ikut terdampak |
| Laptop tidur atau pencatat berhenti | Dashboard menunjukkan jeda, lalu sampel baru masuk setelah pemantauan dilanjutkan |

Gangguan asli login, DNS, atau ISP memerlukan pengamatan ketika kejadian muncul. Bahan uji buatan hanya memeriksa alur keputusan aplikasi.
## Pemeriksaan setelah VPN dimatikan

Pukul 16.03 WIB, aplikasi menghasilkan status akses web tersedia. Kedua probe HTTPS dan Microsoft Connect Test berhasil. TShark mencatat balasan ping gateway sekitar 2,90 ms, 1.1.1.1 sekitar 10,30 ms, dan 8.8.8.8 sekitar 21,64 ms. Pada adaptor Wi-Fi yang sama, SYN ke 1.1.1.1:443 mendapat SYN-ACK. Hasil ini berlaku untuk satu sampel dari laptop pemantau.
