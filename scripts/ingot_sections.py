"""Hand-built sections for the Ingot case study.

Every section is laid out in HTML. Images are single app screens (the original
screen images from the Selected works Figma file, framed in a phone), single
components, or the 3D coins. Whole boards are never pasted in.
"""
from html import escape

IMG = '../assets/images/case-studies/ingot/'
PHONE = (600, 1264)


def h(value):
    return escape(str(value), quote=True)


def img(name, alt, w, h_, cls='', lazy=True):
    loading = ' loading="lazy"' if lazy else ''
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="{IMG}{name}.webp" alt="{h(alt)}" width="{w}" height="{h_}"{loading} decoding="async">'


def phone(name, alt, cls='ig-phone'):
    w, h_ = (480, 1011) if name.startswith('screens/') else PHONE
    return img(name, alt, w, h_, cls)


def paras(items):
    return ''.join(f'<p>{h(p)}</p>' for p in items)


def intro(text):
    return f'<div class="case-prose"><p>{h(text)}</p></div>' if text else ''


def cards(items, cls='ig-cards'):
    rows = ''.join(f'<li class="ig-card"><h3>{h(c["title"])}</h3><p>{h(c["body"])}</p></li>' for c in items)
    return f'<ul class="{cls}">{rows}</ul>'


def phone_row(steps, cls='ig-row'):
    items = ''.join(f'''<li>
                  {phone(s['image'], s.get('alt', s.get('label', '')))}
                  {f'<p class="ig-row__label">{h(s["label"])}</p>' if s.get('label') else ''}
                </li>''' for s in steps)
    return f'<ol class="{cls}">{items}</ol>'


def process(s):
    first = s['firstDirection']
    return (cards(s['steps'], 'ig-cards ig-cards--four ig-cards--plain')
            + f'<h3 class="ig-sub">{h(first["title"])}</h3>'
            + phone_row(first['screens'], 'ig-row ig-row--five'))


def structure(tabs):
    items = ''.join(f'''<li class="ig-tab{' is-main' if t.get('main') else ''}">
                  <p class="ig-tab__name">{h(t['name'])}</p>
                  <ul>{''.join(f'<li>{h(p)}</li>' for p in t['pages'])}</ul>
                </li>''' for t in tabs)
    return f'<ul class="ig-tabs" aria-label="App structure">{items}</ul>'


def journeys(items):
    rows = []
    for j in items:
        last = len(j['steps']) - 1
        chips = ''.join(f'<li class="ig-chip{" is-end" if i in (0, last) else ""}">{h(step)}</li>' for i, step in enumerate(j['steps']))
        rows.append(f'<li class="ig-journey"><p class="ig-journey__name">{h(j["name"])}</p><ol class="ig-chips">{chips}</ol></li>')
    return f'<ul class="ig-journeys">{"".join(rows)}</ul>'


def naira(flows):
    return ''.join(f'<h3 class="ig-sub">{h(f["title"])}</h3>' + phone_row(f['steps']) for f in flows)


def decisions(items):
    rows = []
    for i, d in enumerate(items):
        flip = ' ig-decision--flip' if i % 2 else ''
        dark = ' is-dark' if d['tint'].lower() in ('#000000', '#dd9201') else ''
        rows.append(f'''<div class="ig-decision{flip}{dark}" style="--stage:{h(d['tint'])}">
                <div class="ig-decision__text">
                  <h3>{h(d['title'])}</h3>
                  {paras(d['body'])}
                </div>
                <div class="ig-stage">
                  {phone(d['images'][0], d['alts'][0])}
                  {phone(d['images'][1], d['alts'][1])}
                </div>
              </div>''')
    return '<div class="ig-decisions">' + ''.join(rows) + '</div>'


def before_after(s):
    home, splash = s['home'], s['splash']
    notes = ''.join(f'<li>{h(n)}</li>' for n in home['notes'])
    versions = ''.join(f'<figure>{phone(v["image"], v["label"] + " splash screen")}<figcaption>{h(v["label"])}</figcaption></figure>' for v in splash['versions'])
    return f'''<div class="ig-compare">
                <div class="ig-compare__text">
                  <h3>{h(home['title'])}</h3>
                  <ul class="ig-notes">{notes}</ul>
                </div>
                <div class="ig-compare__phones">
                  <figure>{phone(home['before'], 'Home screen before')}<figcaption>Before</figcaption></figure>
                  <figure>{phone(home['after'], 'Home screen after')}<figcaption>After</figcaption></figure>
                </div>
              </div>
              <div class="ig-compare ig-compare--splash">
                <div class="ig-compare__phones ig-compare__phones--three">{versions}</div>
                <div class="ig-compare__text">
                  <h3>{h(splash['title'])}</h3>
                  {paras(splash['body'])}
                </div>
              </div>'''


def states(items):
    cells = ''.join(f'''<li>
                  {phone(st['image'], st['title'] + ' screen')}
                  <h3>{h(st['title'])}</h3>
                  <p>{h(st['body'])}</p>
                </li>''' for st in items)
    return f'<ul class="ig-states">{cells}</ul>'


