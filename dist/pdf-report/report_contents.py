"""Explicit section and page destinations for the report contents."""
import re
from html import escape


GROUPS = (
    ('Report Overview', 'summary', (
        ('Report summary', 'summary', 2),
        ('VIB Valuation Estimate', 'score', 3),
        ('Report notes & disclaimer', 'disclaimer', 17),
    )),
    ('Legal & compliance', 'ownership', (
        ('Ownership & transferability', 'ownership', 4),
        ('Legal history', (('legal-2025', 5), ('legal-2024', 6)), None),
        ('Challan history', 'challans', 7),
    )),
    ('Service & maintenance summary', 'service-summary', (
        ('Service & maintenance summary', 'service-summary', 8),
        ((('Odometer reading', 'odometer'), ('accident history', 'accidents')),
         (('odometer', 9), ('accidents', 10)), None),
        ('Service history', 'service-history', 11),
    )),
    ('Specifications', 'safety-ratings', (
        ((('Safety ratings', 'safety-ratings'), ('emissions', 'emissions')),
         (('safety-ratings', 12), ('emissions', 13)), None),
        ('Safety, fuel & performance', 'safety', 12),
        ('Entertainment & communication', 'entertainment', 13),
        ('Interior & exterior', 'interior', 14),
        ('Dimensions & capacity', 'dimensions', 15),
        ('Comfort & convenience', 'comfort', 16),
    )),
)

CSS = r'''
#contents a{color:inherit;text-decoration:none}
#contents a:hover{text-decoration:underline;text-underline-offset:3pt}
#contents a:focus-visible{outline:3px solid var(--vib-focus);outline-offset:3px}
#contents a.contents-row:hover{background:var(--vib-base)}
.contents-page-links{display:inline-flex;justify-content:flex-end;align-items:center;white-space:nowrap}
.contents-page-links a{padding:0 2pt}
.contents-page-links a:last-child{padding-right:0}
'''


def _row(label, destination, number, page_numbers=None):
    if isinstance(destination, str):
        if page_numbers and isinstance(number, int):
            number = page_numbers[destination]
        return (f'<a class="contents-row" href="#{destination}">'
                f'<span>{escape(label)}</span><span class="leader" aria-hidden="true"></span>'
                f'<span class="ref">{number}</span></a>')

    if isinstance(label, str):
        label_html = f'<a href="#{destination[0][0]}">{escape(label)}</a>'
        accessible_label = label
    else:
        label_html = ' &amp; '.join(f'<a href="#{target}">{escape(text)}</a>' for text, target in label)
        accessible_label = ' & '.join(text for text, _ in label)
    references = '<span aria-hidden="true">–</span>'.join(
        f'<a href="#{target}" aria-label="{escape(accessible_label)}, page {page_numbers.get(target, page) if page_numbers else page}">{page_numbers.get(target, page) if page_numbers else page}</a>'
        for target, page in destination
    )
    return (f'<div class="contents-row"><span>{label_html}</span>'
            '<span class="leader" aria-hidden="true"></span>'
            f'<span class="ref contents-page-links">{references}</span></div>')


def add_contents_links(document, timeline_range=None, closing_page=17, page_numbers=None):
    groups = []
    for index, (title, destination, rows) in enumerate(GROUPS, 1):
        if index == 1:
            rows = tuple((label, target, closing_page if target == 'disclaimer' else number)
                         for label, target, number in rows)
            if timeline_range:
                rows = rows[:-1] + (('Vehicle timeline', 'vehicle-timeline', timeline_range),) + rows[-1:]
        suffix = ' last' if index == len(GROUPS) else ''
        groups.append(
            f'<section class="card contents-group{suffix}">'
            f'<span class="contents-index" aria-hidden="true">{index:02d}</span><div>'
            f'<h2><a href="#{destination}">{escape(title)}</a></h2>'
            + ''.join(_row(*row, page_numbers=page_numbers) for row in rows) + '</div></section>'
        )
    document, count = re.subn(
        r'(<article\b[^>]*\bid="contents"[^>]*>[\s\S]*?<div class="contents">)[\s\S]*?(</div><footer\b)',
        lambda match: match[1] + '\n'.join(groups) + match[2], document,
    )
    assert count == 1, 'Replace only the contents groups'
    return document.replace('</style>', CSS + '\n</style>', 1)
