/* Croissant 3D di pembuka: bisa diputar, dipanggang, lalu dibelah. Remahnya ikut jatuh. */
const Croissant = (() => {
  const V3 = THREE.Vector3,
    clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
    lerp = (a, b, t) => a + (b - a) * t,
    ss = (a, b, x) => ((x = clamp((x - a) / (b - a))), x * x * (3 - 2 * x));
  let R,
    scene,
    cam,
    grup,
    kiri,
    kanan,
    remah,
    aktif = false,
    W,
    H,
    U = { matang: { value: 1 } };
  const S = { panggang: 1, belah: 0, x: 0, y: 0, skala: 1, putar: 0, miring: 0, vPutar: 0 },
    X0 = -0.4;
  const TIPE = { u1: Uint8Array, i1: Int8Array, u2: Uint16Array, u4: Uint32Array };
  async function baca(url) {
    const b = await (await fetch(url)).arrayBuffer(),
      n = new DataView(b).getUint32(0, true),
      h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))),
      o = {};
    for (const [k, t, m, z] of h.b) o[k] = new TIPE[t](b, 4 + n + m, z);
    const p = new Float32Array(o.p.length);
    // Blender tegaknya z, three.js tegaknya y; belahannya jadi pusat
    for (let i = 0; i < p.length; i += 3) {
      const v = [0, 1, 2].map((j) => h.lo[j] + (o.p[i + j] / 65535) * (h.hi[j] - h.lo[j]));
      p[i] = v[0] - X0;
      p[i + 1] = v[2];
      p[i + 2] = -v[1];
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    g.setIndex(new THREE.BufferAttribute(o.i, 1));
    if (o.n) {
      const q = new Float32Array(o.n.length);
      for (let i = 0; i < q.length; i += 3) {
        q[i] = o.n[i] / 127;
        q[i + 1] = o.n[i + 2] / 127;
        q[i + 2] = -o.n[i + 1] / 127;
      }
      g.setAttribute('normal', new THREE.BufferAttribute(q, 3));
    } else g.computeVertexNormals();
    if (o.t) g.setAttribute('uv', new THREE.BufferAttribute(o.t, 2, true));
    if (o.c) {
      const c = new Float32Array(o.c.length),
        K = new THREE.Color();
      for (let i = 0; i < c.length; i += 3) {
        K.setRGB(o.c[i] / 255, o.c[i + 1] / 255, o.c[i + 2] / 255).convertSRGBToLinear();
        c[i] = K.r;
        c[i + 1] = K.g;
        c[i + 2] = K.b;
      }
      g.setAttribute('color', new THREE.BufferAttribute(c, 3));
    }
    return g;
  }
  function cermin(g) {
    const c = g.clone(),
      p = c.attributes.position,
      n = c.attributes.normal,
      i = c.index.array.slice();
    for (let k = 0; k < p.count; k++) {
      p.setX(k, -p.getX(k));
      n.setX(k, -n.getX(k));
    }
    for (let k = 0; k < i.length; k += 3) [i[k], i[k + 1]] = [i[k + 1], i[k]];
    c.setIndex(new THREE.BufferAttribute(i, 1));
    return c;
  }
  const gbr = (u, warna) =>
    new Promise((ya, tidak) =>
      new THREE.TextureLoader().load(
        u,
        (t) => {
          t.flipY = false;
          if (warna) t.colorSpace = THREE.SRGBColorSpace;
          t.anisotropy = 8;
          ya(t);
        },
        undefined,
        tidak,
      ),
    );
  /* studio foto kecil: langit-langit hangat dan tiga kotak lampu */
  function studio() {
    const s = new THREE.Scene(),
      kotak = (x, y, z, w, h, c, k) => {
        const m = new THREE.Mesh(
          new THREE.PlaneGeometry(w, h),
          new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 }),
        );
        m.position.set(x, y, z);
        m.lookAt(0, 0, 0);
        s.add(m);
      };
    s.add(new THREE.Mesh(new THREE.SphereGeometry(30, 24, 16), new THREE.MeshBasicMaterial({ color: '#8d7350', side: 1 })));
    kotak(-9, 12, 6, 9, 7, '#fff0d8', 11);
    kotak(13, 5, 7, 6, 10, '#ffe2b8', 4);
    kotak(0, -4, 14, 16, 5, '#ffd9a0', 1.6);
    const p = new THREE.PMREMGenerator(R),
      t = p.fromScene(s, 0.03).texture;
    p.dispose();
    return t;
  }
  function kulit(m) {
    m.onBeforeCompile = (s) => {
      s.uniforms.matang = U.matang;
      s.fragmentShader =
        'uniform float matang;\n' +
        s.fragmentShader.replace(
          '#include <map_fragment>',
          `#include <map_fragment>
        { vec3 a=diffuseColor.rgb; float l=dot(a,vec3(.35,.5,.15)); vec3 emas=pow(a,vec3(1.03,1.06,1.12))*vec3(1.12,1.06,.84);
          vec3 mentah=vec3(.95,.74,.42)*(.74+.55*smoothstep(.02,.42,l));
          float q=smoothstep(0.,1.,matang+(.18-l)*.55*sin(3.1416*clamp(matang,0.,1.)));
          diffuseColor.rgb=mix(mentah,emas,q); }`,
        );
    };
    return m;
  }
  let q = 1.5,
    dp = 1;
  async function siap(kanvas, kecil, maju) {
    R = new THREE.WebGLRenderer({ canvas: kanvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
    R.outputColorSpace = THREE.SRGBColorSpace;
    R.toneMapping = THREE.ACESFilmicToneMapping;
    R.toneMappingExposure = 1.02;
    R.shadowMap.enabled = true;
    R.shadowMap.type = THREE.VSMShadowMap;
    scene = new THREE.Scene();
    cam = new THREE.PerspectiveCamera(24, 1, 1, 200);
    cam.position.set(0, 0, 60);
    scene.environment = studio();
    const l = new THREE.DirectionalLight('#fff0d6', 2.5);
    l.position.set(-16, 26, 34);
    l.castShadow = true;
    l.shadow.mapSize.setScalar(1024);
    Object.assign(l.shadow.camera, { left: -30, right: 30, top: 24, bottom: -24, near: 5, far: 90 });
    l.shadow.radius = 5;
    l.shadow.blurSamples = 9;
    l.shadow.bias = -0.0012;
    l.shadow.normalBias = 0.06;
    scene.add(l);
    const alas = new THREE.Mesh(new THREE.PlaneGeometry(160, 120), new THREE.ShadowMaterial({ color: '#7a3a05', opacity: 0.36 }));
    alas.position.z = -4.2;
    alas.receiveShadow = true;
    scene.add(alas);
    let n = 0;
    const hit = (p) => p.then((x) => (maju(++n / 5), x)),
      k = kecil ? '_k' : '';
    const [a, b, d, w, nm] = await Promise.all(
      [baca('data/kanan.bin'), baca('data/kiri.bin'), baca('data/dalam.bin'), gbr(`img/kulit${k}.webp`, 1), gbr(`img/kulit_n${k}.webp`)].map(hit),
    );
    const m = kulit(
        new THREE.MeshPhysicalMaterial({
          map: w,
          normalMap: nm,
          normalScale: new THREE.Vector2(1.25, 1.25),
          roughness: 0.52,
          clearcoat: 0.22,
          clearcoatRoughness: 0.35,
          envMapIntensity: 0.85,
        }),
      ),
      mi = new THREE.MeshPhysicalMaterial({
        vertexColors: true,
        roughness: 0.62,
        envMapIntensity: 0.95,
        side: 2,
        sheen: 0.3,
        sheenColor: new THREE.Color('#ffdc9a'),
      });
    S.kulit = m;
    grup = new THREE.Group();
    kanan = new THREE.Group();
    kiri = new THREE.Group();
    const mesh = (g, m, ke, bay = true) => {
      const x = new THREE.Mesh(g, m);
      x.castShadow = bay;
      x.receiveShadow = true;
      x.position.y = -2.7;
      ke.add(x);
      return x;
    };
    mesh(a, m, kanan);
    mesh(b, m, kiri);
    S.isi = [mesh(d, mi, kanan, false), mesh(cermin(d), mi, kiri, false)];
    grup.add(kanan, kiri);
    scene.add(grup);
    /* remah: kepingan kulit melengkung */
    const g = new THREE.PlaneGeometry(1, 0.62, 5, 4),
      p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        y = p.getY(i);
      p.setXYZ(i, x * (1 + 0.25 * Math.sin(y * 9)), y * (1 + 0.3 * Math.sin(x * 7)), 0.55 * x * x + 0.3 * y * y);
    }
    g.computeVertexNormals();
    remah = new THREE.InstancedMesh(g, new THREE.MeshPhysicalMaterial({ side: 2, roughness: 0.45, clearcoat: 0.3 }), 130);
    remah.castShadow = true;
    remah.frustumCulled = false;
    remah.data = [];
    const c = new THREE.Color(),
      nol = new THREE.Matrix4().makeScale(0, 0, 0);
    for (let i = 0; i < 130; i++) {
      remah.setMatrixAt(i, nol);
      remah.setColorAt(i, c.set(['#c9761b', '#e7a742', '#a4530e', '#f1c873'][i % 4]));
      remah.data.push({ t: 0, p: new V3(), v: new V3(), r: new THREE.Euler(), w: new V3(), s: 1 });
    }
    scene.add(remah);
    ukur();
    // shader dan kedua keadaan (utuh dan terbelah) disiapkan di balik layar pembuka, lalu diukur waktu satu bingkainya
    S.belah = 1;
    gambar(0);
    await Promise.race([R.compileAsync(scene, cam), jeda(2500)]);
    gambar(0);
    await tuntas(R.getContext());
    S.belah = 0;
    let t = 0;
    for (;;) {
      t = await ukurGL(R.getContext(), () => gambar(0));
      if (window.__paksa || t < 14 || !pelan()) break;
    }
    if (t > 30 && !window.__paksa) {
      buang();
      throw 'kartu grafis terlalu lambat';
    }
    return true;
  }
  let ke = 0;
  /* x, y dalam satuan layar -1..1 */
  function tabur(x, y, n, kuat = 1) {
    const h = Math.tan((cam.fov * Math.PI) / 360) * 60,
      w = h * cam.aspect;
    while (n--) {
      const d = remah.data[ke++ % 130],
        a = Math.random() * 6.283,
        v = (3 + Math.random() * 11) * kuat;
      d.t = 1;
      d.p.set(x * w + Math.cos(a) * 1.6, y * h + Math.sin(a) * 1.1, 4 + Math.random() * 2);
      d.v.set(Math.cos(a) * v, Math.sin(a) * v + 7 * kuat, Math.random() * 9 * kuat);
      d.r.set(a, a * 2, a * 3);
      d.w.set(Math.random() * 12 - 6, Math.random() * 12 - 6, Math.random() * 12 - 6);
      d.s = 0.16 + Math.random() ** 2 * 0.75;
    }
  }
  function ukur() {
    const l = layar();
    W = l[0];
    H = l[2];
    // paling tajam 1,5 kali, dan tidak pernah lebih dari 2,2 juta titik
    dp = Math.min(devicePixelRatio || 1, q, Math.sqrt(2.2e6 / (W * H)));
    R.setPixelRatio(dp);
    R.setSize(W, H, false);
    cam.aspect = W / H;
    cam.updateProjectionMatrix();
  }
  /** Satu tingkat lebih ringan; false kalau sudah yang paling ringan. */
  function pelan() {
    if (dp < 0.75) return false;
    q = Math.max(0.7, dp * 0.76);
    ukur();
    return true;
  }
  function buang() {
    R.dispose();
    R.forceContextLoss();
  }
  const M = new THREE.Matrix4(),
    Q = new THREE.Quaternion(),
    K = new V3();
  function gambar(dt) {
    U.matang.value = S.panggang;
    S.kulit.normalScale.setScalar(lerp(0.55, 1.25, S.panggang));
    const h = Math.tan((cam.fov * Math.PI) / 360) * 60,
      w = h * cam.aspect,
      b = S.belah,
      kemas = ss(0, 1, b);
    grup.position.set(S.x * w, S.y * h, 0);
    grup.scale.setScalar(S.skala * lerp(0.84, 1, ss(0, 0.9, S.panggang)));
    grup.rotation.set(0.95 + S.miring - kemas * 0.62, 0, -0.16 * (1 - kemas));
    grup.rotation.order = 'XZY';
    const sp = S.putar * (1 - kemas);
    grup.rotateY(sp);
    const jauh = b * (cam.aspect < 1 ? 1.4 : 3.2),
      tegak = cam.aspect < 1 ? kemas * 3.1 : 0;
    kanan.position.set(jauh, -tegak * 0.9, 0);
    kiri.position.set(-jauh, tegak * 0.9, 0);
    kanan.rotation.y = kemas * 1.02;
    kiri.rotation.y = -kemas * 1.02;
    kanan.rotation.z = -kemas * 0.1;
    kiri.rotation.z = kemas * 0.1;
    S.isi[0].visible = S.isi[1].visible = b > 0.002;
    for (let i = 0; i < 130; i++) {
      const d = remah.data[i];
      if (d.t <= 0) continue;
      d.v.y -= 42 * dt;
      d.p.addScaledVector(d.v, dt);
      d.r.x += d.w.x * dt;
      d.r.y += d.w.y * dt;
      d.r.z += d.w.z * dt;
      if (d.p.y < -h - 3) d.t = 0;
      remah.setMatrixAt(i, M.compose(d.p, Q.setFromEuler(d.r), K.setScalar(d.t ? d.s : 0)));
    }
    remah.instanceMatrix.needsUpdate = true;
    R.render(scene, cam);
  }
  return { siap, S, tabur, ukur, gambar, pelan, buang, clamp, lerp, ss };
})();
