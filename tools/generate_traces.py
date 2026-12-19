#!/usr/bin/env python3
"""Build the CSS-only work traces. Uses only the Python standard library."""
import argparse
from pathlib import Path
import re
from urllib.parse import quote, unquote
import xml.etree.ElementTree as ET

START = '/* BEGIN generated work traces */'
END = '/* END generated work traces */'
# Visual order within a given effort, from quiet to active.
MODELS = [
    'gpt-5.6-luna', 'gpt-6-luna', 'gpt-6.1-terra', 'gpt-6-sol',
    'gpt-6.1-sol', 'gpt-6.2-sol', 'gpt-6-astra', 'gpt-6.2-astra', 'gpt-6.3-astra',
]
EFFORT = ['low', 'medium', 'high', 'xhigh', 'max', 'ultra', 'persistent']
# The last seven models have Ultra. Only the final model has Persistent.
CEILINGS = [4, 4, 5, 5, 5, 5, 5, 5, 6]
PROFILES = [(m, e) for j, e in enumerate(EFFORT) for i, m in enumerate(MODELS) if CEILINGS[i] >= j]
# One row per extra route. Each follows grid intersections on the existing 36 px grid.
ROUTES = [
    (1, 2, 5, 12, 25, 19, 8, 40), (9, 3, 8, 17, 27, 21, 11, 139),
    (13, 1, 6, 14, 28, 22, 9, 210), (2, 1, 5, 10, 26, 20, 12, 61),
    (7, 3, 9, 18, 28, 23, 6, 109), (16, 2, 7, 14, 25, 18, 10, 301),
    (18, 1, 4, 11, 26, 16, 7, 17),
]


