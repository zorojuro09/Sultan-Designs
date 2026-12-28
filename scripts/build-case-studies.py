"""Build the six case-study pages from editable JSON and available media exports.

Run from any directory: python scripts/build-case-studies.py
Missing exports render as intentional placeholders. Original image files remain intact.
"""
from pathlib import Path
from html import escape
from urllib.parse import quote
import json
import re
from nexa_sections import render_nexa_research, render_nexa_structure, render_nexa_screens
from sturdi_sections import render_sturdi_sections
from ingot_sections import render_ingot_sections

ROOT = Path(__file__).resolve().parents[1]
FEATURED = ['nexa', 'hikaru', 'sturdi', 'ingot']
ORDER = ['nexa', 'hikaru', 'sturdi', 'ingot', 'autopulse', 'wvlk', 'lyrics', 'voxpilot']
PREVIEWS = {
    'nexa': 'project-nexa-preview.webp',
    'autopulse': 'project-autopulse-preview.webp',
    'wvlk': 'project-wvlk-preview.webp',
    'lyrics': 'project-lyrics-preview.webp',
    'hikaru': 'project-hikaru-preview.webp',
    'sturdi': 'case-studies/sturdi/hero-phone.webp',
    'ingot': 'case-studies/ingot/hero-phone.webp',
    'voxpilot': 'project-voxpilot-preview.webp',
}
COLORS = {
    'nexa': ('#347ac3', '#eef2f6'),
    'autopulse': ('#187bd2', '#f2f4f3'),
    'wvlk': ('#09876c', '#edf3ee'),
    'lyrics': ('#540e76', '#f0edf3'),
    'hikaru': ('#8e5c5c', '#f5efec'),
    'sturdi': ('#1d4ed8', '#eef2f6'),
    'ingot': ('#dd9201', '#eeeeee'),
    'voxpilot': ('#7c18c2', '#f2edf7'),
}


def h(value):
    return escape(str(value), quote=True)


def paragraphs(items):
    return ''.join(f'<p>{h(item)}</p>' for item in items)


def slug_id(value):
    return re.sub(r'[^a-z0-9-]+', '-', str(value).lower()).strip('-')


def media_path(slug, media):
    supplied = media['filename'].replace('\\', '/')
    if supplied.startswith('assets/images/case-studies/'):
        rel = Path(supplied)
    else:
        rel = Path('assets/images/case-studies') / slug / Path(supplied).name
    path = (ROOT / rel).resolve()
    allowed = (ROOT / 'assets/images/case-studies' / slug).resolve()
    if not path.is_relative_to(allowed):
        raise ValueError(f'Media path escapes its project folder: {supplied}')
    return rel, path


def render_media(slug, media, data=None):
    if media.get('kind') == 'screen-gallery':
        heading_id = 'nexa-' + slug_id(media['id']) + '-heading'
        screens = []
        for i, screen in enumerate(media['screens'], 1):
            path = (ROOT / screen['filename']).resolve()
            if not path.is_relative_to((ROOT / 'assets/images').resolve()) or not path.is_file():
                raise ValueError(f'Missing or invalid screen export: {screen["filename"]}')
            url = '../' + quote(path.relative_to(ROOT).as_posix(), safe='/')
            screens.append(f'''<figure class="nexa-screen">
              <a class="nexa-screen__image" href="{h(url)}" target="_blank" rel="noopener" aria-label="View {h(screen['title'])} screen at full size (opens in a new tab)">
                <img src="{h(url)}" alt="{h(screen['alt'])}" width="{screen['width']}" height="{screen['height']}" loading="lazy" decoding="async">
              </a>
              <figcaption><h4>{h(screen['title'])}</h4><p>{h(screen['caption'])}</p></figcaption>
            </figure>''')
        return f'''<section class="nexa-screen-showcase" id="media-{h(slug_id(media['id']))}" data-media-slot="{h(slug_id(media['id']))}" aria-labelledby="{h(heading_id)}">
          <header><h3 id="{h(heading_id)}">{h(media['title'])}</h3><p>{h(media['caption'])}</p></header>
          <div class="nexa-screen-grid">{''.join(screens)}</div>
        </section>'''
    rel, expected = media_path(slug, media)
    actual = expected if expected.is_file() else None
    if actual is None:
        for ext in ['.webp', '.png', '.jpg', '.jpeg', '.svg', '.avif', '.mp4', '.webm']:
            candidate = expected.with_suffix(ext)
            if candidate.is_file():
                actual = candidate
                break
    media_id = slug_id(media['id'])
    if actual is not None:
        url = '../' + quote(actual.relative_to(ROOT).as_posix(), safe='/')
        if actual.suffix.lower() in ['.mp4', '.webm']:
            content = f'<video controls preload="metadata" playsinline aria-label="{h(media["title"])}"><source src="{h(url)}">Your browser does not support this video.</video>'
        else:
            content = f'<img src="{h(url)}" alt="{h(media.get("alt", media.get("caption", media["title"])))}" loading="lazy" decoding="async">'
            if media.get('frame') == 'scroll':
                content = f'<div class="case-media__scroll" tabindex="0" data-lenis-prevent aria-label="{h(media["title"])}, scrollable">{content}</div>'
    else:
        kind = 'Video' if expected.suffix.lower() in ['.mp4', '.webm'] else 'Image'
        icon = '<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><rect x="3" y="5" width="26" height="22" rx="2" stroke="currentColor" stroke-width="1.2"/><circle cx="11" cy="12" r="2.5" stroke="currentColor" stroke-width="1.2"/><path d="m4 24 8-8 5 5 5-7 6 10" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></svg>'
        content = f'<div class="case-media__placeholder">{icon}<span class="case-eyebrow">{kind} placeholder</span><strong>{h(media["title"])}</strong></div>'
    head = ''
    if media.get('heading'):
        intro = f'<p>{h(media["text"])}</p>' if media.get('text') else ''
        head = f'<header class="case-media__head"><h3>{h(media["heading"])}</h3>{intro}</header>'
        if media.get('id') == 'style-guide' and data is not None:
            head += foundations(data)
    return f'{head}<figure class="case-media" id="media-{h(media_id)}" data-media-slot="{h(media_id)}">{content}</figure>'


