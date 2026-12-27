"""Writes index.html: film + tracked labels + closing line. python build.py <folder with s04.json s05.json s06.json>"""
import json, sys, os
OFF = 8.                                          # film time of the old 5.5 s mark and later: +5.5 intro, +2.5 his-eyes shot
D = {k: v for x in ("s04", "s05", "s06") for k, v in json.load(open(f"{sys.argv[1]}/{x}.json")).items()}
#   id, point, shot start, from frame, to frame, dx, dy, title, line, colour
L = [("motor", "MOTOR", 8, 17, 52, -300, -170, "MOTOR", "makes the rotation", "#ff8a3c"), ("gears", "GEARS", 8, 17, 57, 120, 90, "GEARS", "add force", "#ff8a3c"), ("knee", "KNEE", 8, 60, 84, 330, 90, "KNEE", "bends", "#4cc9ff"),
     ("ctrl", "CONTROLLER", 11.5, 28, 60, 300, -250, "CONTROLLER", "runs every command", "#4cc9ff"),
     ("kid", "KID", 14, 17, 48, 0, -30, "KID", "5.1 m", "#4cc9ff"), ("crate", "CRATE", 14, 23, 48, 170, 110, "CRATE", "5.2 m", "#ff8a3c"), ("gear", "GEAR", 14, 29, 48, -170, -150, "GEAR", "6.2 m", "#ff8a3c")]
H = []; J = []
for id_, p, s0, a, b, dx, dy, t, sub, c in L:
    P = D[p]; st = s0+OFF+(a-1)/24; d = (b-a+1)/24; idx = list(range(a-1, b)); n = len(idx)
    W, Ht = abs(dx), abs(dy); x0, y0 = min(0, dx), min(0, dy)
    line = "" if id_ == "kid" else f'<svg class="ln" style="left:{x0}px;top:{y0}px" width="{max(2,W)}" height="{max(2,Ht)}"><path id="{id_}-l" d="M{-x0} {-y0} L{dx-x0} {dy-y0}" stroke="{c}" stroke-width="3" fill="none" pathLength="1" stroke-dasharray="1" /></svg><i class="dot" style="background:{c}"></i>'
    H.append(f'''      <div id="{id_}" class="clip lab" data-start="{st:.4f}" data-duration="{d:.4f}" data-track-index="2" data-layout-allow-overflow>
        <div id="{id_}-m" class="mv">{line}<div id="{id_}-t" class="tx" style="left:{dx}px;top:{dy}px"><b>{t}</b><span style="color:{c}">{sub}</span></div></div>
      </div>''')
    J.append(f'tl.fromTo("#{id_}-m",{{x:{P[idx[0]][0]},y:{P[idx[0]][1]}}},{{keyframes:{{x:{[P[i][0] for i in idx]},y:{[P[i][1] for i in idx]}}},ease:"none",duration:{(n-1)/24:.4f},immediateRender:false}},{st:.4f});')
    if id_ != "kid": J.append(f'tl.fromTo("#{id_}-l",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.25,ease:"power2.out"}},{st:.4f});')
    J.append(f'tl.fromTo("#{id_}-t",{{opacity:0}},{{opacity:1,duration:.2}},{st+.14:.4f});')
    if b < {8: 84, 11.5: 60, 14: 48}[s0]: J.append(f'tl.to("#{id_}",{{opacity:0,duration:.16}},{st+d-.18:.4f});')
html = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #03060f; }}
      #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; font-family: "Inter", sans-serif; color: #fff; background: #03060f; }}
      #film {{ position: absolute; inset: 0; width: 1920px; height: 1080px; object-fit: cover; }}
      .lab {{ position: absolute; inset: 0; z-index: 2; }}
      .mv {{ position: absolute; left: 0; top: 0; width: 0; height: 0; }}
      .ln {{ position: absolute; overflow: visible; }}
      .dot {{ position: absolute; left: -8px; top: -8px; width: 16px; height: 16px; border-radius: 50%; }}
      .tx {{ position: absolute; white-space: nowrap; transform: translateY(-100%); padding: 0 0 10px 0; text-shadow: 0 2px 18px rgba(2, 6, 20, .95), 0 0 4px rgba(2, 6, 20, .8); }}
      .tx b {{ display: block; font-size: 52px; line-height: 1; font-weight: 800; letter-spacing: -.01em; }}
      .tx span {{ display: block; margin-top: 8px; font-size: 34px; line-height: 1.1; font-weight: 600; }}
      #end {{ position: absolute; inset: 0; z-index: 3; }}
      #scrim {{ position: absolute; inset: 0; background: linear-gradient(90deg, rgba(2, 5, 16, 0) 46%, rgba(2, 5, 16, .80) 68%, rgba(2, 5, 16, .88) 100%); }}
      #line {{ position: absolute; left: 1110px; top: 372px; font-size: 76px; line-height: 1.12; font-weight: 800; letter-spacing: -.025em; }}
      #line span {{ display: block; }}
      #black {{ position: absolute; inset: 0; background: #03060f; z-index: 9; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="40" data-width="1920" data-height="1080">
      <video id="film" class="clip" src="assets/film.mp4" data-start="0" data-duration="40" data-track-index="0" muted playsinline></video>
      <audio id="score" src="assets/score.wav" data-start="0" data-duration="40" data-track-index="1" data-volume="1"></audio>
{chr(10).join(H)}
      <div id="end" class="clip" data-start="37.5" data-duration="2.5" data-track-index="2">
        <div id="scrim"></div>
        <div id="line"><span id="l1">EVERY GREAT</span><span id="l2">INVENTION STARTS</span><span id="l3">WITH AN IDEA.</span></div>
      </div>
      <div id="fade" class="clip" data-start="0" data-duration="40" data-track-index="3"><div id="black"></div></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {(chr(10)+"      ").join(J)}
      tl.fromTo("#scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: .5 }}, 37.5);
      ["#l1", "#l2", "#l3"].forEach((id, i) => tl.fromTo(id, {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, 37.54 + i * .07));
      tl.fromTo("#black", {{ opacity: .6 }}, {{ opacity: 0, duration: .3, ease: "none" }}, 0);
      tl.to("#black", {{ opacity: 1, duration: .25, ease: "none" }}, 39.73);
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html"), "w").write(html)
