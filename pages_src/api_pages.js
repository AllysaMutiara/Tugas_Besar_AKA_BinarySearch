/* ===== Versi Cloudflare Pages: Python berjalan di browser (Pyodide) =====
   Blok ini menggantikan fungsi api() versi Flask. URL dan isi respons sama,
   tetapi yang menjawab adalah web_api.handle() di Python, bukan server.
   Upload dataset: satu jendela "Ganti dataset" (seret file atau pilih file). */
const PY_FILES = __PY_FILES__;

// ------------------------------------------------------------ status memuat
// Hanya tampil selama Python/dataset dimuat atau bila gagal; setelah siap disembunyikan.
const statusPy = document.createElement("div");
statusPy.className = "pesan";
statusPy.style.cssText = "grid-column: 1 / -1; margin: 0";
statusPy.textContent = "Memuat Python (Pyodide) dan dataset… pertama kali bisa 5–20 detik.";
document.querySelector("main").prepend(statusPy);
function status(teks, error = false) {
  statusPy.hidden = !teks;
  statusPy.className = "pesan" + (error ? " error" : "");
  statusPy.textContent = teks || "";
}

// ------------------------------------------------------------ gaya jendela upload
document.head.insertAdjacentHTML("beforeend", `<style>
  dialog.unggah { width: min(560px, calc(100vw - 32px)); max-width: none; }
  dialog.unggah h3 { display: flex; align-items: center; gap: 10px; }
  .zona-csv { display:flex; flex-direction:column; align-items:center; gap:4px; cursor:pointer; margin: 4px 0 14px;
              border:1.5px dashed var(--garis-kuat); border-radius:16px; padding:34px 16px; text-align:center;
              background:rgb(6 12 30 / .45); color:var(--teks); transition:border-color .15s, box-shadow .15s, background .15s; }
  .zona-csv:hover, .zona-csv.aktif { border:1.5px solid var(--aksen); background:rgb(47 123 255 / .14);
              box-shadow:0 0 0 4px rgb(47 123 255 / .14), 0 0 34px rgb(47 123 255 / .22); }
  .zona-csv.aktif svg.ikon { transform: translateY(-4px) scale(1.06); }
  .zona-csv svg.ikon { width:52px; height:52px; padding:12px; border-radius:16px; margin-bottom:10px; color:#fff;
              background:linear-gradient(135deg, var(--aksen), var(--cyan)); box-shadow:0 0 22px rgb(47 123 255 / .5);
              transition: transform .25s var(--lambat, ease); }
  .zona-csv b { font-size:18px; line-height:26px; font-weight:700; }
  .zona-csv u { color:var(--cyan); text-underline-offset:3px; }
  .zona-csv small { margin-top:6px; color:var(--redup); font-size:12px; }
  .unggah .salah { margin:0 0 14px; padding:9px 14px; border-radius:10px; font-size:13px;
              background:var(--merah-latar); border:1px solid rgb(255 92 122 / .35); color:#ffb3c1; }
  .unggah .info-data { margin:0 0 18px; font-size:12px; line-height:18px; color:var(--redup); }
  .unggah .info-data b { color:var(--teks); font-weight:600; }
  #lapisDrop { position:fixed; inset:12px; z-index:60; display:grid; place-items:center; pointer-events:none;
               border:2px dashed var(--aksen); border-radius:22px; background:rgb(6 11 26 / .78);
               backdrop-filter:blur(4px); opacity:0; transition:opacity .15s; }
  #lapisDrop.tampil { opacity:1; }
  #lapisDrop div { text-align:center; font-size:22px; font-weight:700; }
  #lapisDrop svg.ikon { width:56px; height:56px; padding:12px; margin-bottom:12px; border-radius:16px; color:#fff;
               background:linear-gradient(135deg, var(--aksen), var(--cyan)); box-shadow:0 0 30px rgb(47 123 255 / .6); }
  #lapisDrop span { display:block; margin-top:6px; font-size:14px; font-weight:400; color:var(--redup); }
</style>`);

// ------------------------------------------------------------ jendela upload
const dlg = document.createElement("dialog");
dlg.className = "m3 unggah";
dlg.innerHTML = `
  <h3>${ikon("upload").replace('class="ikon"', 'class="ikon" style="width:22px;height:22px;color:var(--aksen-terang)"')}<span id="unggahJudul">Ganti dataset</span></h3>
  <label class="zona-csv" id="zonaCsv">
    <input type="file" accept=".csv,text/csv" hidden id="pilihCsv">
    ${ikon("upload")}
    <b>Seret file CSV ke sini</b>
    <span>atau <u>klik untuk memilih file</u></span>
    <small>misalnya data_selected.csv atau creditcard.csv · wajib ada kolom Amount<br>file hanya dibaca di browser ini, tidak di-upload ke mana pun</small>
  </label>
  <div class="salah" id="unggahSalah" hidden></div>
  <p class="info-data" id="unggahInfo"></p>
  <div class="aksi"><button class="btn text" id="unggahBatal" type="button">Batal</button></div>`;
