"""Hand-built sections for the Sturdi case study.

Every section is laid out in HTML. Images are single app screens or single
components exported from the Selected works Figma file, never whole boards.
"""
from html import escape

IMG = '../assets/images/case-studies/sturdi/'


def h(value):
    return escape(str(value), quote=True)


def img(name, alt, w, h_, cls='', lazy=True):
    loading = ' loading="lazy"' if lazy else ''
    c = f' class="{cls}"' if cls else ''
    return f'<img{c} src="{IMG}{name}.webp" alt="{h(alt)}" width="{w}" height="{h_}"{loading} decoding="async">'


def phone(name, alt):
    """A phone that rises out of the bottom edge of its card."""
    return img(name, alt, 640, 1164 if name.startswith('ba-') else 1200, 'st-phone')


def problems(items):
    cards = ''.join(f'''<li class="st-problem">
                  {img('3d-' + p['icon'], '', 160, 160, 'st-problem__icon')}
                  <h3>{h(p['title'])}</h3>
                  <p>{h(p['body'])}</p>
                </li>''' for p in items)
    return f'<ul class="st-problems">{cards}</ul>'


def compare(items):
    rows = []
    for c in items:
        rows.append(f'''<div class="st-compare">
                <div class="st-compare__text">
                  <h3>{h(c['title'])}</h3>
                  <p>{h(c['body'])}</p>
                </div>
                <div class="st-stage" style="--stage:{h(c['tint'])}">
                  <figure><figcaption class="mono">Before</figcaption>{phone(c['before'], c['title'] + ' screen before the redesign')}</figure>
                  <figure><figcaption class="mono">After</figcaption>{phone(c['after'], c['title'] + ' screen after the redesign')}</figure>
                </div>
              </div>''')
    return '<div class="st-compares">' + ''.join(rows) + '</div>'


def structure(data):
    tabs = ''.join(f'''<li class="st-tree__tab">
                  <p class="st-tree__name">{h(t['name'])}</p>
                  <ul>{''.join(f'<li>{h(p)}</li>' for p in t['pages'])}</ul>
                </li>''' for t in data['tabs'])
    return f'''<div class="st-tree" role="group" aria-label="App structure">
                <p class="st-tree__root">{h(data['root'])}</p>
                <ul class="st-tree__tabs">{tabs}</ul>
              </div>'''


def flow(steps):
    items = ''.join(f'''<li class="st-flow__step">
                  {img(s['image'], s['label'], 520, 1151, 'st-screen')}
                  <p class="mono">{h(s['label'])}</p>
                </li>''' for s in steps)
    return f'<ol class="st-flow">{items}</ol>'


def decisions(items):
    rows = []
    for i, d in enumerate(items):
        flip = ' st-decision--flip' if i % 2 else ''
        rows.append(f'''<div class="st-decision{flip}">
                <div class="st-decision__text">
                  <h3>{h(d['title'])}</h3>
                  <p>{h(d['body'])}</p>
                </div>
                <div class="st-stage" style="--stage:{h(d['tint'])}">
                  <figure>{phone(d['images'][0], d['alts'][0])}</figure>
                  <figure>{phone(d['images'][1], d['alts'][1])}</figure>
                </div>
              </div>''')
    return '<div class="st-decisions">' + ''.join(rows) + '</div>'


def style_guide(data):
    def swatch(c, big):
        dark = c.get('dark', False)
        return f'<li class="st-swatch{" st-swatch--big" if big else ""}{" is-dark" if dark else ""}" style="background:{h(c["value"])}"><span>{h(c["label"])}</span><span class="mono">{h(c["value"].upper())}</span></li>'
    main = ''.join(swatch(c, True) for c in data['main'])
    soft = ''.join(swatch(c, False) for c in data['soft'])
    emoji = ''.join(f'<li style="background:{h(e["bg"])}">{img("3d-" + e["icon"], "", 160, 160)}</li>' for e in data['emoji'])
    return f'''<div class="st-style">
                <ul class="st-swatches st-swatches--main">{main}</ul>
                <ul class="st-swatches st-swatches--soft">{soft}</ul>
                <div class="st-style__grid">
                  <div class="st-card st-type">
                    <p class="st-type__aa" aria-hidden="true">Aa</p>
                    <p class="st-type__name">Plus Jakarta Sans</p>
                    <p class="st-type__note">{h(data['type'])}</p>
                  </div>
                  <div class="st-card st-icons">
                    <p class="st-card__title">Hugeicons</p>
                    {img('icons', 'Line icons: home, wallet, credit, chat, card, freeze, search and notifications', 1080, 88)}
                  </div>
                  <div class="st-card st-emoji">
                    <p class="st-card__title">Apple emoji and Memoji</p>
                    <ul>{emoji}</ul>
                  </div>
                  <div class="st-card st-components">
                    <p class="st-card__title">Components</p>
                    <div class="st-components__cards">
                      {img('card-active', 'Virtual USD card', 728, 432)}
                      {img('card-frozen', 'Virtual USD card, frozen', 728, 432)}
                    </div>
                    <div class="st-components__controls">
                      <span class="st-input"><small>Phone number</small>+234 905 152 4246</span>
                      <span class="st-input is-error"><small>BVN</small>1499 266 1676</span>
                      <span class="st-btn">Continue</span>
                      <span class="st-btn is-off">Continue</span>
                      {img('tab-bar', 'Floating tab bar: Home, Wallet, Credit, Advisory, Profile', 760, 144, 'st-components__tabs')}
                    </div>
                  </div>
                </div>
              </div>'''


def screens(items):
    cells = ''.join(f'<li>{img("screens/" + s["image"], s["alt"], 572, 1273, "st-screen")}</li>' for s in items)
    return f'<ul class="st-screens">{cells}</ul>'


def intro(text):
    return f'<div class="case-prose"><p>{h(text)}</p></div>' if text else ''


def render_sturdi_sections(data, list_details, paragraphs):
    s = data['sturdi']
    return [
        ('overview', 'Overview', 'Overview', 'The project.', f'<div class="case-prose">{paragraphs(data["overview"][:1])}</div>'),
        ('challenge', 'Challenge', 'The challenge', data['problem']['title'], f'<div class="case-prose">{paragraphs(data["problem"]["paragraphs"])}</div>' + problems(s['problems'])),
        ('approach', 'Approach', 'The approach', data['approachTitle'], list_details(data['process'], 'case-process')),
        ('before-after', 'Before &amp; after', 'Before &amp; after', s['compareTitle'], intro(s['compareIntro']) + compare(s['compare'])),
        ('structure', 'Structure', 'Structure', s['structureTitle'], intro(s['structureIntro']) + structure(s['structure'])),
        ('sending-money', 'Sending money', 'Key flow', s['flowTitle'], intro(s['flowIntro']) + flow(s['flow'])),
        ('decisions', 'Decisions', 'Design decisions', s['decisionsTitle'], decisions(s['decisions'])),
        ('style-guide', 'Style guide', 'Style guide', s['styleTitle'], intro(s['styleIntro']) + style_guide(s['style'])),
        ('screens', 'Screens', 'More screens', s['screensTitle'], screens(s['screens'])),
    ]
