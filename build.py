"""Builds Vertline's public pages: home, support, race guides, and (only with --legal) privacy and terms.

Usage: python3 -I build.py                                    home, support and race guides
       python3 -I build.py --legal <path to the app repo>     also privacy and terms (default: ../vertline)

--legal is separate on purpose: the live privacy page and Terms must match the app version people can
download, and the app repo's text can be ahead of it. See README.md for what to publish when.
site.json holds the store switch and prices. races.json holds the race facts, each from the race's own site.
No third-party packages: the legal markdown is plain ('#' headings, paragraphs, '-' bullets, **bold**, links).
"""
import html
import json
import pathlib
import re
import sys

OUT = pathlib.Path(__file__).resolve().parent
ARGS = sys.argv[1:]
LEGAL = '--legal' in ARGS
PATHS = [a for a in ARGS if a != '--legal']
APP = pathlib.Path(PATHS[0]) if PATHS else OUT.parent / 'vertline'
SITE = json.loads((OUT / 'site.json').read_text())
RACES = json.loads((OUT / 'races.json').read_text())
RACES_CHECKED = 'December 24, 2026'
URL = 'https://fae-apps.github.io/vertline-site/'
# Optional: a dated price change that is announced but not in the App Store yet.
PRICE_NOTE = f"<p>{html.escape(SITE['price_note'])}</p>" if SITE.get('price_note') else ''
STORE_URL = f"https://apps.apple.com/app/id{SITE['app_store_id']}"
EMAIL = 'mike@formeragencyexecs.com'
NAME = 'Vertline: Ultra Trainer'
HEADLINE = 'Your 50K to 100 mile plan, from first long run to last aid station.'
PITCH = ('Ultra training plans built on vert and time on feet, plus race day: '
         'splits, cutoffs, drop bags, crew and fuel.')
NAV = (('index.html', 'Home'), ('races.html', 'Race guides'), ('support.html', 'Support'),
       ('privacy.html', 'Privacy Policy'), ('terms.html', 'Terms of Service'))


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', out)
    out = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2">\1</a>', out)
    out = re.sub(r'(?<![">])\b(https?://[^\s<)]+[^\s<).,;])', r'<a href="\1">\1</a>', out)
    out = re.sub(r'(?<![\w:>])([\w.+-]+@[\w-]+\.[\w.]+\w)', r'<a href="mailto:\1">\1</a>', out)
    return out


def md(text):
    """Plain markdown to HTML: headings, paragraphs, '-' lists, blockquotes."""
    blocks, out = re.split(r'\n\s*\n', text.strip()), []
    for block in blocks:
        lines = block.splitlines()
        if lines[0].startswith('#'):
            level = len(lines[0]) - len(lines[0].lstrip('#'))
            out.append(f'<h{level}>{inline(lines[0][level:].strip())}</h{level}>')
        elif all(l.startswith('- ') for l in lines):
            out.append('<ul>' + ''.join(f'<li>{inline(l[2:])}</li>' for l in lines) + '</ul>')
        elif all(l.startswith('>') for l in lines):
            out.append('<blockquote><p>' + inline(' '.join(l.lstrip('> ') for l in lines)) + '</p></blockquote>')
        else:
            out.append('<p>' + inline(' '.join(lines)) + '</p>')
    return '\n'.join(out)


def page(name, sub, body, file, hero=False, title=None, desc=PITCH):
    links = ''.join(f'<a href="{href}"' + (' aria-current="page"' if href == file else '') + f'>{label}</a>' for href, label in NAV)
    title = title or (NAME if hero else f'{sub} · {NAME}')
    link = URL if file == 'index.html' else URL + file
    e = html.escape
    # Safari's own banner. Only once the app is live, or it points at a missing listing.
    banner = f'\n<meta name="apple-itunes-app" content="app-id={SITE["app_store_id"]}">' if SITE['store_live'] else ''
    if hero:
        head = f'<header class="hero"><p class="brand"><img src="icon.png" alt="">{e(name)} <small>{e(sub)}</small></p><h1>{e(HEADLINE)}</h1></header>'
    else:
        head = f'<header><img src="icon.png" alt="Vertline app icon"><div><h1>{e(name)}</h1><small>{e(sub)}</small></div></header>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{banner}
