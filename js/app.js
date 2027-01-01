const $ = (s) => document.querySelector(s),
  { clamp, lerp, ss } = Croissant,
  tenang = matchMedia('(prefers-reduced-motion:reduce)').matches,
  C = Croissant.S;
const el = (t, h, a = {}) => Object.assign(document.createElement(t), { innerHTML: h }, a);
let lebar = innerWidth,
  tinggi = innerHeight,
  kecil = lebar < 860,
  tiga = false;

/* ---------- isi halaman dari data ---------- */
const kartu = ROTI.map((r) => {
  const a = el('article', `<h2>${r.n}</h2><p>${r.d}</p><button class="beli">Masukkan kotak <b>Rp${r.h}.000</b></button>`);
  a.style.cssText = `--t:${r.t};--w:${r.w};color:${r.t}`;
  $('#kartu').append(a);
  a.querySelector('.beli').onclick = () => tambah(r.k, true);
  return a;
});
OVEN.forEach(([j, k]) =>
  $('#gelombang').append(
    el(
      'li',
      `<time>${j}</time><div>${k.map((x) => `<figure><img src="img/atas/${x}.webp" alt="" loading="lazy" width="480" height="480"><figcaption>${ROTI.find((r) => r.k == x).n}</figcaption></figure>`).join('')}</div>`,
    ),
  ),
);
ROTI.forEach((r) =>
  $('#nampan').append(
    el('button', `<img src="img/atas/${r.k}.webp" alt="" loading="lazy" width="480" height="480">${r.n}<small>Rp${r.h}.000</small>`, {
      onclick: () => tambah(r.k),
    }),
  ),
);

/* ---------- kotak isi enam ---------- */
const alas = $('.alas'),
  dus = $('#dus');
let isi = [];
try {
  isi = JSON.parse(localStorage.renyah || '[]')
    .filter((k) => ROTI.some((r) => r.k == k))
    .slice(0, 6);
} catch {}
const slot = [...Array(6)].map((_, i) => {
  const b = el('button', '');
  b.onclick = () => {
    if (!isi[i]) return;
    isi.splice(i, 1);
    susun();
  };
  alas.append(b);
  return b;
});
let tutupT;
function susun(baru = -1) {
  slot.forEach((b, i) => {
    const r = ROTI.find((x) => x.k == isi[i]);
    b.innerHTML = r ? `<img src="img/atas/${r.k}.webp" alt="" class="${i == baru ? 'masuk' : ''}">` : '';
    b.setAttribute('aria-label', r ? `Keluarkan ${r.n}` : `Tempat ${i + 1}, kosong`);
  });
  const n = isi.length,
    h = isi.reduce((a, k) => a + ROTI.find((r) => r.k == k).h, 0);
  $('#isi').textContent = n;
  $('#total').textContent = n ? `${n == 6 ? 'Kotaknya penuh.' : `Masih muat ${6 - n} lagi.`} Totalnya Rp${h}.000.` : 'Kotaknya masih kosong.';
  $('#salin').disabled = !n;
  $('#salin').textContent = 'Salin pesanan';
  clearTimeout(tutupT);
  dus.classList.remove('rapat');
  try {
    localStorage.renyah = JSON.stringify(isi);
  } catch {}
}
function tambah(k, jauh) {
  if (isi.length >= 6) {
    $('#total').textContent = 'Kotaknya sudah penuh. Keluarkan satu dulu, ya.';
    if (jauh) gulir('#kotak');
    return;
  }
  isi.push(k);
  susun(isi.length - 1);
  const t = $('.kot');
  t.classList.remove('loncat');
  void t.offsetWidth;
  t.classList.add('loncat');
}
$('#salin').onclick = async () => {
  const j = {};
  isi.forEach((k) => (j[k] = (j[k] || 0) + 1));
  const s =
    'Pesanan Renyah\n' +
    Object.entries(j)
      .map(([k, n]) => `${n} ${ROTI.find((r) => r.k == k).n}`)
      .join('\n') +
    '\nTotal Rp' +
    isi.reduce((a, k) => a + ROTI.find((r) => r.k == k).h, 0) +
    '.000';
  try {
    await navigator.clipboard.writeText(s);
    $('#salin').textContent = 'Tersalin';
  } catch {
    $('#total').textContent = s.replaceAll('\n', ', ');
  }
  dus.classList.add('rapat');
  tutupT = setTimeout(() => dus.classList.remove('rapat'), 3600);
};
susun();