def list_details(items, css_class, numbered=False):
    rows = []
    for i, item in enumerate(items, 1):
        number = ''
        if css_class == 'case-process':
            rows.append(f'<li>{number}<div><h3>{h(item["title"])}</h3><p>{h(item["body"])}</p></div></li>')
        else:
            rows.append(f'<li>{number}<h3>{h(item["title"])}</h3><p>{h(item["body"])}</p></li>')
    return f'<ol class="{css_class}">{"".join(rows)}</ol>'


def foundations(data):
    parts = []
    # Show colour tokens only when confirmed from an original style guide.
    colors = [c for c in data.get('palette', []) if data.get('paletteConfirmed') and re.fullmatch(r'#[0-9a-fA-F]{6}', c.get('value', ''))]
    if colors:
        swatches = ''.join(f'<li><i style="background:{h(c["value"])}" aria-hidden="true"></i><span>{h(c["label"])}</span><span>{h(c["value"].upper())}</span></li>' for c in colors)
        parts.append(f'<div class="case-foundations__colour"><h3>Colour</h3><ul class="case-swatches">{swatches}</ul></div>')
    if data.get('typography'):
        if data.get('typeSpecimens'):
            specimens = ''.join(f'<li><span class="case-type__name" style="font-family:{h(t["stack"])}">{h(t["name"])}</span><span class="case-type__sample" style="font-family:{h(t["stack"])}">Aa Bb Cc 123</span><span class="case-type__use">{h(t["use"])}</span></li>' for t in data['typeSpecimens'])
            parts.append(f'<div class="case-foundations__type"><h3>Typography</h3><ul class="case-type">{specimens}</ul></div>')
        else:
            parts.append('<div><h3>Typography</h3><p>' + h(' · '.join(data['typography'])) + '</p></div>')
    return '<div class="case-foundations">' + ''.join(parts) + '</div>' if parts else ''


def to_subfolder(markup):
    """Point relative links and assets in the shared shell one folder up."""
    return re.sub(r'((?:href|src)=")(?!https?:|#|mailto:|\.\./|data:)', r'\1../', markup)


