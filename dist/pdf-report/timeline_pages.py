"""Key vehicle events and findings for the light VIB report preview."""
import json
import re
from datetime import datetime
from pathlib import Path

from reportlib import badge, esc, page


HERE = Path(__file__).resolve().parent
PAGE_IDS = ('vehicle-timeline',) + tuple(f'vehicle-timeline-{i}' for i in range(2, 4))

CSS = r'''
.vehicle-timeline-page .report-header{margin-bottom:16pt}
.vehicle-timeline-page .report-header .report-copy{font-size:10pt;line-height:1.45;margin-top:8pt}
.vehicle-timeline-page .report-body{gap:12pt}
.vehicle-journey{display:grid;gap:8pt;margin:0;padding:0;list-style:none}
.vehicle-journey-item{position:relative;padding-left:22pt;break-inside:avoid}
.vehicle-journey-item::before{content:"";position:absolute;z-index:1;left:6pt;top:22pt;width:14pt;height:14pt;box-sizing:border-box;border:2pt solid var(--vib-base);border-radius:50%;background:var(--vib-focus);transform:translate(-50%,-50%)}
.vehicle-journey-item:not(:last-child)::after{content:"";position:absolute;left:6pt;top:22pt;width:1px;height:calc(100% + 8pt);background:var(--vib-secondary);transform:translateX(-50%)}
.journey-event{position:relative;padding:12pt 18pt}
.journey-event-top{display:flex;align-items:center;justify-content:space-between;gap:12pt;margin-bottom:6pt}
.journey-date{display:inline-block;background:var(--vib-base);border-radius:999pt;padding:3pt 8pt;color:var(--vib-heading);font-size:10pt;line-height:1.35;font-weight:600;font-variant-numeric:tabular-nums}
.journey-event h2{font:600 12pt/1.35 Plex,Arial,sans-serif;letter-spacing:0;margin:0 0 4pt;color:var(--vib-heading)}
.journey-event p{font-size:9.5pt;line-height:1.45;color:var(--vib-secondary);margin:0}
.journey-event .status-pill{flex:none;font-size:8pt;line-height:1.35;padding:2pt 5pt}
'''


def _date(text):
    normalized = text.replace('Sept', 'Sep').replace(',', '')
    for fmt in ('%d %b %Y', '%d %B %Y'):
        try:
            return datetime.strptime(normalized, fmt).date()
        except ValueError:
            pass
    raise ValueError(f'Unrecognized report date: {text}')


def _fields(case):
    return {f['label'].strip().rstrip(':'): f['value'] for f in case['fields']}


def _event(key, date_text, title, detail, *, tone='', status=''):
    if date_text is None:
        # Keep findings with no confirmed date separate from dated chronology.
        order, label, iso = (9999, 0, 0), 'Date not available', None
    elif len(date_text) == 4:
        order = (int(date_text), 0, 0)
        label, iso = date_text + ' · year only', date_text
    else:
        d = _date(date_text)
        order = (d.year, d.month, d.day)
        label, iso = d.strftime('%d %b %Y'), d.isoformat()
    return dict(key=key, order=order, label=label, iso=iso, title=title,
                detail=detail, tone=tone, status=status)


