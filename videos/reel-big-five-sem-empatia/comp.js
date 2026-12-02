/* Reel Big Five: borderline e sem empatia. Tudo é função pura do tempo: window.seek(frame). */
(function () {
  const FPS = 24;
  const $ = (id) => document.getElementById(id);
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, u) => a + (b - a) * u;
  const prog = (t, a, b) => (b <= a ? (t >= b ? 1 : 0) : clamp((t - a) / (b - a)));
  const eOut = (u) => 1 - Math.pow(1 - u, 3);
  const eIn = (u) => u * u * u;
  const eInOut = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
  const eBack = (u) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); };
  function spring(t, f = 3.2, z = 0.5) {
    if (t <= 0) return 0;
    const w = 2 * Math.PI * f, wd = w * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + ((z * w) / wd) * Math.sin(wd * t));
  }
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

  // ---------- cores
  const INK = '#141210', CREAM = '#EFE6D6', PAPERW = '#FBF8F1', RED = '#CC0000', AMBER = '#F6B92B';
  const COLD = '#C7D4DD', STEEL = '#2A5878', ICE = '#C6E6FF';

  // ---------- narração e tempo
  const LINES = [
    ['L1', ['Quem diz que borderline não tem empatia', 'nunca viu um borderline derrubar um café no colega.']],
    ['L2', ['Você esbarra na xícara.', 'O café vai na blusa da colega.']],
    ['L3', ['Seu rosto queima.', 'Vergonha e medo sobem juntos.']],
    ['L4', ['No Big Five, esse é o primeiro traço:', 'emoção negativa lá no alto.']],
    ['L5', ['A colega sorri e diz que está tudo bem.', 'Você não acredita.', 'Tem certeza de que agora ela te despreza.']],
    ['L6', ['Segundo traço:', 'confiança baixa nos outros.']],
    ['L7', ['Antes de pensar, você já está limpando.', 'E a mancha aumenta.']],
    ['L8', ['Terceiro traço:', 'pouco tempo entre sentir e agir.']],
    ['P1', 2.5],
    ['L9', ['Agora troca a pessoa,', 'mesma copa, mesma colega.']],
    ['L10', ['Aqui, vergonha e medo quase não sobem.', 'E o que a colega sente não pesa.']],
    ['L11', ['O café cai igual.', 'A colega diz que está tudo bem.', 'Assunto encerrado.']],
    ['P2', 2.4],
    ['L12', ['O que separa as duas pessoas é a emoção', 'e o quanto o outro pesa.']],
    ['L13', ['Nas duas cenas, a blusa continuou manchada.']],
    ['L14', ['Quem perde o sono por uma mancha', 'se importa.']],
    ['L15', ['Manda pra quem você quer que entenda.']],
  ];
  const WPS = 3.35, GAP_S = 0.13, GAP_L = 0.18;
  const A = {}; const WORDS = [];
  const norm = (w) => w.toLowerCase().replace(/[.,:?!]/g, '');
  (function buildTiming() {
    const M = window.TIMING;
    let t = 0.06;
    for (const [id, val] of LINES) {
      if (typeof val === 'number') { A[id] = { s: t, e: t + val }; t += val; continue; }
      val.forEach((sent, i) => {
        const sid = id + '.' + (i + 1);
        const ws = sent.split(' ');
        const weights = ws.map((w) => norm(w).length + 2); const tw = weights.reduce((a, b) => a + b, 0);
        const dur = Math.max(0.5, ws.length / WPS);
        let acc = 0; const arr = [];
        ws.forEach((w, k) => {
          let s, e;
          if (M && M[sid]) { s = M[sid][k][0]; e = M[sid][k][1]; }
          else { s = t + (dur * acc) / tw; acc += weights[k]; e = t + (dur * acc) / tw; }
          const o = { w, s, e, sid, k }; arr.push(o); WORDS.push(o);
        });
        A[sid] = { s: arr[0].s, e: arr[arr.length - 1].e, words: arr };
        t = A[sid].e + (i < val.length - 1 ? GAP_S : GAP_L);
      });
      A[id] = { s: A[id + '.1'].s, e: A[id + '.' + val.length].e };
    }
    if (M) {
      A.P1 = { s: A.L8.e + 0.2, e: M.VIR[0] };
      A.P2 = { s: A.L11.e + 0.2, e: A.L12.s - 0.05 };
    }
  })();
  const END = A.L15.e + 1.15;
  const wt = (sid, word, nth = 0) => { const c = A[sid].words.filter((o) => norm(o.w) === norm(word)); return (c[nth] || c[0] || A[sid].words[0]).s; };

  // ---------- cenas
  const S = {};
  const M = window.TIMING;
  S.hook = [0, M.HOOK];
  S.f1 = [S.hook[1], A['L2.2'].s - 0.05];
  S.f2 = [S.f1[1], A.L3.s - 0.05];
  S.f3 = [S.f2[1], A.L4.s - 0.05];
  S.c1 = [S.f3[1], A.L5.s - 0.05];
  S.f4 = [S.c1[1], A['L5.2'].s - 0.05];
  S.f5 = [S.f4[1], A.L6.s - 0.05];
  S.c2 = [S.f5[1], A.L7.s - 0.05];
  S.f6 = [S.c2[1], A.L8.s - 0.05];
  S.c3 = [S.f6[1], A.P1.s];
  S.f7 = [A.P1.s, A.P1.e];
  S.fb = [M.VIR[0], M.VIR[0] + M.VIR[1]];
  S.f9 = [S.fb[1], A['L10.1'].s + 0.5 * (A['L10.1'].e - A['L10.1'].s)];
  S.c4 = [S.f9[1], A.L11.s - 0.05];
  S.f10 = [S.c4[1], A['L11.2'].s - 0.05];
  S.f11 = [S.f10[1], A['L11.3'].s - 0.05];
  S.f12 = [S.f11[1], A.P2.s];
  S.f13 = [A.P2.s, A.P2.e];
  S.f14 = [A.P2.e, A.L13.s - 0.05];
  S.f15 = [S.f14[1], A.L14.s - 0.05];
  S.f16 = [S.f15[1], A.L15.s - 0.05];
  S.t2 = [S.f16[1], END];
  const ORDER = Object.keys(S);
  const sceneAt = (t) => { for (const k of ORDER) if (t >= S[k][0] && t < S[k][1]) return k; return ORDER[ORDER.length - 1]; };

  // filmagem: clipe, tempo de origem em função do progresso u e da duração d, e zoom
  const FOOT = {
    hook: { clip: 'h', map: (u, d) => Math.max(0, u * d - 1 / 24), z: [1.0, 1.06] },
    fb: { clip: 'h', map: (u, d) => Math.min(M.HOOK + u * d - 1 / 24, 8.0), z: [1.03, 1.08] },
    f1: { clip: 'a', map: (u, d) => { const end = 2.56, st = Math.max(0, end - d), hold = d - (end - st), tt = u * d; return tt < hold ? st : st + (tt - hold); }, z: [1.07, 1.0] },
    f2: { clip: 'a', map: (u, d) => Math.min(2.67 + u * d, 5.5), z: [1.0, 1.06] },
    f3: { clip: 'a', map: (u, d) => Math.min(5.6 + u * d, 9.9), z: [1.0, 1.06] },
    f4: { clip: 'a', map: (u, d) => { const r = Math.min(1, 2.3 / d); return 5.5 - (1 - u) * d * r; }, z: [1.05, 1.13] },
    f5: { clip: 'a', map: (u, d) => { const r = Math.min(1, 3.2 / d); return 10.08 + u * d * r; }, z: [1.0, 1.06] },
    f6: { clip: 'a', map: (u, d) => { const r = Math.min(1, 3.3 / d); return 13.4 + u * d * r; }, z: [1.06, 1.0] },
    f7: { clip: 'a', map: (u, d) => Math.min(16.8 + u * d, 19.95), z: [1.0, 1.08] },
    f8: { clip: 'c', map: (u) => 0.5 + u * 2.9, z: [1.0, 1.04] },
    f9: { clip: 'c', map: (u, d) => Math.min(3.6 + u * d, 7.6), z: [1.0, 1.04] },
    f10: { clip: 'c', map: (u, d) => Math.min(9.0 + u * d, 10.7), z: [1.0, 1.05] },
    f11: { clip: 'c', map: (u, d) => Math.min(11.0 + u * d, 15.0), z: [1.05, 1.0] },
    f12: { clip: 'c', map: (u, d) => Math.min(15.2 + u * d, 16.6), z: [1.0, 1.04] },
    f13: { clip: 'c', map: (u, d) => Math.min(16.8 + u * d, 19.95), z: [1.0, 1.07] },
    f14: { clip: 'b', map: (u, d) => Math.min(0.2 + u * d, 7.5), z: [1.0, 1.0] },
    f15: { clip: 'b', map: (u, d) => Math.min(8.1 + u * d, 12.2), z: [1.0, 1.05] },
    f16: { clip: 'b', map: (u, d) => Math.min(14.4 + u * d, 19.95), z: [1.0, 1.0] },
  };
  const R1 = { label: 'EMOÇÃO<br>NEGATIVA', to: 1, val: 'ALTA' };
  const R2 = { label: 'CONFIANÇA<br>NOS OUTROS', to: 0, val: 'BAIXA' };
  const R3 = { label: 'PENSAR<br>ANTES DE AGIR', to: 0, val: 'POUCO' };
  const COL = {
    c1: { theme: 'warm', clip: 'a', src: [8.6, 9.9], rot: -3, tag: 'TRAÇO 1', eyebrow: 'BIG FIVE: OS CINCO TRAÇOS DA PERSONALIDADE',
      rows: [{ ...R1, at: wt('L4.2', 'negativa') }] },
    c2: { theme: 'warm', clip: 'a', src: [12.3, 13.3], rot: 2.5, tag: 'TRAÇO 2', eyebrow: 'BIG FIVE NO BORDERLINE',
      rows: [{ ...R1, set: true }, { ...R2, at: wt('L6.2', 'baixa') }] },
    c3: { theme: 'warm', clip: 'a', src: [15.3, 16.6], rot: -2, tag: 'TRAÇO 3', eyebrow: 'BIG FIVE NO BORDERLINE', foot: 'Médias de grupo. Fontes na legenda.',
      rows: [{ ...R1, set: true }, { ...R2, set: true }, { ...R3, at: wt('L8.2', 'pouco') }] },
    c4: { theme: 'cold', clip: 'c', src: [5.4, 7.0], rot: 3, tag: 'PESSOA FRIA', eyebrow: 'BIG FIVE NESTE PERSONAGEM', foot: 'Personagem ilustrativo. A raiva pode aparecer.',
      focus: [0.62, 0.42, 1.35],
      rows: [{ label: 'EMOÇÃO<br>NEGATIVA', to: 0, val: 'BAIXA', at: wt('L10.1', 'quase') },
        { label: 'SE IMPORTAR<br>COM O OUTRO', to: 0, val: 'BAIXO', at: wt('L10.2', 'sente') },
        { ...R3, late: S.c4[1] - 1.0 }] },
  };

  // ---------- imagens
  let pending = [];
  function setImg(el, clip, src) {
    const n = clamp(Math.round(src * 24) + 1, 1, clip === 'h' ? 193 : 481);
    const url = 'frames/' + clip + '/' + String(n).padStart(4, '0') + '.jpg';
    if (el.dataset.u !== url) { el.dataset.u = url; el.src = url; pending.push(el.decode().catch(() => {})); }
  }
  // textura de papel determinística
  (function grain() {
    const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const d = x.createImageData(256, 256);
    let s = 1234567; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    for (let i = 0; i < d.data.length; i += 4) { const v = 218 + Math.floor(rnd() * 37); d.data[i] = v; d.data[i + 1] = v - 2; d.data[i + 2] = v - 6; d.data[i + 3] = 255; }
    x.putImageData(d, 0, 0); $('grain').style.backgroundImage = 'url(' + c.toDataURL() + ')';
  })();

  function placePhoto(wrap, img, r, border, rot, scale, focus) {
    wrap.hidden = false;
    wrap.style.width = r.w + 'px'; wrap.style.height = r.h + 'px';
    wrap.style.transform = `translate(${r.x}px,${r.y}px) rotate(${rot}deg) scale(${scale})`;
    const iw = r.w - 2 * border, ih = r.h - 2 * border;
    const f = focus || [0.5, 0.5, 1];
    // cobre a área interna mantendo 9:16, com foco e ampliação
    const base = Math.max(iw / 1080, ih / 1920) * f[2];
    const w = 1080 * base, h = 1920 * base;
    const left = clamp(iw / 2 - f[0] * w, iw - w, 0), top = clamp(ih / 2 - f[1] * h, ih - h, 0);
    img.style.left = border + left + 'px'; img.style.top = border + top + 'px'; img.style.width = w + 'px'; img.style.height = h + 'px';
    img.style.clipPath = `inset(${-top}px ${w - iw + left}px ${h - ih + top}px ${-left}px)`;
    const dots = wrap.querySelector('.dots');
    dots.style.left = border + 'px'; dots.style.top = border + 'px'; dots.style.width = iw + 'px'; dots.style.height = ih + 'px';
  }

  // ---------- peças de texto
  const strip = (txt, o) => {
    // tira de papel com texto: o = {x,y,size,bg,color,font,rot,scale,op,pad,ls,origin}
    const font = o.font || 'Bowlby';
    if (o.fit) o.size = fit(txt.replace(/<[^>]+>/g, ''), font, o.weight, o.fit - (o.ls || 0) * txt.length, o.size);
    return `<div class="abs nowrap" style="left:${o.x}px;top:${o.y}px;transform:translate(${o.ax || '-50%'},0) rotate(${o.rot || 0}deg) scale(${o.scale == null ? 1 : o.scale});transform-origin:${o.origin || '50% 50%'};opacity:${o.op == null ? 1 : o.op};` +
      `background:${o.bg || 'transparent'};color:${o.color || INK};font-family:'${font}';font-weight:${o.weight || (font === 'Mont' ? 900 : 400)};font-size:${o.size}px;line-height:1;letter-spacing:${o.ls || 0}px;` +
      `padding:${o.pad || '0'};${o.shadow ? 'text-shadow:' + o.shadow + ';' : ''}${o.box ? 'box-shadow:' + o.box + ';' : ''}">${txt}</div>`;
  };
  const _mc = document.createElement('canvas').getContext('2d');
  const tw100 = (txt, font, weight) => { _mc.font = `${weight || (font === 'Mont' ? 900 : 400)} 100px '${font || 'Bowlby'}'`; return _mc.measureText(txt).width; };
  const fit = (txt, font, weight, maxW, maxSize) => Math.min(maxSize, Math.floor((100 * maxW) / tw100(txt, font, weight)));
  const SH = '0 4px 18px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.6)';
  const BOX = '0 10px 24px rgba(30,20,10,.28)';
  const pop = (t, at, d = 0.2) => { const u = prog(t, at, at + d); return { op: u <= 0 ? 0 : 1, scale: u <= 0 ? 0.7 : lerp(0.7, 1, eBack(u)) }; };
  const rise = (t, at, d = 0.26) => { const u = eOut(prog(t, at, at + d)); return { op: u, dy: lerp(46, 0, u) }; };

  // ---------- painel de barras
  function card(c, t, s, y, theme) {
    const warm = theme === 'warm';
    const dotC = warm ? RED : STEEL, track = warm ? '#DDD5C8' : '#C4CFD8';
    const n = c.rows.length, rowH = 100, h = 44 + rowH * n;
    const inU = eOut(prog(t, s + 0.3, s + 0.72));
    const float = Math.sin((t - s) * 1.1) * 3;
    const zoom = lerp(1.0, 1.02, prog(t, s, s + 4.5));
    let rows = '';
    c.rows.forEach((r, i) => {
      let pos = r.to, vOp = 1, vSc = 1, rowOp = 1, pulse = 0;
      if (r.at != null) {
        pos = lerp(0.5, r.to, spring(t - r.at, 2.4, 0.55));
        const u = prog(t, r.at + 0.22, r.at + 0.4); vOp = u <= 0 ? 0 : 1; vSc = u <= 0 ? 0.6 : lerp(0.6, 1, eBack(u));
        pulse = Math.max(0, 1 - Math.abs(t - (r.at + 0.25)) / 0.35);
      } else if (r.late != null) { rowOp = prog(t, r.late, r.late + 0.25) * 0.6; }
      else { rowOp = 0.82; }
      const ty = 22 + i * rowH;
      rows += `<div class="abs" style="left:0;top:${ty}px;width:880px;height:${rowH}px;opacity:${rowOp};">` +
        (pulse > 0 ? `<div class="abs" style="left:14px;top:4px;width:852px;height:${rowH - 8}px;border-radius:16px;background:${warm ? 'rgba(204,0,0,' : 'rgba(42,88,120,'}${0.12 * pulse});"></div>` : '') +
        `<div class="abs" style="left:34px;top:${(rowH - 70) / 2}px;width:336px;font:900 33px/1.07 'Mont';letter-spacing:.2px;color:${INK}">${r.label}</div>` +
        `<div class="abs" style="left:376px;top:${rowH / 2 - 5}px;width:314px;height:10px;border-radius:5px;background:${track}"></div>` +
        `<div class="abs" style="left:${376 + pos * 314 - 21}px;top:${rowH / 2 - 21}px;width:42px;height:42px;border-radius:50%;background:${dotC};box-shadow:0 3px 8px rgba(0,0,0,.25)"></div>` +
        `<div class="abs nowrap" style="left:718px;top:${rowH / 2 - 19}px;font:400 37px/1 'Bowlby';color:${dotC};opacity:${vOp};transform:scale(${vSc});transform-origin:0 50%">${r.val}</div>` +
        `</div>`;
    });
    const eb = c.eyebrow ? `<div class="abs nowrap" style="left:74px;top:${y - 36}px;font:900 23px/1 'Mont';letter-spacing:2.4px;color:${warm ? '#7A6650' : '#4D6577'};opacity:${inU}">${c.eyebrow}</div>` : '';
    const ft = c.foot ? `<div class="abs nowrap" style="left:70px;top:${y + h + 14}px;font:600 22px/1 'Mont';color:${warm ? '#7A6650' : '#4D6577'};opacity:${inU * 0.95}">${c.foot}</div>` : '';
    return eb + `<div class="abs" style="left:62px;top:${y}px;width:880px;height:${h}px;transform:perspective(1500px) translateY(${lerp(240, 0, inU) + float}px) rotateX(${lerp(24, 2.5, inU)}deg) scale(${zoom});transform-origin:50% 100%;opacity:${prog(t, s + 0.3, s + 0.45)};` +
      `background:#FFFFFF;border-radius:26px;box-shadow:0 26px 50px rgba(40,25,10,.22),0 4px 10px rgba(40,25,10,.14);overflow:hidden">${rows}</div>` + ft;
  }

  // ---------- legenda palavra a palavra
  const HL = { 'L1.2': ['café'], 'L9.1': ['pessoa'], 'L2.2': ['blusa'], 'L3.1': ['queima'], 'L5.2': ['não', 'acredita'], 'L5.3': ['despreza'],
    'L7.2': ['aumenta'], 'L10.2': ['não', 'pesa'], 'L11.3': ['assunto', 'encerrado'], 'L13.1': ['manchada'] };
  const NOCAP = new Set(['L14.1', 'L14.2', 'L15.1']);
  const CHUNKS = [];
  (function buildCaps() {
    for (const [id, val] of LINES) {
      if (typeof val === 'number') continue;
      val.forEach((_, i) => {
        const sid = id + '.' + (i + 1); if (NOCAP.has(sid)) return;
        const ws = A[sid].words; const hl = (HL[sid] || []).slice();
        // marca a sequência destacada (última ocorrência contígua)
        const flags = ws.map(() => false);
        if (hl.length) { for (let k = ws.length - hl.length; k >= 0; k--) { if (hl.every((h, j) => norm(ws[k + j].w) === h)) { for (let j = 0; j < hl.length; j++) flags[k + j] = true; break; } } }
        let out = [], cur = null;
        ws.forEach((o, k) => {
          if (flags[k]) { if (!cur || !cur.hl) { cur = { hl: true, words: [] }; out.push(cur); } cur.words.push(o); }
          else {
            if (!cur || cur.hl || cur.words.length >= 3 || cur.closed) { cur = { hl: false, words: [] }; out.push(cur); }
            cur.words.push(o); if (/[,.:]$/.test(o.w)) cur.closed = true;
          }
        });
        // palavra curta sozinha se junta ao vizinho
        for (let k = 0; k < out.length; k++) {
          const c = out[k];
          if (!c.hl && c.words.length === 1 && norm(c.words[0].w).length <= 3) {
            const nx = out[k + 1], pv = out[k - 1];
            if (nx && !nx.hl) { nx.words.unshift(c.words[0]); out.splice(k, 1); k--; }
            else if (pv && !pv.hl) { pv.words.push(c.words[0]); out.splice(k, 1); k--; }
          }
        }
        out.forEach((c, k) => {
          c.s = c.words[0].s - 0.02; const last = c.words[c.words.length - 1].e;
          c.e = k < out.length - 1 ? out[k + 1].words[0].s - 0.02 : last + 0.28; c.sid = sid; c.n = CHUNKS.length; CHUNKS.push(c);
        });
      });
    }
  })();
  function captions(t, theme) {
    const c = CHUNKS.find((c) => t >= c.s && t < c.e); if (!c) return '';
    const cold = theme === 'paperCold' || theme === 'footCold';
    const onPaper = theme === 'paperWarm' || theme === 'paperCold';
    const col = onPaper ? INK : '#FFFFFF';
    const hlCol = onPaper ? (cold ? STEEL : RED) : (cold ? ICE : AMBER);
    const stroke = onPaper ? '' : (window.__capStrong ? '-webkit-text-stroke:10px rgba(10,8,6,.88);paint-order:stroke fill;text-shadow:0 4px 16px rgba(0,0,0,.7);' : '-webkit-text-stroke:7px rgba(0,0,0,.5);paint-order:stroke fill;text-shadow:0 4px 14px rgba(0,0,0,.6);');
    const out = prog(t, c.e - 0.085, c.e); const exitSc = lerp(1, 0.86, out), exitOp = 1 - out;
    let html = ''; let size = 62, stack = false;
    if (c.hl) {
      const up = c.words.map((o) => o.w.replace(/[.,:]$/g, '').toUpperCase());
      const one = up.reduce((a, w) => a + tw100(w, 'Bowlby', 400) + 28, 0);
      size = Math.min(104, Math.floor((100 * 770) / one));
      if (size < 78 && up.length > 1) { stack = true; size = Math.min(76, Math.floor((100 * 770) / Math.max(...up.map((w) => tw100(w, 'Bowlby', 400))))); }
    }
    c.words.forEach((o, k) => {
      const u = prog(t, o.s - 0.02, o.s + 0.14);
      const vis = t >= o.s - 0.02;
      let tr;
      if (c.hl) tr = `scale(${vis ? lerp(0.6, 1, eBack(u)) : 0.6})`;
      else if (c.n % 2 === 0) tr = `scale(${vis ? lerp(0.72, 1, eBack(u)) : 0.72})`;
      else tr = `translateY(${vis ? lerp(34, 0, eOut(u)) : 34}px)`;
      const txt = esc(o.w.replace(/[.,:]$/g, ''));
      html += `<span style="display:inline-block;margin:0 ${c.hl ? 14 : 9}px;opacity:${vis ? 1 : 0};transform:${tr};transform-origin:50% 80%">${c.hl ? txt.toUpperCase() : txt}</span>` + (stack && k < c.words.length - 1 ? '<br>' : '');
    });
    return `<div class="abs" style="left:102px;top:1346px;width:800px;height:170px;display:flex;align-items:center;justify-content:center;opacity:${exitOp};transform:scale(${exitSc});transform-origin:50% 60%">` +
      `<div style="text-align:center;font-family:'${c.hl ? 'Bowlby' : 'Mont'}';font-weight:${c.hl ? 400 : 800};font-size:${size}px;line-height:1.02;color:${c.hl ? hlCol : col};${stroke}">${html}</div></div>`;
  }

  // ---------- desenho de cada quadro
  function draw(t) {
    const k = sceneAt(t); const [s, e] = S[k]; const d = e - s; const u = prog(t, s, e);
    const foot = $('foot'), paper = $('paper'), phA = $('phA'), phB = $('phB'), over = $('over'), overFoot = $('overFoot');
    let o = '', of = '', pb = '', capTheme = 'foot', flash = 0, fade = 0;
    phA.hidden = true; phB.hidden = true; paper.hidden = true; foot.hidden = true;
    paper.style.background = CREAM;

    if (FOOT[k]) {
      const F = FOOT[k]; foot.hidden = false; setImg(foot, F.clip, F.map(u, d));
      foot.style.transform = `scale(${lerp(F.z[0], F.z[1], u)})`;
      if (F.clip === 'c') capTheme = 'footCold';
    }

    if (k === 'hook') {
      // título fixo do quadro 0 até o primeiro corte, acima dos olhos
      const b0 = wt('L1.2', 'nunca') - 0.04, b1 = wt('L1.2', 'derrubar') - 0.06;
      const out = prog(t, b0 - 0.1, b0);
      of += strip('BORDERLINE', { x: 502, y: 236, size: 84, fit: 620, bg: RED, color: '#fff', pad: '8px 26px 12px', rot: -2, box: BOX, op: 1 - out, scale: lerp(1.05, 1, eOut(prog(t, 0, 0.25))) });
      of += strip(`É FRIO<span style="display:inline-block;transform:scale(${lerp(1.16, 1, eOut(prog(t, 0, 0.3)))}) rotate(6deg);color:${AMBER};transform-origin:30% 80%">?</span>`, { x: 502, y: 352, size: 92, color: '#fff', op: 1 - out, shadow: SH });
      if (t >= b0 && t < b1) {
        // b-roll por cima, a fala continua: o rosto que cora
        const q = (t - b0) / (b1 - b0); setImg(foot, 'a', 8.75 + (t - b0)); foot.style.transform = `scale(${lerp(1.04, 1.1, q)})`;
        window.__capStrongOff = true;
      } else {
        foot.style.transform = `scale(${lerp(1.0, 1.05, u) + (t >= b1 ? 0.05 : 0)})`;
      }
    }
    if (k === 'fb') {
      // a cor esfria enquanto ele fala
      const cold = eInOut(prog(t, s + 0.1, s + 1.6));
      of += `<div class="abs" style="left:0;top:0;width:1080px;height:1920px;background:#2f6088;mix-blend-mode:color;opacity:${0.34 * cold}"></div>`;
      const a = pop(t, wt('L9.2', 'mesma', 0), 0.2), b2 = pop(t, wt('L9.2', 'mesma', 1), 0.2);
      of += strip('MESMA COPA', { x: 502, y: 240, size: 54, font: 'Mont', bg: PAPERW, color: INK, pad: '12px 22px', rot: -2, op: a.op, scale: a.scale, box: BOX });
      of += strip('MESMA COLEGA', { x: 502, y: 350, size: 54, font: 'Mont', bg: '#F1F6FA', color: '#1E3F5A', pad: '12px 22px', rot: 1.5, op: b2.op, scale: b2.scale, box: BOX });
      capTheme = 'footCold';
    }
    if (COL[k]) {
      const c = COL[k]; const warm = c.theme === 'warm';
      paper.hidden = false; paper.style.background = warm ? CREAM : COLD;
      const inU = eOut(prog(t, s, s + 0.42));
      setImg($('imgA'), c.clip, lerp(c.src[0], c.src[1], u));
      const z = lerp(1, 1.03, u), drift = (t - s) * 0.25;
      const r = { x: lerp(0, 280, inU), y: lerp(0, 214, inU) - drift * 3, w: lerp(1080, 460, inU), h: lerp(1920, 690, inU) };
      const fz = c.focus ? [lerp(0.5, c.focus[0], inU), lerp(0.5, c.focus[1], inU), lerp(1, c.focus[2], inU)] : [0.5, lerp(0.5, 0.4, inU), lerp(1, 1.12, inU)];
      placePhoto(phA, $('imgA'), r, lerp(0, 16, inU), lerp(0, c.rot, inU) + drift * 0.5, inU >= 1 ? z : 1, fz);
      const tp = pop(t, s + 0.34, 0.22);
      o += `<div class="abs" style="left:${r.x + r.w / 2 - 80}px;top:${r.y - 20}px;width:160px;height:42px;background:${warm ? 'rgba(204,0,0,.86)' : 'rgba(42,88,120,.88)'};transform:rotate(${c.rot * -1.6}deg);opacity:${prog(t, s + 0.3, s + 0.4)}"></div>`;
      o += strip(c.tag, { x: 312, y: 846, ax: '-50%', size: warm ? 44 : 46, bg: INK, color: warm ? CREAM : '#EAF3FA', pad: '12px 24px 14px', rot: -6, op: tp.op, scale: tp.scale, box: BOX });
      const n = c.rows.length; const cy = n === 1 ? 1050 : n === 2 ? 1012 : 978;
      o += card(c, t, s, cy, c.theme);
      capTheme = warm ? 'paperWarm' : 'paperCold';
      flash = 0.5 * (1 - prog(t, s, s + 0.14));
    }

    if (k === 'f4') {
      const at = wt('L5.1', 'tudo'); const p = pop(t, at, 0.2);
      of += strip('TUDO BEM', { x: 700, y: 600, size: 50, font: 'Mont', bg: PAPERW, color: INK, pad: '14px 24px', rot: 5, op: p.op, scale: p.scale, box: BOX });
    }
    if (k === 'f5') {
      const at = wt('L5.2', 'não') - 0.05; const q = Math.max(0, t - at);
      const inn = pop(t, s + 0.02, 0.18);
      const shake = q > 0 && q < 0.18 ? Math.sin(q * 70) * 10 : 0;
      const x = 250 + shake, y = 610 + 900 * Math.max(0, q - 0.16) * Math.max(0, q - 0.16), rot = -4 + (q > 0.16 ? 160 * (q - 0.16) : 0), op = inn.op * (1 - prog(q, 0.36, 0.6));
      of += strip('TUDO BEM', { x, y, size: 50, font: 'Mont', bg: PAPERW, color: INK, pad: '14px 24px', rot, op, scale: inn.scale, box: BOX });
    }
    if (k === 'f7') {
      const a = rise(t, s + 0.12), b1 = pop(t, s + 0.8, 0.2), b2 = pop(t, s + 1.12, 0.2);
      of += strip('A BLUSA JÁ FOI LAVADA.', { x: 502, y: 430 + a.dy, size: 58, fit: 820, font: 'Mont', color: '#fff', op: a.op, shadow: SH });
      of += strip('VOCÊ AINDA', { x: 502, y: 530, size: 96, fit: 800, color: AMBER, op: b1.op, scale: b1.scale, shadow: SH });
      of += strip('REVÊ A CENA.', { x: 502, y: 640, size: 96, fit: 800, color: AMBER, op: b2.op, scale: b2.scale, shadow: SH });
    }
    if (k === 't1') {
      paper.hidden = false;
      const wipe = eInOut(prog(t, s + 0.1, e - 0.05));
      pb += `<div class="abs" style="left:0;top:0;width:1080px;height:${1920 * wipe}px;background:${COLD}"></div>`;
      const z = lerp(1, 1.05, u);
      const w1 = pop(t, wt('L9.1', 'agora'), 0.18), w2 = pop(t, wt('L9.1', 'troque'), 0.18), w3 = pop(t, wt('L9.1', 'a'), 0.18), w4 = pop(t, wt('L9.1', 'pessoa'), 0.2);
      const sp = (p, txt, c) => `<span style="display:inline-block;opacity:${p.op};transform:scale(${p.scale});transform-origin:50% 80%;color:${c || 'inherit'};margin:0 .13em">${txt}</span>`;
      o += `<div class="abs" style="left:0;top:700px;width:1004px;text-align:center;transform:rotate(-2deg) scale(${z});font-family:'Bowlby';color:${INK};line-height:1.08">` +
        `<div class="nowrap" style="font-size:${fit('AGORA TROQUE', 'Bowlby', 400, 700, 98)}px">${sp(w1, 'AGORA')}${sp(w2, 'TROQUE')}</div>` +
        `<div class="nowrap" style="font-size:${fit('A PESSOA.', 'Bowlby', 400, 690, 128)}px;margin-top:14px">${sp(w3, 'A', wipe > 0.5 ? STEEL : RED)}${sp(w4, 'PESSOA.', wipe > 0.5 ? STEEL : RED)}</div></div>`;
      capTheme = 'paperWarm';
    }
    if (k === 'f8') {
      const a = pop(t, wt('L9.2', 'mesma', 0), 0.2), b = pop(t, wt('L9.2', 'mesma', 1), 0.2);
      of += strip('MESMA COPA.', { x: 502, y: 420, size: 96, fit: 800, color: '#fff', op: a.op, scale: a.scale, shadow: SH });
      of += strip('MESMA COLEGA.', { x: 502, y: 535, size: 96, fit: 800, color: '#fff', op: b.op, scale: b.scale, shadow: SH });
    }
    if (k === 'f9') {
      const q = prog(t, s + 0.14, s + 0.3); const sc = q <= 0 ? 1.2 : lerp(1.2, 1, eOut(q));
      of += strip('PESSOA FRIA', { x: 502, y: 330, size: 80, fit: 620, bg: '#F1F6FA', color: '#1E3F5A', pad: '12px 30px 16px', rot: -5, op: q <= 0 ? 0 : 1, scale: sc, box: BOX });
      const r2 = rise(t, s + 0.45);
      of += strip('personagem ilustrativo', { x: 500, y: 470 + r2.dy * 0.4, size: 28, font: 'Mont', weight: 800, color: '#fff', op: r2.op, shadow: SH });
    }
    if (k === 'f13') {
      const a = rise(t, s + 0.12), b1 = pop(t, s + 0.72, 0.2), b2 = pop(t, s + 1.04, 0.2);
      of += strip('DE NOITE,', { x: 502, y: 430 + a.dy, size: 58, font: 'Mont', color: '#fff', op: a.op, shadow: SH });
      of += strip('NENHUMA CENA', { x: 502, y: 530, size: 100, fit: 800, color: ICE, op: b1.op, scale: b1.scale, shadow: SH });
      of += strip('PRA REVER.', { x: 502, y: 632, size: 100, fit: 800, color: ICE, op: b2.op, scale: b2.scale, shadow: SH });
    }
    if (k === 'f14') {
      const mk = (x, warm, title, dots, delay) => {
        const inU = eOut(prog(t, s + delay, s + delay + 0.45));
        const a1 = wt('L12.1', 'emoção') - 0.1, a2 = wt('L12.2', 'outro') - 0.1;
        const labels = ['EMOÇÃO<br>NEGATIVA', 'SE IMPORTAR<br>COM O OUTRO', 'PENSAR<br>ANTES DE AGIR'];
        const ats = [a1, a2, null]; const col = warm ? RED : STEEL; let rows = '';
        labels.forEach((lb, i) => {
          const at = ats[i]; const pos = at == null ? dots[i] : lerp(0.5, dots[i], spring(t - at, 2.4, 0.55));
          const pulse = at == null ? 0 : Math.max(0, 1 - Math.abs(t - (at + 0.3)) / 0.5);
          const dim = at == null ? 0.5 * prog(t, s + 1.0, s + 1.3) : 1;
          rows += `<div class="abs" style="left:0;top:${100 + i * 122}px;width:430px;height:122px;opacity:${dim}">` +
            (pulse > 0 ? `<div class="abs" style="left:8px;top:4px;width:414px;height:114px;border-radius:14px;background:${warm ? 'rgba(204,0,0,' : 'rgba(42,88,120,'}${0.14 * pulse})"></div>` : '') +
            `<div class="abs" style="left:24px;top:14px;width:390px;font:900 27px/1.08 'Mont';color:${INK}">${lb}</div>` +
            `<div class="abs" style="left:26px;top:92px;width:378px;height:8px;border-radius:4px;background:${warm ? '#DDD5C8' : '#C4CFD8'}"></div>` +
            `<div class="abs" style="left:${26 + pos * 378 - 17}px;top:79px;width:34px;height:34px;border-radius:50%;background:${col};box-shadow:0 2px 6px rgba(0,0,0,.25)"></div></div>`;
        });
        return `<div class="abs" style="left:${x}px;top:296px;width:430px;height:478px;transform:perspective(1400px) translateY(${lerp(-90, 0, inU) + Math.sin((t - s) * 1.2 + x) * 3}px) rotateX(${lerp(-28, 0, inU)}deg) rotateY(${warm ? 5 : -5}deg) scale(${lerp(1, 1.03, u)});transform-origin:50% 0;opacity:${prog(t, s + delay, s + delay + 0.15)};background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 26px 50px rgba(0,0,0,.3)">` +
          `<div class="abs nowrap" style="left:0;top:0;width:430px;height:86px;background:${col};color:#fff;font:400 ${warm ? 44 : 40}px/86px 'Bowlby';text-align:center">${title}</div>${rows}</div>`;
      };
      of += mk(62, true, 'BORDERLINE', [1, 0.5, 0], 0.1) + mk(512, false, 'PESSOA FRIA', [0, 0, 0], 0.26);
      capTheme = 'foot';
    }
    if (k === 'f15') capTheme = 'foot';
    if (k === 'f16') {
      const w = (word, n) => pop(t, wt('L14.1', word, n || 0), 0.18);
      const a = w('quem'), b = w('por'), c2 = pop(t, wt('L14.2', 'se'), 0.22);
      of += strip('QUEM PERDE O SONO', { x: 502, y: 400, size: 60, fit: 760, font: 'Mont', bg: PAPERW, color: INK, pad: '14px 24px', rot: -2, op: a.op, scale: a.scale, box: BOX });
      of += strip('POR UMA MANCHA', { x: 502, y: 510, size: 60, fit: 760, font: 'Mont', bg: PAPERW, color: INK, pad: '14px 24px', rot: 1.5, op: b.op, scale: b.scale, box: BOX });
      of += strip('SE IMPORTA.', { x: 502, y: 640, size: 100, fit: 740, bg: RED, color: '#fff', pad: '12px 30px 18px', rot: -2, op: c2.op, scale: c2.scale, box: BOX });
    }
    if (k === 't2') {
      paper.hidden = false;
      const z = lerp(1, 1.04, u);
      const p1 = pop(t, wt('L15.1', 'manda'), 0.18), p2 = pop(t, wt('L15.1', 'você'), 0.18), p3 = pop(t, wt('L15.1', 'entenda'), 0.22);
      o += `<div class="abs" style="left:0;top:0;width:1004px;height:1920px;transform:scale(${z});transform-origin:50% 45%">` +
        strip('MANDA PRA QUEM', { x: 502, y: 640, size: 84, fit: 780, color: INK, op: p1.op, scale: p1.scale }) +
        strip('VOCÊ QUER QUE', { x: 502, y: 750, size: 84, fit: 780, color: INK, op: p2.op, scale: p2.scale }) +
        strip('ENTENDA.', { x: 502, y: 870, size: 136, fit: 720, bg: RED, color: '#fff', pad: '10px 34px 20px', rot: -2, op: p3.op, scale: p3.scale, box: BOX }) + `</div>`;
      const f = rise(t, A.L15.e - 0.1);
      o += strip('Dr. Fabio Schmidt · CRM-SP 183549', { x: 502, y: 1250 + f.dy * 0.4, size: 32, font: 'Mont', weight: 800, color: INK, op: f.op });
      o += strip('Conteúdo educativo. Não substitui avaliação.', { x: 502, y: 1304 + f.dy * 0.4, size: 24, font: 'Mont', weight: 600, color: '#6B5D4F', op: f.op });
      capTheme = 'paperWarm';
      fade = prog(t, END - 0.12, END);
    }

    overFoot.innerHTML = of; over.innerHTML = o; $('paperBg').innerHTML = pb;
    window.__capStrong = (k === 'hook' || k === 'fb') && !window.__capStrongOff; window.__capStrongOff = false;
    $('cap').innerHTML = captions(t, capTheme);
    $('flash').style.opacity = flash; $('fade').style.opacity = fade;
  }

  // ---------- plano de efeitos sonoros (lido pelo render)
  const SFX = [];
  const sfx = (t, file, peak, extra) => SFX.push(Object.assign({ t: Math.max(0, t), file, peak }, extra || {}));
  sfx(wt('L1.2', 'nunca') - 0.14, 'editorpro/Whoosh_Swipe9.mp3', -27);
  sfx(wt('L1.2', 'derrubar') - 0.16, 'editorpro/Whoosh_Fino6.mp3', -28);
  sfx(S.hook[1] - 0.12, 'editorpro/Whoosh_Swipe9.mp3', -25);
  ['c1', 'c2', 'c3'].forEach((k, i) => {
    sfx(S[k][0], i % 2 ? 'editorpro/Shutter_Camera2.mp3' : 'editorpro/Shutter_Camera.mp3', -24);
    sfx(S[k][0] + 0.32, 'editorpro/HUD_Pop-Up2.mp3', -27);
    const r = COL[k].rows.find((r) => r.at != null); sfx(r.at + 0.22, i % 2 ? 'editorpro/Futurista_Click4.mp3' : 'editorpro/Futurista_Click7.mp3', -26);
    sfx(S[k][1] - 0.1, i % 2 ? 'editorpro/Whoosh_Fino6.mp3' : 'editorpro/Whoosh_Swipe9.mp3', -27);
  });
  sfx(S.f5[0] + 0.2, 'editorpro/Futurista_Click4.mp3', -27);
  sfx(S.fb[0] - 0.05, 'editorpro/Whoosh_Gelo.mp3', -25, { dur: 1.7 });
  sfx(S.f9[0] + 0.24, 'gerados/Carimbo_tipografico_papel.mp3', -19, { ss: 0.2, dur: 0.5, hp: 150 });
  sfx(S.c4[0], 'editorpro/Shutter_Camera2.mp3', -24);
  sfx(S.c4[0] + 0.32, 'editorpro/HUD_Pop-Up2.mp3', -27);
  COL.c4.rows.filter((r) => r.at != null).forEach((r, i) => sfx(r.at + 0.22, i ? 'editorpro/Futurista_Click4.mp3' : 'editorpro/Futurista_Click7.mp3', -26));
  sfx(S.c4[1] - 0.1, 'editorpro/Whoosh_Swipe9.mp3', -27);
  sfx(S.f14[0] + 0.1, 'editorpro/HUD_Pop-Up2.mp3', -27);
  sfx(S.f14[0] + 0.26, 'editorpro/HUD_Pop-Up2.mp3', -28);
  sfx(wt('L14.2', 'se') + 0.02, 'gerados/Carimbo_tipografico_papel.mp3', -19, { ss: 1.4, dur: 0.5, hp: 150 });
  sfx(S.t2[0] - 0.1, 'editorpro/Whoosh_Fino6.mp3', -26);
  sfx(wt('L15.1', 'entenda') + 0.02, 'gerados/Carimbo_tipografico_papel.mp3', -19, { ss: 2.6, dur: 0.5, hp: 150 });

  window.COMP = { FPS, END, frames: Math.round(END * FPS), S, A, SFX, CHUNKS: CHUNKS.map((c) => ({ s: c.s, e: c.e, hl: c.hl, txt: c.words.map((o) => o.w).join(' ') })) };
  window.safe = function () {
    let L = 1e9, R = -1e9, B = -1e9, T = 1e9; const bad = [];
    for (const id of ['over', 'overFoot', 'cap']) {
      const w = document.createTreeWalker($(id), NodeFilter.SHOW_TEXT);
      for (let n = w.nextNode(); n; n = w.nextNode()) {
        if (!n.nodeValue.trim()) continue; const el = n.parentElement;
        let op = 1; for (let q = el; q && q.id !== 'stage'; q = q.parentElement) op *= parseFloat(getComputedStyle(q).opacity);
        if (op < 0.08) continue;
        const rg = document.createRange(); rg.selectNodeContents(n); const r = rg.getBoundingClientRect(); if (!r.width) continue;
        L = Math.min(L, r.left); R = Math.max(R, r.right); B = Math.max(B, r.bottom); T = Math.min(T, r.top);
        if (r.left < 54 || r.right > 950 || r.bottom > 1536) bad.push([n.nodeValue.trim().slice(0, 24), Math.round(r.left), Math.round(r.right), Math.round(r.bottom)]);
      }
    }
    return { L, R, B, T, bad };
  };
  window.seek = async function (frame) {
    pending = []; draw(frame / FPS + 1e-4);
    if (pending.length) await Promise.all(pending);
    return true;
  };
})();