<link rel="canonical" href="{link}"><meta property="og:type" content="website"><meta property="og:url" content="{link}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{URL}social.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="icon.png"><link rel="stylesheet" href="style.css"></head><body><main>
{head}
{body}
<footer><nav>{links}</nav><p class="muted">© 2026 FAE Apps · <a href="mailto:{EMAIL}">{EMAIL}</a></p></footer>
</main></body></html>
"""


def store_link():
    if not SITE['store_live']:
        return '<p class="badge">Coming soon to the App Store</p>'
    if (OUT / 'app-store-badge.svg').exists():
        return f'<p><a class="store" href="{STORE_URL}"><img src="app-store-badge.svg" alt="Download on the App Store" height="54"></a></p>'
    return f'<p><a class="badge" href="{STORE_URL}">Get Vertline on the App Store</a></p>'


def mins(hhmm):
    h, m = hhmm.split(':')
    return int(h) * 60 + int(m)


def clock(total):
    """Minutes after midnight on race day to '2:10 PM' (whole minutes, rounded down)."""
    total = int(total) % 1440
    return f"{total // 60 % 12 or 12}:{total % 60:02d} {'AM' if total < 720 else 'PM'}"


def race_page(r):
    e, start = html.escape, mins(r['start'])
    official = r.get('official')
    heads = official or [f'{g} h even pace' for g in r['goals']]
    rows = []
    for stop in r['stops']:
        name, mile, cutoff, crew = stop[:4]
        if official:
            times = [clock(mins(t)) for t in stop[4:]]
        else:
            finish = r['stops'][-1][1]
            times = [clock(start + g * 60 * mile / finish) for g in r['goals']]
        cells = ''.join(f'<td>{t}</td>' for t in times)
        cut = f'<strong>{clock(mins(cutoff))}</strong>' if cutoff else 'Not listed'
        rows.append(f'<tr><th scope="row">{e(name)}</th><td>{mile:g}</td><td>{cut}</td><td>{e(crew)}</td>{cells}</tr>')
    how = '' if official else ('<p class="muted">Even-pace times are simple estimates: your finish time spread evenly over the distance, '
                               'with no allowance for hills, heat, night or stops.</p>')
    facts = ''.join(f'<li><strong>{k}:</strong> {e(v)}</li>' for k, v in (
        ('Date', r['when']), ('Start', r['start_note']), ('Course', f"{r['distance']}, {r['where']}"),
        ('Climbing', r['climb']), ('Time limit', r['limit'])))
    sources = ''.join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in r['sources'])
    body = f"""<p class="pitch">Cutoffs, crew access and pacing in one place.</p>
