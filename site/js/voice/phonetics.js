/* From letters to sounds. The same rules as kaisu/phonology.py; tests/test_voice.py checks both against each other.
   Nothing here knows how a sound is produced: every voice engine starts from `plan`. */
export const INITIALS = [...'ptkbdgmnljwhc'], VOWELS = [...'ieaou'], DIPHTHONGS = ['ai', 'au', 'oi'], FINALS = [...'nlk'];
const CLUSTERS = {j: [[...'pbgmh'], ['a', 'o', 'u'], ['au']], w: [[...'tdgh'], ['a', 'e', 'i'], ['ai']]};
const IPA = {j: 'j', w: 'w', c: 't͡ʃ', ai: 'ai̯', au: 'au̯', oi: 'oi̯'};
export const RIMES = [...VOWELS.flatMap(v => ['', ...FINALS].map(f => v + f)), ...DIPHTHONGS, ...DIPHTHONGS.map(d => d + 'n')];
export const SYLLABLES = (() => {
  const s = INITIALS.flatMap(c => RIMES.map(r => c + r)).filter(x => !/^(ji|wu)/.test(x));
  for (const [g, [cs, vs, ds]] of Object.entries(CLUSTERS)) for (const c of cs) {
    for (const v of vs) for (const f of ['', ...FINALS]) s.push(c + g + v + f);
    for (const d of ds) s.push(c + g + d);
  }
  return s;
})();
const SET = new Set(SYLLABLES), RSET = new Set(RIMES);

/** syllable -> {consonant, glide, vowel, final} */
export function parts(s) {
  const consonant = s[0]; let r = s.slice(1), glide = '';
  if (r[0] === 'j' || r[0] === 'w') { glide = r[0]; r = r.slice(1); }
  const n = DIPHTHONGS.includes(r.slice(0, 2)) ? 2 : 1;
  return {consonant, glide, vowel: r.slice(0, n), final: r.slice(n)};
}
/** string of sounds -> syllables; null if it cannot be divided */
export function syllabify(t) {
  const out = []; let i = 0; const n = t.length;
  while (i < n) {
    let j = i + 1;
    if (j < n && (t[j] === 'j' || t[j] === 'w')) j++;
    if (j >= n || !VOWELS.includes(t[j])) return null;
    const dip = DIPHTHONGS.includes(t.slice(j, j + 2)); j += dip ? 2 : 1;
    if (j < n && (dip ? t[j] === 'n' : FINALS.includes(t[j]))) {
      const k = j + 1, vowel = k < n && VOWELS.includes(t[k]), group = k + 1 < n && (t[k] === 'j' || t[k] === 'w') && CLUSTERS[t[k]][0].includes(t[j]);
      if (!vowel && !group) j++;
    }
    out.push(t.slice(i, j)); i = j;
  }
  return out;
}
/** can this string be one word of the language? */
export function isWord(w) {
  const s = syllabify(w);
  return !!s && s.length <= 3 && s.every((x, i) => i ? x[0] === 's' && RSET.has(x.slice(1)) : SET.has(x));
}
/** names may have syllables in any number: every one must begin like a word, or with s inside */
export function isPronounceable(w) {
  const s = syllabify(w);
  return !!s && s.every((x, i) => SET.has(x) || (i > 0 && x[0] === 's' && RSET.has(x.slice(1))));
}
export function ipa(w) {
  const s = syllabify(w); if (!s) return '';
  return s.map(x => { const p = parts(x); return (IPA[p.consonant] || p.consonant) + p.glide + (IPA[p.vowel] || p.vowel) + p.final; }).join('.');
}
/** Text in Kaisu -> phrases of words, ready to be said. The melody carries no meaning, so a question only changes the pause.
    -> [{words: [{text, syllables, ipa}], pause}], with `unknown` for what cannot be pronounced */
export function plan(text) {
  const groups = [], unknown = []; let words = [];
  const close = pause => { if (words.length) groups.push({words, pause}); words = []; };
  for (const m of text.normalize('NFC').matchAll(/[\p{L}\p{M}\p{N}'’-]+|[.,;:?!()"«»\n]/gu)) {
    const t = m[0];
    if (/^[.,;:?!()"«»\n]$/.test(t)) { close(/[,()"«»]/.test(t) ? .22 : .42); continue; }
    for (const p of t.split('-').filter(Boolean)) {                                     // the parts of a compound are said as words
      const w = p.toLowerCase();
      if (/^[ptkbdgmnljwhcsieaou]+$/.test(w) && isPronounceable(w)) words.push({text: p, sounds: w, syllables: syllabify(w), ipa: ipa(w)});
      else unknown.push(p);
    }
  }
  close(.42); return {groups, unknown};
}
export const transcription = text => plan(text).groups.map(g => g.words.map(w => w.ipa).join(' ')).join(' | ');
