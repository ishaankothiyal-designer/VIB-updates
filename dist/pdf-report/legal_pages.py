"""Source-faithful ownership, legal-history and challan report pages (4–7)."""
import json
import re
from datetime import datetime
from pathlib import Path

from reportlib import page, card, paragraph, kv, raw_table, badge, esc


CSS = r'''
/* Page-specific structure; the shared report palette and type remain authoritative. */
.ownership-page .report-card { padding:16pt 20pt; }
.ownership-page .kv-grid { row-gap:13pt; }
.ownership-page .report-table td { padding:8pt 0; }
.ownership-page .report-table td:last-child { padding-left:16pt; font-weight:600; }
.ownership-page .modification-table td { padding:9pt 0; }
.ownership-page .modification-table td:first-child { max-width:330pt; }
.ownership-page .report-table tbody tr:first-child td { border-top:0; }
.ownership-page .expiry-label { color:var(--vib-error); white-space:nowrap; }
.ownership-page .critical-value, .legal-overview .critical-value { color:var(--vib-error); }
.ownership-page .registration-age { display:block; margin-top:4pt; color:var(--vib-text); font-size:9pt; line-height:1.4; font-weight:400; }
.legal-overview .kv-grid { row-gap:13pt; }
.legal-year-heading { display:flex; align-items:center; justify-content:space-between; padding:8pt 1pt 0; }
.legal-year-heading h2 { margin:0; color:var(--vib-heading); font:600 16pt/1.2 Plex,Arial,sans-serif; }
.legal-year-heading span { color:var(--vib-secondary); font-size:10pt; }
.legal-cases { display:grid; grid-template-columns:1fr; gap:12pt; align-items:start; }
.legal-cases .report-card { padding:16pt 18pt; }
.legal-cases .kv-grid { row-gap:12pt; }
.legal-cases .kv-grid dt { font-size:9pt; }
.legal-cases .kv-grid dd { font-size:10.5pt; line-height:1.3; }
.legal-case-summary { border-top:1px solid var(--vib-line); padding-top:16pt; margin-top:16pt; }
.legal-case-summary h3 { color:var(--vib-secondary); font:400 10pt/1.4 Plex,Arial,sans-serif; margin:0 0 4pt; }
.legal-case-summary p { margin:0; font-size:12pt; line-height:1.45; color:var(--vib-text); }
.legal-case-wide .kv-grid { row-gap:20pt; }
.challans-page .report-body { gap:10pt; }
.challan-alert { display:flex; align-items:center; justify-content:space-between; gap:16pt; padding:16pt 20pt!important; }
.challan-alert h2 { margin:0 0 3pt; color:var(--vib-heading); font:600 13pt/1.3 Plex,Arial,sans-serif; }
.challan-alert p { margin:0; color:var(--vib-secondary); font-size:10pt; line-height:1.4; }
.challan-pay { color:var(--vib-paper); background:#000; border:1px solid #000; border-radius:6pt; font-size:10pt; font-weight:600; padding:7pt 10pt; white-space:nowrap; }
.challan-timeline { display:grid; gap:12pt; margin:0; padding:0; list-style:none; }
.challan-timeline-item { position:relative; padding-left:22pt; }
.challan-timeline-item::before { content:""; position:absolute; z-index:1; left:6pt; top:25pt; width:14pt; height:14pt; box-sizing:border-box; border:2pt solid var(--vib-base); border-radius:50%; background:var(--vib-focus); transform:translate(-50%,-50%); }
.challan-timeline-item:not(:last-child)::after { content:""; position:absolute; left:6pt; top:25pt; width:1px; height:calc(100% + 12pt); background:var(--vib-secondary); transform:translateX(-50%); }
.challan-group { padding:14pt 18pt!important; }
.challan-timeline-item .challan-group { position:relative; }
.challan-group .card-heading { margin-bottom:10pt; }
.challan-group .card-heading h2 { font-size:14pt; padding:3pt 8pt; border-radius:999px; background:var(--vib-base); }
.challan-group .card-heading>span { color:var(--vib-secondary); font-size:9pt; }
.challan-record { display:grid; grid-template-columns:minmax(0,1fr) 94pt; gap:4pt 10pt; padding:14pt 0; }
.challan-record+.challan-record { border-top:1px solid var(--vib-line); }
.challan-record:first-child { padding-top:0; }
.challan-record:last-child { padding-bottom:0; }
.challan-record .challan-details { min-width:0; }
.challan-date { margin:0 0 5pt; color:var(--vib-secondary); font-size:8.5pt; line-height:1.25; }
.challan-date-value { color:var(--vib-text); }
.challan-violation { margin:0; color:var(--vib-text); font-size:9.1pt; line-height:1.3; font-weight:600; }
.challan-location { margin:5pt 0 0; color:var(--vib-secondary); font-size:8.3pt; line-height:1.3; }
.challan-amount { display:flex; flex-direction:column; align-items:flex-end; gap:5pt; }
.challan-amount strong { color:var(--vib-heading); font-size:12pt; line-height:1.15; }
.challan-amount .status-pill { font-size:8pt; padding:3pt 6pt; line-height:1.2; white-space:nowrap; }
'''


def _fields(items):
    return [(item['label'], item['value']) for item in items]


