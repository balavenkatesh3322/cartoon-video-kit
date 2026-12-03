// quick framing dump (no cards): node tools/dumpcam.mjs out.json
import { writeFileSync } from 'fs';
import { TOTAL, shotAt, camAt, actorsAt } from '../web/story.js';
const out = [];
for (let f = 0; f < TOTAL; f++) { const S = shotAt(f); out.push({ f, sid: S.id, set: S.set, cam: camAt(f), actors: actorsAt(f, null).map((a) => ({ who: JSON.parse(a.key)[0], x: a.x, y: a.y, z: a.z, s: a.s })) }); }
writeFileSync(process.argv[2], JSON.stringify(out)); console.log('dumped', out.length);
