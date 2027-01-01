#!/usr/bin/env node
/* node cli.js "Quiero agua."          Spanish -> Kaisu
   node cli.js --es "mi wal man."      Kaisu -> Spanish
   Add --json for the full result: options, gloss, tree, rules and notes. */
const K = require('./src/grammar.js'), F = require('./src/to-kaisu.js'), B = require('./src/to-spanish.js'), D = require('./data.json'); K.load(D); F.init(D); B.init(D);
const a = process.argv.slice(2), json = a.includes('--json'), back = a.includes('--es'), t = a.filter(x => !x.startsWith('--')).join(' '); if (!t) { console.log('node cli.js [--es] [--json] "text"'); process.exit(2); }
const r = back ? B.translate(t) : F.translate(t); if (json) console.log(JSON.stringify(r, null, 1)); else for (const x of r) { if (!x.ok) { console.log('✗ ' + (x.es || x.text || '') + '\n  ' + x.error); continue; } if (back) { console.log(x.es); for (const w of x.table) console.log(`  ${w.form.padEnd(14)} ${w.es}`); x.notes.forEach(n => console.log('  · ' + n)); } else { x.options.forEach((o, i) => console.log((i ? '  también: ' : '') + o.text + (i ? '' : `\n  ${o.gloss}`))); x.options[0].notes.forEach(n => console.log('  · ' + n)); } } process.exit(r.every(x => x.ok) ? 0 : 1);
