# Draws every card of the profile README into src/: hand-written cards (hero, links, work, numbers, terminal)
# and cards from live GitHub data (stats, heatmap, months).
# Run: GH_TOKEN=... python draw.py && python build.py   (build.py embeds subset fonts into img/)
# A GitHub Action runs both every night so the numbers stay current.
import datetime as dt, json, os, subprocess, urllib.request
from collections import defaultdict
from html import escape as esc

LOGIN = 'karthikeyansundaram2'
BG, PANEL, LINE, INK, MUTED, DIM, HOT, HOT_INK = '#0c0c0f', '#141418', '#26262c', '#f3f1ea', '#a4a4ac', '#73737c', '#ff5a1f', '#140804'

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''
# faint grid lines + a soft orange glow in the corner: the background of every big card
DEFS = f'''<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#18181d"/></pattern>
<radialGradient id="glow" cx="1" cy="0" r=".9"><stop offset="0" stop-color="{HOT}" stop-opacity=".16"/><stop offset="1" stop-color="{HOT}" stop-opacity="0"/></radialGradient></defs>'''

def card(w, h, glow=True):
    return (f'<rect width="{w}" height="{h}" rx="20" fill="{BG}"/><rect width="{w}" height="{h}" rx="20" fill="url(#g)"/>'
            + (f'<rect width="{w}" height="{h}" rx="20" fill="url(#glow)"/>' if glow else '')
            + f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="19.5" fill="none" stroke="{LINE}"/>')

def svg(name, w, h, aria, body, css='', glow=True):
    os.makedirs('src', exist_ok=True)
    open(f'src/{name}.svg', 'w').write(HEAD.format(w=w, h=h, a=esc(aria), css=css) + DEFS + card(w, h, glow) + body + '\n</svg>')

def title(x, y, text, size=32):
    return f'<text x="{x}" y="{y}" class="s up" font-size="{size}" font-weight="700" letter-spacing="-1" fill="{INK}">{text}</text>'

mw = lambda s, size: len(s) * size * .6          # JetBrains Mono advance is 0.6em
fmt = lambda n: f'{n:,}'

# ---------------------------------------------------------------- hero
# monogram: a K drawn as a signal trace inside a rounded square
MARK = f'''<rect x="0" y="0" width="132" height="132" rx="30" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<path d="M38 30 V102" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>
<path d="M96 30 L58 66 L96 102" fill="none" stroke="{HOT}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="58" cy="66" r="7" fill="{INK}"/>'''
chips = [('distributed systems', 1), ('real-time', 0), ('event-driven', 0), ('AWS serverless', 0), ('AI products', 0)]
x, cs = 214, []
for i, (t, hot) in enumerate(chips):
    cw = mw(t, 14) + 30
    cs.append(f'<g class="up" style="animation-delay:{.45 + i*.07:.2f}s"><rect x="{x:.0f}" y="216" width="{cw:.0f}" height="36" rx="18" fill="{PANEL}" stroke="{HOT if hot else LINE}"/>'
              f'<text x="{x + 15:.0f}" y="239" class="m" font-size="14" fill="{INK}">{t}</text></g>')
    x += cw + 10
svg('hero', 1200, 300, "Hi, I'm Karthi. Senior backend engineer. I build backends that stay fast and correct when traffic stops being polite. Open to remote roles.",
    css='.st{transform-box:fill-box;transform-origin:center;animation:st .6s cubic-bezier(.34,1.56,.64,1) .8s both}@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}'
        '.pu{animation:pu 2s ease-out infinite}@keyframes pu{0%{r:5px;opacity:.9}100%{r:14px;opacity:0}}',
    body=f'''
<g class="up" transform="translate(48,56)">{MARK}</g>
<text x="210" y="118" class="s up" font-size="68" font-weight="700" letter-spacing="-2.6" fill="{INK}" style="animation-delay:.1s">Hi, I'm</text>
<rect x="404" y="58" width="232" height="80" rx="14" fill="{HOT}" class="up" style="animation-delay:.2s"/>
<text x="420" y="118" class="s up" font-size="68" font-weight="700" letter-spacing="-2.6" fill="{HOT_INK}" style="animation-delay:.2s">Karthi</text>
<text x="212" y="178" class="s up" font-size="22" fill="#bdbdc4" style="animation-delay:.3s">Senior backend engineer. I build backends that stay fast when traffic stops being polite.</text>
{''.join(cs)}
<g class="st"><g transform="rotate(-4 1040 76)"><rect x="890" y="50" width="262" height="52" rx="12" fill="{INK}"/>
<circle cx="916" cy="76" r="5" fill="#22c55e"/><circle cx="916" cy="76" r="5" fill="none" stroke="#22c55e" stroke-width="2" class="pu"/>
<text x="932" y="82" class="m" font-size="17" font-weight="700" fill="{BG}">open to remote roles</text></g></g>''')

# ---------------------------------------------------------------- link buttons
for name, label, sub, hot in [('btn-portfolio', 'work.kaivonlabs.com', '', 1), ('btn-linkedin', 'LinkedIn', '', 0),
                              ('btn-kaivon', 'Kaivon Labs', 'studio', 0), ('btn-email', 'Email', '', 0)]:
    bw = int(mw(label, 17) + (mw(sub, 14) + 14 if sub else 0) + 44)
    fg, bg, bd = (HOT_INK, HOT, HOT) if hot else (INK, PANEL, LINE)
    open(f'src/{name}.svg', 'w').write(HEAD.format(w=bw, h=46, a=label, css='') + f'''<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>
<text x="22" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{label}{f'<tspan font-weight="400" fill="{MUTED}" font-size="14" dx="14">{sub}</tspan>' if sub else ''}</text>
</svg>''')

# ---------------------------------------------------------------- work cards (one SVG each, so each can link)
STATUS = {'live': ('#22c55e', 'LIVE · BETA'), 'shipped': (HOT, 'SHIPPED'), 'wip': ('#eab308', 'IN PROGRESS'), 'idea': ('#8b8b94', 'IN THE WORKS'),
          'built': (HOT, 'BUILT END TO END'), 'eng': ('#8b8b94', 'ENGINEER'), 'oss': ('#22c55e', 'OPEN SOURCE')}
WORK = [
    ('kanakku', 'Kanakku', 'live', 'Speak a GST invoice in Tamil, Hindi or English',
     ['Sarvam STT → LLM → a Rule-46 tax invoice with GSTIN', 'checks, CGST/SGST/IGST split and GSTR-1 exports'], 'PWA · Supabase · AWS SES · Razorpay'),
    ('stoik', 'Stoik', 'shipped', 'Crypto market-making engine for token issuers',
     ['Avellaneda–Stoikov reservation pricing, continuous', 'quoting and inventory-risk control'], '12 CEX + 5 DEX connectors'),
    ('avatar', 'Live Avatar', 'wip', 'Real-time talking avatar with voice sync',
     ['A lip-synced Indian character driven by Sarvam voice,', 'Tamil-first, self-hosted on cloud GPUs'], 'TTS · lip-sync · GPU inference'),
    ('aidev', 'AI Software Dev', 'idea', 'From an idea to a full working application',
     ['A Replit-style dev agent: specialised agents', 'that plan, build and test together'], 'LangGraph · multi-agent'),
    ('aadigo', 'Aadigo', 'built', 'Tokenised digital gold, backed 1:1',
     ['ERC-20 gold with a Proof-of-Reserve engine and', 'mint guards that enforce reserves ≥ supply'], 'Web3 · real-time buy/sell, mint & burn'),
    ('zodor', 'Zodor', 'eng', 'Real-world assets on Avalanche',
     ['Equity, real estate and carbon credits as compliant', 'tokens, with zero-knowledge KYC'], 'Web3 · passkey wallets · stablecoin gas'),
]
for key, name, st, lead, body, tags in WORK:
    col, lab = STATUS[st]
    pw = mw(lab, 12) + 28
    svg(f'work-{key}', 580, 250, f'{name} ({lab.lower()}): {lead}. {" ".join(body)} {tags}.', glow=False, body=f'''
<text x="36" y="66" class="s up" font-size="34" font-weight="700" letter-spacing="-1" fill="{INK}">{name}</text>
<g class="up" style="animation-delay:.1s"><rect x="{544 - pw:.0f}" y="38" width="{pw:.0f}" height="28" rx="14" fill="none" stroke="{col}"/>
<circle cx="{558 - pw:.0f}" cy="52" r="4" fill="{col}"/><text x="{568 - pw:.0f}" y="57" class="m" font-size="12" font-weight="700" fill="{col}">{lab}</text></g>
<text x="36" y="106" class="s up" font-size="19" font-weight="500" fill="{INK}" style="animation-delay:.15s">{esc(lead)}</text>
<text x="36" y="140" class="m" font-size="14" fill="{MUTED}">{esc(body[0])}</text>
<text x="36" y="162" class="m" font-size="14" fill="{MUTED}">{esc(body[1])}</text>
<line x1="36" y1="190.5" x2="544" y2="190.5" stroke="{LINE}"/>
<text x="36" y="219" class="m" font-size="13" fill="{DIM}">{esc(tags)}</text>
<text x="544" y="219" class="m" font-size="15" font-weight="700" fill="{HOT}" text-anchor="end">→</text>''')

svg('patternwise', 1200, 250, 'Patternwise, open source: learn interviews the way they actually work. 18 DSA pattern visualizers, 130+ lessons across LLD, system design and AI engineering, and an AI mock interviewer.', body=f'''
<text x="48" y="70" class="s up" font-size="40" font-weight="700" letter-spacing="-1.2" fill="{INK}">Patternwise</text>
<g class="up" style="animation-delay:.1s"><rect x="300" y="44" width="148" height="30" rx="15" fill="none" stroke="#22c55e"/><circle cx="318" cy="59" r="4" fill="#22c55e"/>
<text x="330" y="64" class="m" font-size="13" font-weight="700" fill="#22c55e">OPEN SOURCE</text></g>
<text x="48" y="112" class="s up" font-size="21" fill="#bdbdc4" style="animation-delay:.15s">Learn interviews the way they actually work: recognise the pattern, watch it run, practise it, defend it.</text>
''' + ''.join(f'''<g class="up" style="animation-delay:{.25 + i*.08:.2f}s"><rect x="{48 + i*372}" y="140" width="352" height="74" rx="14" fill="{PANEL}" stroke="{LINE}"/>
<text x="{70 + i*372}" y="186" class="s" font-size="30" font-weight="700" letter-spacing="-1" fill="{HOT}">{a}</text>
<text x="{70 + i*372 + len(a)*18 + 14:.0f}" y="184" class="m" font-size="14" fill="{MUTED}">{b}</text></g>'''
    for i, (a, b) in enumerate([('18', 'DSA visualizers'), ('130+', 'lessons, LLD to AI eng'), ('AI', 'mock interviewer')])))

# ---------------------------------------------------------------- numbers from production
NUMS = [('<5ms', 'live-session latency,', 'down from 200ms', 1), ('99%', 'uptime on a serverless', 'fitness platform', 0),
        ('+30%', 'peak launch-day', 'throughput', 0), ('−40%', 'release cycle time', 'with new CI/CD', 0)]
svg('numbers', 1200, 300, 'Numbers from production: live-session latency cut from 200ms to under 5ms, 99% uptime on a serverless fitness platform, 30% more peak launch-day throughput, 40% shorter release cycle.', body=title(48, 72, 'Numbers from production') +
    f'<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">10XU · Diagnal · Alter · LeagueX</text>' +
    ''.join(f'''<g class="up" style="animation-delay:{.15 + i*.1:.2f}s"><rect x="{48 + i*279}" y="106" width="263" height="156" rx="16" fill="{HOT if hot else PANEL}" stroke="{HOT if hot else LINE}"/>
<text x="{70 + i*279}" y="176" class="s" font-size="58" font-weight="700" letter-spacing="-2.4" fill="{HOT_INK if hot else INK}">{esc(big)}</text>
<text x="{70 + i*279}" y="212" class="m" font-size="14" fill="{'#4a1c0a' if hot else MUTED}">{a}</text><text x="{70 + i*279}" y="234" class="m" font-size="14" fill="{'#4a1c0a' if hot else MUTED}">{b}</text></g>'''
            for i, (big, a, b, hot) in enumerate(NUMS)))

# ---------------------------------------------------------------- terminal
lines = [('$', 'whoami', 'p'), ('', 'karthi  ·  senior backend engineer  ·  7+ years', 'b'),
         ('', 'queues, caches, WebSockets, and the boring guarantees that make them trustworthy.', 'o'),
         ('$', 'cat now.txt', 'p'), ('→', 'building Kaivon Labs: Kanakku is live, Live Avatar is next', 'n'),
         ('→', 'maintaining Patternwise, a free interview-prep platform (good first issues open)', 'n'),
         ('→', 'shipping with Claude Code every day: agents, evals, multi-model pipelines', 'n'),
         ('$', 'cat looking-for.txt', 'p'), ('→', 'senior backend / platform roles · remote worldwide · full-time or contract', 'h')]
y, out = 112, []
for i, (p, t, k) in enumerate(lines):
    if k == 'p' and i: y += 12
    pc = HOT if p == '$' else DIM
    tc = {'p': INK, 'b': INK, 'o': '#bdbdc4', 'n': '#dcdad3', 'h': HOT}[k]
    out.append(f'<g class="ty" style="animation-delay:{.4 + i*.3:.2f}s">' + (f'<text x="64" y="{y}" class="m" font-size="18" font-weight="700" fill="{pc}">{p}</text>' if p else '') +
               f'<text x="{90 if p else 64}" y="{y}" class="m" font-size="18" font-weight="{700 if k in "pbh" else 400}" fill="{tc}">{esc(t)}</text></g>')
    y += 34
H = y + 52
out.append(f'<g class="ty" style="animation-delay:{.4 + len(lines)*.3:.2f}s"><text x="64" y="{y + 12}" class="m" font-size="18" font-weight="700" fill="{HOT}">$</text><rect x="90" y="{y - 3}" width="11" height="20" fill="{HOT}" class="bl"/></g>')
svg('terminal', 1200, H + 20, 'whoami: Karthi, senior backend engineer, 7+ years. Now: building Kaivon Labs, maintaining Patternwise, shipping with Claude Code. Looking for senior backend or platform roles, remote worldwide, full-time or contract.',
    css='.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}', body=f'''
<rect x="24" y="24" width="1152" height="{H - 28}" rx="14" fill="#111115" stroke="{LINE}"/>
<circle cx="50" cy="52" r="6" fill="{HOT}"/><circle cx="70" cy="52" r="6" fill="#3a3a42"/><circle cx="90" cy="52" r="6" fill="#3a3a42"/>
<text x="600" y="57" class="m" font-size="14" fill="{DIM}" text-anchor="middle">karthi@kaivonlabs: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="{LINE}"/>
{''.join(out)}''')

# ---------------------------------------------------------------- live GitHub numbers
token = os.environ.get('GH_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
q = '{ user(login:"%s"){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }' % LOGIN
req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(), {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'})
cal = json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']
weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in w['contributionDays']] for w in cal['weeks']]
days = [d for w in weeks for d in w]
today = days[-1][0]

months = defaultdict(int)
for d, n in days: months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)} or dict(months)
bk = max(full, key=full.get)

