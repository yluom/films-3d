const fs=require('fs');const W=__dirname+'/../';const all=[...Object.values(JSON.parse(fs.readFileSync(W+'ov.json'))),...JSON.parse(fs.readFileSync(W+'pages/huh.json')).results];const f=process.argv[2];let s=fs.readFileSync(f,'utf8');
s=s.split('\n').filter(l=>!/^\| `(cri|grillon|mains)\.wav/.test(l)).join('\n').replace(/^Every source is released under CC0 1\.0[\s\S]*?ffmpeg\.\n/m,'The first two sections must be credited (CC BY 4.0). Everything under "Freesound" and "The Designer\'s Choice" is CC0 1.0 unless\nits line says otherwise. Licences were read on 27 and 28 December 2026. The clips were cut, filtered and layered with ffmpeg.\n');
const g=i=>{const x=all.find(x=>x.id.startsWith(i));return `[${x.title.trim()}](${x.foreign_landing_url}) by ${x.creator} | ${x.license==='cc0'?'CC0 1.0':'CC BY '+x.license_version} |`};
const by=[['boum','large blast','c385b9ac'],['boum-long','long blast','34e6ac98'],['montee','riser','f9b90f54'],['passe','slow pass of air','3752e098']],z=[['coeur','heart','3d1be8fd'],['cymbale','reversed cymbal','8ea16107'],['huh','the puzzled "huh?" (variant 2; variant 1 is 899e51c8, variant 3 is CC BY)','219b0106']];
for(const [n,,i] of by)if(all.find(x=>x.id.startsWith(i)).license!=='by')throw n;for(const [n,,i] of z)if(all.find(x=>x.id.startsWith(i)).license!=='cc0')throw n;
const U='https://www.scottbuckley.com.au/library/';const head=`
## To credit wherever the film is shown

> Music: "Uprising" and "Hyperion" by Scott Buckley (www.scottbuckley.com.au), released under CC BY 4.0, edited.
> Sounds: ${by.map(([,,i])=>{const x=all.find(x=>x.id.startsWith(i));return `"${x.title.trim()}" by ${x.creator}`}).join(', ')} (freesound.org), CC BY, edited.
> Voice: Piper, French model trained on Multilingual LibriSpeech (openslr.org/94), CC BY 4.0, edited.

## Score, by Scott Buckley

| File | What it is | Title and page | Licence |
|---|---|---|---|
${[['m-sombre','drums in the dark'],['m-rayon','the beam'],['m-coup','the big hit'],['m-montee','the rise to the match'],['m-service','hush of the serve'],['m-echange','the rally and its stop'],['m-retour','the return on the landing'],['m-fin','last bars']].map(([n,w])=>`| \`${n}.wav\` | ${w} | [Uprising](${U}uprising/) | CC BY 4.0 |`).join('\n')}
| \`m-table.wav\` | the table | [Hyperion](${U}hyperion/) | CC BY 4.0 |

## Other sounds added for version 2

| File | What it is | Title, author and page | Licence |
|---|---|---|---|
${[...by,...z].map(([n,w,i])=>`| \`${n}.wav\` | ${w} | ${g(i)}`).join('\n')}
| \`tchole.wav\` | the winner's shout, synthetic: spoken by [Piper](https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/mls/medium), then raised, stretched and driven | model fr_FR-mls-medium, data [Multilingual LibriSpeech](http://openslr.org/94/) | CC BY 4.0 (data) |
`;
const i=s.indexOf('\n## ');s=s.slice(0,i)+head+s.slice(i);fs.writeFileSync(f,s)