document.body.append(dlg);

let selesaiUnggah = null;   // resolver Promise yang sedang menunggu file
let unggahWajib = false;

function tutupUnggah(file) {
  if (!selesaiUnggah) return;
  const f = selesaiUnggah;
  selesaiUnggah = null;
  dlg.close();
  f(file);
}

// Membuka jendela upload. wajib=true: tidak bisa ditutup (belum ada data).
// Mengembalikan File yang dipilih, atau null bila dibatalkan.
function bukaUnggah({ wajib = false, pesanSalah = "" } = {}) {
  unggahWajib = wajib;
  $("unggahJudul").textContent = wajib ? "Pilih dataset" : "Ganti dataset";
  $("unggahBatal").hidden = wajib;
  $("unggahSalah").hidden = !pesanSalah;
  $("unggahSalah").textContent = pesanSalah;
  $("unggahInfo").innerHTML = infoDataset();
  $("zonaCsv").classList.remove("aktif");
  return new Promise((selesai) => {
    selesaiUnggah = selesai;
    if (!dlg.open) dlg.showModal();
  });
}

function terimaFile(file) {
  if (!file) return;
  if (!/\.csv$/i.test(file.name)) {
    $("unggahSalah").hidden = false;
    $("unggahSalah").textContent = `${file.name} bukan file .csv`;
    return;
  }
  tutupUnggah(file);
}

$("pilihCsv").onchange = (e) => { terimaFile(e.target.files[0]); e.target.value = ""; };
$("unggahBatal").onclick = () => tutupUnggah(null);
dlg.addEventListener("cancel", (e) => { e.preventDefault(); if (!unggahWajib) tutupUnggah(null); });
const zona = $("zonaCsv");
zona.addEventListener("dragover", (e) => { e.preventDefault(); zona.classList.add("aktif"); });
zona.addEventListener("dragleave", () => zona.classList.remove("aktif"));
zona.addEventListener("drop", (e) => {
  e.preventDefault(); e.stopPropagation();
  zona.classList.remove("aktif");
  terimaFile(e.dataTransfer.files[0]);
});
// file yang dijatuhkan di luar kotak (tapi di dalam jendela) juga diterima
dlg.addEventListener("dragover", (e) => e.preventDefault());
dlg.addEventListener("drop", (e) => { e.preventDefault(); e.stopPropagation(); terimaFile(e.dataTransfer.files[0]); });

// ------------------------------------------------------------ dataset
let namaDataset = null;
let totalDataset = 0;

function infoDataset() {
  if (!WEB) return "Python sedang dimuat…";
  return `Dataset sekarang: <b>${namaDataset ? esc(namaDataset) : "data.csv (bawaan situs)"}</b>, ` +
    `<b>${totalDataset.toLocaleString("id-ID")}</b> data · Python ${esc(PY.version)}.<br>` +
    "Perubahan data hanya tersimpan di tab ini; pakai “Unduh CSV” untuk menyimpannya.";
}

// data.csv dari situs (hasil build_pages.py). Pages mengembalikan halaman HTML
// untuk file yang tidak ada, jadi jenis isinya ikut dicek.
async function csvDariSitus() {
  try {
    const r = await fetch("data.csv", { cache: "no-store" });
    const jenis = r.headers.get("content-type") || "";
    if (r.ok && !jenis.includes("text/html")) return new Uint8Array(await r.arrayBuffer());
  } catch (_) { /* tidak ada */ }
  return null;
}

function sebabError(e) {
  const baris = e.message.trim().split("\n");
  return baris[baris.length - 1].replace(/^\w+(Error|Exception): /, "").replace(" di /data.csv", "");
}

// Jika situs tidak membawa data.csv, jendela upload langsung dibuka
// (tanpa menunggu Pyodide selesai dimuat).
const csvPertama = csvDariSitus().then(async (isi) => {
  if (isi) return { isi, nama: null };
  const file = await bukaUnggah({ wajib: true });
  return { isi: new Uint8Array(await file.arrayBuffer()), nama: file.name };
});

// ------------------------------------------------------------ Python
let WEB = null;   // modul web_api setelah siap (dipakai handler sinkron)
let PY = null;    // interpreter Pyodide