def _rows(section, cls=''):
    rows = []
    for item in section['rows']:
        value = esc(item['value'])
        if item['label'] == 'Hypothecation (vehicle loan)' and item['value'].startswith('Yes'):
            value = f'<span class="critical-value">{value}</span>'
        rows.append([esc(item['label']), value])
    return raw_table([], rows, widths=[62, 38], cls=cls)


def _year(group):
    return f'<div class="legal-year-heading"><h2>{esc(group["year"])}</h2><span>{esc(group["count"])}</span></div>'


def _challan_record(record):
    location = f'<p class="challan-location">{esc(record["location"])}</p>' if record['location'] else ''
    status = '' if record['status'].strip().lower() == 'pending' else badge(record['status'], 'attention')
    date, separator, identifier = record['dateAndId'].partition(' • ')
    date_and_id = f'<span class="challan-date-value">{esc(date)}</span>{esc(separator + identifier)}'
    return f'''<div class="challan-record"><div class="challan-details">
      <p class="challan-date">{date_and_id}</p>
      <p class="challan-violation">{esc(record['violation'])}</p>{location}</div>
      <div class="challan-amount"><strong>{esc(record['amount'])}</strong>{status}</div></div>'''


def render_pages():
    source = json.loads(Path(__file__).with_name('legal-source.json').read_text())['pages']
    ownership, legal_2025, legal_2024, challans = source

    owner, transfer, modification = ownership['sections']
    ownership_fields = kv(_fields([field for row in owner['rows'] for field in row]))
    pucc_value = next(field['value'] for row in owner['rows'] for field in row if field['label'] == 'PUCC validity')
    ownership_fields = ownership_fields.replace(
        f'<dt>PUCC validity</dt><dd>{esc(pucc_value)}</dd>',
        f'<dt>PUCC validity</dt><dd>{esc(pucc_value)} <span class="expiry-label">(Expired)</span></dd>',
    )
    registration_value = next(field['value'] for row in owner['rows'] for field in row if field['label'] == 'Registration date')
    cover_template = Path(__file__).parents[1].joinpath('v2/layout.html').read_text()
    report_date_text = re.search(r'Report generated on (\d{1,2} \w+, \d{4})', cover_template).group(1)
    registered = datetime.strptime(registration_value, '%d %B, %Y').date()
    report_date = datetime.strptime(report_date_text, '%d %B, %Y').date()
    elapsed_months = (report_date.year - registered.year) * 12 + report_date.month - registered.month - (report_date.day < registered.day)
    years, months = divmod(elapsed_months, 12)
    age = f'{years} year' + ('s' if years != 1 else '') + f' {months} month' + ('s' if months != 1 else '')
    ownership_fields = ownership_fields.replace(
        f'<dt>Registration date</dt><dd>{esc(registration_value)}</dd>',
        f'<dt>Registration date</dt><dd>{esc(registration_value)}<span class="registration-age">{age} old · as of report date</span></dd>',
    )
    ownership_body = card('', ownership_fields)
    ownership_body += card(transfer['title'], _rows(transfer))
    ownership_body += card(modification['title'], _rows(modification, 'modification-table'))
    p4 = page(4, 'ownership', owner['title'], '', ownership_body, cls='ownership-page')

    overview = [field for row in legal_2025['overview'] for field in row]
    legal_group = legal_2025['groups'][0]
    overview_fields = kv(_fields(overview))
    for field in overview:
        if field['label'] in ('Criminal cases', 'Civil case') and field['value'].isdigit() and int(field['value']) > 0:
            overview_fields = overview_fields.replace(
                f'<dt>{esc(field["label"])}</dt><dd>{esc(field["value"])}</dd>',
                f'<dt>{esc(field["label"])}</dt><dd class="critical-value">{int(field["value"]):02d}</dd>',
            )
    p5_body = card('', overview_fields, cls='legal-overview')
    p5_body += _year(legal_group)
    p5_body += '<div class="legal-cases">' + ''.join(card(case['title'], kv(_fields(case['fields']), columns=2)) for case in legal_group['cases']) + '</div>'
    p5 = page(5, 'legal-2025', legal_2025['title'], '', p5_body, cls='legal-page legal-2025-page')

    legal_group = legal_2024['groups'][0]
    case = legal_group['cases'][0]
    case_fields = case['fields']
    wide_case = kv(_fields(case_fields[:5]))
    for field in case_fields[5:]:
        wide_case += f'<section class="legal-case-summary"><h3>{esc(field["label"])}</h3><p>{esc(field["value"])}</p></section>'
    p6_body = _year(legal_group) + card(case['title'], wide_case, cls='legal-case-wide')
    p6 = page(6, 'legal-2024', 'Legal history', '', p6_body, cls='legal-page legal-2024-page')

    callout = challans['callout']
    p7_body = f'''<section class="card report-card challan-alert"><div><h2>{esc(callout['headline'])}</h2><p>{esc(callout['description'])}</p></div><span class="challan-pay">{esc(callout['action'])}</span></section>'''
    p7_body += '<ol class="challan-timeline" aria-label="Pending challans by year">'
    for group in challans['groups']:
        p7_body += '<li class="challan-timeline-item">' + card(group['year'], '<div class="challan-records">' + ''.join(_challan_record(record) for record in group['records']) + '</div>', cls='challan-group', aside=f'<span>{esc(group["count"])}</span>') + '</li>'
    p7_body += '</ol>'
    p7 = page(7, 'challans', challans['title'], '', p7_body, cls='challans-page dense')
    return [p4, p5, p6, p7]
