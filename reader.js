// reader.js - turns a text file into a song, inside the visitor's own browser.
//
// The file is treated as words on a page and nothing else. It is measured, never
// executed, never put into the page as markup, and never sent anywhere: the page's
// security policy (top of index.html) forbids every outgoing connection.
//
//   Length is pitch.    One letter, one piano key.
//   Depth is speed.     Each level of indentation halves the time.
//   Waiting is harmony. A line with lines tucked beneath it holds its note under them.
//   A blank line is a breath.
(() => {
  const BEAT = 60 / 112, RATE = 44100, KEYS = 88, FOLD = 60;
  const MAX_BYTES = 2e6, MAX_SECONDS = 150;
  const refuse = message => Object.assign(new Error(message), { friendly: true });

  async function textOf(file) {
    if (file.size > MAX_BYTES) throw refuse('That file is too big. Please choose one under 2 megabytes.');
    const bytes = new Uint8Array(await file.arrayBuffer());
    const notText = () => refuse('That does not look like plain text. Photos, music, PDFs and Word documents will not work, but you could copy the words into a .txt file.');
    const starts = (...b) => b.every((x, i) => bytes[i] === x);
    if (starts(0x25, 0x50, 0x44, 0x46)) throw notText();                         // PDF
    if (starts(0xff, 0xfe)) return new TextDecoder('utf-16le').decode(bytes);
    if (starts(0xfe, 0xff)) return new TextDecoder('utf-16be').decode(bytes);
    let odd = 0;
    for (const b of bytes) if (b < 32 && b !== 9 && b !== 10 && b !== 13 && b !== 12) { if (b === 0) throw notText(); odd++; }
    if (odd > bytes.length / 200) throw notText();
    try { return new TextDecoder('utf-8', { fatal: true }).decode(bytes); }
    catch { return new TextDecoder('windows-1252').decode(bytes); }              // older text files
  }

  function fold(line) {                         // a long paragraph becomes lines, as on a page
    if (line.length <= KEYS) return [line];
    const pad = line.match(/^ */)[0].slice(0, 24), out = [];
    let rest = line.trim();
    while (rest.length > FOLD) {
      let cut = rest.lastIndexOf(' ', FOLD);
      if (cut < FOLD / 2) cut = FOLD;
      out.push(pad + rest.slice(0, cut).trimEnd());
      rest = rest.slice(cut).trimStart();
    }
    if (rest) out.push(pad + rest);
    return out;
  }

  function compose(text) {
    let lines = [];
    for (const raw of text.split(/\r\n|\r|\n/)) {
      for (const l of fold(raw.replace(/\t/g, '    ').replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]/g, '').trimEnd())) lines.push(l);
      if (lines.length > 6000) break;
    }
    while (lines.length && !lines[0]) lines.shift();
    while (lines.length && !lines[lines.length - 1]) lines.pop();
    if (!lines.length) throw refuse('That file is empty, so it is perfectly silent.');

    const indent = lines.map(l => l.length - l.trimStart().length);
    const steps = indent.filter((n, i) => lines[i] && n >= 2);
    const unit = steps.length ? Math.min(8, steps.reduce((a, b) => Math.min(a, b))) : 4;
    const total = lines.filter(Boolean).length, notes = [], held = [];
    let now = 0, last = 0;
    const release = level => { while (held.length && held[held.length - 1].level >= level) { const h = held.pop(); h.note.beats = now - h.note.start; } };
    for (let i = 0; i < lines.length && now * BEAT < MAX_SECONDS; i++) {
      if (!lines[i]) { if (lines[i - 1]) now += 1; last = i; continue; }
      release(indent[i]);
      let next = i + 1;
      while (next < lines.length && !lines[next]) next++;
      const note = { line: i + 1, start: now, key: Math.min(lines[i].length, KEYS), held: false };
      if (next < lines.length && indent[next] > indent[i] && held.length < 3) {
        note.held = true; held.push({ level: indent[i], note });
      } else {
        note.beats = 2 / 2 ** Math.min(3, Math.floor(indent[i] / unit)); now += note.beats;
      }
      notes.push(note); last = i;
    }
    release(-1);
    lines = lines.slice(0, last + 1);
    return { lines, total, played: lines.filter(Boolean).length, notes: notes.filter(n => n.beats > 0), beats: now };
  }

  function perform(song) {                       // beats to seconds; every ending slows down
    const at = [0], step = 1 / 16;
    for (let b = step; b <= song.beats + 1; b += step) at.push(at[at.length - 1] + step * BEAT * (1 + .55 * Math.min(1, Math.max(0, (b - song.beats + 7) / 7)) ** 1.3));
    const when = b => at[Math.min(at.length - 1, Math.round(b / step))];
    for (const n of song.notes) {
      let busy = 0;
      for (const m of song.notes) busy += Math.exp(-(((m.start - n.start) / 2.5) ** 2));
      n.loud = .45 + .046 * (busy / 4.43) ** 1.6;
      n.t = when(n.start); n.end = Math.max(when(n.start + n.beats), n.t + .05);
    }
  }

  async function sound(notes) {
    const secs = Math.max(...notes.map(n => n.end)) + 5;
    const ctx = new OfflineAudioContext(2, Math.ceil(secs * RATE), RATE);
    const wave = amps => ctx.createPeriodicWave(new Float32Array(amps.length + 1), new Float32Array([0, ...amps]));
    const string = wave([1, .46, .24, .13, .07, .04, .02]), bow = wave([1, .5, .32, .2, .11, .07, .04]);
    const out = ctx.createGain(), hall = ctx.createConvolver(), wet = ctx.createGain();
    const echo = ctx.createBuffer(2, 2.6 * RATE, RATE);
    for (let c = 0; c < 2; c++) {
      const e = echo.getChannelData(c); let soft = 0;
      for (let i = 0; i < e.length; i++) { soft += .25 * (Math.random() * 2 - 1 - soft); e[i] = soft * Math.exp(-i / RATE / .62) * Math.min(1, i / RATE / .03); }
    }
    hall.buffer = echo; wet.gain.value = .5;
    out.connect(ctx.destination); out.connect(hall).connect(wet).connect(ctx.destination);
    for (const n of notes) {
      const f = 440 * 2 ** ((n.key - 49) / 12), g = ctx.createGain(), dark = ctx.createBiquadFilter();
      const level = n.loud * (440 / Math.max(f, 300)) ** .28, stop = n.held ? n.end + .8 : n.end + 3;
      dark.type = 'lowpass'; dark.connect(g).connect(out);
      g.gain.setValueAtTime(0, n.t);
      if (n.held) {
        dark.frequency.value = Math.min(4200, f * 7);
        g.gain.linearRampToValueAtTime(.13 * level, n.t + Math.min(.22, (n.end - n.t) / 2));
        g.gain.setValueAtTime(.13 * level, n.end); g.gain.linearRampToValueAtTime(0, stop);
      } else {
        dark.frequency.setValueAtTime(Math.min(12000, f * 9), n.t); dark.frequency.setTargetAtTime(f * 1.6, n.t, .5);
        g.gain.linearRampToValueAtTime(.34 * level, n.t + .006); g.gain.setTargetAtTime(0, n.t + .006, 1.0 * (220 / f) ** .4);
        g.gain.linearRampToValueAtTime(0, stop);
      }
      for (const cents of n.held ? [-3, 3] : [0]) {
        const o = ctx.createOscillator(); o.setPeriodicWave(n.held ? bow : string); o.frequency.value = f; o.detune.value = cents;
        o.connect(dark); o.start(n.t); o.stop(stop);
      }
    }
    return ctx.startRendering();
  }

  function wav(buffer) {
    const l = buffer.getChannelData(0), r = buffer.getChannelData(1), n = l.length, v = new DataView(new ArrayBuffer(44 + n * 4));
    let peak = 0; for (let i = 0; i < n; i++) peak = Math.max(peak, Math.abs(l[i]), Math.abs(r[i]));
    const gain = Math.min(1.6, .9 / (peak || 1)), fade = 3 * RATE;
    const word = (at, s) => [...s].forEach((c, i) => v.setUint8(at + i, c.charCodeAt(0)));
    word(0, 'RIFF'); v.setUint32(4, 36 + n * 4, true); word(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 2, true);
    v.setUint32(24, RATE, true); v.setUint32(28, RATE * 4, true); v.setUint16(32, 4, true); v.setUint16(34, 16, true); word(36, 'data'); v.setUint32(40, n * 4, true);
    for (let i = 0; i < n; i++) { const k = 32767 * gain * Math.min(1, (n - i) / fade); v.setInt16(44 + i * 4, l[i] * k, true); v.setInt16(46 + i * 4, r[i] * k, true); }
    return URL.createObjectURL(new Blob([v], { type: 'audio/wav' }));
  }

  window.readSong = async file => {
    const song = compose(await textOf(file));
    perform(song);
    const buffer = await sound(song.notes), cut = song.played < song.total;
    return {
      label: file.name.slice(0, 60), file: true, phase: null, secs: buffer.duration, lines: song.lines, audio: wav(buffer),
      notes: song.notes.map(n => [n.t, n.end, n.line, 0, +n.held]),
      about: cut ? `The beginning of your file: the first ${song.played} lines, as many as fit in two and a half minutes.`
        : `Your file, read from top to bottom: ${song.total} ${song.total === 1 ? 'line' : 'lines'}.`,
    };
  };
})();