<p class="muted">Checked against the race's own website on {RACES_CHECKED}. Races change details, so confirm everything in the official race guide.</p>
<ul class="facts">{facts}</ul>
<h2>{e(r['table_title'])}</h2>
<p>{e(r['table_note'])}</p>
<div class="scroll" tabindex="0" role="region" aria-label="{e(r['name'])} cutoffs"><table>
<thead><tr><th scope="col">Station</th><th scope="col">Mile</th><th scope="col">Cutoff</th><th scope="col">Crew</th>{''.join(f'<th scope="col">{h}</th>' for h in heads)}</tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p class="muted swipe">Swipe the table sideways for pacing times.</p>
{how}
<p class="note">{e(r['takeaway'])}</p>
<h2>Crew and drop bags</h2>
<ul>{''.join(f'<li>{e(c)}</li>' for c in r['crew'])}</ul>
<h2>Pacers</h2>
<p>{e(r['pacers'])}</p>
<p>{e(r['tips'])}</p>
<h2>Plan it in Vertline</h2>
<p>Add your race and its aid stations and Vertline shows an estimated buffer at every cutoff, free. The app starts empty, so you enter the numbers from the race guide yourself. Premium adds hills, night and aid time to your splits, plus a crew sheet you can share.</p>
{store_link()}
<h2>Sources</h2>
<ul>{sources}</ul>
<p class="muted">{e(r['source_note'])}</p>
<p class="muted">Vertline is not affiliated with or endorsed by this race or its organizers. Vertline is a training guide, not medical advice.</p>
"""
    desc = f"{r['name']} cutoff times, crew access, pacer rules and pacing by finish time, with links to the official race pages."
    return page(r['name'], 'Race guide', body, f"{r['slug']}.html", title=f"{r['name']}: cutoffs, crew access and pacing", desc=desc)


def legal(file):
    text = (APP / 'docs' / 'legal' / file).read_text()
    title = re.match(r'# (.+)', text).group(1)
    eff = re.search(r'\*\*Effective date:\*\* (.+)', text).group(1).strip()
    ver = re.search(r'\*\*Version:\*\* (.+)', text).group(1).strip()
    body = re.sub(r'\A# .+\n', '', text)
    body = re.sub(r'\*\*(Effective date|Version):\*\* .+\n', '', body)
    head = f'<p class="muted">Version {html.escape(ver)} · effective {html.escape(eff)}</p>'
    return title, head + md(body)


if LEGAL:
    for out_name, file in (('privacy', 'privacy-policy.md'), ('terms', 'terms-of-service.md')):
        title, body = legal(file)
        (OUT / f'{out_name}.html').write_text(page('Vertline', title, body, f'{out_name}.html'))

index = f"""<p class="pitch">{html.escape(PITCH)}</p>
{store_link()}
<div class="shots">
<figure><img src="shot-plan.jpg" width="780" height="1530" alt="A training week in Vertline with time, vert and distance in miles and feet"><figcaption>Your week, in time and vert</figcaption></figure>
<figure><img src="shot-splits.jpg" width="780" height="1530" alt="Split planner showing arrival times, cutoffs and buffers for two aid stations"><figcaption>Your buffer at each cutoff <span class="tag">Premium</span></figcaption></figure>
<figure><img src="shot-crew.jpg" width="780" height="1530" alt="Crew plan with an arrival window and what to hand over at one aid station"><figcaption>A plan your crew can follow <span class="tag">Premium</span></figcaption></figure>
</div>
<p class="muted">Screens show the app's made-up sample race. Arrival times are estimates.</p>
<h2>Training and race day in one app</h2>
<p>Many running apps stop at the training plan. Many race planners start at the start line. Vertline does both: a 50K to 100 mile plan built around climbing, then your cutoffs, splits, drop bags, crew and fuel. No account. Works offline. Cancel any time in your iPhone settings.</p>
<h2>What it does</h2>
<ul class="features">
<li><strong>Training plans for 50K to 100 miles</strong>, built on weekly hours and vert, with down weeks, a taper and limits on how fast training grows.</li>
<li><strong>Apple Health import</strong> matches your runs to the plan and tracks load and vert, including Apple Watch runs. It only reads; it doesn't send workouts to your watch yet.</li>
<li><strong>Race day planning</strong>: aid stations, the cutoffs you enter and a buffer at each one. <span class="tag">Premium</span> adds splits for hills, night and time in aid.</li>
<li><strong>Drop bags and crew</strong>: packing and crew checklists. <span class="tag">Premium</span> adds a bag for each station, arrival windows and a crew sheet you can text.</li>
<li><strong>Fueling</strong>: your carb, fluid and sodium targets turned into race totals. <span class="tag">Premium</span> adds a plan for each section.</li>
<li><strong>Guides and safety</strong>: 19 sourced guides, warning cards and an "I feel unwell" sheet. All free.</li>
<li><strong>Private by design</strong>: no account and no ads. Your races, plans and runs stay on your iPhone, and the app works offline.</li>
</ul>
<h2>Free and Premium</h2>
<div class="tiers">
<section><h3>Free</h3><ul>
<li>One upcoming race and a full plan for it</li>
<li>Move or skip a workout within its week</li>
<li>Run log, Apple Health import, weekly load</li>
<li>Aid stations with a cutoff buffer at each one (simple pace estimate)</li>
<li>Fueling calculator, gut-training log, a drop bag, crew checklist and kit list</li>
<li>Up to 3 active shoes</li>
<li>Every guide, safety warning, export and erase</li>
</ul></section>
<section class="pro"><h3>Premium</h3><p class="price">{SITE['price_month']}/month or {SITE['price_year']}/year</p>{PRICE_NOTE}<ul>
<li>Unlimited races and plans</li>
<li>Split planner that counts hills, night and time in aid</li>
<li>Per-station drop bags, crew plan and crew sheet</li>
<li>Fueling plan for every section between aid stations</li>
<li>Plan tools: missed week, sick week, swap a workout</li>
<li>Unlimited shoes and gear lists, 12-week trends</li>
</ul></section>
</div>
<p class="muted">U.S. prices. Premium auto-renews until cancelled. The yearly plan may include a 1-week free trial for eligible new subscribers. Cancel anytime in Settings › [your name] › Subscriptions.</p>
<h2>Race guides</h2>
<p>Cutoffs, crew access and pacing, checked against each race's own website.</p>
<ul>{''.join(f'<li><a href="{r["slug"]}.html">{html.escape(r["name"])}</a>, {html.escape(r["when"])}</li>' for r in RACES)}</ul>
<p class="note">Vertline is a training guide, not medical advice. In an emergency, call your local emergency number.</p>
"""

support = f"""<p>Need help with Vertline? Email <a href="mailto:{EMAIL}">{EMAIL}</a>. We aim to reply within two business days. Please don't send health details you'd rather keep private; we don't need them to help.</p>
<h2>Common questions</h2>
<h3>How does Apple Health work with Vertline?</h3>
<p>With your permission, Vertline reads your workouts, running distance and heart rate (including runs from Apple Watch and apps that write to Health) to match runs to your plan and show load and vert. It only reads: it never writes to Health, never sends Health data anywhere, and doesn't keep it in backups. Turn access on or off in Settings › Privacy &amp; Security › Health › Vertline. You can also log runs by hand.</p>
<h3>I bought Premium. How do I get it on a new or reinstalled iPhone?</h3>
<p>Open Vertline, go to More › Settings, and tap Restore purchases while signed in with the same Apple ID you bought with.</p>
<h3>How do I cancel or change my subscription?</h3>
<p>Open your iPhone's Settings › [your name] › Subscriptions › Vertline, or in the app go to More › Settings › Manage subscription. Cancel at least 24 hours before the period ends to avoid the next charge; Premium stays on until the end of the period you paid for. Apple handles payments and refunds: request a refund at <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p>
<h3>What happens to my stuff if Premium ends?</h3>
<p>Nothing is deleted. Premium items stay readable and in your export; editing them needs Premium again. Guides, safety warnings, your data and export are always free.</p>
<h3>How do I export or erase my data?</h3>
<p>Your races, plans and runs live only on your iPhone; there's no account, and we can't see or recover them. In More › Settings, tap Export to save one file of everything (plus a runs CSV) through the share sheet. Erase all data deletes everything Vertline stored on this iPhone (export first if you want a copy). Deleting the app also deletes its data.</p>
<h3>How do I switch between kilometers and miles?</h3>
<p>Go to More › Settings › Units. Distances, vert and paces update everywhere; nothing you entered is lost.</p>
<h3>Are cutoffs and split times accurate?</h3>
<p>Cutoffs are what you enter from the race. Splits and buffers are estimates: terrain, weather, night and how your day goes can change them a lot. Always check the official race guide.</p>
<h3>Contact</h3>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> with your iPhone model, iOS version and the app version (shown at the bottom of More › Settings).</p>
<p class="note">Vertline is a training guide, not medical advice. Adjust to how you feel, follow your race's rules, and see a clinician for pain or illness. In an emergency, call your local emergency number.</p>
"""

races = f"""<p class="pitch">Cutoffs, crew access and pacing for races people train a year for.</p>
<p>Each guide links to the race's own pages and says when we last checked them. The official race guide always wins.</p>
<ul class="features">{''.join(f'<li><a href="{r["slug"]}.html"><strong>{html.escape(r["name"])}</strong></a><br>{html.escape(r["when"])} · {html.escape(r["where"])}</li>' for r in RACES)}</ul>
<p class="muted">Vertline is not affiliated with or endorsed by these races.</p>
"""

(OUT / 'index.html').write_text(page('Vertline', 'Ultra Trainer', index, 'index.html', hero=True))
(OUT / 'support.html').write_text(page('Vertline', 'Support', support, 'support.html'))
(OUT / 'races.html').write_text(page('Vertline', 'Race guides', races, 'races.html'))
for r in RACES:
    (OUT / f"{r['slug']}.html").write_text(race_page(r))
print('built', sorted(p.name for p in OUT.glob('*.html')), '' if LEGAL else '(privacy and terms left as they are)')
