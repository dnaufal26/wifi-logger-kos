"""Status yang ditampilkan kepada penghuni dan bukti di baliknya."""
from dataclasses import dataclass

OK = "OK"
NO_REPLY = "TIDAK_MERESPONS"
SEND_FAILED = "GAGAL_KIRIM"
ERROR = "ERROR_UKUR"
NO_RESPONSE = {NO_REPLY, SEND_FAILED}

UP_STATES = {"WEB_OK", "NORMAL", "GATEWAY_SILENT", "PARTIAL_PUBLIC", "TCP_REACHABLE"}
DOWN_STATES = {"LOCAL_ACCESS", "UPSTREAM_ACCESS", "LOGIN_POSSIBLE", "DNS_ISSUE", "WEB_ISSUE"}
DNS_FAILURES = {"DNS_FAILED"}


@dataclass(frozen=True)
class Diagnosis:
    title: str
    evidence: str
    action: str


DIAGNOSES = {
    "WEB_OK": Diagnosis(
        "Akses web tersedia",
        "Setidaknya satu situs uji menjawab melalui HTTPS dengan sertifikat yang valid.",
        "Kalau masih bermasalah, coba situs yang sama di HP. Catat situs, lantai, dan perangkat yang terdampak.",
    ),
    "ALTERNATE_ROUTE": Diagnosis(
        "Tes internet memakai jalur lain",
        "Rute melalui gateway kos masih tercatat, tetapi sedikitnya satu target IP publik memakai jalur lain. VPN bisa menyebabkan kondisi ini.",
        "Jika diizinkan, jeda VPN sebentar lalu bandingkan statusnya. Kalau VPN wajib aktif, "
        "bandingkan dengan HP di Wi-Fi kos yang tidak memakai VPN atau data seluler.",
    ),
    "OTHER_NETWORK": Diagnosis(
        "Jalur aktif bukan gateway kos",
        "Rute yang diperiksa belum menunjukkan gateway kos.",
        "Pilih Wi-Fi kos. Jika memakai VPN atau koneksi lain, cek jalur aktif sebelum mengulang tes.",
    ),
    "NO_NETWORK": Diagnosis(
        "Laptop belum punya jalur internet",
        "Laptop belum memiliki rute IPv4 menuju alamat uji publik.",
        "Sambungkan laptop ke Wi-Fi kos dan tunggu beberapa detik. Cek juga koneksi HP di tempat yang sama.",
    ),
    "LOGIN_POSSIBLE": Diagnosis(
        "Wi-Fi mungkin meminta masuk",
        "Tes HTTP dialihkan atau mendapat isi yang berbeda, sementara kedua tes HTTPS belum berhasil.",
        "Buka pengaturan Wi-Fi dan pilih opsi masuk ke jaringan jika muncul. Pastikan halamannya milik jaringan kos.",
    ),
    "DNS_ISSUE": Diagnosis(
        "Alamat situs gagal ditemukan",
        "Kedua nama situs uji gagal diterjemahkan ke IP, sementara salah satu alamat IP publik masih bisa dijangkau.",
        "Coba situs lain dan bandingkan dengan HP di Wi-Fi yang sama. Jika sama-sama gagal, kirim laporan dengan hasil DNS.",
    ),
    "WEB_ISSUE": Diagnosis(
        "Situs uji gagal dibuka",
        "Jalur ke IP publik masih merespons, sementara kedua situs uji belum menjawab sesuai harapan.",
        "Coba dua situs berbeda di browser. Periksa opsi masuk Wi-Fi dan bandingkan dengan HP di jaringan yang sama.",
    ),
    "LOCAL_ACCESS": Diagnosis(
        "Akses ke jaringan kos perlu diperiksa",
        "Router kos dan target publik tidak merespons dari laptop ini.",
        "Coba sambungkan ulang Wi-Fi. Jika HP juga gagal di lokasi yang sama, minta petugas memeriksa daya router atau access point.",
    ),
    "UPSTREAM_ACCESS": Diagnosis(
        "Jalur internet dari kos perlu diperiksa",
        "Router kos menjawab, sementara target IP publik dan kedua situs uji gagal dijangkau.",
        "Cek apakah HP penghuni lain juga gagal. Kirim jam gangguan dan lokasi ke petugas. Minta petugas memeriksa lampu internet sebelum menghubungi ISP.",
    ),
    "PROBE_ERROR": Diagnosis(
        "Hasil belum cukup",
        "Sebagian pemeriksaan belum bisa dijalankan atau hasilnya belum meyakinkan.",
        "Cek laptop tersambung ke Wi-Fi kos, lalu tunggu sampel berikutnya. Catat keluhan jika masalah berlanjut.",
    ),
    "LEGACY_UNCERTAIN": Diagnosis(
        "Catatan lama dengan pemeriksaan terbatas",
        "Sampel ini dibuat sebelum pemeriksaan login dan akses web tersedia.",
        "Cocokkan waktunya dengan keluhan penghuni.",
    ),
    "NORMAL": Diagnosis(
        "Target ping merespons",
        "Sampel lama berhasil mengukur respons gateway dan alamat publik.",
        "Cocokkan waktunya dengan keluhan penghuni.",
    ),
    "GATEWAY_SILENT": Diagnosis(
        "Gateway tidak menjawab ping",
        "Setidaknya satu alamat publik masih merespons.",
        "Cek akses situs dan bandingkan dengan perangkat lain.",
    ),
    "PARTIAL_PUBLIC": Diagnosis(
        "Sebagian target ping merespons",
        "Setidaknya satu alamat publik masih merespons.",
        "Cocokkan waktunya dengan keluhan penghuni.",
    ),
    "TCP_REACHABLE": Diagnosis(
        "Satu jalur TCP merespons",
        "Ping publik gagal, sementara koneksi TCP ke 1.1.1.1:443 berhasil.",
        "Cek akses situs dan bandingkan dengan perangkat lain.",
    ),
    "MIXED": Diagnosis(
        "Gejala berubah selama gangguan",
        "Lebih dari satu pola pemeriksaan muncul selama gangguan.",
        "Bandingkan perangkat dan lantai yang terdampak, lalu teruskan laporan ke petugas.",
    ),
}


def classify_sample(route, router, primary, backup, tcp, portal, web_a, web_b):
    if route in {"ALTERNATE_ROUTE", "OTHER_NETWORK", "NO_NETWORK"}:
        return route
    if route != OK:
        return "PROBE_ERROR"
    if OK in (web_a, web_b):
        return "WEB_OK"
    if "PROBE_ERROR" in (web_a, web_b):
        return "PROBE_ERROR"
    if portal in {"HTTP_REDIRECT", "HTTP_ALTERED"}:
        return "LOGIN_POSSIBLE"
    if OK in (primary, backup, tcp):
        if web_a in DNS_FAILURES and web_b in DNS_FAILURES:
            return "DNS_ISSUE"
        return "WEB_ISSUE"
    if all(result in NO_RESPONSE for result in (primary, backup, tcp)):
        if router == OK:
            return "UPSTREAM_ACCESS"
        if router in NO_RESPONSE:
            return "LOCAL_ACCESS"
    return "PROBE_ERROR"


def display_status(row):
    status = row["status"]
    if status in DIAGNOSES:
        return status
    if row["internet_ping"] is not None and row["router_ping"] is None:
        return "GATEWAY_SILENT"
    return "LEGACY_UNCERTAIN"
