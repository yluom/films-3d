const fs=require('fs');const [,,src,dst]=process.argv;let s=fs.readFileSync(src,'utf8');const row=s.split('\n').find(l=>l.startsWith('| `ballast.wav`'));if(!row)throw 'row';
s=s.replace(row,row.replace('`ballast.wav`','`ronflement.wav`').replace(/\| ([^|]*) \|/,(m,d)=>`| ${d.trim()}, low-passed at 900 Hz |`));
s=s.trimEnd()+`

## Made for the second sound pass

Built only from recordings listed in this file (speed curves, filters, flanging, reversal), nothing new was downloaded.
\`passe.wav\` and \`boum.wav\` are CC BY, so the sounds that contain them stay under the credit at the top.

| File | What it is | Made from |
|---|---|---|
| \`contacteur.wav\` | contactor of a hall, four takes | \`taiko\`, \`disjoncteur\`, \`metal\` |
| \`aspiration.wav\` | air drawn into the racket | \`souffle-fort\` reversed, \`cymbale\` |
| \`jet.wav\` | the ball leaves, slowed with the picture | \`souffle-fort\`, \`souffle-long\`, \`tonnerre\` |
| \`turbo.wav\` | the ball speeds up again | \`souffle-long\`, \`passe\`, \`tonnerre\` |
| \`relance.wav\` | wave and re-launch on the bounce | \`boum\`, \`tonnerre\`, \`souffle-fort\`, \`passe\` |
`;fs.writeFileSync(dst,s)