def spec(i):
    if i == len(PROFILES)-1:
        return 96, 4.2
    return 36 + i, (160 + 4 * (i + i // 9)) / 100


def svg_url(svg):
    ET.fromstring(svg)
    return 'url("data:image/svg+xml,' + quote(svg, safe="/:,;= '()-") + '")'


def trace_geometry(d):
    coords = list(map(int, d[1:].split()))
    pts = list(zip(coords[::2], coords[1::2]))
    assert pts[0] == pts[-1] and all(x % 36 == 0 and y % 36 == 0 for x, y in pts)
    length = 0
    short = 'M%d %d' % pts[0]
    for (x, y), (u, v) in zip(pts, pts[1:]):
        assert u == x or v == y
        if u != x:
            short += 'H%d' % u
        if v != y:
            short += 'V%d' % v
        length += abs(x-u) + abs(y-v)
    return short, length


def read_idle(css, side):
    # Idle SVGs stay byte-for-byte unchanged. Reuse their paths, phases and velocities.
    idle = re.search(r'--ns-flow-' + side + r':-webkit-cross-fade\((url\("[^"]+"\))', css)[1]
    svg = ET.fromstring(unquote(idle.split(',', 1)[1][:-2]))
    base = []
    for p in svg.findall('.//{*}path')[::4]:
        trace_geometry(p.attrib['d'])
        anim = p[0].attrib
        px = sum(map(float, p.attrib['stroke-dasharray'].split()))
        base.append((p.attrib['d'], p.attrib['stroke'], -int(anim['from']), px / float(anim['dur'][:-1])))
    assert len(base) == 3
    return idle, base


def route(i):
    y0, a, b, c, d, e, f, phase = ROUTES[i]
    pts = [(a,0),(b,0),(b,2),(c,2),(c,1),(d,1),(d,4),(e,4),(e,5),(f,5),(f,3),(a,3),(a,0)]
    path = 'M' + ' '.join(f'{x*36} {(y0+(5-y if i in (1,2,5) else y))*36}' for x, y in pts)
    ink = ['#54c5d5','#ee5364','#f45563','#57c8d8','#f45563','#57c8d8','#54c5d5'][i]
    return path, ink, phase, (173 if i % 2 else 195) / 3


def strip(side, i, base):
    east = side == 'east'
    count, speed = spec(i)
    total = (count + (0 if east else 1)) // 2
    extra = total - 18
    anchor = 'xMaxYMin' if east else 'xMinYMin'
    flip = 'translate(1800 0) scale(-1 1) ' if east else ''
    svg = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1800 864' preserveAspectRatio='{anchor} slice' fill='none'><g transform='{flip}translate(.5 .5)'>"]
    turns = list(range(int(east), len(ROUTES), 2))
    # Split the increase between long paths and short runs near the edges.
    counts = [2, 2, 14 + extra // 2] + [0] * len(turns)
    for j in range(extra - extra // 2):
        counts[3 + j % len(turns)] += 1
    assert sum(counts) == total
    for j, ((path, ink, phase, px), n) in enumerate(zip(base + [route(k) for k in turns], counts)):
        if not n:
            continue
        d, length = trace_geometry(path)
        pitch = length / n
        assert pitch > 72
        # One clock per route. A dash always travels exactly one pitch per cycle,
        # so speed is independent of count and the seam never jumps.
        seconds = pitch / (speed * px)
        svg.append(f"<g stroke='{ink}'><animate attributeName='stroke-dashoffset' from='-{phase}' to='-{phase+pitch:.6f}' dur='{seconds:.9f}s' repeatCount='indefinite'/>")
        svg.append(f"<defs><path id='l{j}' d='{d}'/></defs>")
        svg.append(f"<use href='#l{j}' stroke-dasharray='72 {pitch-72:.6f}' stroke-width='3' opacity='.06'/>")
        svg.append(f"<use href='#l{j}' stroke-dasharray='72 {pitch-72:.6f}' opacity='.28'/>")
        for lead, span, opacity in [(29,43,'.55'),(59,13,'.88')]:
            svg.append(f"<use href='#l{j}' stroke-dasharray='0 {lead} {span} {pitch-72:.6f}' opacity='{opacity}'/>")
        svg.append('</g>')
    svg.append('</g></svg>')
    return svg_url(''.join(svg))


def prop(key, syntax, default):
    return f'@property --ns-{key} {{ syntax:"<{syntax}>"; inherits:false; initial-value:{default}; }}'


def generate(css):
    assert len(PROFILES) == len(set(PROFILES)) == 53
    theme = re.search(r':root\[data-codexthemes-theme="([^"]+)"\]', css)[1]
    host = f':root[data-codexthemes-theme="{theme}"]:not([data-reduced-motion=true]) [data-request-input-activity-root]:has([data-composer-placement="thread"])'
    trigger = '[data-composer-placement="thread"] button[data-composer-navigation-target="reasoning"]'
    halves = {s:read_idle(css, s) for s in ('west', 'east')}
    blank = svg_url("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1800 864'/>")
    lines = [START, '/* Same model and effort markers as the composer. All counts describe a complete two-sided tile. */',
             prop('profile', 'integer', 23), prop('speed', 'number', 1), prop('pulses', 'integer', 28)]
    lines += [prop('weight-'+str(i), 'number', 0) for i in range(len(PROFILES))]
    lines += ['@media (prefers-reduced-motion:no-preference) {',
              '  @supports (background-image:if(style(--ns-flow-mix:0%):none;else:none)) {',
              '    '+host+' {']
    def emit(s):
        lines.append('      '+s)
    emit('/* Unknown model gets the Sol baseline. Unknown effort gets High. */')
    emit('--ns-model-rank:5; --ns-offset:18; --ns-ceiling:43;')
    for token, rank in [('luna',1),('terra',2),('sol',5),('astra',8)]:
        emit(f'&:has({trigger} [data-model-selection-label*="-{token}" i]) {{ --ns-model-rank:{rank}; --ns-ceiling:{(36 if rank < 2 else 43)}; }}')
    for rank, slug in enumerate(MODELS):
        emit(f'&:has({trigger} [data-model-selection-label="{slug}" i]) {{ --ns-model-rank:{rank}; }}')
    for key, offset in zip(EFFORT[:-1] + ['minimal'], [0,9,18,27,36,43,0]):
        emit(f'&:has({trigger}[data-selected-reasoning-effort="{key}"]) {{ --ns-offset:{offset}; }}')
    emit('--ns-profile:calc(var(--ns-model-rank) + min(var(--ns-offset),var(--ns-ceiling)));')
    emit(f'&:has({trigger}[data-selected-reasoning-effort="persistent"]) {{ --ns-profile:52; }}')
    # Keep SVG assets in a flat rule so portable CSS validators can parse it linearly.
    lines += ['    }', '    '+host+' {']
    emit('--ns-speed:if(style(--ns-profile:52):4.2;else:calc(1.6 + .04 * (var(--ns-profile) + round(down, var(--ns-profile) / 9, 1))));')
    emit('--ns-pulses:if(style(--ns-profile:52):96;else:calc(36 + var(--ns-profile)));')
    emit('--ns-clear:'+blank+';')
    for side,(idle,_) in halves.items():
        emit(f'--ns-flow-{side}:-webkit-cross-fade({idle},var(--ns-clear),var(--ns-flow-mix));')
    emit('transition:--ns-flow-mix 650ms ease-in-out,')
    emit('  '+',\n        '.join(f'--ns-weight-{i} 520ms ease-in-out' for i in range(len(PROFILES)))+';')
    for i in range(len(PROFILES)):
        emit(f'--ns-weight-{i}:if(style(--ns-profile:{i}):1;else:0);')
    emit('/* Normalize interrupted transitions when the effort slider moves quickly. */')
    emit('--ns-total-weight:max(.001,' + ' + '.join(f'var(--ns-weight-{i})' for i in range(len(PROFILES))) + ');')
    emit('/* Keep inactive images out of the rendered layer list. The final comma joins the original idle layers. */')
    emit('--ns-work-traces:if(style(--ns-flow-mix:0%): ;else:')
    for i,(m,e) in enumerate(PROFILES):
        count,speed = spec(i)
        emit(f'  /* {i:02}: {m} / {e}, {count} pulses at {speed:.2f}x */')
        emit(f'  if(style(--ns-weight-{i}:0): ;else:')
        for side, align in [('west','left'),('east','right')]:
            image = strip(side,i,halves[side][1])
            emit(f'    -webkit-cross-fade(var(--ns-clear),{image},calc(var(--ns-weight-{i}) * var(--ns-flow-mix) / var(--ns-total-weight))) {align} top / 50% 864px repeat-y,')
        emit('  )')
    emit(');')
    lines += ['    }', '  }', '}', END]
    return '\n'.join(lines)


def rebuild(css):
    block = generate(css)
    if START in css:
        a, b = css.index(START), css.index(END)+len(END)
        return css[:a] + block + css[b:]
    assert css.count('    var(--ns-flow-west) left top') == 1
    css = css.replace('    var(--ns-flow-west) left top','    var(--ns-work-traces,) var(--ns-flow-west) left top')
    pos = css.rindex(':root', 0, css.index('  --ns-panel-grid:'))
    return css[:pos]+block+'\n\n'+css[pos:]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    path = root / 'theme.css'
    page = root / 'docs' / 'index.html'
    old, html = path.read_text(), page.read_text()
    assert html.count(old) == 1, 'The preview must embed the release CSS once'
    new = rebuild(old)
    if args.check:
        if old != new:
            raise SystemExit('Run tools/generate_traces.py to refresh the CSS and preview')
    else:
        path.write_text(new)
        page.write_text(html.replace(old, new))
    print(f'{len(PROFILES)} work profiles, CSS and preview in sync')