/* ---------- jam oven, waktu Jakarta ---------- */
function jam() {
  const [h, m] = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Jakarta', hour: '2-digit', minute: '2-digit', hour12: false })
      .format(new Date())
      .split(':')
      .map(Number),
    n = (h % 24) * 60 + m,
    t = OVEN.map(([j]) => +j.slice(0, 2) * 60 + +j.slice(3));
  let i = t.findIndex((x) => x > n),
    s = i < 0 ? t[0] + 1440 - n : t[i] - n;
  if (i < 0) i = 0;
  const w = s < 60 ? `${s} menit` : `${Math.floor(s / 60)} jam${s % 60 ? ` ${s % 60} menit` : ''}`;
  $('#lagi').textContent = `Sekarang ${String(h).padStart(2, '0')}.${String(m).padStart(2, '0')} di Jakarta. Roti berikutnya keluar ${w} lagi.`;
  document.querySelectorAll('#gelombang li').forEach((l, k) => l.classList.toggle('nanti', k == i));
}
jam();
setInterval(jam, 20000);

/* ---------- gambar berurutan ---------- */
const muatGambar = (u) =>
  new Promise((ya) => {
    const g = new Image();
    g.decoding = 'async';
    g.onload = () =>
      g.decode
        ? g.decode().then(
            () => ya(g),
            () => ya(g),
          )
        : ya(g);
    g.onerror = () => ya(null);
    g.src = u;
  });
/* Foto berurutan dalam satu berkas. Yang disimpan berkas kecilnya; yang dibuka jadi gambar hanya yang dekat dengan
   yang sedang dilihat, ditambah beberapa yang jarang-jarang untuk geseran cepat. Kalau semuanya dibuka sekaligus,
   memorinya bisa lebih dari 600 MB dan ponsel menutup halamannya. */
const bukaFoto = (b) =>
  window.createImageBitmap
    ? createImageBitmap(b).catch(() => null)
    : muatGambar(URL.createObjectURL(b)).then((g) => (g && URL.revokeObjectURL(g.src), g));
class Urut {
  constructor(alamat, n, jarang, dekat) {
    this.a = alamat;
    this.n = n;
    this.jarang = jarang;
    this.jauh = dekat;
    this.b = [];
    this.g = [];
    this.antre = new Set();
    this.jalan = false;
    this.di = -99;
  }
  async mulai() {
    if (this.jalan) return;
    this.jalan = true;
    this.henti = new AbortController();
    try {
      const r = (await fetch(this.a, { signal: this.henti.signal })).body.getReader();
      let sisa = new Uint8Array(0),
        isi = null,
        k = 0;
      for (;;) {
        const { done, value } = await r.read();
        if (value) {
          const b = new Uint8Array(sisa.length + value.length);
          b.set(sisa);
          b.set(value, sisa.length);
          sisa = b;
        }
        let o = 0;
        if (!isi && sisa.length > 4) {
          const n = new DataView(sisa.buffer, sisa.byteOffset).getUint32(0, true);
          if (sisa.length >= 4 + n) {
            isi = JSON.parse(new TextDecoder().decode(sisa.subarray(4, 4 + n)));
            o = 4 + n;
          }
        }
        while (isi && k < isi.length && sisa.length - o >= isi[k][1]) {
          const [i, n] = isi[k++];
          this.b[i] = new Blob([sisa.slice(o, o + n)], { type: 'image/webp' });
          o += n;
          if (this.perlu(i)) this.buka(i);
        }
        if (o) sisa = sisa.slice(o);
        if (done) break;
      }
    } catch {
      this.jalan = false;
    }
  }
  selisih(i) {
    const d = Math.abs(i - this.di);
    return this.putar ? Math.min(d, this.n - d) : d;
  }
  perlu(i) {
    return i % this.jarang == 0 || this.selisih(i) <= this.jauh;
  }
  buka(i) {
    if (this.g[i] || !this.b[i] || this.antre.has(i)) return;
    this.antre.add(i);
    bukaFoto(this.b[i]).then((g) => {
      this.antre.delete(i);
      if (!g || !this.jalan || !this.perlu(i)) return g?.close?.();
      this.g[i] = g;
      kotor = true;
    });
  }
  /* pindahkan jendelanya: yang dekat dibuka, yang sudah jauh ditutup */
  geser(i) {
    if (i === this.di) return;
    this.di = i;
    for (let d = 0; d <= this.jauh; d++) for (const s of [1, -1]) this.buka(this.putar ? (((i + d * s) % this.n) + this.n) % this.n : i + d * s);
    for (const k in this.g)
      if (this.g[k] && k % this.jarang && this.selisih(+k) > this.jauh + 3) {
        this.g[k].close?.();
        delete this.g[k];
      }
  }
  lepas() {
    if (!this.jalan) return;
    this.henti?.abort();
    this.g.forEach((g) => g?.close?.());
    this.b = [];
    this.g = [];
    this.antre.clear();
    this.jalan = false;
    this.di = -99;
  }
  dekat(i, putar) {
    this.putar = putar;
    this.geser(i);
    for (let d = 0; d < this.n; d++)
      for (const s of [1, -1]) {
        let k = i + d * s;
        if (putar) k = ((k % this.n) + this.n) % this.n;
        if (this.g[k]) return this.g[k];
      }
  }
}
let kotor = true;
const foto = ROTI.map((r) => new Urut(`data/${r.k}.pak.bin`, FOTO, 10, 3)),
  hp = lebar / tinggi < 0.62,
  jalan = new Urut(`data/${hp ? 'hp' : 'toko'}.pak.bin`, LANGKAH, 16, 4);

