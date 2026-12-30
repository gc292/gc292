"""Generate neofetch profile SVGs."""
import html
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TREFOIL = [
    '',
    '       %%%XXXXXX%%%X    #####%%XXxx+=',
    '     ##%Xx+===+xX%%#%####%%XXxx++==;;;:',
    '   %##%X+;:...:=+X##%%XXxx+==;::.........',
    '  X###%x=.......%%%Xx++=;:................',
    '  %###%X=.     %Xxx=;:....#%x     ........',
    '  X%##%Xx;   XXx+=;:...%####%x;   =.......',
    '  =X%%%%Xx= XXx+;:...  +X####Xx: %x=:.....',
    '   =xXXXXXx+++=;....    +%###%X+##%x=:...',
    '    :=+x++x++++++x.      x%##%X+;Xx+;...',
    '      :;;=========+=+++xx;%##%Xx;=;...',
    '        ....::::::::;;;;;;%##%X+;...',
    '          +...............%%%%x+;.',
    '          =+++=;:.........%%%X+=:.',
    '           +xxxXXx=      %%XX+=:.',
    '           ;xX%####%X  %%XXx+=:..',
    '            ;xX%#####%%XXx+=:...',
    '              =xXXXXXxx+==:...',
    '                :;===;;:....',
    '                   ......',
    '',
]


def render(config, theme, compact=False):
    if theme == 'dark':
        bg, fg, key, value, muted = '#161b22', '#c9d1d9', '#ffa657', '#a5d6ff', '#616e7f'
    else:
        bg, fg, key, value, muted = '#f6f8fa', '#24292f', '#953800', '#0550ae', '#8c959f'
    width, height = (650, 585) if compact else (985, 355)
    column, offset = (24, 230) if compact else (350, 0)
    columns = 65
    text = []

    def plain(x, y, content, color=fg, size=15):
        text.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{html.escape(content)}</text>')

    def row(y, label, content):
        prefix = label + ':' if label else ''
        gap = columns - len(prefix) - len(content)
        if gap < 3:
            raise ValueError(f'Profile row is too long: {label}. Shorten its value in profile.json.')
        padding = ' ' + '.' * (gap - 2) + ' ' if label else '\u00a0' * gap
        text.append(f'<text x="{column}" y="{y + offset}"><tspan fill="{key}">{html.escape(prefix)}</tspan><tspan fill="{muted}">{padding}</tspan><tspan fill="{value}">{html.escape(content)}</tspan></text>')

    def section(y, title):
        plain(column, y + offset, '- ' + title + ' ' + '─' * (columns - len(title) - 3))

    plain(28, 34, '$ whoami', muted, 14)
    center = 325 if compact else 172
    top = 27 if compact else 83
    text.append(f'<g transform="translate({center} {top}) scale(0.8)">')
    for i, line in enumerate(TREFOIL):
        plain(-131, i * 12, line.replace(' ', '\u00a0'), value, 10.5)
    text.append('</g>')
    plain(column, 30 + offset, config['heading'])
    plain(column, 43 + offset, '─' * columns, muted)
    for i, (label, content) in enumerate(config['system']): row(65 + i * 20, label, content)
    section(160, 'Languages')
    for i, (label, content) in enumerate(config['languages']): row(185 + i * 20, label, content)
    section(260, 'Hobbies')
    for i, (label, content) in enumerate(config['hobbies']): row(285 + i * 20, label, content)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(config['heading'])} neofetch profile">
<rect width="{width}" height="{height}" rx="15" fill="{bg}"/>
<g font-family="Consolas, 'DejaVu Sans Mono', monospace" font-size="15" fill="{fg}" xml:space="preserve" style="white-space:pre">{''.join(text)}</g></svg>"""


if __name__ == '__main__':
    config = json.loads((ROOT / 'profile.json').read_text())
    rendered = {
        f'profile-{theme}{"_compact" if compact else ""}': render(config, theme, compact)
        for theme in ('dark', 'light') for compact in (False, True)
    }
    readme_path = ROOT / 'README.md'
    readme = readme_path.read_text()
    for stem, svg in rendered.items():
        data = (svg + '\n').encode()
        version = hashlib.sha256(data).hexdigest()[:12]
        filename = f'{stem}-{version}.svg'
        pattern = re.escape(stem) + r'(?:-[0-9a-f]{12})?\.svg(?:\?v=[0-9a-f]+)?'
        readme, count = re.subn(pattern, filename, readme)
        if count != 1:
            raise ValueError(f'Expected one README image for {stem}')
        (ROOT / filename).write_bytes(data)
        for previous in ROOT.glob(f'{stem}-*.svg'):
            if previous.name != filename and re.fullmatch(pattern, previous.name):
                previous.unlink()
    readme_path.write_text(readme)
