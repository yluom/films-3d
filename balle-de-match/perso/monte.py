import re
def sub(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)>=1,(p,a);s=s.replace(a,b)
    open(p,'w').write(s)
B='src/examples/flagship/balle_de_match/';H='src/examples/flagship/salle_stj/'
sub(H+'chantier.blood',[('''@derive(Copy)
pub enum CueKind''','''/// The cut of the prologue. The scenes play on their own clock (`from`, the "scene second" of every key in the prologue);
/// a take shows them from film second `at`, at `speed`. The match starts at film second `MATCH_ON`, its scenes at `PROLOGUE_S`.
@derive(Copy)
pub struct Take { pub at: f32, pub from: f32, pub speed: f32 }
pub const MATCH_ON: f32 = 13.2
pub const TAKES: [Take; 9] = [
    Take { at: 0.0, from: 0.50, speed: 1.0 }        // The sign.
    Take { at: 2.1, from: 2.60, speed: 1.0 }        // The lamps die.
    Take { at: 3.6, from: 4.10, speed: 1.3095 }     // The rise in the dark.
    Take { at: 5.7, from: 6.85, speed: 1.0 }        // Clac, "huh?".
    Take { at: 6.9, from: 8.05, speed: 0.8334 }     // Black.
    Take { at: 7.8, from: 8.80, speed: 1.0 }        // The hit.
    Take { at: 9.3, from: 8.85, speed: 1.0 }        // The same instant from the front: the hero under the light.
    Take { at: 10.2, from: 10.60, speed: 1.9167 }   // The table.
    Take { at: 11.4, from: 12.90, speed: 1.1111 }   // The flight.
]
/// The take of the hero under the new light; its scene seconds are those of the hit.
pub const DAZZLE: u64 = 6
/// The take on screen at film second `f`; none in the match.
pub fn take_at(f: f32) -> ?u64 {
    if f + 0.0005 >= MATCH_ON { return null }
    let k: u64 = 0
    for i in 0..9 { if f + 0.0005 >= TAKES[i].at { k = i } }
    k
}
/// Scene second at film second `f`.
pub fn scene_at(f: f32) -> f32 {
    if let k = take_at(f) { TAKES[k].from + (f - TAKES[k].at) * TAKES[k].speed } else { f - MATCH_ON + PROLOGUE_S }
}
/// Film second at which scene second `s` is first seen (a scene second that is cut out gives the next cut).
pub fn film_at(s: f32) -> f32 {
    if s >= PROLOGUE_S { return s - PROLOGUE_S + MATCH_ON }
    for i in 0..9 {
        if i == DAZZLE { continue }
        let end = if i == 8 { MATCH_ON } else { TAKES[i + 1].at }
        let f = TAKES[i].at + std.f32.max(s - TAKES[i].from, 0.0) / TAKES[i].speed
        if f < end { return f }
    }
    MATCH_ON
}

@derive(Copy)
pub enum CueKind''')])
m=open(B+'main.blood').read()
def r(a,b,n=1):
    global m
    assert m.count(a)>=1,a;m=m.replace(a,b)
r('priv const TOTAL_S: f32 = 28.34','priv const TOTAL_S: f32 = 27.4')
r('MATCH_AT: f32 = 14.9 // The prologue ends here.','MATCH_AT: f32 = 14.9 // The prologue ends here, in scene seconds (see `salle_stj.TAKES`).\n/// Share of the shutter that the players get: their faces and rackets stay readable in the fast gestures.\npriv const CRISP: f32 = 0.45')
r('let film_t = bloodshot.secs(sample.t_ns)','let aired = bloodshot.secs(sample.t_ns)\n            let film_t = bloodshot.salle_stj.scene_at(aired) // Scene seconds: every key and light below is on this clock.\n            let dazzle = bloodshot.salle_stj.take_at(aired) == bloodshot.salle_stj.DAZZLE')
r('let shutter = stage.shutter_s','let shutter = stage.shutter_s\n            let still = CRISP * shutter')
r('let u1 = u0 + shutter\n                let t9 = sample.t_ns + bloodshot.sec(shutter.to_f64())','let u1 = u0 + still\n                let t9 = sample.t_ns + bloodshot.sec(shutter.to_f64())')
r('bloodshot.balle_de_match.props.ball(r.props, r.spin, mut stage.scene3d, 0.0, 0.0, waiting_ball(u0), waiting_ball(u1))','bloodshot.balle_de_match.props.ball(r.props, r.spin, mut stage.scene3d, 0.0, 0.0, waiting_ball(u0), waiting_ball(u0 + still))')
r('u0: f32, u1: f32, t0: u64, t1: u64) {','u0: f32, u1: f32, t0: u64, t1: u64) {\n    let f0 = DARK_AT + u0\n    let f1 = DARK_AT + u1')
r('w0: f32, w1: f32, t0: u64, t1: u64) {','w0: f32, w1: f32, f0: f32, f1: f32, t0: u64, t1: u64) {')
r('    let t = bloodshot.secs(t0)\n','')
r('mien(who, t), mien(who, bloodshot.secs(t1))','mien(who, f0), mien(who, f1)')
m=m.replace('bloodshot.secs(t0)','f0').replace('bloodshot.secs(t1)','f1')
r('let w1 = world(t + shutter)','let w1 = world(t + still)')
r('w0, w1, sample.t_ns, t1)','w0, w1, film_t, film_t + still, sample.t_ns, t1)')
i=m.index('    let cuts: Vec<u64> = [');j=m.index('\n',i)
print(m[i:j])
new='''    let cuts: Vec<u64> = []
    for k in 1..9 { cuts.push(at(bloodshot.salle_stj.TAKES[k].at)) }
    for c in [0.0f32, CUT_SERVE, SERVE_OUT, CUT_DIVE, CUT_SPIN, CUT_COUNTER, CUT_WINNER, CUT_COMET, CUT_WIDE, CUT_JOY, CUT_LOGO] { cuts.push(at(bloodshot.salle_stj.MATCH_ON + c)) }'''
m=m[:i]+new+m[j:]
r('seq.seek(at(bloodshot.salle_stj.CUT_LED))','seq.seek(at(bloodshot.salle_stj.film_at(bloodshot.salle_stj.BIG_HIT)))')
r('seq.seek(at(bloodshot.salle_stj.CUT_SHOW))','seq.seek(at(bloodshot.salle_stj.film_at(bloodshot.salle_stj.CUT_SHOW)))')
for x in('MATCH_AT))','MATCH_AT + CHASE_AT))','MATCH_AT + 7.85))'):r('seq.seek(at('+x,'seq.seek(at(bloodshot.salle_stj.MATCH_ON'+x[8:])
open(B+'main.blood','w').write(m)
sub(B+'rally.blood',[('FILM_S: f32 = 13.44','FILM_S: f32 = 14.2')])
sub(B+'camera.blood',[('CUT_SPIN: f32 = 5.62','CUT_SPIN: f32 = 5.80'),('CUT_COUNTER: f32 = 6.325','CUT_COUNTER: f32 = 6.10'),
('/// Their loop has gone: a turning view from the roof.\npriv const CUT_ROOF: f32 = 6.98\npriv const CUT_WINNER: f32 = 7.30','/// Their loop has gone: our player loads the last one. The view from the roof is off (it was too short to be read).\npriv const CUT_ROOF: f32 = 7.10\npriv const CUT_WINNER: f32 = 7.10'),
('CUT_COMET: f32 = 7.95','CUT_COMET: f32 = 8.15'),('CUT_WIDE: f32 = 9.19','CUT_WIDE: f32 = 8.95')])
