/* Kelancaran di semua perangkat: ukuran layar yang tidak ikut bilah alamat, pengukur kartu grafis sebelum halaman dibuka,
   penjaga yang menurunkan beban memakai waktu sungguhan, dan gambar jadi untuk perangkat tanpa kartu grafis yang memadai. */
const sentuh = matchMedia('(pointer: coarse)').matches,
  akar = document.documentElement.classList;
akar.toggle('sentuh', sentuh);
/** Tulis gaya dan teks hanya kalau nilainya berubah. */
const tulis = (e, k, v) => {
    const c = (e._g ??= {});
    if (c[k] === v) return;
    c[k] = v;
    if (k[0] == '-') e.style.setProperty(k, v);
    else e.style[k] = v;
  },
  jeda = (ms = 0) => new Promise((ok) => setTimeout(ok, ms));
/* Layar sentuh: H saat bilah alamat tampak (bagian yang menempel), HL saat bilahnya hilang (kanvas di belakang). */
const layar = (() => {
  let p;
  return () => {
    if (!sentuh) return [innerWidth, innerHeight, innerHeight];
    p ??= ['svh', 'lvh'].map((u) => {
      const e = document.createElement('div');
      e.style.cssText = `position:absolute;top:0;width:0;height:100${u};visibility:hidden;pointer-events:none`;
      document.body.append(e);
      return e;
    });
    return [innerWidth, p[0].offsetHeight || innerHeight, p[1].offsetHeight || innerHeight];
  };
})();
/** Tunggu sampai kartu grafis benar-benar selesai, tanpa menahan halaman. */
const tuntas = async (g, maks = 1500) => {
  if (!g.fenceSync) return;
  const s = g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE, 0),
    a = performance.now();
  g.flush();
  while (g.clientWaitSync(s, 0, 0) == g.TIMEOUT_EXPIRED && performance.now() - a < maks) await jeda();
  g.deleteSync(s);
};
/** Benar kalau perangkat ini tidak kuat menggambar 3D: tidak ada kartu grafis, hanya ditiru prosesor, atau gagal uji kilat (kurang dari 0,2 detik). */
const lemahGL = async () => {
  try {
    const k = document.createElement('canvas');
    k.width = k.height = 1024;
    const g = k.getContext('webgl2');
    if (!g) return true;
    const e = g.getExtension('WEBGL_debug_renderer_info'),
      n = e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : '';
    if (/swiftshader|llvmpipe|softpipe|software|basic render/i.test(n)) return true;
    const P = g.createProgram();
    [
      [g.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'],
      [g.FRAGMENT_SHADER, 'precision highp float;uniform float s;void main(){vec3 v=vec3(gl_FragCoord.xy*.01,s);for(int i=0;i<56;i++)v=abs(v.yzx*1.31-vec3(.7,.4,.9)*dot(v,vec3(.31,.27,.19)))+.001;gl_FragColor=vec4(fract(v),1.);}'],
    ].forEach(([t, s]) => {
      const h = g.createShader(t);
      g.shaderSource(h, s);
      g.compileShader(h);
      g.attachShader(P, h);
    });
    g.linkProgram(P);
    g.useProgram(P);
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
    g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW);
    const a = g.getAttribLocation(P, 'a'),
      u = g.getUniformLocation(P, 's');
    g.enableVertexAttribArray(a);
    g.vertexAttribPointer(a, 2, g.FLOAT, false, 0, 0);
    let t = 1e4;
    for (let i = 0; i < 4; i++) {
      const m = performance.now();
      g.uniform1f(u, i);
      g.drawArrays(g.TRIANGLES, 0, 3);
      await tuntas(g, 400);
      t = Math.min(t, performance.now() - m);
      if (t < 20) break;
    }
    g.getExtension('WEBGL_lose_context')?.loseContext();
    return t > 55;
  } catch {
    return true;
  }
};
/** Waktu satu bingkai, yang tercepat dari beberapa kali. */
const ukurGL = async (g, gambar, n = 5) => {
  let t = 1e4;
  for (let i = 0; i < n; i++) {
    const a = performance.now();
    gambar(i);
    await tuntas(g);
    t = Math.min(t, performance.now() - a);
    if (t > 120) break;
  }
  return t;
};
/** Penjaga: dipanggil tiap bingkai. Kalau separuh bingkai dalam 1,3 detik lebih lama dari 42 ms, turunkan satu tingkat. */
const penjaga = (boleh, turun) => {
  let L = [],
    m = 0,
    lalu = 0,
    tunggu = 0;
  return (n) => {
    const d = n - lalu;
    lalu = n;
    tunggu ||= n + 900;
    if (!boleh() || window.__paksa || d > 2500 || document.hidden) {
      L = [];
      m = 0;
      return;
    }
    if (n < tunggu) return;
    L.push(d);
    m += d;
    if (m < 1300 || L.length < 3) return;
    const t = L.sort((a, b) => a - b)[L.length >> 1];
    L = [];
    m = 0;
    if (t < 42) return;
    tunggu = n + 350;
    turun(t);
  };
};
/** Gambar jadi yang saling larut. kunci(nama) memilih gambarnya; yang berikutnya diambil lebih dulu. */
const bingkaiDiam = (wadah, alamat) => {
  const el = [0, 1].map(() => {
      const i = new Image();
      i.alt = '';
      wadah.append(i);
      return i;
    }),
    ada = {};
  let kini = '',
    k = 0;
  const ambil = (n) => {
    const u = alamat(n);
    return (ada[u] ??= (() => {
      const i = new Image();
      i.src = u;
      return i.decode().then(
        () => u,
        () => '',
      );
    })());
  };
  return {
    ambil,
    ulang: () => (kini = ''),
    kunci(n, lanjut = []) {
      if (n === kini) return;
      kini = n;
      ambil(n).then((u) => {
        if (kini !== n || !u) return;
        k = 1 - k;
        el[k].src = u;
        el[k].className = 'on';
        el[1 - k].className = '';
        lanjut.forEach((q) => q && ambil(q));
      });
    },
  };
};
/** Tekstur bayangan three.js: empat contoh yang dihaluskan, bukan tujuh belas. */
const bayanganRingan = (T) => {
  const K = T.ShaderChunk.shadowmap_pars_fragment,
    a = K.indexOf('shadow = (', K.indexOf('defined( SHADOWMAP_TYPE_PCF )')),
    z = K.indexOf(');', K.indexOf('1.0 / 17.0', a) - 2);
  if (a < 0 || z < a) return;
  T.ShaderChunk.shadowmap_pars_fragment =
    K.slice(0, a) +
    `vec2 tq = shadowCoord.xy * shadowMapSize - 0.5, tf = fract( tq ), tc = ( floor( tq ) + 0.5 ) * texelSize;
     shadow = mix(
       mix( texture2DCompare( shadowMap, tc, shadowCoord.z ), texture2DCompare( shadowMap, tc + vec2( texelSize.x, 0.0 ), shadowCoord.z ), tf.x ),
       mix( texture2DCompare( shadowMap, tc + vec2( 0.0, texelSize.y ), shadowCoord.z ), texture2DCompare( shadowMap, tc + texelSize, shadowCoord.z ), tf.x ), tf.y ` +
    K.slice(z);
};
/** Panel yang isinya berganti saat digulir diberi tinggi isi terpanjangnya, supaya tidak naik turun. isi: daftar teks per elemen. */
const kunciTinggi = (panel, pilihan, isi) => {
  const k = panel.cloneNode(true);
  k.style.cssText = `position:absolute;visibility:hidden;min-height:0;width:${panel.offsetWidth}px;transform:none`;
  panel.parentElement.append(k);
  let t = 0;
  for (const q of isi) {
    pilihan.forEach((s, i) => q[i] !== undefined && (k.querySelector(s).textContent = q[i]));
    t = Math.max(t, k.offsetHeight);
  }
  k.remove();
  panel.style.minHeight = t ? t + 'px' : '';
};