/* ---------- glasir: warna berikutnya meleleh turun ---------- */
const kg = $('#glasir'),
  g2 = kg.getContext('2d'),
  kk = $('#kue'),
  k2 = kk.getContext('2d'),
  kj = $('#jalan'),
  j2 = kj.getContext('2d');
let rasio = 1,
  diam = false; // true: croissant dari gambar jadi, bukan 3D langsung
const acak = (n) => {
  const x = Math.sin(n * 127.1) * 43758.5453;
  return x - Math.floor(x);
};
function lelehan(c, warna, p, benih) {
  const L = lebar,
    T = tinggi,
    n = Math.round(clamp(L / 74, 6, 22)),
    lw = L / n,
    dasar = lerp(-T * 0.12, T * 1.12, p),
    pj = Math.sin(clamp(p) * Math.PI) ** 0.8 * T * 0.3;
  c.beginPath();
  c.moveTo(-30, -40);
  c.lineTo(L + 30, -40);
  let x = L;
  c.lineTo(L + 30, dasar);
  c.lineTo(L, dasar);
  for (let i = n - 1; i >= 0; i--) {
    const w = lw * (0.44 + 0.3 * acak(i + benih)),
      d = pj * (0.12 + acak(i * 3 + benih) ** 1.7),
      cx = (i + 0.5) * lw,
      y = dasar + d,
      r = w / 2,
      a = (lw - w) / 2;
    c.bezierCurveTo(x - a * 0.2, dasar - 0, cx + r, dasar - a * 0.3, cx + r, dasar + Math.min(d, a * 1.6));
    c.lineTo(cx + r, Math.max(dasar + Math.min(d, a * 1.6), y - r));
    c.bezierCurveTo(cx + r * 1.12, y + r * 0.75, cx - r * 1.12, y + r * 0.75, cx - r, Math.max(dasar + Math.min(d, a * 1.6), y - r));
    c.lineTo(cx - r, dasar + Math.min(d, a * 1.6));
    c.bezierCurveTo(cx - r, dasar - a * 0.3, x - lw + a * 0.2, dasar, x - lw, dasar);
    x -= lw;
  }
  c.lineTo(-30, dasar);
  c.closePath();
  c.save();
  c.shadowColor = '#3a120a55';
  c.shadowBlur = diam ? 0 : 20 * rasio;
  c.shadowOffsetY = 10 * rasio;
  c.fillStyle = warna;
  c.fill();
  c.restore();
  if (p > 0.01 && p < 0.99) {
    c.save();
    c.clip();
    c.lineWidth = 9;
    c.strokeStyle = '#ffffff4d';
    c.translate(-5, -9);
    c.stroke();
    c.restore();
  }
}
/* remah 2D di panggung roti */
const biji = [];
function semai(x, y, n, w) {
  while (n--) {
    const a = Math.random() * 6.283,
      v = 90 + Math.random() * 420;
    biji.push({
      x,
      y,
      u: Math.cos(a) * v,
      v: Math.sin(a) * v - 260,
      r: a,
      w: Math.random() * 14 - 7,
      s: 3 + Math.random() ** 2 * 15,
      c: w[(Math.random() * w.length) | 0],
      k: Math.random(),
    });
  }
  if (biji.length > 160) biji.splice(0, biji.length - 160);
}
const P = { putar: 0, v: 0, seret: false, i: 0 },
  ptj = $('#petunjuk'),
  tkL = $('#toko .lekat');
