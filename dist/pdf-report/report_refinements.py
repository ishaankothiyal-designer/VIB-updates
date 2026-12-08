"""Current web-only report presentation revisions."""
import base64
import re
from pathlib import Path

from reportlib import card, esc, page


ASSETS = Path(__file__).with_name('assets') / 'valuation-logos'
VEHICLE_SEAL = Path(__file__).with_name('assets') / 'vehicle-seal-backdrop.png'
COVERAGE_POINTS = (
    'Odometer tampering', 'Flooding', 'Accident history', 'Challan',
    'Legal', 'Service gaps', 'Theft', 'Ownership',
)

# Existing three source ranges are retained. Cars24 is a new illustrative value.
PARTNERS = (
    ('Cars24', 'cars24', '₹3,40,000 – ₹4,00,000'),
    ('OLX', 'olx', '₹3,60,000 – ₹4,00,000'),
    ('CarDekho', 'cardekho', '₹3,50,000 – ₹3,90,000'),
    ('Spinny', 'spinny', '₹3,20,000 – ₹3,80,000'),
)

CSS = r'''
/* Dark viewer surround is screen-only; report sheets keep their own palette. */
@media screen{
body{background:var(--vib-heading)}
.review-bar{color:var(--vib-line)}
.review-bar strong{color:var(--vib-paper)}
.review-label:before{background:var(--vib-paper)}
}
/* User-approved 32px card corners and softer decorative rules. */
.card{--vib-line:var(--vib-base);border-radius:32px}
/* Contents rules meet the visual centre of the labels and page numbers. */
.contents-row{align-items:center}
.contents-row+.contents-row{margin-top:4.5pt}
.contents-row .leader{align-self:center}
/* All cards share the 24pt outer margin; repeat that edge in each footer. */
.footer{left:24pt;right:24pt}
.cover-date{left:24pt;right:24pt;text-align:center}
/* Cover brand lockup follows the supplied seal-and-three-line-name reference. */
#cover .cover-brand{display:flex;align-items:center;gap:10pt;flex:none;color:var(--vib-heading)}
#cover .cover-brand img{width:48pt;height:48pt;object-fit:contain;flex:none}
#cover .cover-brand-wordmark{font:600 12pt/1.25 Plex,Arial,sans-serif;letter-spacing:0}
/* Eight user-supplied coverage points fit below the vehicle details in two rows. */
#cover .coverage{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));column-gap:10pt;row-gap:7pt;margin-bottom:0;list-style:none;padding-left:0;padding-bottom:0}
#cover .coverage li{display:flex;align-items:center;gap:6pt;min-width:0;font-size:8pt;line-height:1.4;color:var(--vib-secondary);white-space:nowrap}
#cover .coverage li::before{content:'';flex:none;width:3pt;height:3pt;border-radius:50%;background:var(--vib-secondary)}
.spec-closing .disclaimer-copy{margin:auto 0 0}
/* Supplied decorative seal sits behind the summary car, within its header. */
#summary .vehicle-card{isolation:isolate}
#summary .vehicle-seal{position:absolute;right:32pt;top:18pt;width:100pt;height:100pt;object-fit:contain;z-index:0;pointer-events:none}
#summary .vehicle-car{right:24pt;top:39pt;width:116pt;height:73pt}
#summary .vehicle-title{position:relative;z-index:1}
#summary .vehicle-car,#summary .vehicle-facts{z-index:1}
.valuation-page .report-header h1{font-size:30pt;line-height:1.18}
.valuation-page .value-hero{padding:25pt 24pt}
.value-hero .value-label{font-size:10pt;line-height:1.4;color:var(--vib-secondary);margin:0 0 12pt}
.value-hero .value-range{display:block;font-size:31pt;line-height:1.2;font-weight:600;letter-spacing:-.8pt;color:var(--vib-heading);font-variant-numeric:tabular-nums}
.value-hero .value-vehicle{font-size:10pt;line-height:1.5;color:var(--vib-text);margin:13pt 0 0}
.marketplace-card .card-heading{margin-bottom:4pt}
.marketplace-card .estimate-sample{font-size:8pt;line-height:1.4;color:var(--vib-secondary);white-space:nowrap}
.marketplace-row{display:grid;grid-template-columns:115pt minmax(0,1fr);align-items:center;gap:24pt;min-height:68pt;padding:14pt 0}
.marketplace-row+.marketplace-row{border-top:1px solid var(--vib-line)}
.marketplace-row .partner-brand{display:flex;align-items:center;min-height:28pt}
.partner-logo{object-fit:contain;object-position:left center;max-width:100%;width:68pt;height:18pt}
.partner-logo.logo-olx{width:28pt;height:28pt}
.partner-logo.logo-spinny{width:56pt;height:20pt}
.partner-estimate{display:block;text-align:right;color:var(--vib-heading);font-size:11pt;line-height:16pt;font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}
/* Reduced report heading scale, with the shared card-title exception below. */
.cover-main h1{font-size:40pt}
.cover-car-caption h2{font-size:17pt}
.cover-details h3{font-size:9pt}
.contents-title h1{font-size:29pt}
.contents-group h2{font-size:10pt}
.vehicle-title h1{font-size:19pt}
.summary-title h2{font-size:23pt}
.finding h3{font-size:9.5pt}
.report-header h1{font-size:27pt}
.spec-page .report-header h1{font-size:25pt}
.spec-closing .report-header h1{font-size:29pt}
.valuation-page .report-header h1{font-size:27pt}
.card-heading h2,.challan-group .card-heading h2{font-size:12pt}
/* Case values share one scale; card titles sit 2 CSS px above them. */
.legal-case-wide .kv-grid dd{font-size:10.5pt}
.legal-year-heading h2{font-size:13pt}
.legal-case-summary h3{font-size:9pt;line-height:1.45;margin-bottom:5pt}
.legal-case-summary p{font-size:10.5pt;line-height:1.45;font-weight:600}
.challan-alert h2{font-size:10pt;line-height:1.4;font-weight:600;letter-spacing:0}
.service-regularity h3{font-size:11.5pt}
.odometer-findings h2{font-size:11.5pt}
.spec-closing .support-title{font-size:14pt}
'''


