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


def load_structure():
    root = Path(__file__).resolve().parents[1]
    return json.loads((root / 'case-study-content/nexa-structure.json').read_text(encoding='utf-8'))


def bullet_list(items, css_class='nexa-list'):
    return f'<ul class="{css_class}">' + ''.join(f'<li>{h(item)}</li>' for item in items) + '</ul>'


def render_nexa_research():
    data = load_structure()
    study = data['research']
    topics = ''.join(f'<li><span class="nexa-index" aria-hidden="true">{i:02}</span><div><h4>{h(t["title"])}</h4><p>{h(t["question"])}</p></div></li>' for i, t in enumerate(study['topics'], 1))
    groups = []
    for group in study.get('findings', []):
        stats = ''.join(f'''<li class="nexa-stat" style="--value:{int(s['value'])}">
              <span class="nexa-stat__ring" aria-hidden="true"></span>
              <strong>{int(s['value'])}%</strong>
              <p>{h(s['label'])}</p>
            </li>''' for s in group['stats'])
        groups.append(f'<div class="nexa-findings__group"><h4 class="nexa-small-heading">{h(group["title"])}</h4><ul class="nexa-stats">{stats}</ul></div>')
    personas = []
    for persona in study.get('personas', []):
        initial = h(persona['name'][:1])
        personas.append(f'''<article class="nexa-persona">
          <header><span class="nexa-persona__avatar" aria-hidden="true">{initial}</span><div><h4>{h(persona['name'])}</h4><p>{h(persona['role'])}</p></div></header>
          <p class="nexa-persona__meta">{h(' · '.join(persona.get('meta', [])))}</p>
          <dl>
            <div><dt>Behaviour</dt><dd>{bullet_list(persona['behaviour'])}</dd></div>
            <div><dt>Goals</dt><dd>{bullet_list(persona['goals'])}</dd></div>
            <div><dt>What NEXA should do</dt><dd>{bullet_list(persona['needs'])}</dd></div>
          </dl>
        </article>''')
    return f'''
      <div class="case-prose"><p>A short survey showed how small teams already communicate, where their tools get in the way and what they wish those tools did instead.</p></div>
      <section class="nexa-study-block" id="survey" aria-labelledby="survey-heading">
        <p class="nexa-kicker mono">Survey</p>
        <h3 id="survey-heading">Start with how teams work.</h3>
        <div class="nexa-study-overview">
          <div class="nexa-study-count"><strong>{study['participants']}</strong><span class="mono">Participants</span></div>
          <div class="nexa-study-context"><p>{h(study['audience'])}</p><dl><div><dt>Method</dt><dd>{h(study['method'])}</dd></div><div><dt>Focus</dt><dd>{h(study['focus'])}</dd></div></dl></div>
        </div>
        <h4 class="nexa-small-heading">What the survey asked about</h4>
        <ol class="nexa-research-topics">{topics}</ol>
      </section>
      <section class="nexa-study-block" id="findings" aria-labelledby="findings-heading">
        <p class="nexa-kicker mono">Findings</p>
        <h3 id="findings-heading">Busy tools, scattered conversations.</h3>
        <div class="nexa-findings">{''.join(groups)}</div>
        <p class="nexa-caption">Share of survey respondents, rounded.</p>
        <div class="nexa-needs">
          <div><h4 class="nexa-small-heading">What people need</h4>{bullet_list(study.get('needs', []), 'nexa-list nexa-list--arrows')}</div>
          <div><h4 class="nexa-small-heading">Where they get stuck</h4>{bullet_list(study.get('challenges', []), 'nexa-list nexa-list--arrows')}</div>
        </div>
      </section>
      <section class="nexa-study-block" id="personas" aria-labelledby="personas-heading">
        <p class="nexa-kicker mono">Personas</p>
        <h3 id="personas-heading">Two people, two kinds of pressure.</h3>
        <div class="nexa-personas">{''.join(personas)}</div>
      </section>
    '''


