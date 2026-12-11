"""Local contextual help; importing this module opens no browser."""
from pathlib import Path
from urllib.parse import quote
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    'Text to animation': 'text', 'Video to animation': 'video',
    'Edit animation': 'editing', 'Retarget animation': 'editing',
    'Animation player': 'editing', '3D mesh': 'editing',
    'Installation': 'models', 'Updates': 'settings',
    'Application log': 'troubleshooting', 'Advanced operations': 'automation',
    'Options': 'settings',
}


def help_url(page='overview', locale='en', root=ROOT):
    reader = Path(root).resolve() / 'Documentation/Documentation.html'
    if not reader.is_file():
        raise FileNotFoundError('Documentation/Documentation.html is missing; keep the complete Documentation folder beside the launcher.')
    locale = locale if locale in ('en', 'fr') else 'en'
    page = PAGES.get(page, page if page in ('overview', 'installation', 'models', 'text', 'video', 'editing', 'settings', 'automation', 'troubleshooting') else 'overview')
    return reader.as_uri() + '#/' + quote(locale, safe='') + '/' + quote(page, safe='')


def open_help(page='overview', locale='en'):
    return webbrowser.open(help_url(page, locale))