run = best = 0
best_end = today
for d, n in days:
    run = run + 1 if n else 0
    if run > best: best, best_end = run, d
rec_day, rec_n = max(days, key=lambda x: x[1])
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'
tiles = [(fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
         (f'{best}d', ['longest streak, ending', f'{best_end.day} {best_end.strftime("%b %Y")}'], 0),
         (fmt(rec_n), ['record for a single day,', f'{rec_day.day} {rec_day.strftime("%b %Y")}'], 0)]
svg('stats', 1200, 316, f'On GitHub: {tiles[0][0]} contributions in the last year, a {best}-day longest streak, and {rec_n} contributions as a single-day record.',
    body=title(48, 72, 'On GitHub') + f'<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">{stamp}</text>' +
    ''.join(f'''<g class="up" style="animation-delay:{.15 + i*.1:.2f}s"><rect x="{48 + i*376}" y="108" width="352" height="168" rx="16" fill="{HOT if hot else PANEL}" stroke="{HOT if hot else LINE}"/>
<text x="{70 + i*376}" y="182" class="s" font-size="66" font-weight="700" letter-spacing="-2.4" fill="{HOT_INK if hot else INK}">{big}</text>
<text x="{70 + i*376}" y="220" class="m" font-size="14" fill="{'#4a1c0a' if hot else MUTED}">{s[0]}</text><text x="{70 + i*376}" y="242" class="m" font-size="14" fill="{'#4a1c0a' if hot else MUTED}">{s[1]}</text></g>'''
            for i, (big, s, hot) in enumerate(tiles)))

# heatmap: the last 26 weeks, one cell per day with its count
last = weeks[-26:]
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]
RAMP = [('#3a1a0e', '#f0b9a3'), ('#7a2f12', INK), ('#c44516', INK), (HOT, HOT_INK)]
def shade(n):
    return ('#16161b', '') if not n else RAMP[sum(n > c for c in cut)]
cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    x = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or ci == 0):
            seen.add(d.month); labels.append(f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="{MUTED}">{d.strftime("%b")}</text>')
        y = 128 + ((d.weekday() + 1) % 7) * 42.4
        bg, fg = shade(n)
        cells.append(f'<g class="pop" style="animation-delay:{ci*.025:.3f}s"><rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="8" fill="{bg}"/>' +
                     (f'<text x="{x+19:.1f}" y="{y+24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="{fg}" text-anchor="middle">{n}</text>' if n else '') + '</g>')
six = sum(n for w_ in last for _, n in w_)
legend = ''.join(f'<rect x="{1000 + k*22}" y="453" width="16" height="16" rx="4" fill="{c}"/>' for k, c in enumerate(['#16161b'] + [r[0] for r in RAMP]))
svg('heatmap', 1200, 490, f'{fmt(six)} contributions in the last 6 months, shown per day.',
    css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}', body=f'''
<text x="48" y="72" class="s up" font-size="34" font-weight="700" letter-spacing="-1" fill="{HOT}">{fmt(six)}<tspan fill="{INK}" font-size="22" font-weight="500" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="{DIM}">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="{DIM}" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="{DIM}">more</text>''')

# months: the last 12 months as bars, the best full month highlighted, the current one marked "so far"
keys = sorted(months)[-12:]
top = max(months[k] for k in keys) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]; h = max(3, 190 * n / top); x = 48 + i * 92.5; y = 300 - h; hot = k == bk
    bars.append(f'''<rect x="{x+12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{HOT if hot else '#2c2c33'}" class="bar" style="animation-delay:{.1 + i*.06:.2f}s"/>
<text x="{x+45:.1f}" y="{y-10:.1f}" class="m up" font-size="14" font-weight="600" fill="{HOT if hot else '#dcdad3'}" text-anchor="middle" style="animation-delay:{.5 + i*.06:.2f}s">{fmt(n)}</text>
<text x="{x+45:.1f}" y="326" class="m" font-size="14" fill="{MUTED}" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>''' +
        (f'<text x="{x+45:.1f}" y="346" class="m" font-size="12" fill="{DIM}" text-anchor="middle">so far</text>' if k == (today.year, today.month) else ''))
svg('months', 1200, 370, f'Contributions per month over the last 12 months; best month {dt.date(bk[0], bk[1], 1).strftime("%B %Y")} with {fmt(full[bk])}.',
    css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}',
    body=title(48, 72, f'Best month: <tspan fill="{HOT}">{fmt(full[bk])}</tspan> in {dt.date(bk[0], bk[1], 1).strftime("%B")}') +
    f'<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">contributions per month</text><line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="{LINE}"/>' + ''.join(bars))

print('drawn', today, '| last year:', cal['totalContributions'], '| best month:', full[bk], '| streak:', best)
