"""Builds Vertline's public pages (index, support, privacy, terms) from the app repo's legal text.

Usage: python3 -I build.py <path to the vertline app repo>   (default: ../vertline)
Rebuild after any change to docs/legal/*.md in the app repo, so the web copy matches the in-app copy.
No third-party packages: the legal markdown is plain ('#' headings, paragraphs, '-' bullets, **bold**, links).
"""
import html
import pathlib
import re
import sys

OUT = pathlib.Path(__file__).resolve().parent
APP = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else OUT.parent / 'vertline'
EMAIL = 'mike@formeragencyexecs.com'
NAME = 'Vertline: Ultra Trainer'
PITCH = ('Ultra training plans built on vert and time on feet, plus race day: '
         'splits, cutoffs, drop bags, crew and fuel.')
NAV = (('index.html', 'Home'), ('support.html', 'Support'),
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


def page(name, sub, body, hero=False):
    cur = 'index.html' if hero else next(h for h, l in NAV if l == sub or sub.startswith(l))
    links = ''.join(f'<a href="{href}"' + (' aria-current="page"' if href == cur else '') + f'>{label}</a>' for href, label in NAV)
    title = NAME if hero else f'{sub} · {NAME}'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(PITCH)}">
<link rel="icon" href="icon.png"><link rel="stylesheet" href="style.css"></head><body><main>
<header{' class="hero"' if hero else ''}><img src="icon.png" alt="Vertline app icon"><div><h1>{html.escape(name)}</h1><small>{html.escape(sub)}</small></div></header>
{body}
<footer><nav>{links}</nav><p class="muted">© 2026 FAE Apps · <a href="mailto:{EMAIL}">{EMAIL}</a></p></footer>
</main></body></html>
"""


def legal(file):
    text = (APP / 'docs' / 'legal' / file).read_text()
    title = re.match(r'# (.+)', text).group(1)
    eff = re.search(r'\*\*Effective date:\*\* (.+)', text).group(1).strip()
    ver = re.search(r'\*\*Version:\*\* (.+)', text).group(1).strip()
    body = re.sub(r'\A# .+\n', '', text)
    body = re.sub(r'\*\*(Effective date|Version):\*\* .+\n', '', body)
    head = f'<p class="muted">Version {html.escape(ver)} · effective {html.escape(eff)}</p>'
    return title, head + md(body)


for out_name, file in (('privacy', 'privacy-policy.md'), ('terms', 'terms-of-service.md')):
    title, body = legal(file)
    (OUT / f'{out_name}.html').write_text(page('Vertline', title, body))

index = f"""<p class="pitch">{html.escape(PITCH)}</p>
<p class="badge">App Store link coming soon</p>
<h2>What it does</h2>
<ul class="features">
<li><strong>Training plans for 50K to 100 miles</strong>, built on weekly hours and vert, with down weeks, taper and safe ramp limits.</li>
<li><strong>Apple Health sync</strong> matches your runs and Apple Watch workouts to the plan and tracks load and vert.</li>
<li><strong>Race day planning</strong>: aid stations, cutoff buffers, estimated splits and night sections.</li>
<li><strong>Drop bags and crew</strong>: packing checklists, crew arrival windows and a crew sheet you can text.</li>
<li><strong>Fueling</strong>: your carbs, fluid and sodium targets turned into totals and per-leg plans.</li>
<li><strong>Guides and safety</strong>: 19 sourced guides, warning cards and an "I feel unwell" sheet. All free.</li>
<li><strong>Private by design</strong>: no account, your training data stays on your iPhone, works offline.</li>
</ul>
<h2>Free and Premium</h2>
<div class="tiers">
<section><h3>Free</h3><ul>
<li>One upcoming race and a full plan for it</li>
<li>Run log, Apple Health import, weekly load</li>
<li>Aid stations with a cutoff buffer at each one (flat-pace estimate)</li>
<li>Fueling calculator, gut-training log, a drop bag, crew checklist and kit lists</li>
<li>Every guide, safety warning, export and erase</li>
</ul></section>
<section class="pro"><h3>Premium</h3><p class="price">$0.99/month or $9.99/year</p><ul>
<li>Unlimited races and plans</li>
<li>Split planner with per-station cutoff buffers</li>
<li>Per-station drop bags, crew plan and crew sheet</li>
<li>Fueling plan for every leg between aid stations</li>
<li>Plan tools: move, swap, missed week, sick week</li>
<li>Unlimited shoes and gear lists, 12-week trends</li>
</ul></section>
</div>
<p class="muted">Premium auto-renews until cancelled. The annual plan may include a 7-day free trial when offered. Cancel anytime in Settings › [your name] › Subscriptions.</p>
<p class="note">Vertline is a training guide, not medical advice. In an emergency, call your local emergency number.</p>
"""

support = f"""<p>Need help with Vertline? Email <a href="mailto:{EMAIL}">{EMAIL}</a>. We usually reply within two business days. Please don't send health details you'd rather keep private; we don't need them to help.</p>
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
<p>Your data lives only on your iPhone; there's no account and we can't see or recover it. In More › Settings, tap Export to save one file of everything (plus a runs CSV) through the share sheet. Erase all data deletes everything Vertline stored on this iPhone (export first if you want a copy). Deleting the app also deletes its data.</p>
<h3>What does "Share anonymous usage data" do?</h3>
<p>When it's on, Vertline sends anonymous events, such as app opens, setup and Premium steps, so we know what to improve. It never includes your races, runs, notes or Apple Health data. Turn it off any time in More › Settings.</p>
<h3>How do I switch between kilometers and miles?</h3>
<p>Go to More › Settings › Units. Distances, vert and paces update everywhere; nothing you entered is lost.</p>
<h3>Are cutoffs and split times accurate?</h3>
<p>Cutoffs are what you enter from the race. Splits and buffers are estimates: terrain, weather, night and how your day goes can change them a lot. Always check the official race guide.</p>
<h3>Contact</h3>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> with your iPhone model, iOS version and the app version (shown at the bottom of More › Settings).</p>
<p class="note">Vertline is a training guide, not medical advice. Adjust to how you feel, follow your race's rules, and see a clinician for pain or illness. In an emergency, call your local emergency number.</p>
"""

(OUT / 'index.html').write_text(page('Vertline', 'Ultra Trainer', index, hero=True))
(OUT / 'support.html').write_text(page('Vertline', 'Support', support))
print('built', sorted(p.name for p in OUT.glob('*.html')))