function gambarRoti(t, dt) {
  const n = ROTI.length,
    i = clamp(Math.floor(t), 0, n - 1),
    f = clamp(t - i),
    pindah = i < n - 1 ? ss(0.66, 1, f) : 0,
    c = g2;
  c.setTransform(rasio, 0, 0, rasio, 0, 0);
  c.fillStyle = ROTI[i].w;
  c.fillRect(0, 0, lebar, tinggi);
  if (pindah > 0) lelehan(c, ROTI[i + 1].w, pindah, i * 7);
  const k = k2;
  k.setTransform(rasio, 0, 0, rasio, 0, 0);
  k.clearRect(0, 0, lebar, tinggi);
  const datar = tinggi < 520 && lebar > 560,
    sempit = kecil && !datar,
    uk = sempit ? Math.min(lebar * 1.22, tinggi * 0.62) : Math.min(lebar * 0.66, tinggi * 1.16),
    cx = sempit ? lebar / 2 : lebar * 0.665,
    cy = sempit ? tinggi * 0.37 : tinggi * 0.5;
  const taruh = (j, geser, skala, pt) => {
    const im = foto[j].dekat(Math.round((((pt / 6.283) * FOTO) % FOTO) + FOTO) % FOTO, true);
    if (!im) return;
    const w = uk * skala,
      h = (w * im.height) / im.width;
    k.drawImage(im, cx - w / 2, cy - h / 2 + geser, w, h);
  };
  const dasar = P.putar + f * 1.5;
  if (pindah < 1) taruh(i, ss(0.55, 1, pindah) * tinggi * 1.1, 1 - pindah * 0.12, dasar);
  if (pindah > 0.35) {
    const q = clamp((pindah - 0.35) / 0.65),
      b = 1 - (1 - q) ** 3;
    taruh(i + 1, (1 - b) * -tinggi * 0.95, 1, P.putar - (1 - q) * 1.6);
  }
  for (let a = biji.length; a--;) {
    const b = biji[a];
    b.v += 1500 * dt;
    b.x += b.u * dt;
    b.y += b.v * dt;
    b.r += b.w * dt;
    if (b.y > tinggi + 40) {
      biji.splice(a, 1);
      continue;
    }
    k.save();
    k.translate(b.x, b.y);
    k.rotate(b.r);
    k.scale(1, 0.35 + 0.65 * Math.abs(Math.sin(b.r * 1.7 + b.k * 6)));
    k.fillStyle = b.c;
    k.beginPath();
    k.moveTo(-b.s, -b.s * 0.3);
    k.lineTo(-b.s * 0.2, -b.s * (0.5 + b.k * 0.3));
    k.lineTo(b.s, -b.s * 0.1);
    k.lineTo(b.s * 0.5, b.s * 0.5);
    k.lineTo(-b.s * 0.6, b.s * 0.45);
    k.fill();
    k.restore();
  }
  kartu.forEach((a, j) => {
    let o = 0,
      y = 0;
    if (j == i) {
      o = 1 - ss(0.62, 0.74, f) * (i < n - 1);
      y = -ss(0.62, 0.8, f) * 50 * (i < n - 1);
    } else if (j == i + 1) {
      o = ss(0.9, 1, f);
      y = (1 - o) * 60;
    }
    tulis(a, 'opacity', +o.toFixed(3));
    tulis(a, 'visibility', o > 0.02 ? 'visible' : 'hidden');
    tulis(a, 'transform', `translateY(${y.toFixed(1)}px)`);
    tulis(a, 'pointerEvents', o > 0.6 ? 'auto' : 'none');
  });
  const r = pindah > 0.5 ? ROTI[i + 1] : ROTI[i];
  P.i = pindah > 0.5 ? i + 1 : i;
  tulis(ptj, 'color', r.t);
  return pindah > 0.12 ? ROTI[i + 1] : r;
}
/* ---------- jalan masuk toko ---------- */
let langkah = 0;
const kata = [...document.querySelectorAll('#toko p')];
function gambarToko(p) {
  const pan = !hp && lebar / tinggi < 0.9 ? 0.126 * ss(0.62, 0.93, p) : 0; /* di ponsel pandangannya bergeser ke satu nampan */
  /* dua bingkai terdekat dicampur supaya langkahnya halus */
  const tuju = clamp(p / 0.93) * (LANGKAH - 1);
  if (Math.abs(p - tK) > 1e-5) langkah = tuju;
  else langkah += (Math.round(tuju) - langkah) * 0.2;
  if (Math.abs(langkah - Math.round(langkah)) < 0.01) langkah = Math.round(langkah);
  const f = langkah,
    a = Math.floor(f),
    kiri = jalan.dekat(a),
    kanan = jalan.g[a + 1];
  const isi = (im, o) => {
    const s = Math.max(lebar / im.width, tinggi / im.height),
      w = im.width * s,
      h = im.height * s;
    j2.globalAlpha = o;
    j2.drawImage(im, (lebar - w) / 2 - pan * w, (tinggi - h) / 2, w, h);
  };
  if (kiri) {
    j2.setTransform(rasio, 0, 0, rasio, 0, 0);
    isi(kiri, 1);
    if (kanan && jalan.g[a] && f > a) isi(kanan, f - a);
    j2.globalAlpha = 1;
  }
  const s = Math.max(lebar / 16, tinggi / 9);
  const ec = `width:${s * 16}px;height:${s * 9}px;left:${((lebar - s * 16) / 2 - (hp ? 0.126 : pan) * s * 16).toFixed(1)}px;top:${(tinggi - s * 9) / 2}px;visibility:${p > 0.9 ? 'visible' : 'hidden'}`;
  if (etalase._c !== ec) etalase.style.cssText = etalase._c = ec;
  tulis(tkL, '--redup', (1 - ss(0.56, 0.7, p)).toFixed(3));
  [
    [0.02, 0.26],
    [0.36, 0.6],
    [0.8, 1.2],
  ].forEach(([a, b], i) => {
    const o = ss(a, a + 0.06, p) * (1 - ss(b - 0.06, b, p));
    tulis(kata[i], 'opacity', o.toFixed(3));
    tulis(kata[i], 'transform', `translateY(${((1 - o) * 34).toFixed(1)}px)`);
  });
}