def valuation_page(footer_logo):
    hero = card('', '''<p class="value-label">Fair market value range</p>
        <strong class="value-range">₹3,50,000 – ₹4,10,000</strong>
        <p class="value-vehicle">Hyundai Creta · SX (O) · 2024</p>''', cls='value-hero')
    hero = hero.replace('<section ', '<section id="valuation" ', 1)
    rows = []
    for name, key, value in PARTNERS:
        svg = (ASSETS / f'{key}.svg').read_text()
        if key == 'spinny':
            # Frame the existing path bounds, removing only the source canvas whitespace.
            svg = svg.replace('viewBox="0 0 3698.59 1649.33"',
                              'viewBox="557.18 383.8275 2541.14 859.0975"')
        logo = 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()
        rows.append(f'''<div class="marketplace-row">
            <div class="partner-brand"><img class="partner-logo logo-{key}" src="{logo}" alt="{esc(name)}"></div>
            <strong class="partner-estimate">{esc(value)}</strong></div>''')
    body = hero + card('Marketplace estimates', ''.join(rows), cls='marketplace-card',
                       aside='<span class="estimate-sample">Illustrative estimates</span>')
    return page(3, 'score', 'VIB Valuation Estimate',
                'Valuation is sourced from multiple partners and market trends to get a realistic price range.', body,
                section='Valuation', cls='valuation-page').replace('__LOGO__', footer_logo)


def apply_refinements(document, footer_logo):
    cover_match = re.search(r'<article\b[^>]*\bid="cover"[^>]*>[\s\S]*?</article>', document)
    assert cover_match, 'Cover sheet required for the brand revision'
    original_cover = cover_match.group(0)
    eyebrow = '<span class="eyebrow">An evidence-led perspective</span>'
    assert original_cover.count(eyebrow) == 1
    brand = (
        '<div class="cover-brand" role="img" aria-label="Vehicle Information Bureau">'
        f'<img src="{esc(footer_logo)}" width="64" height="64" alt="">'
        '<span class="cover-brand-wordmark" aria-hidden="true">Vehicle<br>Information<br>Bureau</span></div>'
    )
    cover = original_cover.replace(eyebrow, brand, 1)
    sample_label = '<span class="sample-label">Illustrative vehicle details</span>'
    assert cover.count(sample_label) == 1
    cover = cover.replace(sample_label, '', 1)
    cover, count = re.subn(r'<footer\b[^>]*>[\s\S]*?</footer>', '', cover)
    assert count == 1, 'Remove only the cover footer'
    document = document.replace(original_cover, cover, 1)
    coverage = '<ul class="coverage" aria-label="Report coverage">' + ''.join(
        f'<li>{esc(point)}</li>' for point in COVERAGE_POINTS
    ) + '</ul>'
    document, count = re.subn(r'<div class="coverage">[\s\S]*?</div>',
                             lambda _: coverage, document)
    assert count == 1, 'Replace only the cover coverage points'
    assert document.count('<h3>Mileage</h3>') == 1, 'Rename only the report-summary finding'
    document = document.replace('<h3>Mileage</h3>', '<h3>Odometer tampering</h3>', 1)
    seal = 'data:image/png;base64,' + base64.b64encode(VEHICLE_SEAL.read_bytes()).decode()
    assert document.count('<img class="vehicle-car"') == 1, 'Decorate only the report-summary car'
    document = document.replace('<img class="vehicle-car"',
                                f'<img class="vehicle-seal" src="{seal}" width="388" height="388" alt="" aria-hidden="true"><img class="vehicle-car"', 1)
    document, count = re.subn(r'<article\b[^>]*\bid="score"[^>]*>[\s\S]*?</article>',
                             lambda _: valuation_page(footer_logo), document)
    assert count == 1, 'Replace only the score/valuation sheet'
    return document.replace('</style>', CSS + '\n</style>', 1)