def build_page(data, next_data, shell):
    slug = data['slug']
    accent, surface = COLORS[slug]
    prefix, suffix = shell
    prefix = prefix.replace('<title>Work | Sultan Aleje</title>', f'<title>{h(data["name"])} case study | Sultan Aleje</title>')
    prefix = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{h(data["summary"])}">', prefix)
    prefix = re.sub(r'(<link rel="stylesheet" href="css/site.css[^"]*">)', r'\1\n  <link rel="stylesheet" href="css/case-study.css?v=7">', prefix)
    prefix = prefix.replace('<body class="page-work">', f'<body class="page-case" style="--case-accent:{accent};--case-surface:{surface}">')
    prefix = prefix.replace('</head>', '  <script src="js/case-study-outline.js?v=1" defer></script>\n</head>')
    if data.get('headLinks'):
        prefix = prefix.replace('</head>', '  ' + '\n  '.join(data['headLinks']) + '\n</head>')
    if slug == 'nexa':
        prefix = prefix.replace('</head>', '  <link rel="stylesheet" href="css/nexa-study.css?v=5">\n  <script src="js/nexa-study.js?v=1" defer></script>\n</head>')
    if slug == 'sturdi':
        prefix = prefix.replace('</head>', '  <link rel="stylesheet" href="css/sturdi-study.css?v=3">\n</head>')
    if slug == 'ingot':
        prefix = prefix.replace('</head>', '  <link rel="stylesheet" href="css/ingot-study.css?v=1">\n</head>')
    prefix, suffix = to_subfolder(prefix), to_subfolder(suffix)
    overview_media = []
    design_media = []
    for media in data['media']:
        key = (media['id'] + ' ' + media['title']).lower()
        if any(word in key for word in ['flow', 'wireframe', 'architecture', 'research']):
            overview_media.append(media)
        else:
            design_media.append(media)
    audience = ''
    if data.get('audience'):
        audience = '<div class="case-audience"><h3>Who it\u2019s for</h3><ul>' + ''.join(f'<li>{h(a)}</li>' for a in data['audience']) + '</ul></div>'
    problem = data['problem']
    decisions = ''.join(f'<div class="case-decision"><h3>{h(d["title"])}</h3><p>{h(d["body"])}</p></div>' for d in data['decisions'])
    web_class = ' case-hero__media--web' if slug in ['hikaru', 'voxpilot'] else ''
    tools = ' · '.join(data['tools']) if data['tools'] else 'Desktop web'
    tools_label = 'Tools' if data['tools'] else 'Format'
    is_nexa = slug == 'nexa'
    full_screens = render_nexa_screens(data['fullScreenGallery']) if is_nexa and data.get('fullScreenGallery') else ''
    sections = [('overview', 'Overview', '01 / Overview', 'The project.', f'<div class="case-prose">{paragraphs(data["overview"][:1])}</div>{audience}'),
                ('challenge', 'Challenge', '02 / The challenge', problem['title'], f'<div class="case-prose">{paragraphs(problem["paragraphs"])}</div>{list_details(data["goals"], "case-goals", numbered=True)}')]
    if slug == 'sturdi':
        sections = render_sturdi_sections(data, list_details, paragraphs)
    elif slug == 'ingot':
        sections = render_ingot_sections(data, list_details, paragraphs)
    elif is_nexa:
        sections += [('research', 'Research', 'Research', data.get('researchTitle', 'Listening first.'), render_nexa_research()),
                     ('structure', 'Structure', 'Structure', data.get('structureTitle', 'Organising the conversations.'), render_nexa_structure()),
                     ('design', 'Design', 'The design', data.get('designTitle', 'The details that make it work.'),
                      ''.join(render_media(slug, m) for m in overview_media) + f'<div class="case-decisions">{decisions}</div>' + foundations(data) + ''.join(render_media(slug, m) for m in design_media))]
    else:
        sections += [('approach', 'Approach', 'The approach', data.get('approachTitle', 'From problem to direction.'), list_details(data['process'], 'case-process', numbered=True) + ''.join(render_media(slug, m) for m in overview_media)),
                     ('design', 'Design', 'The design', data.get('designTitle', 'The details that make it work.'),
                      (f'<div class="case-decisions">{decisions}</div>' if decisions else '') +
                      ('' if any(m['id'] == 'style-guide' for m in design_media) else foundations(data)) +
                      ''.join(render_media(slug, m, data) for m in design_media))]
    if data.get('reflection'):
        sections.append(('reflection', 'Reflection', 'Outcome &amp; reflection', data['outcome']['title'], f'<div class="case-prose">{paragraphs(data["reflection"])}</div>'))
    sub_links = {
        'research': [('survey', 'Survey'), ('findings', 'Findings'), ('personas', 'Personas')],
        'structure': [('architecture', 'Architecture'), ('user-flows', 'User flows'), ('task-flows', 'Task flows')],
    }
    toc, body = [], []
    for n, (sid, short, label, title, content) in enumerate(sections, 1):
        label = re.sub(r'^\d\d / ', '', label)
        toc.append(f'<a href="#{sid}">{short}</a>')
        body.append(f'''<section class="case-section" id="{sid}" aria-labelledby="{sid}-heading">
              <p class="case-section__label mono" data-mono>{label}</p>
              <h2 class="h3" id="{sid}-heading" data-lines>{h(title)}</h2>
              {content}
            </section>''')
    if full_screens:
        toc.append('<a href="#all-screens">All screens</a>')
    toc_html = '\n              '.join(toc)
    body_html = '\n            '.join(body)
    main = f'''
      <main id="main-content" class="case-study-main">
        <a class="case-breadcrumb mono arrow-link" href="../projects.html"><span class="arrow" aria-hidden="true">&larr;</span> <span data-roll>All work</span></a>
        <header class="case-hero">
          <div class="case-hero__intro">
            <h1 class="h1" data-split data-immediate>{h(data['name'])}</h1>
            <p class="case-tagline lead" data-lines>{h(data['tagline'])}</p>
          </div>
          <figure class="case-hero__media visual{web_class}">
            <span class="visual__curtain" aria-hidden="true"></span>
            <img src="../assets/images/{PREVIEWS[slug]}" alt="{h(data['name'])} final interface preview" width="{1120 if web_class else 532}" height="{696 if web_class else 1100}" fetchpriority="high" decoding="async">
          </figure>
        </header>
        <dl class="case-facts mono">
          <div><dt>My role</dt><dd>{h(data['role'])}</dd></div>
          <div><dt>Scope</dt><dd>{h(data['scope'])}</dd></div>
          <div><dt>{tools_label}</dt><dd>{h(tools)}</dd></div>
        </dl>
        <div class="case-body">
          <aside class="case-toc">
            <p class="case-toc__label mono">In this case study</p>
            <div class="case-toc__progress" data-reading-progress role="progressbar" aria-label="Case study reading progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div>
            <nav class="mono" aria-label="Case study sections">
              {toc_html}
            </nav>
          </aside>
          <div class="case-content">
            {body_html}
            {full_screens}
          </div>
        </div>
        <a class="case-next" href="{h(next_data['slug'])}.html" data-cursor="Next">
          <span class="case-next__label mono">Next case study</span>
          <strong class="h1" data-split>{h(next_data['name'])}</strong>
        </a>
        <div class="case-footer mono">
          <a href="../projects.html" class="arrow-link"><span class="arrow" aria-hidden="true">&larr;</span> <span data-roll>All work</span></a>
          <a href="mailto:omotolanialeje@gmail.com" class="arrow-link"><span data-roll>Start a conversation</span> <span class="arrow" aria-hidden="true">&nearr;</span></a>
        </div>
      </main>'''
    return prefix + main + suffix