/* di depan etalase, rotinya bisa langsung ditunjuk */
const etalase = $('#etalase');
NAMPAN.forEach(([k, x, y]) => {
  const r = ROTI.find((v) => v.k == k),
    b = el('button', `<span>${r.n}</span>`);
  b.setAttribute('aria-label', `Masukkan ${r.n} ke kotak`);
  b.style.cssText = `left:${x}%;top:${y}%`;
  b.onclick = (e) => {
    const penuh = isi.length >= 6;
    tambah(k);
    b.firstChild.textContent = penuh ? 'Kotaknya penuh' : 'Masuk kotak';
    b.classList.add('kena');
    setTimeout(() => {
      b.classList.remove('kena');
      b.firstChild.textContent = r.n;
    }, 1300);
  };
  etalase.append(b);
});

/* ---------- gulir ---------- */
const lenis = tenang || sentuh ? null : new Lenis({ lerp: 0.14, wheelMultiplier: 1 });
function gulir(s) {
  const e = $(s);
  if (lenis) lenis.scrollTo(e, { duration: 1.7 });
  else e.scrollIntoView({ behavior: tenang ? 'auto' : 'smooth' });
}
document.querySelectorAll('a[href^="#"]').forEach(
  (a) =>
    (a.onclick = (e) => {
      e.preventDefault();
      gulir(a.getAttribute('href'));
    }),
);
let kot = {};
const bagian = ['buka', 'lapis', 'roti', 'toko', 'jam', 'kotak'];
function ukur() {
  const w = innerWidth,
    h = $('#roti .lekat').clientHeight || innerHeight;
  if (w == lebar && Math.abs(h - tinggi) < (sentuh ? 180 : 2) && kg.width > 300) {
    bagian.forEach((k) => {
      const r = $('#' + k).getBoundingClientRect();
      kot[k] = [r.top + scrollY, r.height];
    });
    return;
  }
  lebar = w;
  tinggi = h;
  kecil = lebar < 860;
  rasio = Math.min(devicePixelRatio || 1, diam ? 1 : 1.5, Math.sqrt(2e6 / (lebar * tinggi)));
  for (const c of [kg, kk, kj]) {
    c.width = lebar * rasio;
    c.height = tinggi * rasio;
  }
  j2.imageSmoothingQuality = k2.imageSmoothingQuality = 'high';
  if (tiga) Croissant.ukur();
  bagian.forEach((k) => {
    const r = $('#' + k).getBoundingClientRect();
    kot[k] = [r.top + scrollY, r.height];
  });
  kotor = true;
}
new ResizeObserver(ukur).observe(document.body);
addEventListener('resize', ukur);

