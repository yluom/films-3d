const fs=require('fs');const [,,src,dst]=process.argv;let s=fs.readFileSync(src,'utf8');
const r=(a,b)=>{const n=s.split(a).length-1;if(n!==1)throw 'COUNT '+n+' '+a;s=s.replace(a,()=>b)};
const cut=(a,b,n)=>{const i=s.indexOf(a),j=s.indexOf(b,i+1);if(i<0||j<0)throw 'CUT '+a;s=s.slice(0,i)+n+s.slice(j)};
cut('/// Current jumping a gap','/// The brush of the rubber','');
cut('/// The mains buzz of one pair','/// A drum the size of the hall','');
r('heart: audio.Buffer, climb: audio.Buffer, cymbal: audio.Buffer }','heart: audio.Buffer, climb: audio.Buffer, cymbal: audio.Buffer\n    contactor: audio.Buffer, hum: audio.Buffer, intake: audio.Buffer, jet: audio.Buffer, turbo: audio.Buffer, relaunch: audio.Buffer }');
r('climb: tape("montee"), cymbal: tape("cymbale")\n','climb: tape("montee"), cymbal: tape("cymbale")\n        contactor: tape("contacteur"), hum: tape("ronflement"), intake: tape("aspiration"), jet: tape("jet"), turbo: tape("turbo"), relaunch: tape("relance")\n');
s=s.replace('ballast: audio.Buffer\n','GONE\n').replace(', ballast: tape("ballast")','').replace(', GONE','');
cut('    let first_off = dark\n','    // The first drums of the score',`    for c in bloodshot.salle_stj.CUES {
        let t = c.t
        let n = lamp.to_f64()
        match c.kind {
            .LampOff => {
                let pan = std.f32.clamp(c.pan * 3.0, -0.8, 0.8)
                // One contactor per group, a little deeper each time. Its share of the hum sinks with it, so the hum goes down in steps.
                play_tape(mut d.works, k.contactor, t - 0.004, Reel { skip: (lamp % 4).to_f64(), long: 0.98, up: 0.002, down: 0.35, speed: 1.06 - 0.035 * n, pan, gain: CLUNK * (0.85 + 0.04 * n) })
                play_tape(mut d.works, k.hum, 0.0, Reel { long: t.to_f64() + 0.34, up: 0.6, down: 0.36, pan: 0.6 * pan, gain: HUM / LAMPS })
                lamp += 1
            }
            _ => {}
        }
    }

`);
r('priv const HUH_AT','/// The lamps going off: the contactors, the hum they leave behind, and how many groups there are.\npriv const CLUNK: f64 = 0.50\npriv const HUM: f64 = 0.22\npriv const LAMPS: f64 = 7.0\npriv const HUH_AT');
r('    play_tape(mut d.works, k.ballast, back, Reel { long: (OPEN - back).to_f64(), up: 0.10, down: 0.05, gain: 0.09 })\n','    play_tape(mut d.works, k.hum, back, Reel { long: (OPEN - back).to_f64(), up: 0.10, down: 0.05, gain: 0.14 })\n');
r('        play_tape(mut d.works, k.breaker, t, Reel { skip: 0.5 * (i % 4).to_f64(), long: 0.60, up: 0.0005, down: 0.35, speed: 0.58 + 0.04 * (i * 5 % 3).to_f64(), pan, gain: 0.34 - 0.10 * u })\n        crackle(mut d.works, t, 0.24, -pan, 0.16)\n','        play_tape(mut d.works, k.contactor, t - 0.004, Reel { skip: (i % 4).to_f64(), long: 0.90, up: 0.002, down: 0.35, speed: 1.10 + 0.05 * (i * 5 % 3).to_f64(), pan, gain: 0.42 - 0.12 * u })\n');
r('    impact(mut d, k, win, 0.85, 0.0)\n',`    // Air is drawn into the racket, and the ball leaves like a jet that the slow motion catches.
    play_tape(mut d.works, k.intake, win - 0.49, Reel { long: 0.455, up: 0.05, down: 0.008, gain: 0.62 })
    impact(mut d, k, win, 1.0, 0.0)
    play_tape(mut d.works, k.jet, win + 0.012, Reel { long: 1.28, up: 0.004, down: 0.4, gain: 0.80 })
`);
r('swell_to(mut d, k, win - 0.05, 2.2, 0.8)','swell_to(mut d, k, win - 0.045, 2.2, 0.7)');
r('point - offset - 0.35, turns','AWAY - 0.02, turns');
r('    crackle(mut d.works, win + 0.12, 0.8, 0.3, 0.20)\n','');
r('win - 0.05, Reel { skip: 0.25, long: 2.0, up: 0.05, down: 0.9, speed: 0.55, pan: 0.15, gain: 0.42 }','win + 0.30, Reel { skip: 0.25, long: 1.2, up: 0.30, down: 0.6, speed: 0.55, pan: 0.15, gain: 0.32 }');
r('    // --- It lands, and everything comes back.\n',`    // --- Time lets go: the ball shoots off, faster and faster, into a gap as short as a blink.
    let gap: f32 = 0.030
    let rush = (point - gap - offset - AWAY).to_f64()
    play_tape(mut d.works, k.turbo, offset + AWAY, Reel { long: rush, up: 0.03, down: 0.010, speed: 0.495 / rush, gain: 0.85 })

    // --- It lands: a wave opens from the table, the ball is thrown on, and everything comes back.
    play_tape(mut d.works, k.relaunch, point, Reel { long: 1.45, up: 0.0005, down: 0.5, gain: 0.85 })
`);
r('swell_to(mut d, k, point, 1.3, 0.9)','swell_to(mut d, k, point - gap, 1.3, 0.75)');
r('* crowding(d, c.t), 5.5)','* (if c.t == point { 1.35 } else { 1.0 }) * crowding(d, c.t), 5.5)');
r('priv const HUH: f64','/// When slow motion ends and the last ball shoots off again, in match time.\npriv const AWAY: f32 = 9.15\npriv const HUH: f64');
fs.writeFileSync(dst,s);
s=fs.readFileSync(dst,'utf8');
r('up: 0.03, down: 0.010, speed: 0.495 / rush, gain: 0.85 })','up: 0.03, down: 0.010, speed: 0.495 / rush, gain: 1.45 })\n    d.under_hits.push(Dip { t: offset + AWAY + 0.10, long: (point - offset - AWAY).to_f32() - 0.12, to: 0.55, lead: 0.05 })');
r('let gap: f32 = 0.030','let gap: f32 = 0.045');
r('Reel { long: 1.45, up: 0.0005, down: 0.5, gain: 0.85 })','Reel { long: 1.45, up: 0.0005, down: 0.5, gain: 1.45 })\n    d.under_hits.push(Dip { t: point + 0.02, long: 0.42, to: 0.55 })');
r('Reel { long: 1.28, up: 0.004, down: 0.4, gain: 0.80 })','Reel { long: 1.28, up: 0.004, down: 0.4, gain: 1.15 })\n    d.under_hits.push(Dip { t: win + 0.02, long: 0.40, to: 0.55 })');
r('(if c.t == point { 1.35 } else { 1.0 })','(if c.t == point { 2.3 } else if c.t == win { 1.35 } else { 1.0 })');
r('k.roar, point - 0.25, Reel { skip: ROAR_AT - 0.10, long: (whole - point).to_f64() + 0.25, up: 0.25','k.roar, point - 0.02, Reel { skip: ROAR_AT + 0.13, long: (whole - point).to_f64() + 0.02, up: 0.22');
s=s.replace('(point - offset - AWAY).to_f32() - 0.12','point - offset - AWAY - 0.12');
fs.writeFileSync(dst,s);
