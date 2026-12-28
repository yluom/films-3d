#!/usr/bin/env python3
"""autres.py <balle_de_match folder> : the lines the acting needs in main.blood and camera.blood."""
import sys
d=sys.argv[1]
E={'main.blood':[
("squash_at(who, f0), squash_at(who, f1))\n    bloodshot.balle_de_match.props.racket(r.props, mut s, racket_at(a.play","squash_at(who, f0), squash_at(who, f1), sway_at(a.play, w0), sway_at(a.play, w1))\n    bloodshot.balle_de_match.props.racket(r.props, mut s, racket_at(a.play"),
("squash_at(who, f0), squash_at(who, f1))\n    bloodshot.balle_de_match.props.racket(r.props, mut s, racket_at(p","squash_at(who, f0), squash_at(who, f1), sway_at(p, u0), sway_at(p, u1))\n    bloodshot.balle_de_match.props.racket(r.props, mut s, racket_at(p"),
],'camera.blood':[
("v(-1.58, 0.15, 0.84).lerp(v(-1.70, 0.13, 0.73), creep)","v(-1.83, 0.15, 0.84).lerp(v(-1.95, 0.13, 0.73), creep)"),
("v(-2.00, 0.25, -0.60).lerp(v(-1.98, 0.27, -0.60), creep)","v(-2.25, 0.25, -0.60).lerp(v(-2.23, 0.27, -0.60), creep)"),
("aim.lerp(v(-2.07, 0.13, -0.41), k2)","aim.lerp(v(-2.20, 0.13, -0.55), k2)"),
("v(1.98, 0.36, 0.24).lerp(v(2.16, 0.46, 0.06), ease((u - 0.25) / 0.55))","v(1.98, 0.36, 0.20).lerp(v(2.16, 0.44, 0.44), ease((u - 0.32) / 0.50))"),
("v(-1.93, 0.12, 0.92).lerp(v(-2.03, 0.11, 0.80), u)","v(-2.28, 0.12, 0.92).lerp(v(-2.38, 0.11, 0.80), u)"),
("v(-2.42, 0.34, -0.50).lerp(v(-2.36, 0.38, -0.50)","v(-2.72, 0.34, -0.50).lerp(v(-2.66, 0.38, -0.50)"),
("v(-2.50, 0.29, -0.30), 25.0","v(-2.85, 0.29, -0.55), 25.0"),
("let aim = v(1.2, 0.02, -0.30)","let aim = v(1.2, -0.03, -0.17)"),
]}
for f,L in E.items():
    s=open(f'{d}/{f}').read()
    for a,b in L:
        if b in s:continue
        if a not in s:print('NOT FOUND in',f,':',a[:90]);continue
        s=s.replace(a,b)
    open(f'{d}/{f}','w').write(s)