/* ---------- seret ---------- */
function seret(e, gerak, lepas) {
  let x,
    y,
    id = null;
  e.addEventListener('pointerdown', (v) => {
    id = v.pointerId;
    x = v.clientX;
    y = v.clientY;
    e.setPointerCapture(id);
    gerak(0, 0, v, true);
  });
  e.addEventListener('pointermove', (v) => {
    if (v.pointerId != id) return;
    gerak(v.clientX - x, v.clientY - y, v);
    x = v.clientX;
    y = v.clientY;
  });
  const s = () => {
    id = null;
    lepas();
  };
  e.addEventListener('pointerup', s);
  e.addEventListener('pointercancel', s);
}
let genggam = false,
  sisa = 0;
seret(
  $('#pegang'),
  (dx, dy, v, awal) => {
    genggam = true;
    C.vPutar = dx * 0.6;
    C.putar += dx * 0.008;
    C.miring = clamp(C.miring + dy * 0.004, -0.5, 0.5);
    sisa += awal ? 9 : Math.hypot(dx, dy) * 0.09;
    if (tiga && !diam && sisa >= 1) {
      Croissant.tabur((v.clientX / lebar) * 2 - 1, 1 - (v.clientY / tinggi) * 2, Math.min(9, sisa | 0), awal ? 0.8 : 1);
      sisa %= 1;
    }
  },
  () => (genggam = false),
);
let sisa2 = 0;
seret(
  kk,
  (dx, dy, v, awal) => {
    P.seret = true;
    P.putar += dx * 0.011;
    P.v = dx * 0.66;
    if (Math.abs(dx) > 1) $('#petunjuk').style.opacity = 0;
    sisa2 += awal ? 5 : Math.abs(dx) * 0.1;
    if (sisa2 >= 1) {
      semai(v.clientX, v.clientY, Math.min(6, sisa2 | 0), ROTI[P.i].r);
      sisa2 %= 1;
    }
    kotor = true;
  },
  () => (P.seret = false),
);

/* ---------- bingkai ---------- */
const suE = $('#suhu');
let pgE = $('#panggung');
const lap = [...document.querySelectorAll('#lapis article')],
  kepala = document.documentElement;
let lalu = 0,
  yG = -1,
  pecah = false,
  tT = -1,
  tK = -1,
  warnaKini = '',
  yLalu = 0;
