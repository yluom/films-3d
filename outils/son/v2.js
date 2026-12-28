const fs=require('fs');const [,,src,dst]=process.argv;let s=fs.readFileSync(src,'utf8');
const r=(a,b)=>{if(s.split(a).length!==2)throw 'COUNT '+(s.split(a).length-1)+' '+a;s=s.replace(a,()=>b)};
const cut=(a,b,n)=>{const i=s.indexOf(a),j=s.indexOf(b,i+1);if(i<0||j<0)throw 'CUT '+a+' | '+b;s=s.slice(0,i)+n+s.slice(j)};
cut('/// The soundtrack:','namespace',`/// The soundtrack: a hall that changes its lamps, a table that waits for its match, then the point and its last ball.
/// The score is "Uprising", with a passage of "Hyperion", both by Scott Buckley (CC BY 4.0), cut to the picture. The ball,
/// the crowd, the switches, the drums, the large hits and the voices are recordings too: \`assets/club/son/LICENCES.md\`.
/// The match starts at \`offset\`; an offset before the end of the prologue leaves the prologue out.
`);
s=s.replace(/priv const MIX: [^\n]*/,'priv const MIX: [f32; 5] = [1.0, 0.95, 0.62, 1.75, 0.55]');
s=s.replace(/priv const BED_AIR[^\n]*\n/,'').replace(/HITS_AIR: f32 = [\d.]+/,'HITS_AIR: f32 = 1.15');
s=s.replace(/(\/\/\/ The celebration, in match time[^\n]*\n)?priv const CHEER_CUT[\s\S]*?priv const SHOUT_LONG[^\n]*\n/,`/// The voices: a puzzled "huh?" in film time, and the winner's "tcholé!" in match time.
priv const HUH_AT: f32 = 7.05
priv const SHOUT_AT: f32 = 10.35
`);
s=s.replace(/priv const SHOUT: f64 = [\d.]+/,'priv const SHOUT: f64 = 0.62\npriv const HUH: f64 = 0.50');
// synthetic instruments go
cut('/// How a chord is played','/// A burst of air above','\u0001');
const old=fs.readFileSync(src,'utf8');const spin=old.slice(old.lastIndexOf('\n///',old.indexOf('priv fn spinning'))+1,old.indexOf('/// A burst of air above'));s=s.replace('\u0001',()=>spin);
cut('/// Everything the film owns on tape.','/// Where the crowd gets up',`/// Everything the film owns on tape.
priv struct Shelf { racket: audio.Buffer, table: audio.Buffer, dry: audio.Buffer, breaker: audio.Buffer, taiko: audio.Buffer
    metal: audio.Buffer, whips: audio.Buffer, murmur: audio.Buffer, ooh: audio.Buffer, roar: audio.Buffer, claps: audio.Buffer, soles: audio.Buffer
    huh: audio.Buffer, cry: audio.Buffer, long_air: audio.Buffer, big_air: audio.Buffer, slow_air: audio.Buffer, thunder: audio.Buffer, ballast: audio.Buffer
    blast: audio.Buffer, long_blast: audio.Buffer, heart: audio.Buffer, climb: audio.Buffer, cymbal: audio.Buffer }
priv fn shelf() -> Shelf needs { std.sys.Fs, std.sys.Stdio } {
    Shelf {
        racket: tape("raquette"), table: tape("table"), dry: tape("sec"), breaker: tape("disjoncteur"), taiko: tape("taiko")
        metal: tape("metal"), whips: tape("fouets"), murmur: tape("murmure"), ooh: tape("oh"), roar: tape("clameur"), claps: tape("applaudissements"), soles: tape("semelles")
        huh: tape("huh"), cry: tape("tchole"), long_air: tape("souffle-long"), big_air: tape("souffle-fort"), slow_air: tape("passe"), thunder: tape("tonnerre"), ballast: tape("ballast")
        blast: tape("boum"), long_blast: tape("boum-long"), heart: tape("coeur"), climb: tape("montee"), cymbal: tape("cymbale")
    }
}
`);
cut('// D minor for the trouble','/// The buses','');
cut('/// A large hit in three layers','priv struct Contact',`/// A large hit: big drums, a recorded blast and struck metal. \`w\` is its weight, 1 for the big ones.
priv fn impact(mut d: Desk, k: Shelf, t: f32, w: f64, pan: f32) {
    d.under_hits.push(Dip { t, long: 0.08, to: 0.78 })
    for i in 0..3u64 { play_tape(mut d.hits, k.taiko, t + 0.006 * i.to_f32(), Reel { skip: 0.5 * i.to_f64(), long: 0.49, up: 0.0005, down: 0.25, speed: 0.62 + 0.10 * i.to_f64(), pan: 0.5 * (i.to_f32() - 1.0), gain: 0.60 * w }) }
    play_tape(mut d.hits, k.metal, t, Reel { skip: 0.0, long: 1.4, up: 0.0005, down: 1.2, speed: 0.80, pan, gain: 0.12 * w })
    if w > 0.6 { play_tape(mut d.hits, k.blast, t, Reel { long: 0.6 + 2.4 * w, up: 0.0005, down: 0.5 + 2.0 * w, pan, gain: 0.62 * w }) }
    if w > 0.9 {
        play_tape(mut d.hits, k.long_blast, t, Reel { long: 3.5, up: 0.002, down: 3.0, gain: 0.45 * w })
        play_tape(mut d.hits, k.thunder, t, Reel { long: 1.6, up: 0.002, down: 1.4, speed: 1.15, gain: 0.24 * w })
    }
}
/// Recorded air that climbs and stops dead at \`t\`: the reversed cymbal, and \`long\` seconds of the riser under it.
priv fn swell_to(mut d: Desk, k: Shelf, t: f32, long: f64, gain: f64) {
    play_tape(mut d.bed, k.climb, t - long.to_f32(), Reel { skip: 6.05 - long, long, up: 0.4 * long, down: 0.02, gain: 0.34 * gain })
    let short = std.num.min(long, 3.0)
    play_tape(mut d.bed, k.cymbal, t - short.to_f32(), Reel { skip: 3.05 - short, long: short, up: 0.3 * short, down: 0.012, gain: 0.30 * gain })
}
/// A passage of the score, cut on the picture.
priv fn score(mut d: Desk, name: str, t: f32, r: Reel) needs { std.sys.Fs, std.sys.Stdio } { play_tape(mut d.bed, tape(name), t, r) }

/// The lamps die, a man stands in the dark, a beam finds him, the hall opens, and the table waits.
priv fn prologue(mut d: Desk, k: Shelf, until: f32) needs { std.sys.Fs, std.sys.Stdio } {
    let lamp: u64 = 0
    let dark = bloodshot.salle_stj.CUT_HERO
    let first_off = dark
    for c in bloodshot.salle_stj.CUES {
        let t = c.t
        let n = lamp.to_f64()
        match c.kind {
            .LampOff => {
                first_off = std.f32.min(first_off, t)
                lamp_hum(mut d.works, t, c.pan * 2.0, 0.6 * n, 0.010)
                let near = 0.62 + 0.06 * n
                let pan = std.f32.clamp(c.pan * 3.0, -0.8, 0.8)
                // A real breaker each time, a little slower and deeper, and the arc it draws.
                play_tape(mut d.works, k.breaker, t, Reel { skip: 0.5 * (lamp % 2).to_f64(), long: 0.45, up: 0.0005, down: 0.25, speed: 0.95 - 0.045 * n, pan, gain: 0.60 * near })
                crackle(mut d.works, t, 0.22, -pan, 0.30 * near)
                lamp += 1
            }
            _ => {}
        }
    }
    play_tape(mut d.works, k.ballast, 0.0, Reel { long: first_off.to_f64() + 0.25, up: 0.4, down: 0.25, gain: 0.12 })

    // The first drums of the score come in under the lamps; their accent falls on the cut to the man. Then nothing.
    let mute = FACE_HIT - 0.78
    score(mut d, "m-sombre", dark - 2.0, Reel { long: (mute - dark + 2.0).to_f64(), up: 1.6, down: 0.10, gain: 0.95 })
    play_tape(mut d.works, k.soles, mute + 0.40, Reel { skip: 0.5, long: 0.24, up: 0.003, down: 0.06, pan: -0.15, gain: 0.26 })

    // The beam finds him. He does not understand.
    play_tape(mut d.hits, k.breaker, FACE_HIT, Reel { skip: 0.0, long: 0.60, up: 0.0005, down: 0.3, speed: 0.62, gain: 0.75 })
    impact(mut d, k, FACE_HIT, 0.62, 0.0)
    score(mut d, "m-rayon", FACE_HIT - 0.03, Reel { long: 2.2, up: 0.002, down: 1.0, gain: 0.80 })
    play_tape(mut d.voices, k.huh, HUH_AT, Reel { long: 0.60, up: 0.002, down: 0.05, gain: HUH })

    // Arch after arch: six large switches that sink into one long swell.
    let back = bloodshot.salle_stj.CUT_BACK
    play_tape(mut d.works, k.ballast, back, Reel { long: (OPEN - back).to_f64(), up: 0.10, down: 0.05, gain: 0.09 })
    for i in 0..ARCHES {
        let u = i.to_f64() / (ARCHES - 1).to_f64()
        let t = arch_at(i)
        let pan: f32 = (if i % 2 == 0 { -1.0 } else { 1.0 }) * (0.25 + 0.35 * u.to_f32())
        play_tape(mut d.works, k.breaker, t, Reel { skip: 0.5 * (i % 4).to_f64(), long: 0.60, up: 0.0005, down: 0.35, speed: 0.58 + 0.04 * (i * 5 % 3).to_f64(), pan, gain: 0.34 - 0.10 * u })
        crackle(mut d.works, t, 0.24, -pan, 0.16)
        if i % 3 == 0 { impact(mut d, k, t, 0.40 + 0.15 * u, pan) }
    }
    score(mut d, "m-retour", OPEN - 0.80, Reel { long: 0.80, up: 0.10, down: 0.012, gain: 0.75 })
    swell_to(mut d, k, OPEN, 1.45, 1.0)

    // Everything opens on the brass, and stops for the table.
    let table = bloodshot.salle_stj.CUT_TABLE
    let flight = bloodshot.salle_stj.CUT_SHOW
    impact(mut d, k, OPEN, 1.15, 0.0)
    score(mut d, "m-coup", OPEN - 0.07, Reel { long: (table - OPEN).to_f64() + 0.55, up: 0.002, down: 0.60, gain: 1.05 })
    play_tape(mut d.works, k.whips, bloodshot.salle_stj.SIDES_AT - 0.10, Reel { skip: 0.0, long: 0.45, up: 0.02, down: 0.2, speed: 0.8, pan: -0.7, gain: 0.22 })
    play_tape(mut d.works, k.slow_air, table - 0.62, Reel { long: 1.5, up: 0.05, down: 0.5, gain: 0.20 })
    score(mut d, "m-table", table - 0.05, Reel { long: (flight - table).to_f64() + 0.35, up: 0.35, down: 0.50, gain: 0.80 })
    // The rise to the match, cut on the face.
    impact(mut d, k, flight, 0.60, 0.0)
    score(mut d, "m-montee", flight - 0.07, Reel { long: (until - flight).to_f64() + 0.12, up: 0.06, down: 0.05, gain: 1.0 })
    swell_to(mut d, k, until, (until - flight).to_f64(), 0.9)
}

/// One contact of the match, in front of everything. \`wood\` is the racket; otherwise the ball is on the table.
/// Slowed pictures get the same click with a larger, longer one under it.
`);
r('people: audio.sfx.Track, under_hits','people: audio.sfx.Track, voices: audio.sfx.Track, under_hits');
r('people: audio.sfx.Track.new(len, RATE), under_hits','people: audio.sfx.Track.new(len, RATE), voices: audio.sfx.Track.new(len, RATE), under_hits');
r('    let loop_w: f32 = 0.0\n','    let win_w: f32 = 0.0\n');
r('loop_at = t\n                loop_w = e.w } }','loop_at = t } }');
r('.Counter => { if e.by == 1u8 { win = t }','.Counter => { if e.by == 1u8 { win = t\n                win_w = e.w }');
cut('    // The picture runs again once','    // --- The ball.',`    let show = offset >= bloodshot.salle_stj.PROLOGUE_S
    if show { prologue(mut d, k, offset) }

`);
r('if reply > freed { spin_sound(mut d, k, reply, 0.5, 0.75, 0.085) }','if reply > 0.0 { spin_sound(mut d, k, reply, 0.5, 0.75, 0.085) }');
cut('    // --- Face to face: held strings','    // --- The people.',`    // --- Face to face. The climax rings out over the hush, with the deep drums of the score under it.
    play_tape(mut d.ball, k.whips, serve - 0.14, Reel { skip: 0.6, long: 0.45, up: 0.04, down: 0.2, speed: 0.8, pan: -0.3, gain: 0.12 })
    brush(mut d.ball, serve, 0.10, -0.4, 0.20)
    score(mut d, "m-service", offset, Reel { long: 4.4, up: 0.004, down: 1.2, gain: 0.85 })

    // --- The rally. The score climbs for four seconds and breaks off on our last ball.
    let lead: f32 = 4.07
    score(mut d, "m-echange", win - lead, Reel { long: lead.to_f64() + 1.9, up: 0.9, down: 1.5, gain: 1.0 })
    impact(mut d, k, loop_at, 0.55, -0.2)
    if reply > 0.0 { impact(mut d, k, reply, 0.50, 0.3) }
    swell_to(mut d, k, win - 0.05, 2.2, 0.8)

    // --- The last ball, almost still: a blast that sinks, air, the hum of the ball, a heart.
    impact(mut d, k, win, 1.0, 0.0)
    let turn_i = std.num.min(((win_w - SERVE_W) / DT).to_u64() + 2, court.turn.len() - 1)
    let turns = court.turn[turn_i].length() / std.f32.TAU
    spinning(mut d.works, offset, win - offset + 0.12, point - offset - 0.35, turns * 0.55, 0.16)
    play_tape(mut d.works, k.slow_air, win - 0.05, Reel { skip: 0.25, long: 2.0, up: 0.05, down: 0.9, speed: 0.55, pan: 0.15, gain: 0.42 })
    crackle(mut d.works, win + 0.12, 0.8, 0.3, 0.20)
    for i in 0..2u64 { play_tape(mut d.works, k.heart, win + 0.42 + 0.74 * i.to_f32(), Reel { skip: 0.48, long: 0.72, up: 0.004, down: 0.15, speed: 1.15, gain: 0.55 + 0.15 * i.to_f64() }) }

    // --- It lands, and everything comes back.
    let back_in = 0.80
    score(mut d, "m-retour", point - back_in, Reel { long: 0.80 + 1.25, up: 0.10, down: 0.25, gain: 1.15 })
    swell_to(mut d, k, point, 1.3, 0.9)
    impact(mut d, k, point, 1.30, 0.0)
    // The last bars of the score, up to their final chord on the logo.
    score(mut d, "m-fin", logo - 1.07, Reel { long: (whole - logo).to_f64() + 1.05, up: 0.22, down: 0.9, gain: 1.15 })
    swell_to(mut d, k, logo, 1.0, 0.7)
    impact(mut d, k, logo, 1.20, 0.0)

    let shout = offset + SHOUT_AT
    d.under_voice.push(Dip { t: shout + 0.02, long: 0.52, to: 0.50, lead: 0.05 })
    if show { d.under_voice.push(Dip { t: HUH_AT, long: 0.40, to: 0.45, lead: 0.05 }) }
    play_tape(mut d.voices, k.cry, shout, Reel { long: 0.9, up: 0.001, down: 0.1, pan: -0.06, gain: SHOUT })

`);
r('under_ball: Vec<Dip> }','under_ball: Vec<Dip>, under_voice: Vec<Dip> }');r('under_ball: [] }','under_ball: [], under_voice: [] }');
const i0=s.indexOf('    let first: f32 = if show'),i1=s.indexOf('    voice(mut d.people, 260.0');
s=s.slice(0,i0)+`    let first: f32 = if show { arch_at(0) } else { 0.0 }
    play_tape(mut d.people, k.murmur, first, Reel { long: (win + 0.3 - first).to_f64(), up: 1.0, down: 0.3, gain: 0.55 })
    if show {
        play_tape(mut d.people, k.roar, OPEN - 0.45, Reel { skip: ROAR_AT - 0.45, long: 2.6, up: 0.30, down: 1.5, gain: 0.60 })
        play_tape(mut d.people, k.roar, offset - 1.7, Reel { skip: ROAR_AT - 1.5, long: 2.9, up: 0.9, down: 1.2, gain: 0.45 })
        ride_track(mut d.people, [[0.0, 1.0], [OPEN + 0.70, 1.0], [bloodshot.salle_stj.CUT_TABLE + 0.35, 0.28], [bloodshot.salle_stj.CUT_SHOW, 0.40], [offset - 0.4, 1.0]])
    }
    if reply > 0.0 { play_tape(mut d.people, k.ooh, reply - 0.10, Reel { skip: 0.1, long: 1.0, up: 0.20, down: 0.50, speed: 1.08, gain: 0.55 }) }
    ride_track(mut d.people, [[0.0, 1.0], [offset - 0.1, 1.0], [offset + 0.8, 0.45], [serve - 0.6, 0.28], [serve + 0.3, 0.40], [win - 0.9, 1.0], [win, 1.2], [win + 0.12, 0.10], [point, 0.10]])
    // Held breath, then the whole hall at once.
    play_tape(mut d.people, k.roar, point - 0.25, Reel { skip: ROAR_AT - 0.10, long: (whole - point).to_f64() + 0.25, up: 0.25, down: 1.4, gain: 1.45 })
    play_tape(mut d.people, k.claps, point + 0.25, Reel { long: (whole - point).to_f64() - 0.25, up: 0.5, down: 1.2, gain: 0.50 })
    ride_track(mut d.people, [[0.0, 1.0], [logo - 0.3, 1.0], [logo + 0.15, 0.55], [whole, 0.70]])

    // --- The desk.
    voice(mut d.bed, 28.0, 2500.0, 1.12)
`+s.slice(i1);
r('    hollow(mut d.people, 1100.0, 0.50)\n','');s=s.replace(/\/\/\/ Hollows a track[\s\S]*?\n}\n\n?/,'');
r('    in_the_hall(mut d.bed, 1.9, -14.0)\n','    in_the_hall(mut d.bed, 1.6, -21.0)\n    voice(mut d.voices, 110.0, 2200.0, 1.15)\n');
r('    make_room(mut d.hits, d.under_ball.view_of())\n','    make_room(mut d.hits, d.under_ball.view_of())\n    make_room(mut d.bed, d.under_voice.view_of())\n    make_room(mut d.hits, d.under_voice.view_of())\n    make_room(mut d.people, d.under_voice.view_of())\n');
s=s.split('MIX[4] * d.people.samples[i]').join('MIX[4] * d.people.samples[i] + d.voices.samples[i]');
r('y - 0.14 * chest[i % 2].step(y) + 0.30 * edge[i % 2].step(y)','0.9 * y + 0.10 * edge[i % 2].step(y)');
s=s.replace(/    \/\/ Less chest, more edge\.\n    let chest[^\n]*\n/,'');
r('.master_clean(-14.5, -3.8)','.master_clean(-14.2, -3.0)');
fs.writeFileSync(dst,s);