def style_guide(s):
    def swatch(c):
        cls = 'ig-swatch' + (' ig-swatch--big' if c.get('big') else '') + (' is-dark' if c.get('dark') else '') + (' is-line' if c.get('line') else '')
        return f'<li class="{cls}" style="background:{h(c["value"])}"><span>{h(c["label"])}</span><span class="mono">{h(c["value"].upper())}</span></li>'
    swatches = ''.join(swatch(c) for c in s['colours'])
    type_rows = ''.join(f'<li class="ig-type__row ig-type__row--{h(t["size"])}"><span class="ig-type__sample">{h(t["sample"])}</span><span class="ig-type__use">{h(t["use"])}</span></li>' for t in s['type'])
    return f'''<div class="ig-style">
                <ul class="ig-swatches">{swatches}</ul>
                <div class="ig-type">
                  <div class="ig-type__card"><p class="ig-type__aa" aria-hidden="true">Aa</p><p class="ig-type__name">Rubik</p></div>
                  <ul class="ig-type__scale">{type_rows}</ul>
                </div>
                <div class="ig-panel ig-icons">
                  <p class="ig-panel__title">Icons, by Hugeicons</p>
                  {img('icons', 'Line icons from Hugeicons: home, market, trade, wallet, settings, search, notifications, bank, card, cash, QR code, scan, Face ID, lock, security, ID card, history, swap, send, receive, chart, star, support and globe', 2480, 392)}
                </div>
                <div class="ig-components">
                  <div class="ig-panel ig-buttons">
                    <span class="ig-btn">Continue</span>
                    <span class="ig-btn is-outline">Continue</span>
                    <span class="ig-btn is-ochre">Continue</span>
                    <span class="ig-btn is-swipe"><i aria-hidden="true">&raquo;</i>Swipe to Swap</span>
                  </div>
                  <div class="ig-panel ig-parts">
                    {img('comp-rows', 'Watchlist rows for Bitcoin and Tether with price, change and sparkline', 880, 330)}
                    <div class="ig-toggles" aria-hidden="true">
                      <span class="ig-pill is-on">All</span><span class="ig-pill">Hot</span>
                      <span class="ig-switch is-on"></span><span class="ig-switch"></span>
                    </div>
                    {img('comp-tabbar', 'Tab bar: Home, Market, Trade in the middle, Assets and Settings', 860, 190)}
                  </div>
                </div>
              </div>'''


def brand(s):
    coins = ''.join(f'<li>{img(c["image"], c["alt"], 480, 480)}</li>' for c in s['coins'])
    icons = ''.join(img(f'app-icon-{i}', alt, 288, 288) for i, alt in enumerate(['App icon, black bar on ochre', 'App icon, ochre bar on white', 'App icon, ochre bar on black'], 1))
    return f'''<div class="ig-brand">
                <div class="ig-brand__logo">
                  {img('ingot-3d', 'The Ingot gold bar in 3D', 480, 480, 'ig-brand__bar')}
                  <div class="ig-brand__icons">{icons}</div>
                </div>
                <ul class="ig-brand__coins">{coins}</ul>
              </div>'''


def screens(items):
    cells = ''.join(f'<li>{phone("screens/" + s["image"], s["alt"])}</li>' for s in items)
    return f'<ul class="ig-screens">{cells}</ul>'


def render_ingot_sections(data, list_details, paragraphs):
    s = data['ingot']
    return [
        ('overview', 'Overview', 'Overview', 'The project.', f'<div class="case-prose">{paragraphs(data["overview"])}</div>'),
        ('challenge', 'Challenge', 'The challenge', data['problem']['title'], f'<div class="case-prose">{paragraphs(data["problem"]["paragraphs"])}</div>' + cards(s['problems'])),
        ('approach', 'Approach', 'The approach', data['approachTitle'], list_details(data['process'], 'case-process')),
        ('process', 'Process', 'Process', s['processTitle'], intro(s['processIntro']) + process(s)),
        ('structure', 'Structure', 'Structure', s['structureTitle'], intro(s['structureIntro']) + structure(s['tabs'])),
        ('user-flow', 'User flow', 'User flow', s['journeysTitle'], intro(s['journeysIntro']) + journeys(s['journeys'])),
        ('naira-to-bitcoin', 'Naira to Bitcoin', 'Key flow', s['nairaTitle'], intro(s['nairaIntro']) + naira(s['nairaFlows'])),
        ('trading', 'Trading', 'Trading', s['tradeTitle'], intro(s['tradeIntro']) + phone_row(s['trade'])),
        ('decisions', 'Decisions', 'Design decisions', s['decisionsTitle'], decisions(s['decisions'])),
        ('before-after', 'Before &amp; after', 'Before &amp; after', s['compareTitle'], before_after(s)),
        ('errors', 'Errors', 'When things go wrong', s['statesTitle'], intro(s['statesIntro']) + states(s['states'])),
        ('style-guide', 'Visual system', 'Visual system', s['styleTitle'], intro(s['styleIntro']) + style_guide(s)),
        ('brand', 'Logo &amp; coins', 'Logo &amp; coins', s['brandTitle'], f'<div class="case-prose">{paragraphs(s["brand"])}</div>' + brand(s)),
        ('screens', 'Screens', 'More screens', s['screensTitle'], screens(s['screens'])),
        ('takeaways', 'Takeaways', 'Takeaways', 'What I learned.', cards(s['takeaways'], 'ig-cards ig-cards--plain') + f'<p class="ig-note">{h(s["note"])}</p>'),
    ]