const dasarWarna = (d, t) => {
  if (warnaKini == d + t) return;
  warnaKini = d + t;
  kepala.style.setProperty('--tinta', t);
  kepala.style.setProperty('--dasar', d);
};
function bingkai(w) {
  const dt = Math.min(0.05, (w - lalu) / 1000 || 0.016);
  lalu = w;
  lenis && lenis.raf(w);
  const y = scrollY,
    q = (k) => clamp((y - kot[k][0]) / Math.max(1, kot[k][1] - tinggi));
  document.body.classList.toggle('di-atas', y < tinggi * 0.5);
  const yR = kot.roti[0],
    tampak = y < yR;
  if (tiga && tampak) {
    const a = clamp(y / tinggi),
      l = clamp((y - kot.lapis[0]) / (kot.lapis[1] - tinggi)),
      potrait = lebar / tinggi < 0.9,
      masuk = ss(0, 1, a);
    /* emas di pembuka, jadi adonan mentah, lalu dipanggang sambil digulir */
    C.panggang = 1 - ss(0.5, 1, a) + ss(0.34, 0.6, l) * (a >= 1 ? 1 : 0);
    C.belah = ss(0.72, 0.92, l);
    const hw = Math.tan((24 * Math.PI) / 360) * 60 * (lebar / tinggi),
      pas = Math.min(1.42, (hw * 2 * (potrait ? 1.04 : 0.5)) / 20),
      pas2 = potrait ? pas * 0.98 : Math.min(1.25, (hw * 2 * 0.5) / 20);
    C.skala = lerp(pas, pas2, masuk) * (1 + C.belah * (potrait ? 0.12 : 0.34));
    C.x = lerp(0, potrait ? 0 : 0.36, masuk);
    C.y = lerp(potrait ? (lebar > 600 ? -0.08 : 0.05) : -0.2, potrait ? 0.3 : 0.02, masuk);
    if (!genggam) {
      C.vPutar *= 0.94;
      C.putar += C.vPutar * dt;
      C.miring *= 0.95;
      if (!tenang && !diam) C.putar += dt * 0.12 * (1 - Math.min(1, Math.abs(C.vPutar)));
    }
    if (C.belah > 0.12 && !pecah) {
      pecah = true;
      if (!diam) Croissant.tabur(C.x, C.y, 60, 1.3);
    }
    if (C.belah < 0.02) pecah = false;
    tulis(pgE, 'transform', `translateY(${Math.min(0, yR - tinggi - y).toFixed(1)}px)`);
    if (diam) Jadi.gambar(a, l);
    else if (Math.abs(y - yG) > 0.2 || genggam || !tenang || biji.length) Croissant.gambar(dt);
    yG = y;
    const sh = Math.round(lerp(24, 190, ss(0.34, 0.6, l)));
    if (suE._s !== sh) suE.textContent = suE._s = sh;
    [
      [0.02, 0.3],
      [0.34, 0.66],
      [0.72, 1.3],
    ].forEach(([s, e], i) => {
      const o = ss(s, s + 0.05, l) * (1 - ss(e - 0.05, e, l));
      tulis(lap[i], 'opacity', o.toFixed(3));
      tulis(lap[i], 'transform', `translateY(${((1 - o) * 44).toFixed(1)}px)`);
    });
  }
  let d = ROTI[0].w,
    t = ROTI[0].t;
  if (y > yR - tinggi * 1.6 && y < yR + kot.roti[1]) {
    const T = q('roti') * (ROTI.length - 0.35),
      i = Math.floor(T);
    [i, i + 1, i - 1].forEach((k) => foto[k] && foto[k].mulai());
    foto.forEach((f, k) => Math.abs(k - i) > 2 && f.lepas());
    if (!P.seret && Math.abs(P.v) > 0.02) {
      P.v *= 0.94;
      P.putar += P.v * dt;
      kotor = true;
    }
    if (kotor || biji.length || Math.abs(T - tT) > 1e-4) {
      const r = gambarRoti(T, dt);
      if (y >= yR - 60) {
        d = r.w;
        t = r.t;
      }
      P.warna = r;
      tT = T;
    } else if (P.warna && y >= yR - 60) {
      d = P.warna.w;
      t = P.warna.t;
    }
  }
  const yT = kot.toko[0];
  if (y > yT - tinggi * 4 && y < yT + kot.toko[1] + tinggi * 3) jalan.mulai();
  else jalan.lepas();
  if (y > yT - tinggi && y < yT + kot.toko[1]) {
    const p = q('toko');
    if (kotor || Math.abs(p - tK) > 1e-5 || langkah != Math.round(langkah)) {
      gambarToko(p);
      tK = p;
    }
    if (y > yT - 40) {
      const gelap = p < 0.3 || (p > 0.52 && (hp || p < 0.74));
      d = gelap ? '#fff4d9' : '#5c0f20';
      t = gelap ? '#5c0f20' : '#fff4d9';
    }
  }
  if (y > kot.jam[0] - 40) {
    d = '#5c0f20';
    t = '#ffd873';
  }
  if (y > kot.kotak[0] - 40) {
    d = '#f8b9c4';
    t = '#5c0f20';
  }
  if (y > kot.kotak[0] + kot.kotak[1] - 40) {
    d = '#ffd873';
    t = '#5c0f20';
  }
  if (Math.abs(y - yLalu) > 3) {
    $('header').classList.toggle('pergi', y > yLalu && y > kot.jam[0] - 20);
    yLalu = y;
  }
  dasarWarna(d, t);
  kotor = false;
}
/* ---------- croissant dari gambar jadi, untuk perangkat tanpa kartu grafis yang memadai ----------
   putar: croissant emas dari 24 sudut. bakar: adonan jadi emas. belah: terbuka, susunannya beda di layar tegak (p) dan mendatar (l).
   Letak dan besarnya tetap mengikuti gulir lewat transform, jadi geraknya halus. */
