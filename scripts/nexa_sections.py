"""Readable, responsive research and product maps for the NEXA case study."""
from html import escape
from pathlib import Path
from urllib.parse import quote
import json


def h(value):
    return escape(str(value), quote=True)


def route(steps, label=None, outcomes=None):
    items = ''.join(f'<li><span>{h(step)}</span></li>' for step in steps)
    if outcomes:
        branches = ''.join(f'<li>{h(outcome)}</li>' for outcome in outcomes)
        items += f'<li class="nexa-route__decision"><ul aria-label="Alternative outcomes">{branches}</ul></li>'
    return f'<ol class="nexa-route" style="--route-steps:{len(steps) + bool(outcomes)}" aria-label="{h(label or "Journey steps")}">{items}</ol>'


def render_nexa_approach():
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / 'case-study-content/nexa-structure.json').read_text(encoding='utf-8'))
    study = data['research']
    topics = ''.join(f'<li><span class="nexa-index" aria-hidden="true">{i:02}</span><div><h4>{h(t["title"])}</h4><p>{h(t["question"])}</p></div></li>' for i, t in enumerate(study['topics'], 1))
    branches = []
    for i, branch in enumerate(data['architecture']['destinations'], 1):
        groups = []
        for group in branch['groups']:
            children = ''.join(f'<li>{h(child)}</li>' for child in group.get('children', []))
            groups.append(f'<li><strong>{h(group["name"])}</strong>' + (f'<ul>{children}</ul>' if children else '') + '</li>')
        branches.append(f'''<details class="nexa-branch" open>
          <summary><span class="nexa-index" aria-hidden="true">{i:02}</span><span>{h(branch['name'])}</span><span class="nexa-branch__toggle" aria-hidden="true"></span></summary>
          <div class="nexa-branch__body"><p>{h(branch['purpose'])}</p><ul class="nexa-tree">{''.join(groups)}</ul></div>
        </details>''')
    tabs, panels = [], []
    for i, journey in enumerate(data['journeys']):
        slug = journey['id']
        tabs.append(f'<button type="button" id="tab-{h(slug)}" class="nexa-flow-tab" data-flow-tab="{h(slug)}">{h(journey["label"])}</button>')
        routes = []
        for track in journey['routes']:
            note = f'<p class="nexa-route-note"><span>Along the way</span> {h(track["note"])}</p>' if track.get('note') else ''
            routes.append(f'<div class="nexa-flow-track"><h5>{h(track["title"])}</h5>{route(track["steps"], track["title"], track.get("outcomes"))}{note}</div>')
        panels.append(f'''<section id="flow-{h(slug)}" class="nexa-flow-panel" data-flow-panel="{h(slug)}" aria-labelledby="flow-heading-{h(slug)}">
          <header class="nexa-flow-panel__header"><span class="nexa-index" aria-hidden="true">{i + 1:02}</span><div><h4 id="flow-heading-{h(slug)}">{h(journey['title'])}</h4><p>{h(journey['description'])}</p></div></header>
          {''.join(routes)}
        </section>''')
    return f'''
      <div class="case-prose"><p>The process moves from understanding communication habits to organising the app and mapping the routes people take through it.</p></div>
      <section class="nexa-study-block" id="research" aria-labelledby="research-heading">
        <p class="nexa-kicker">Research / 01</p>
        <h3 id="research-heading">Start with how teams work.</h3>
        <div class="nexa-study-overview">
          <div class="nexa-study-count"><strong>{study['participants']}</strong><span>survey participants</span></div>
          <div class="nexa-study-context"><p>{h(study['audience'])}</p><dl><div><dt>Method</dt><dd>{h(study['method'])}</dd></div><div><dt>Focus</dt><dd>{h(study['focus'])}</dd></div></dl></div>
        </div>
        <h4 class="nexa-small-heading">What the survey explored</h4>
        <ol class="nexa-research-topics">{topics}</ol>
        <p class="nexa-caption">Study scope: 25 participants. The questions cover communication habits, friction and expectations for a team workspace.</p>
      </section>
      <section class="nexa-study-block" id="architecture" aria-labelledby="architecture-heading">
        <p class="nexa-kicker">Information architecture / 02</p>
        <h3 id="architecture-heading">A place for every conversation.</h3>
        <p class="nexa-intro">Account access and workspace setup lead into four main destinations. Team conversations live on Home; personal conversations, updates and preferences each have their own place.</p>
        <div class="nexa-map" aria-label="NEXA information architecture">
          <div class="nexa-map__entry"><p class="nexa-small-heading">NEXA / Entry &amp; setup</p>{route(data['architecture']['entry'], 'App entry and workspace setup')}</div>
          <div class="nexa-map__root"><span>Main app</span><small>Four destinations · persistent bottom navigation</small></div>
          <div class="nexa-map__branches">{''.join(branches)}</div>
        </div>
        <p class="nexa-caption">Select a destination heading to fold its detail. “Create new” describes the quick action’s purpose rather than the floating button itself.</p>
      </section>
      <section class="nexa-study-block" id="user-flows" aria-labelledby="user-flows-heading">
        <p class="nexa-kicker">User flows / 03</p>
        <h3 id="user-flows-heading">From opening the app to getting things done.</h3>
        <p class="nexa-intro">Four journeys make the routes easier to follow. Each sequence follows a task; recovery and optional steps stay beside the route they belong to.</p>
        <div class="nexa-flows" data-nexa-flows>
          <div class="nexa-flow-tabs" aria-label="Explore NEXA journeys">{''.join(tabs)}</div>
          {''.join(panels)}
        </div>
        <p class="nexa-caption">Simplified task flows. Related actions share a route, while sign-in recovery, empty results and confirmation steps remain explicit.</p>
      </section>
    '''


def render_nexa_screens(config):
    root = Path(__file__).resolve().parents[1]
    screens = []
    for number in range(config['first'], config['last'] + 1):
        filename = config['filenamePattern'].format(number=number)
        path = (root / filename).resolve()
        if not path.is_relative_to((root / 'assets/images').resolve()) or not path.is_file():
            raise ValueError(f'Missing or invalid NEXA screen: {filename}')
        url = '../' + quote(path.relative_to(root).as_posix(), safe='/')
        screens.append(f'''<li class="nexa-screen">
          <a class="nexa-screen__image" href="{h(url)}" target="_blank" rel="noopener" aria-label="View NEXA screen {number:02} at full size (opens in a new tab)">
            <img src="{h(url)}" alt="NEXA interface screen {number:02}" width="{config['width']}" height="{config['height']}" loading="lazy" decoding="async">
          </a>
          <p class="nexa-full-screen-label">Screen {number:02}</p>
        </li>''')
    return f'''<section class="case-section nexa-full-showcase" id="all-screens" aria-labelledby="all-screens-heading">
      <p class="case-section__label">06 / All screens</p>
      <h2 id="all-screens-heading">The complete experience.</h2>
      <div class="case-prose"><p>Explore all {len(screens)} screens, from onboarding and workspace setup to conversations, meetings and settings. Select any screen to view it at full size.</p></div>
      <ol class="nexa-screen-grid nexa-full-screen-grid" aria-label="All NEXA screens in sequence">{''.join(screens)}</ol>
    </section>'''
