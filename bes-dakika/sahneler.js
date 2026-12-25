kisi('elnur', { shirt: '#ff5040', pants: '#2c4a7f', hair: ['swoop', '#2a1a14'] });
kisi('resad', { shirt: '#22a0c0', pants: '#4b4b57', hat: ['cap', '#5d6470'], hair: ['short', '#2a1a14'], biyik: '#2a1a14', boy: 1.08 });
kisi('ana', { shirt: '#8d4dff', skirt: '#7b3f5c', dungarees: '#fff1d6', hat: ['yazma', '#f2a6bd', '#b8323c'], boy: 1.05 });
kisi('muhtar', { shirt: '#26304a', collar: '#ffffff', pants: '#26304a', hat: ['fotr', '#3a2a22'], hair: ['short', '#4a2a1c'], biyik: '#2a1a14', boy: 1.12 });

esya('saat', (g) => {
  add(g, tube(2.3, .7), '#e0a030', 0, 0, 0, 90); add(g, tube(2, .8), '#fffaf0', 0, 0, .02, 90);
  for (let i = 0; i < 12; i++) { const a = i * 30 * D; add(g, block(.16, i % 3 ? .3 : .5, .1, { r: .03 }), '#26304a', Math.sin(a) * 1.65, Math.cos(a) * 1.65, .46, 0, 0, -i * 30); }
  for (const s of [-1, 1]) { add(g, ball(.24), '#1b1a20', s * .6, .45, .42); add(g, tube(.24, 1.5), '#e0a030', s * .9, -2.7, 0); add(g, block(.7, .35, 1, { r: .1 }), '#ff5040', s * .9, -3.4, .2); }
  add(g, ball(.35), '#e0a030', 0, 2.5, 0);
});
esya('ibre', (g) => { add(g, block(.16, 1.3, .1, { r: .04 }), '#d02030', 0, .6, .56); });
esya('kol', (g) => { add(g, block(.45, 1.7, .45, { r: .15 }), '#e0a030', 0, 0, 0); });
esya('sakal', (g) => {
  add(g, block(1.5, .7, .4, { r: .18 }), '#2a1a14', 0, -.25, 0); add(g, block(1.3, 1.1, .4, { r: .18 }), '#2a1a14', 0, -.95, .04);
  add(g, block(.95, .9, .38, { r: .18 }), '#2a1a14', 0, -1.7, .06); add(g, block(.5, .7, .34, { r: .16 }), '#2a1a14', 0, -2.3, .06);
  for (const q of [-1, 1]) add(g, block(.24, .75, .3, { r: .1 }), '#2a1a14', q * .66, .15, -.02);
});
esya('kar', (g) => { add(g, ball(.13), '#ffffff'); });
esya('karyer', (g) => { add(g, block(60, .12, 50, { r: .02 }), '#f4f8ff', 0, .06, 0); });
esya('karsapka', (g) => { add(g, block(1.5, .45, 1.5, { r: .2 }), '#ffffff'); });
esya('buhar', (g) => { add(g, ball(.17), '#ffffff'); });

const TEL = { armR: [70, 14, 100] };
function saat(x, y, z, donus, boy = 1) { koy('saat', { x, y, z, boy }); koy('ibre', { x, y, z, rz: -donus, boy }); koy('ibre#2', { x, y, z, rz: -donus / 12 - 150, boy: boy * .75 }); }

plan('meydan', { sesler: (c) => [['ding', c.an('beş')], ['pat', c.an('asla')]] }, (c) => {
  const u = c.t > c.an('asla');
  poz('muhtar', { ...(u ? POSES.point(c.t) : POSES.stand(c.t)), x: -3.2, z: -7, yaw: -16, face: u ? 'yell' : 'focus' });
  kamera({ bak: [-6.2, 4.4, -7], uzak: track(c.k, [[0, 24], [1, 20]]), yon: 10, yukseklik: 5 });
});

plan('sokak', { sesler: (c) => [['pop', c.an('geliyorum')], ['uzgun', c.an('kar')]] }, (c) => {
  const kis = c.t > c.an('kar') - .1;
  poz('resad', { ...POSES.stand(c.t), ...TEL, x: 0, z: 1, face: kis ? 'smile' : 'happy' });
  elde('resad', 'R', 'telefon', { rx: 170, boy: .75 });
  if (c.t > c.an('beş')) balon('resad', 'Gəlirəm, gəlirəm!');
  if (kis) {
    koy('karyer', {}); koy('karsapka', { x: 0, y: 6.1, z: 1 });
    const r = rng(5);
    for (let i = 0; i < 90; i++) { const x = r() * 16 - 8, y = r() * 13, z = r() * 14 - 8; koy('kar#' + i, { x: x + Math.sin(c.t * 2 + i) * .4, y: 13 - (y + c.t * 4) % 13, z }); }
  }
  kamera({ bak: 'resad', uzak: track(c.k, [[0, 11], [1, 14]]), yon: 12, yukseklik: 5 });
});

plan('meydan', { sesler: (c) => [['boing', c.an('saat')]] }, (c) => {
  const k = smooth(c.an('dev') - .2, c.an('saat') + .1, c.t);
  saat(1.6, 3.6 * 1.25 + (1 - k) * 14, -2, c.t * 40, 1.25);
  poz('elnur', { ...(k > .9 ? POSES.cheer(c.t) : { ...POSES.stand(c.t), armL: [20, 40, 70], armR: [20, 40, 70] }), x: -2.2, z: 2, yaw: 12, face: k > .9 ? 'grin' : 'focus' });
  if (k >= 1) puf(c.t - c.an('saat') - .1, { x: 1.6, y: .4, z: -1, boy: 1.5 });
  kamera({ bak: [0, 4.4, 0], uzak: 18.5, yon: -8, yukseklik: 3, sars: k > .95 ? .5 * (1 - smooth(0, .4, c.t - c.an('saat'))) : 0 });
});