const Jadi = (() => {
  let k, x, P1, B1, B2, akhir, n1;
  return {
    async siap() {
      const o = lebar / tinggi < 0.9 ? 'p' : 'l';
      k = document.createElement('canvas');
      k.width = k.height = 1300;
      x = k.getContext('2d');
      k.id = 'roti3';
      P1 = new Urut('data/putar.pak.bin', 24, 6, 3);
      B1 = new Urut('data/bakar.pak.bin', 12, 3, 6);
      B2 = new Urut(`data/belah-${o}.pak.bin`, 14, 4, 7);
      const w = document.createElement('div');
      w.id = 'panggung2';
      w.append(k);
      pgE.replaceWith(w);
      pgE = w;
      P1.mulai().then(() => (B1.mulai(), B2.mulai()));
      for (let i = 0; i < 300 && !P1.dekat(0, true); i++) await jeda(20);
      if (!P1.dekat(0, true)) throw 'gambar tidak termuat';
    },
    gambar(a, l) {
      let s, i;
      if (C.belah > 0) [s, i] = [B2, Math.round(C.belah * 13)];
      else if (C.panggang < 1 || a > 0.35) [s, i] = [B1, Math.round(C.panggang * 11)];
      else {
        // sebelum adonannya mulai berubah, arahnya dikembalikan ke depan
        const b = a > 0.02 ? 0 : C.putar;
        C.pt = (C.pt ?? 0) + (((((b - (C.pt ?? 0) + Math.PI) % 6.2832) + 6.2832) % 6.2832) - Math.PI) * 0.2;
        [s, i] = [P1, (((Math.round((C.pt / 6.2832) * 24) % 24) + 24) % 24)];
      }
      const im = s.dekat(i, s === P1) || akhir;
      if (im && (im !== akhir || n1 !== i)) {
        x.clearRect(0, 0, 1300, 1300);
        try {
          x.drawImage(im, 0, 0, 1300, 1300);
          akhir = im;
          n1 = i;
        } catch {
          akhir = null;
        }
      }
      // satu gambar memuat 30 satuan dunia; tinggi layar memuat 25,5
      const u = (tinggi / 25.51) * 30 * C.skala;
      tulis(k, 'transform', `translate(${(lebar / 2 + (C.x * lebar) / 2).toFixed(1)}px,${(tinggi / 2 - (C.y * tinggi) / 2).toFixed(1)}px) scale(${(u / 1300).toFixed(4)}) translate(-650px,-650px)`);
    },
  };
})();
const jadiDiam = async () => {
  if (diam) return;
  await Jadi.siap();
  diam = true;
  akar.add('diam');
  kg.width = 1;
  ukur();
};
const jaga = penjaga(
  () => tiga && !diam && scrollY < kot.roti[0],
  (t) => {
    if (t > 90 || !Croissant.pelan()) jadiDiam().then(() => Croissant.buang(), () => {});
  },
);
const putaran = (w) => {
  requestAnimationFrame(putaran);
  jaga(w);
  bingkai(w);
};
(async () => {
  const m = $('#muat');
  ukur();
  try {
    const isi = (p) => m.style.setProperty('--m', p * 100 + '%');
    isi(0.15);
    try {
      if (!window.__paksa && (await lemahGL())) throw 'tanpa kartu grafis yang memadai';
      await Croissant.siap($('#panggung'), kecil || sentuh, isi);
    } catch (e) {
      console.info('Renyah memakai gambar croissant:', e);
      isi(0.6);
      await jadiDiam();
      isi(1);
    }
    tiga = true;
    pgE.addEventListener('webglcontextlost', (e) => {
      e.preventDefault();
      jadiDiam();
    });
  } catch (e) {
    console.warn('croissant tidak tersedia', e);
    const g = await muatGambar('img/cadangan.webp');
    if (g) {
      g.alt = '';
      g.style.cssText = 'position:absolute;z-index:2;left:15%;width:70%;top:50%;transform:translateY(-50%)';
      $('#buka').append(g);
    }
    lap.forEach((a) => (a.style.cssText = 'opacity:1;position:relative;bottom:auto;padding:12vh 0'));
    $('#lapis').style.height = 'auto';
    $('#lapis .lekat').style.cssText = 'position:static;height:auto;padding:0 var(--g)';
  }
  await document.fonts.ready;
  ukur();
  requestAnimationFrame(putaran);
  setTimeout(() => m.classList.add('sudah'), 250);
  setTimeout(() => m.remove(), 1400);
  window.__siap = true;
})();
