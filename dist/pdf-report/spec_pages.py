"""Exact-source specification and closing pages for the light VIB report.

The source includes inconsistent sample vehicle specifications. Preserve them
verbatim here; this module only changes the layout and visual hierarchy.
"""
import base64
import json
from pathlib import Path

from reportlib import card, esc, kv, page, paragraph, table


SOURCE = Path(__file__).with_name('spec-source.json')

CSS = r'''
.spec-page .report-header h1 { font-size:28pt; line-height:1.15; }
.spec-highlights { margin:0; }
.spec-highlights > div { min-width:0; }
.spec-highlights dt { line-height:1.4; }
.spec-highlights dd { margin-top:6pt; font-size:19pt; line-height:1.25; }
.spec-highlights > div + div { border-left:1px solid var(--vib-line); padding-left:18pt; }
.spec-page .spec-table { table-layout:fixed; }
.spec-page .spec-table th, .spec-page .spec-table td { padding-top:6pt; padding-bottom:6pt; }
.spec-safety .spec-table th, .spec-safety .spec-table td,
.spec-comfort .spec-table th, .spec-comfort .spec-table td { padding-top:8pt; padding-bottom:8pt; }
.spec-page .spec-table th:last-child, .spec-page .spec-table td:last-child { text-align:right; }
.spec-page .spec-table td:last-child { font-weight:600; color:var(--vib-heading); }
.spec-page .spec-table th { font-weight:400; color:var(--vib-secondary); }
.spec-page .spec-table tbody tr:last-child td { border-bottom:0; }
.spec-page .spec-list { margin:0; }
.spec-page .spec-row { display:grid; grid-template-columns:minmax(0,1fr) 155pt; gap:20pt; align-items:center; min-height:45pt; padding:8pt 0; }
.spec-page .spec-row + .spec-row { border-top:1px solid var(--vib-line); }
.spec-page .spec-row dt { color:var(--vib-secondary); font-size:10pt; line-height:1.5; }
.spec-page .spec-row dd { margin:0; text-align:right; font-size:10pt; line-height:1.5; font-weight:600; color:var(--vib-heading); }
.spec-page .spec-list.compact .spec-row { min-height:37pt; padding:6pt 0; }
.spec-page .spec-list.large .spec-row { min-height:61pt; }
.spec-page .spec-feature-grid { display:grid; grid-template-columns:1fr 1fr; gap:0 24pt; margin:0; }
.spec-page .spec-feature-grid > div { padding:11pt 0; border-bottom:1px solid var(--vib-line); min-height:52pt; }
.spec-page .spec-feature-grid > div:nth-last-child(-n+2) { border-bottom:0; }
.spec-page .spec-feature-grid dt { color:var(--vib-secondary); font-size:10pt; line-height:1.4; }
.spec-page .spec-feature-grid dd { margin:4pt 0 0; color:var(--vib-heading); font-size:12pt; font-weight:600; line-height:1.35; }
.spec-closing .report-header h1 { font-size:32pt; max-width:390pt; white-space:pre-line; }
.spec-closing .report-header { text-align:center; }
.spec-closing .report-header h1 { margin-left:auto; margin-right:auto; }
.spec-closing .closing-illustration { width:280pt; height:auto; margin:0 auto 16pt; object-fit:contain; }
.spec-closing { padding-bottom:76pt; }
.spec-closing .report-body { flex:1; }
.spec-closing .closing-message { font-size:15pt; line-height:1.6; margin:0; max-width:440pt; }
.spec-closing .closing-card { padding:26pt; }
.spec-closing .closing-card .support-columns { margin-top:20pt; padding-top:20pt; border-top:1px solid var(--vib-line); }
.spec-closing .support-kicker { font-size:8pt; line-height:1.5; letter-spacing:1.1pt; color:var(--vib-secondary); margin:0 0 9pt; }
.spec-closing .support-title { font-size:17pt; line-height:1.35; margin:0 0 18pt; font-weight:600; color:var(--vib-heading); }
.spec-closing .support-contacts { display:flex; flex-direction:column; gap:9pt; }
.spec-closing .support-contacts a { color:var(--vib-heading); font-size:12pt; line-height:1.4; text-underline-offset:3pt; }
.spec-closing .support-columns { display:grid; grid-template-columns:1.2fr 1fr; gap:26pt; }
.spec-closing .support-columns > div + div { border-left:1px solid var(--vib-line); padding-left:24pt; }
.spec-closing .social-icons { display:flex; gap:12px; flex-wrap:wrap; }
.spec-closing .social-icon { display:flex; flex:none; align-items:center; justify-content:center; width:32px; height:32px; background:var(--vib-heading); border-radius:8px; }
.spec-closing .social-icon img { display:block; width:20px; height:20px; }
.spec-closing .disclaimer-copy { font-size:9.5pt; line-height:1.6; margin:auto 12pt 0; }
'''