def render_nexa_structure():
    data = load_structure()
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
        tabs.append(f'<button type="button" id="tab-{h(slug)}" class="nexa-flow-tab mono" data-flow-tab="{h(slug)}">{h(journey["label"])}</button>')
        routes = []
        for track in journey['routes']:
            note = f'<p class="nexa-route-note"><span>Along the way</span> {h(track["note"])}</p>' if track.get('note') else ''
            routes.append(f'<div class="nexa-flow-track"><h5>{h(track["title"])}</h5>{route(track["steps"], track["title"], track.get("outcomes"))}{note}</div>')
        panels.append(f'''<section id="flow-{h(slug)}" class="nexa-flow-panel" data-flow-panel="{h(slug)}" aria-labelledby="flow-heading-{h(slug)}">
          <header class="nexa-flow-panel__header"><span class="nexa-index" aria-hidden="true">{i + 1:02}</span><div><h4 id="flow-heading-{h(slug)}">{h(journey['title'])}</h4><p>{h(journey['description'])}</p></div></header>
          {''.join(routes)}
        </section>''')
    taskflows = ''.join(f'''<div class="nexa-flow-track"><h5><span class="nexa-index" aria-hidden="true">{i:02}</span> {h(flow['title'])}</h5>{route(flow['steps'], flow['title'])}</div>''' for i, flow in enumerate(data.get('taskflows', []), 1))
    return f'''
      <div class="case-prose"><p>With the needs clear, the next step was deciding where everything lives and how people move between those places.</p></div>
      <section class="nexa-study-block" id="architecture" aria-labelledby="architecture-heading">
        <p class="nexa-kicker mono">Information architecture</p>
        <h3 id="architecture-heading">A place for every conversation.</h3>
        <p class="nexa-intro">Account access and workspace setup lead into four main destinations. Team conversations live on Home, while personal conversations, updates and preferences each have their own place.</p>
        <div class="nexa-map" aria-label="NEXA information architecture">
          <div class="nexa-map__entry"><p class="nexa-small-heading">Entry &amp; setup</p>{route(data['architecture']['entry'], 'App entry and workspace setup')}</div>
          <div class="nexa-map__root"><span>Main app</span><small class="mono">Four destinations · bottom navigation</small></div>
          <div class="nexa-map__branches">{''.join(branches)}</div>
        </div>
      </section>
      <section class="nexa-study-block" id="user-flows" aria-labelledby="user-flows-heading">
        <p class="nexa-kicker mono">User flows</p>
        <h3 id="user-flows-heading">From opening the app to getting things done.</h3>
        <p class="nexa-intro">Four journeys cover the whole app. Each one follows a task from start to finish, with errors and optional steps noted beside the route they belong to.</p>
        <div class="nexa-flows" data-nexa-flows>
          <div class="nexa-flow-tabs" aria-label="Explore NEXA journeys">{''.join(tabs)}</div>
          {''.join(panels)}
        </div>
      </section>
      <section class="nexa-study-block" id="task-flows" aria-labelledby="task-flows-heading">
        <p class="nexa-kicker mono">Task flows</p>
        <h3 id="task-flows-heading">The two most common jobs, step by step.</h3>
        <p class="nexa-intro">Each everyday job is five steps from opening the app.</p>
        <div class="nexa-taskflows">{taskflows}</div>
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
          <p class="nexa-full-screen-label mono">Screen {number:02}</p>
        </li>''')
    return f'''<section class="case-section nexa-full-showcase" id="all-screens" aria-labelledby="all-screens-heading">
      <p class="case-section__label mono" data-mono>07 / All screens</p>
      <h2 class="h3" id="all-screens-heading" data-lines>The complete experience.</h2>
      <div class="case-prose"><p>Explore all {len(screens)} screens, from onboarding and workspace setup to conversations, meetings and settings. Select any screen to view it at full size.</p></div>
      <ol class="nexa-screen-grid nexa-full-screen-grid" aria-label="All NEXA screens in sequence">{''.join(screens)}</ol>
    </section>'''
