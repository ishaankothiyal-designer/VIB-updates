"""Pages 8–11, translated from the original Figma report into light A4 HTML."""
import json
from pathlib import Path

from reportlib import badge, card, esc, kv, page, paragraph, raw_table, table
from report_graphics import CSS as GRAPHICS_CSS, odometer_chart, odometer_legend, odometer_notes, damage_diagram


SOURCE = Path(__file__).with_name('service-source.json')
ICONS = json.loads(Path(__file__).parents[1].joinpath('v2/icons.json').read_text())

CSS = r'''
.service-page .service-metrics .kv-grid>div+div{border-left:1px solid var(--vib-line);padding-left:18pt}
.service-page .service-metrics .kv-grid dd{font-size:19pt;line-height:1.25}
.service-page .service-metrics .kv-grid dt{min-height:26pt;margin-bottom:7pt}
.service-page .service-metrics .kv-grid{column-gap:18pt}
.service-page .critical-value{color:var(--vib-error)}
.service-regularity{padding:12pt 14pt;margin-bottom:17pt;background:var(--vib-success-bg);border-radius:calc(var(--vib-radius) + 4px);display:grid;grid-template-columns:30pt 1fr;gap:11pt;align-items:center}
.service-regularity .status-pill{height:30pt;width:30pt;border-radius:50%;justify-content:center;font-size:12pt;padding:0;margin:0;background:transparent}
.service-page .service-regularity .status-pill svg{width:26pt;height:26pt;stroke-width:2}
.service-regularity .status-pill svg circle{fill:currentColor;stroke:none}
.service-regularity .status-pill svg path{stroke:var(--vib-paper)}
.service-regularity h3{font-size:11.5pt;line-height:1.4;margin:0 0 4pt}
.service-regularity p{font-size:10pt;line-height:1.5;color:var(--vib-secondary);margin:0}
.accident-highlight{background:var(--vib-error-bg);padding:10pt 14pt;margin:0 0 12pt}
.accident-highlight h3{color:var(--vib-error)}
.accident-highlight .status-pill svg path:first-child{fill:currentColor;stroke:none}
.service-summary-table th,.service-summary-table td{padding-top:8pt;padding-bottom:8pt}
.service-summary-table th:last-child,.service-summary-table td:last-child{text-align:right}
.service-summary-table td:nth-child(2){font-weight:600;white-space:nowrap}
.service-summary-table .status-pill{justify-content:center;width:20pt;min-height:18pt;padding:1pt 3pt;font-size:11pt}
.service-condition-legend{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12pt;border-top:1px solid var(--vib-line);margin-top:18pt;padding-top:14pt}
.service-condition-legend>span{display:flex;align-items:center;gap:7pt;font-size:8.3pt;line-height:1.35;color:var(--vib-secondary)}
.service-condition-legend .status-pill{width:15pt;height:15pt;min-width:15pt;justify-content:center;padding:0;font-size:9pt}
.service-page .status-pill svg{width:12pt;height:12pt;stroke-width:1.8;flex:none}
.service-condition-legend .status-pill svg{width:10pt;height:10pt}
.service-page .status-pill.negative{color:var(--vib-error,#B42318);background:var(--vib-error-bg,#FFF1EE)}
.accident-table th{padding-bottom:14pt}
.accident-table td{padding-top:18pt;padding-bottom:18pt;font-size:10pt;line-height:1.6}
.accident-table td:first-child,.accident-table td:last-child{white-space:nowrap}
.accident-table td:last-child,.accident-table th:last-child{text-align:right}
.accident-table td:last-child{font-weight:600;color:var(--vib-heading)}
.service-history-table th{font-size:8pt;line-height:1.4;padding-bottom:12pt}
.service-history-table td{padding-top:11pt;padding-bottom:11pt;font-size:9.5pt;line-height:1.5}
.service-history-table td:nth-child(1){font-weight:600}
.service-history-table td:nth-child(2),.service-history-table td:nth-child(3){white-space:nowrap;font-size:9pt}
.service-history-table td:nth-child(3){font-weight:600;color:var(--vib-heading)}
'''
CSS += GRAPHICS_CSS