def spec_list(rows, cls=''):
    return '<dl class="spec-list ' + esc(cls) + '">' + ''.join(
        '<div class="spec-row"><dt>' + esc(label).replace('\n', '<br>') +
        '</dt><dd>' + esc(value) + '</dd></div>'
        for label, value in rows
    ) + '</dl>'


def highlight_card(rows):
    return card('', kv(rows, columns=3, cls='spec-highlights'))


def feature_grid(rows):
    return '<dl class="spec-feature-grid">' + ''.join(
        f'<div><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>'
        for label, value in rows
    ) + '</dl>'


def social_icons():
    data = json.loads(SOURCE.with_name('closing-social-icons.json').read_text())
    channels = []
    for channel in data['channels']:
        asset = SOURCE.parent / 'assets/social-icons' / (channel['key'] + '.svg')
        icon = 'data:image/svg+xml;base64,' + base64.b64encode(asset.read_bytes()).decode()
        image = f'<img src="{icon}" width="20" height="20" alt="{esc(channel["label"])}">'
        channels.append(f'<span class="social-icon">{image}</span>')
    return '<div class="social-icons" role="group" aria-label="VIB social channels">' + ''.join(channels) + '</div>'


def render_pages():
    """Return report pages 12–17, ordered and containing exact source data."""
    data = json.loads(SOURCE.read_text())['pages']
    result = []

    p = data[0]
    body = highlight_card(p['highlights'])
    for section in p['sections']:
        body += card(section['title'], table(section['headers'], section['rows'], widths=[72, 28], cls='spec-table'))
    result.append(page(12, p['id'], 'Vehicle specifications', p['description'], body,
                       section='Vehicle specifications', cls='spec-page spec-safety'))

    p = data[1]
    body = highlight_card(p['highlights']) + card('', spec_list(p['rows'], 'compact'))
    result.append(page(13, p['id'], p['title'], '', body,
                       section='Vehicle specifications', cls='spec-page'))

    p = data[2]
    body = card('', spec_list(p['rows']))
    result.append(page(14, p['id'], p['title'], '', body,
                       section='Vehicle specifications', cls='spec-page'))

    p = data[3]
    body = highlight_card(p['rows'][:3]) + card('', spec_list(p['rows'][3:], 'large'))
    result.append(page(15, p['id'], p['title'], '', body,
                       section='Vehicle specifications', cls='spec-page'))

    p = data[4]
    section = p['sections'][0]
    body = card('', table(section['headers'], section['rows'], widths=[60, 40], cls='spec-table'))
    body += card('', feature_grid(p['features']))
    result.append(page(16, p['id'], p['title'], '', body,
                       section='Vehicle specifications', cls='spec-page spec-comfort'))

    p = data[5]
    closing_message = paragraph(p['paragraphs'][0], 'closing-message')
    support = p['support']
    support_email = 'support@vib.com'
    support_html = (
        '<div class="support-columns"><div>'
        f'<p class="support-kicker">{esc(support["label"])}</p>'
        f'<h2 class="support-title">{esc(support["title"])}</h2>'
        '<div class="support-contacts">'
        f'<a href="mailto:{esc(support_email)}">{esc(support_email)}</a>'
        f'<a href="tel:02614100244">{esc(support["phone"])}</a>'
        '</div></div><div>'
        f'<p class="support-kicker">{esc(p["social"]["label"])}</p>'
        + social_icons()
        + '</div></div>'
    )
    body = card('', closing_message + support_html, cls='closing-card')
    body += paragraph(p['disclaimer'], 'disclaimer-copy')
    closing_page = page(17, p['id'], p['title'], '', body,
                        section='Vehicle Information Bureau', cls='spec-page spec-closing')
    closing_page = closing_page.replace(
        '<h1>',
        '<img class="closing-illustration" src="__THANKYOU_CAR__" width="1746" height="1164" alt="Vehicle systems illustration"><h1>',
        1,
    )
    result.append(closing_page)
    return result


if __name__ == '__main__':
    pages = render_pages()
    assert len(pages) == 6
    assert all('sheet interior-page' in p for p in pages)
    print('Rendered 6 source-preserving specification/closing pages.')