def timeline_data():
    legal = json.loads((HERE / 'legal-source.json').read_text())['pages']
    _, chart, accidents, _ = json.loads((HERE / 'service-source.json').read_text())['pages']
    preview = json.loads((HERE / 'timeline-preview.json').read_text())
    owner, legal_2025, legal_2024, challans = legal
    ownership = {f['label']: f['value'] for row in owner['sections'][0]['rows'] for f in row}
    transfer = {r['label']: r['value'] for r in owner['sections'][1]['rows']}
    template = (HERE.parent / 'v2/layout.html').read_text()
    manufacture_year = re.search(r'<dt>Manufacture year</dt><dd>(\d{4})</dd>', template).group(1)
    assert ownership['Registration date'] == transfer['NOC issue date']
    events = [_event('registration', ownership['Registration date'], 'Registration & NOC issued',
                     f'{ownership["Registration place"]} · First owner: {ownership["Owner"]}.')]

    accident_summaries = (
        'Left fender repaired and repainted; front bumper replaced.',
        'Rear bumper repaired and repainted; tail light replaced.',
        'Right door dent repair, panel alignment and paint touch-up.',
        'Bonnet repaired; front grille replaced and headlight aligned.',
    )
    for index, ((date_text, impact, claim), summary) in enumerate(zip(accidents['rows'], accident_summaries, strict=True), 1):
        detail = summary + (f' Claim: ₹{claim}.' if claim != '-' else '')
        events.append(_event(f'accident-{index}', date_text, 'Accident & repair record', detail,
                             tone='attention', status='Damage recorded'))

    criminal = _fields(legal_2025['groups'][0]['cases'][0])
    events.append(_event('criminal-incident', criminal['Accident date'], 'Traffic incident recorded',
                         f'{criminal["Place"]} · {criminal["FIR summary"]}.',
                         tone='attention', status='Legal record'))
    events.append(_event('criminal-filing', criminal['Filing date'], 'Criminal case filed',
                         f'{criminal["FIR number"]} · {criminal["Violation"]} · {criminal["Acts/Sections"]}.'))
    civil_5 = _fields(legal_2025['groups'][0]['cases'][1])
    civil_6 = _fields(legal_2024['groups'][0]['cases'][0])
    assert civil_5['Filing date'] == civil_6['Filing date']
    assert civil_5['Disposed date'] == civil_6['Disposal date']
    events.append(_event('civil-filings', civil_5['Filing date'], 'Civil case filings',
                         f'Two recorded entries · {civil_5["Violation"]} · {civil_5["Legal position"]}.'))
    events.append(_event('civil-disposals', civil_6['Disposal date'], 'Civil case disposal recorded',
                         'Disposal recorded for both entries; mutual settlement noted.'))

    for group in challans['groups']:
        for index, record in enumerate(group['records']):
            date_text = record['dateAndId'].partition(' • ')[0]
            detail = 'Over-speeding · NH-24, New Delhi.' if record['location'] else 'Over-speeding.'
            events.append(_event(f'challan-{group["year"]}-{index}', date_text,
                                 'Traffic challan · ' + record['amount'], detail,
                                 tone='attention', status=record['status']))

    events.append(_event('manufacture', manufacture_year, 'Manufacture year recorded',
                         f'Hyundai Creta · SX (O). Registration shows {ownership["Registration date"]}; verify the dates.'))
    events.append(_event('pucc', ownership['PUCC validity'], 'PUCC validity ended',
                         'Pollution certificate validity expired.', tone='attention', status='Expired'))
    events.append(_event('fitness', ownership['Fitness validity'], 'Fitness certificate valid until',
                         'Recorded certificate expiry date.'))

    # The user-requested display date is sample preview data, separate from the
    # chart's independent source geometry and the service-table dates/readings.
    decreases = [segment for segment in chart['chart']['source_line_segments'] if segment['type'] == 'decreased']
    assert len(decreases) == 1
    odometer_finding = preview['odometer_finding']
    assert odometer_finding['illustrative'] and odometer_finding['date']
    events.append(_event('odometer-tampering', odometer_finding['date'], 'Odometer tampering detected',
                         'Lower reading at S7 than S6. Ask the owner to explain the discrepancy.',
                         tone='attention', status='Odometer alert'))

    listing = preview['online_listing']
    assert listing['illustrative'] and listing['date'] and listing['asking_price'] is None
    events.append(_event('online-sale-listing', listing['date'], listing['title'],
                         f'{listing["platform"]} · Example online marketplace listing.', status='Illustrative'))
    events.sort(key=lambda e: (e['order'], e['key']))
    return events


def _render_event(event):
    date = (f'<time class="journey-date" datetime="{event["iso"]}">{esc(event["label"])}</time>'
            if event['iso'] else f'<span class="journey-date">{esc(event["label"])}</span>')
    status = badge(event['status'], event['tone']) if event.get('status') else ''
    return (f'<li class="vehicle-journey-item" data-event="{esc(event["key"])}">'
            f'<section class="card journey-event"><div class="journey-event-top">{date}{status}</div>'
            f'<h2>{esc(event["title"])}</h2><p>{esc(event["detail"])}</p></section></li>')


def render_pages():
    events = timeline_data()
    bundles = [events[start:start + 7] for start in range(0, len(events), 7)]
    assert len(bundles) == len(PAGE_IDS), 'Review pagination when the record count changes'
    pages = []
    for index, bundle in enumerate(bundles):
        dated = [event for event in bundle if event['iso']]
        start = dated[0]['label'].split(' · ')[0]
        end = dated[-1]['label'].split(' · ')[0]
        undated = ' · Includes undated records' if len(dated) != len(bundle) else ''
        description = f'{start} – {end}{undated} · {index + 1} of {len(bundles)}'
        body = '<ol class="vehicle-journey" aria-label="Key vehicle events and findings">' + ''.join(_render_event(e) for e in bundle) + '</ol>'
        pages.append(page(17 + index, PAGE_IDS[index], 'Vehicle timeline', description, body,
                          section='Vehicle timeline', cls='vehicle-timeline-page'))
    return pages