def _condition_marker(kind):
    tone, icon, label = {
        'positive': ('success', 'CHECK', 'Positive Condition (Good/No Issues)'),
        'neutral': ('attention', 'ALERT', 'Neutral Condition (Minor Concern)'),
        'negative': ('negative', 'ALERT', 'Negative Condition (Potential Issue)'),
    }[kind]
    return f'<span class="status-pill {tone}" role="img" aria-label="{esc(label)}">{ICONS[icon]}</span>'


def render_pages():
    source = json.loads(SOURCE.read_text())
    service, odometer, accidents, history = source['pages']

    # User-approved correction; preserve the original source snapshot on disk.
    for row in service['rows']:
        if row[0] == 'Last service at authorized service centre':
            row[1] = '31 Oct, 2026'

    service_rows = [[esc(label), f'<span class="critical-value">{esc(value)}</span>' if tone == 'negative' else esc(value), _condition_marker(tone)]
                    for label, value, tone in service['rows']]
    regularity = f'''<div class="service-regularity">{_condition_marker('positive')}
      <div><h3>No issues found with the service history</h3><p>Last serviced 2 months ago</p></div></div>'''
    legend = '<div class="service-condition-legend">' + ''.join(
        f'<span>{_condition_marker(tone)}{esc(label)}</span>'
        for tone, label in zip(['positive', 'neutral', 'negative'], service['legend'])) + '</div>'
    metrics_html = kv(service['metrics'], columns=3)
    for label, value in service['metrics']:
        if label in {'Total loss reported', 'Accidental history'} and value.strip().lower() == 'yes':
            metrics_html = metrics_html.replace(
                f'<dt>{esc(label)}</dt><dd>{esc(value)}</dd>',
                f'<dt>{esc(label)}</dt><dd class="critical-value">{esc(value)}</dd>',
            )
    summary_body = card('', metrics_html, cls='service-metrics')
    summary_body += card(service['section_title'], regularity + raw_table(
        service['table_headers'], service_rows, [65, 23, 12], cls='service-summary-table') + legend)
    p8 = page(8, service['id'], service['title'], '', summary_body,
              section='Service & maintenance', cls='service-page service-summary-page')

    chart_intro = '<p class="chart-subtitle">8 service records · 2022–2025</p>'
    chart_body = card('Recorded mileage', chart_intro + odometer_chart(odometer['chart']) + odometer_legend(), cls='odometer-chart-card', aside=badge('1 lower reading', 'critical')) + odometer_notes(ICONS)
    p9 = page(9, odometer['id'], odometer['title'], odometer['description'], chart_body,
              section='Service & maintenance', cls='service-page odometer-page')

    accident_highlight = f'''<div class="service-regularity accident-highlight">{_condition_marker('negative')}
      <div><h3>{len(accidents['rows'])} accident records found</h3><p>Repairs and replacements are recorded for this vehicle.</p></div></div>'''
    accidents_body = card('Damage locations', accident_highlight + damage_diagram(), cls='damage-map-card')
    accidents_body += card('Accident records', table(accidents['table_headers'], accidents['rows'],
                                    [20, 63, 17], cls='accident-table'))
    accident_intro = 'See whether this vehicle has been damaged in the past, which parts were affected, and the recorded claim amounts where available.'
    p10 = page(10, accidents['id'], accidents['title'], accident_intro, accidents_body,
               section='Service & maintenance', cls='service-page accidents-page')

    history_body = card('', table(history['table_headers'], history['rows'],
                                  [11, 17, 19, 53], cls='service-history-table'))
    p11 = page(11, history['id'], history['title'], '', history_body,
               section='Service & maintenance', cls='service-page service-history-page')
    return [p8, p9, p10, p11]