const siap = (async () => {
  const py = await loadPyodide({ indexURL: new URL("pyodide/", location.href).href });
  PY = py;
  py.FS.mkdirTree("/app/search");
  for (const f of PY_FILES) {
    const r = await fetch("py/" + f, { cache: "no-cache" });   // selalu cek versi terbaru
    if (!r.ok) throw new Error(`Gagal memuat py/${f}`);
    py.FS.writeFile("/app/" + f, await r.text());
  }
  py.runPython("import sys; sys.path.insert(0, '/app')");
  const web = py.pyimport("web_api");

  // Muat CSV; jika file dari pengguna salah, buka lagi jendela upload dengan pesan error.
  let { isi, nama } = await csvPertama;
  for (;;) {
    status("Membaca dan mengurutkan data…");
    await new Promise((r) => setTimeout(r, 30));
    py.FS.writeFile("/data.csv", isi);
    try {
      totalDataset = web.mulai();
      break;
    } catch (e) {
      if (nama === null) throw e;
      const file = await bukaUnggah({ wajib: true, pesanSalah: `${nama} tidak bisa dibaca: ${sebabError(e)}` });
      isi = new Uint8Array(await file.arrayBuffer());
      nama = file.name;
    }
  }
  namaDataset = nama;
  WEB = web;
  status("");
  return web;
})();
siap.catch((e) => status("Gagal memuat: " + e.message, true));

async function api(url, opsi = {}) {
  const web = await siap;
  // beri waktu browser menggambar teks "Mengukur…" sebelum Python sibuk
  await new Promise((r) => setTimeout(r, 30));
  const u = new URL(url, location.href);
  const hasil = JSON.parse(web.handle(
    opsi.method || "GET",
    u.pathname,
    JSON.stringify(Object.fromEntries(u.searchParams)),
    opsi.body ?? null,
  ));
  if (hasil.status >= 400) throw new Error(hasil.isi.error || `HTTP ${hasil.status}`);
  return hasil.isi;
}

// ------------------------------------------------------------ ganti dataset
async function gantiDataset(file) {
  if (!file) return;
  if (!WEB) { snackbar("Python belum siap, tunggu sebentar.", true); return; }
  if (!/\.csv$/i.test(file.name)) { snackbar(`${file.name} bukan file .csv`, true); return; }

  const isiBaru = new Uint8Array(await file.arrayBuffer());
  const isiLama = PY.FS.readFile("/data.csv");
  status(`Membaca ${file.name}…`);
  await new Promise((r) => setTimeout(r, 30));

  PY.FS.writeFile("/data.csv", isiBaru);
  try {
    totalDataset = WEB.mulai();
  } catch (e) {
    PY.FS.writeFile("/data.csv", isiLama);     // kembalikan dataset sebelumnya
    totalDataset = WEB.mulai();
    status("");
    // buka lagi jendela upload dengan pesan error; data lama tetap dipakai
    gantiDataset(await bukaUnggah({ pesanSalah: `${file.name} tidak bisa dibaca: ${sebabError(e)}` }));
    return;
  }
  namaDataset = file.name;
  status("");
  await muatSemua();
  snackbar(`${file.name}: ${totalDataset.toLocaleString("id-ID")} data dimuat`);
}

// tombol "Ganti dataset" di topbar membuka jendela upload
(() => {
  const b = document.createElement("button");
  b.className = "btn tonal";
  b.id = "tombolGanti";
  b.innerHTML = ikon("upload") + "Ganti dataset";
  b.onclick = async () => {
    if (!WEB) { snackbar("Python belum siap, tunggu sebentar.", true); return; }
    gantiDataset(await bukaUnggah());
  };
  $("tombolMuatUlang").before(b);
})();

// Pintasan: file CSV yang dijatuhkan di mana saja pada halaman langsung dimuat
(() => {
  const lapis = document.createElement("div");
  lapis.id = "lapisDrop";
  lapis.innerHTML = `<div>${ikon("upload")}<br>Lepaskan untuk mengganti dataset<span>file CSV hanya dibaca di browser ini</span></div>`;
  document.body.append(lapis);

  const aktif = (e) => WEB && !dlg.open && [...(e.dataTransfer?.types || [])].includes("Files");
  let hitung = 0;
  addEventListener("dragenter", (e) => { if (aktif(e)) { hitung++; lapis.classList.add("tampil"); } });
  addEventListener("dragleave", () => { if (--hitung <= 0) { hitung = 0; lapis.classList.remove("tampil"); } });
  addEventListener("dragover", (e) => { if (aktif(e) || dlg.open) e.preventDefault(); });
  addEventListener("drop", (e) => {
    e.preventDefault();                        // jangan biarkan browser membuka file
    hitung = 0;
    lapis.classList.remove("tampil");
    if (aktif(e)) gantiDataset(e.dataTransfer.files[0]);
  });
})();

// ------------------------------------------------------------ unduh CSV
(() => {
  const b = document.createElement("button");
  b.className = "btn tonal";
  b.innerHTML = ikon("download") + "Unduh CSV";
  // handler sinkron (tanpa await) agar browser tidak memblokir unduhan
  b.onclick = () => {
    if (!WEB) { snackbar("Python belum siap, tunggu sebentar.", true); return; }
    const url = URL.createObjectURL(new Blob([WEB.unduh_csv()], { type: "text/csv" }));
    const a = document.createElement("a");
    a.href = url; a.download = "data_selected.csv";
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  document.querySelector(".halaman .spasi").after(b);
})();