def main():
    source = (ROOT / 'projects.html').read_text(encoding='utf-8')
    prefix, remainder = source.split('<main id="main-content">', 1)
    suffix = remainder.split('</main>', 1)[1]
    shell = (prefix, suffix)
    pages = [json.loads((ROOT / 'case-study-content' / f'{slug}.json').read_text(encoding='utf-8')) for slug in ORDER]
    folder = ROOT / 'case-studies'
    folder.mkdir(exist_ok=True)
    manifest = ['# Case-study media import list', '', 'The existing phone and laptop previews are already on the pages. The slots below are for original high-resolution exports, rather than the long reference boards.', '', 'Use 1600–2400 px-wide image exports or 2× exports of your frames. Keep full desktop-page exports at their natural height. SVG is useful for diagrams with small text. Optional walkthroughs can be short, silent MP4 or WebM recordings.', '', 'Save each export at the listed path. PNG, JPG, SVG and WebP images with the same filename stem are also accepted. MP4/WebM are accepted for walkthroughs. Then run `python scripts/build-case-studies.py` to replace the placeholders. The build leaves missing media as intentional placeholders.', '']
    for i, data in enumerate(pages):
        assert data['slug'] == ORDER[i]
        featured = [pg for pg in pages if pg['slug'] in FEATURED]
        loop = featured if data['slug'] in FEATURED else pages
        output = build_page(data, loop[(loop.index(data) + 1) % len(loop)], shell)
        (folder / f'{data["slug"]}.html').write_text(output, encoding='utf-8', newline='\n')
        manifest += [f'## {data["name"]}', '', '| Import | File | Export guidance |', '| --- | --- | --- |']
        if data['slug'] == 'nexa':
            manifest[-2:-2] = ['Research, information architecture and user flows are authored in the page. No image exports are needed for these sections. To add survey-result charts later, provide the original response totals per question; the current visual records the study scope only.', '']
        for media in data['media']:
            if media.get('kind') == 'screen-gallery':
                manifest.append(f'| {media["title"]} (already included) | ' + ', '.join(f'`{s["filename"]}`' for s in media['screens']) + ' | The four original screen exports are already displayed individually. No further import is needed. |')
                continue
            rel, path = media_path(data['slug'], media)
            path.parent.mkdir(parents=True, exist_ok=True)
            guidance = media.get('description', media.get('alt', media['title'])) + (f' Suggested ratio: {media["aspect"]}.' if media.get('aspect') else '')
            manifest.append(f'| {media["title"]} | `{rel.as_posix()}` | {guidance} |')
        manifest.append('')
        if data.get('fullScreenGallery'):
            gallery = data['fullScreenGallery']
            manifest += [f'The complete screen gallery is already included after Outcome & Reflection, using `{gallery["filenamePattern"].format(number=gallery["first"])}` through `{gallery["filenamePattern"].format(number=gallery["last"])}` in numerical order.', '']
        print(f'Built case-studies/{data["slug"]}.html')
    (ROOT / 'CASE_STUDY_MEDIA.md').write_text('\n'.join(manifest), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