plan('meydan', { isik: 'aksam', sesler: (c) => [['ding', c.an('çaya')]] }, (c) => {
  const ic = Math.max(0, Math.sin((c.t - c.an('çaya')) * 3)) * .5;
  koy('sandalye', { x: -1.9, z: -1 }); saat(-1.9, 4.1, -.4, 150, .95);
  koy('masa', { x: 1.2, z: 1.6 }); koy('caydanlik', { x: 2.2, y: 2.44, z: 1.9, boy: .7 });
  koy('kol', { x: .1, y: 3.5, z: .9, rz: -70, rx: 20 }); koy('cay', { x: 1, y: 3.5 + ic, z: 1.4, boy: 1.5 });
  poz('elnur', { ...POSES.shrug(), x: 2.7, z: -4.5, yaw: -30, face: 'shock' });
  if (c.t > c.an('oturdu')) balon('elnur', 'Ay saat?!');
  kamera({ bak: [.3, 4, 0], uzak: track(c.k, [[0, 19.5], [1, 17.5]]), yon: 8, yukseklik: 7 });
});

plan('sokak', { sesler: (c) => [['pop', c.an('herkesi')], ['ding', c.an('önceden')]] }, (c) => {
  poz('elnur', { ...POSES.yell(c.t), x: 0, z: 3, face: c.t > c.an('önceden') ? 'grin' : 'yell2' });
  if (c.t > c.an('herkesi')) balon('elnur', 'Dünən gəlin!');
  kalabalik(c.t, { n: 8, alan: [-5, -6, 5, -3], hal: 'stand', face: 'happy' });
  kamera({ bak: 'elnur', uzak: track(c.k, [[0, 9], [1, 11]]), yon: -18, yukseklik: 13 });
});

plan('meydan', { isik: 'gece', sesler: (c) => [['adim', c.an('gün'), .9], ['uzgun', c.an('geç')]] }, (c) => {
  const z = track(c.t, [[c.an('gün'), -15], [c.an('geldi') + .2, -1]]), dur = c.t > c.an('geldi') + .2, y = dur ? POSES.cheer : (t) => POSES.run(t * 9);
  if (c.t > c.an('gün')) {
  poz('resad', { ...y(c.t), x: -3, z, face: 'happy' }); poz('muhtar', { ...y(c.t + .3), x: 3, z: z - .6, face: 'grin' });
  elde('muhtar', 'R', 'cay', { boy: 1.4, rx: 0 });
  kalabalik(c.t, { n: 8, alan: [-6, Math.max(-15, z - 6), 6, Math.max(-13, z - 4)], hal: 'cheer', face: 'happy' }); }
  poz('elnur', { x: 0, z: 2, lean: dur ? 0 : 8, head: dur ? [0, -25, 0] : [22, 0, 8], armL: [25, 30, 80], armR: [25, 30, 80], face: dur ? 'sideeye' : 'blink' });
  if (dur) balon('resad', 'Tez gəldik?');
  kamera({ bak: [0, 4.3, 0], uzak: 18.5, yon: 0, yukseklik: 9 });
});

plan('sokak', { isik: 'aksam', sesler: (c) => [['pop', c.an('annesine')]] }, (c) => {
  poz('elnur', { ...POSES.stand(c.t), ...TEL, x: 0, z: 0, lean: 5, face: c.t > c.an('beş') ? 'smile' : 'worry' });
  elde('elnur', 'R', 'telefon', { rx: 170, boy: .75 });
  if (c.t > c.an('beş')) balon('elnur', 'Beş dəqiqəyə!');
  kamera({ bak: 'elnur', uzak: track(c.k, [[0, 12], [1, 9]]), yon: -20, yukseklik: 4 });
});

function sakalli(p) { poz('elnur', p); koy('sakal', { x: p.x, y: 4.02, z: p.z + .74 }); }
plan('ev', { ic: true, sesler: (c) => [['pat', c.an('kapıyı')], ['dramatik', c.an('sakalı')]] }, (c) => {
  sakalli({ x: 5.6, z: -6.6, armL: [8, 6, 8], armR: [150 + 10 * Math.sin(c.t * 9), 10, 5], face: 'awkward' });
  kamera({ bak: [5.4, 3.6, -6.6], uzak: track(c.t, [[0, 9], [c.an('sakalı'), 9], [c.s, 12]]), yon: -14, yukseklik: 3 });
});

plan('ev', { ic: true, isik: 'gunduz', sesler: (c) => [['ding', c.an('sıcaktı')], ['supriz', c.sozSonu]] }, (c) => {
  const son = c.t > c.sozSonu;
  koy('masa', { x: 0, z: 3 }); koy('cay', { x: 0, y: 2.44, z: 3.3, boy: 1.5 });
  for (let i = 0; i < 6; i++) { const q = (c.t * .6 + i / 6) % 1; koy('buhar#' + i, { x: Math.sin(q * 6 + i) * .18, y: 3.7 + q * 1.3, z: 3.3, boy: .2 + Math.sin(q * 3.14) * .45 }); }
  poz('ana', { ...POSES.stand(c.t), x: -1.9, z: .2, yaw: 24, armR: son ? [30, 40, 70] : [10, 8, 10], face: son ? 'happy' : 'smile' });
  sakalli({ x: 1.9, z: 0, armL: [8, 6, 8], armR: [8, 6, 8], face: son ? 'shock' : 'blink' });
  if (son) balon('ana', 'Tez gəldin!');
  kamera({ bak: [0, 4, 1], uzak: track(c.k, [[0, 13], [1, 15.5]]), yon: 0, yukseklik: 9 });
});
