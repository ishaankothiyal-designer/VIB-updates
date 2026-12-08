"""Repeated, print-safe section navigation for the A4 web report."""
import re
from html import escape


SECTIONS = (
    ('overview', 'Report Overview', 'contents'),
    ('valuation', 'Valuation', 'score'),
    ('legal', 'Legal & compliance', 'ownership'),
    ('service', 'Service history', 'service-summary'),
    ('safety-emissions', 'Safety & Emissions', 'safety-ratings'),
    ('oem', 'Specifications', 'safety'),
)

PAGE_SECTIONS = {
    'cover': 'overview', 'contents': 'overview',
    'summary': 'overview', 'score': 'valuation', 'disclaimer': 'overview',
    'ownership': 'legal', 'legal-2025': 'legal',
    'legal-2024': 'legal', 'challans': 'legal',
    'service-summary': 'service', 'odometer': 'service',
    'accidents': 'service', 'service-history': 'service',
    'safety-ratings': 'safety-emissions', 'emissions': 'safety-emissions',
    'safety': 'oem', 'entertainment': 'oem', 'interior': 'oem',
    'dimensions': 'oem', 'comfort': 'oem',
}
PAGES_WITHOUT_NAVIGATION = {'cover', 'contents', 'disclaimer'}

CSS = r'''
/* The section bar replaces the repeated page-category eyebrow. */
.report-nav{position:absolute;top:16pt;left:36pt;right:36pt;z-index:5;display:grid;grid-template-columns:1.1fr .75fr 1.3fr 1fr 1.35fr 1fr;gap:6pt}
.report-nav .section-pill{display:flex;align-items:center;justify-content:center;min-width:0;height:24pt;padding:0 8pt;border:1px solid var(--vib-line);border-radius:999pt;background:var(--vib-paper);color:var(--vib-secondary);font:400 8.5pt/1.2 Plex,Arial,sans-serif;white-space:nowrap;text-decoration:none}
.report-nav .section-pill.active{background:var(--vib-heading);border-color:var(--vib-heading);color:var(--vib-paper);font-weight:600}
.interior-page{padding-top:56pt}
.spec-closing{padding-top:34pt}
.report-header>.eyebrow,.contents-title>.eyebrow,.score-heading>.eyebrow{display:none}
.report-header h1,.contents-title h1,.score-heading h1{margin-top:0}
.score-heading{top:56pt}
.contents-title{top:36pt}
.contents{top:96pt}
#summary .vehicle-card{top:56pt}
#summary .summary-title{top:276pt}
#summary .finding-list{top:344pt}
'''


def navigation(active):
    pills = []
    for key, label, target in SECTIONS:
        current = ' aria-current="location"' if key == active else ''
        cls = 'section-pill active' if key == active else 'section-pill'
        pills.append(f'<a class="{cls}" href="#{target}"{current}>{escape(label)}</a>')
    return '<nav class="report-nav" aria-label="Report sections">' + ''.join(pills) + '</nav>'


def add_navigation(document, timeline_ids=()):
    seen = set()
    page_sections = {**PAGE_SECTIONS, **{target: 'overview' for target in timeline_ids}}

    def insert(match):
        opening, page_id = match.group(1), match.group(2)
        active = page_sections[page_id]
        seen.add(page_id)
        bar = '' if page_id in PAGES_WITHOUT_NAVIGATION else navigation(active)
        return opening[:-1] + f' data-report-section="{active}">' + bar

    document = re.sub(r'(<article\b[^>]*\bid="([^"]+)"[^>]*>)', insert, document)
    assert seen == set(page_sections), 'Every report sheet needs a section assignment'
    document = document.replace('Table of contents', 'What is inside this report')
    document = document.replace("querySelectorAll('a.contents-row')", "querySelectorAll('#contents a[href^=\"#\"],a.section-pill')")
    return document.replace('</style>', CSS + '\n</style>', 1)
