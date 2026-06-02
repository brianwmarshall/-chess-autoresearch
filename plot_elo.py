#!/usr/bin/env python3
"""
Plot ELO progression from autoresearch_log.jsonl
Run any time: python3 plot_elo.py
"""
import json
import os

LOG_FILE = "/Users/brianmarshall/Downloads/autoresearch_log.jsonl"
OUT_FILE = "/Users/brianmarshall/Downloads/elo_progress.html"

def load_log():
    if not os.path.exists(LOG_FILE):
        print(f"No log file yet at {LOG_FILE}")
        return []
    entries = []
    with open(LOG_FILE) as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return entries

def make_chart(entries):
    exps    = [0] + [e["experiment"] for e in entries]
    elos    = [1423.0] + [e["elo_after"] for e in entries]
    descs   = ["Baseline"] + [e["description"] for e in entries]
    kept    = [True] + [e["kept"] for e in entries]
    deltas  = [0.0] + [e["delta"] for e in entries]

    points_js = []
    for i, (exp, elo, desc, k, d) in enumerate(zip(exps, elos, descs, kept, deltas)):
        color = "#22c55e" if k else "#ef4444"
        sign = "+" if d >= 0 else ""
        tip = desc.replace("'", "\\'")
        points_js.append(f'{{x:{exp},y:{elo},color:"{color}",tip:"{tip} ({sign}{d})",kept:{str(k).lower()}}}')

    points_str = ",\n    ".join(points_js)

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Chess AutoResearch - ELO Progress</title>
<style>
  body {{ font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 20px; }}
  h1 {{ color: #38bdf8; margin-bottom: 4px; }}
  p  {{ color: #94a3b8; margin-top: 0; }}
  canvas {{ background: #1e293b; border-radius: 12px; display: block; margin: 20px auto; }}
  #tooltip {{ position: absolute; background: #334155; border: 1px solid #475569;
              border-radius: 8px; padding: 8px 12px; font-size: 13px; pointer-events: none;
              display: none; max-width: 260px; line-height: 1.5; }}
  .legend {{ display: flex; gap: 24px; margin: 0 auto 10px; max-width: 860px; }}
  .dot {{ width: 12px; height: 12px; border-radius: 50%; display: inline-block; margin-right: 6px; vertical-align: middle; }}
</style>
</head>
<body>
<h1>Chess AutoResearch — ELO Progression</h1>
<p>TorchChess vs Moonfish &nbsp;|&nbsp; Baseline: 1423 &nbsp;|&nbsp; Green = kept &nbsp;Red = reverted</p>
<div class="legend">
  <span><span class="dot" style="background:#22c55e"></span>Kept</span>
  <span><span class="dot" style="background:#ef4444"></span>Reverted</span>
  <span><span class="dot" style="background:#38bdf8"></span>Best ELO line</span>
</div>
<canvas id="c" width="860" height="420"></canvas>
<div id="tooltip"></div>
<script>
const data = [
    {points_str}
];

const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
const PAD = {{top:30, right:30, bottom:50, left:70}};
const W = canvas.width - PAD.left - PAD.right;
const H = canvas.height - PAD.top - PAD.bottom;

const xs = data.map(d=>d.x);
const ys = data.map(d=>d.y);
const minX = Math.min(...xs), maxX = Math.max(...xs, 1);
const minY = Math.min(...ys) - 50, maxY = Math.max(...ys) + 50;

function px(x) {{ return PAD.left + (x - minX) / (maxX - minX || 1) * W; }}
function py(y) {{ return PAD.top  + (1 - (y - minY) / (maxY - minY)) * H; }}

// Grid
ctx.strokeStyle = '#334155'; ctx.lineWidth = 1;
for (let v = Math.ceil(minY/50)*50; v <= maxY; v += 50) {{
    ctx.beginPath(); ctx.moveTo(PAD.left, py(v)); ctx.lineTo(PAD.left+W, py(v)); ctx.stroke();
    ctx.fillStyle='#64748b'; ctx.font='12px system-ui'; ctx.textAlign='right';
    ctx.fillText(v, PAD.left-8, py(v)+4);
}}
for (let i = 0; i <= maxX; i++) {{
    ctx.beginPath(); ctx.moveTo(px(i), PAD.top); ctx.lineTo(px(i), PAD.top+H); ctx.stroke();
    ctx.fillStyle='#64748b'; ctx.font='12px system-ui'; ctx.textAlign='center';
    ctx.fillText(i, px(i), PAD.top+H+18);
}}

// Axes labels
ctx.fillStyle='#94a3b8'; ctx.font='13px system-ui';
ctx.textAlign='center'; ctx.fillText('Experiment #', PAD.left+W/2, canvas.height-4);
ctx.save(); ctx.translate(16, PAD.top+H/2); ctx.rotate(-Math.PI/2);
ctx.fillText('TorchChess ELO', 0, 0); ctx.restore();

// Best ELO line
let best = data[0].y;
ctx.strokeStyle='#38bdf8'; ctx.lineWidth=2; ctx.setLineDash([6,3]);
ctx.beginPath();
data.forEach((d,i) => {{
    if (d.y > best) best = d.y;
    i===0 ? ctx.moveTo(px(d.x), py(best)) : ctx.lineTo(px(d.x), py(best));
}});
ctx.stroke(); ctx.setLineDash([]);

// Scatter dots
data.forEach(d => {{
    ctx.beginPath();
    ctx.arc(px(d.x), py(d.y), 7, 0, Math.PI*2);
    ctx.fillStyle = d.color;
    ctx.fill();
    ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 2;
    ctx.stroke();
}});

// Tooltip
const tip = document.getElementById('tooltip');
canvas.addEventListener('mousemove', e => {{
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    let found = null;
    data.forEach(d => {{
        const dx = px(d.x)-mx, dy = py(d.y)-my;
        if (Math.sqrt(dx*dx+dy*dy) < 12) found = d;
    }});
    if (found) {{
        tip.style.display='block';
        tip.style.left=(e.clientX+12)+'px';
        tip.style.top=(e.clientY-10)+'px';
        tip.innerHTML = `<b>Exp ${{found.x}}</b>: ${{found.tip}}<br>ELO: <b>${{found.y}}</b>`;
    }} else {{ tip.style.display='none'; }}
}});
</script>
</body>
</html>"""
    with open(OUT_FILE, "w") as f:
        f.write(html)
    print(f"Chart saved to {OUT_FILE}")
    os.system(f"open '{OUT_FILE}'")

entries = load_log()
if not entries:
    print("No experiments logged yet. Run autoresearch_loop.py first.")
else:
    print(f"Found {len(entries)} experiments.")
    make_chart(entries)
