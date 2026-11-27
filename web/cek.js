const TIMEOUT_MS = 5000;
const CHECKS = [
  {
    label: "Situs PTS Kost",
    field: document.querySelector("#kost-result"),
    url: "/probe.json",
    matches: (body) => body.service === "pts-kost-connectivity",
  },
  {
    label: "Layanan pembanding",
    field: document.querySelector("#reference-result"),
    url: "https://cloudflare-dns.com/dns-query?name=example.com&type=A",
    headers: { Accept: "application/dns-json" },
    matches: (body) => body.Status === 0 && body.Answer?.some((answer) => answer.type === 1),
  },
];

const STATUS = {
  ok: {
    title: "Akses internet tersedia",
    text: "Kedua layanan menjawab. Jika satu aplikasi atau situs masih sulit dibuka, coba dari perangkat lain pada Wi-Fi yang sama.",
  },
  partial: {
    title: "Sebagian layanan bisa dijangkau",
    text: "Satu pemeriksaan berhasil. Coba situs lain atau cek ulang dari perangkat lain pada Wi-Fi yang sama.",
  },
  failed: {
    title: "Akses internet belum terverifikasi",
    text: "Kedua pemeriksaan gagal. Cek sambungan Wi-Fi dan lihat apakah perangkat meminta masuk ke jaringan. Jika masih gagal, bandingkan dengan HP lain.",
  },
};

const result = document.querySelector("#result");
const title = document.querySelector("#judul-hasil");
const explanation = document.querySelector("#result-text");
const retry = document.querySelector("#retry");
const copy = document.querySelector("#copy");
const copyNote = document.querySelector("#copy-note");
const report = document.querySelector("#report");
const checkedAt = document.querySelector("#checked-at");
const offlineNote = document.querySelector("#offline-note");

async function probe(check) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  const started = performance.now();

  try {
    const response = await fetch(check.url, {
      signal: controller.signal,
      headers: check.headers,
      cache: "no-store",
      credentials: "omit",
      redirect: "error",
      referrerPolicy: "no-referrer",
    });
    if (!response.ok) {
      return { ok: false, text: `Layanan menjawab HTTP ${response.status}` };
    }

    const body = await response.json();
    if (!check.matches(body)) {
      return { ok: false, text: "Respons tidak sesuai" };
    }
    const duration = Math.max(1, Math.round(performance.now() - started));
    return { ok: true, text: `Merespons · ${duration} ms` };
  } catch {
    return { ok: false, text: controller.signal.aborted ? "Waktu tunggu habis" : "Pemeriksaan gagal" };
  } finally {
    clearTimeout(timer);
  }
}

async function runChecks() {
  if (result.dataset.state === "checking") return;
  retry.disabled = true;
  copy.disabled = true;
  report.hidden = true;
  copyNote.hidden = true;
  checkedAt.textContent = "";
  checkedAt.removeAttribute("datetime");
  result.dataset.state = "checking";
  title.textContent = "Sedang memeriksa akses internet";
  explanation.textContent = "Menunggu respons dari dua layanan.";
  for (const check of CHECKS) check.field.textContent = "Memeriksa…";

  const readings = await Promise.all(CHECKS.map(probe));
  const successes = readings.filter((reading) => reading.ok).length;
  const state = successes === CHECKS.length ? "ok" : successes ? "partial" : "failed";
  const { title: summary, text } = STATUS[state];

  const now = new Date();
  const localTime = new Intl.DateTimeFormat("id-ID", {
    dateStyle: "medium",
    timeStyle: "long",
  }).format(now);

  readings.forEach((reading, index) => {
    CHECKS[index].field.textContent = reading.text;
  });
  result.dataset.state = state;
  title.textContent = summary;
  explanation.textContent = text;
  checkedAt.dateTime = now.toISOString();
  checkedAt.textContent = localTime;
  report.value = [
    "Hasil cek internet PTS Kost",
    localTime,
    summary,
    ...readings.map((reading, index) => `${CHECKS[index].label}: ${reading.text}`),
    "Diukur dari browser pada jalur aktif perangkat.",
  ].join("\n");

  retry.disabled = false;
  copy.disabled = false;
}

async function copyReport() {
  try {
    await navigator.clipboard.writeText(report.value);
    copyNote.textContent = "Hasil tersalin. Tambahkan lantai dan gejala sebelum dikirim.";
  } catch {
    report.hidden = false;
    report.focus();
    report.select();
    copyNote.textContent = "Salin teks di bawah, lalu tambahkan lantai dan gejala.";
  }
  copyNote.hidden = false;
}

retry.addEventListener("click", runChecks);
copy.addEventListener("click", copyReport);
window.addEventListener("online", runChecks);
window.addEventListener("offline", runChecks);
runChecks();

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js")
    .then(() => navigator.serviceWorker.ready)
    .then(() => {
      offlineNote.textContent = "Halaman siap dibuka kembali di browser ini saat internet putus.";
    })
    .catch(() => {
      offlineNote.textContent = "Biarkan tab terbuka agar pemeriksaan tetap bisa dijalankan saat koneksi putus.";
    });
}
