"""Indian emission standards and the report's recorded PUC information."""
import json
from pathlib import Path

from reportlib import card, esc, page, raw_table


CSS = r'''
.emissions-page .report-body{gap:10pt}
.emissions-page .report-card{padding:16pt 22pt}
.emissions-page .card-heading{margin-bottom:10pt}
.emission-standard-grid{display:grid;grid-template-columns:1fr}
.emission-standard-grid dt,.emission-puc-grid dt{font-size:9pt;line-height:1.4;color:var(--vib-secondary);margin-bottom:5pt}
.emission-standard-grid dd{font-size:26pt;font-weight:600;line-height:1.2;color:var(--vib-heading);margin:0}
.emission-standard-grid small{display:block;font-size:8.5pt;line-height:1.4;font-weight:400;color:var(--vib-secondary);margin-top:4pt}
.emission-standard-note{margin:12pt 0 0;padding:8pt 12pt;border-radius:calc(6pt + 4px);background:var(--vib-attention-bg);font-size:9.5pt;line-height:1.5;color:var(--vib-attention)}
.emission-puc-grid{display:grid;grid-template-columns:1.4fr .7fr 1fr;gap:18pt}
.emission-puc-grid>div+div{padding-left:18pt;border-left:1px solid var(--vib-line)}
.emission-puc-grid dd{font-size:12pt;line-height:1.4;font-weight:600;margin:0;color:var(--vib-heading);white-space:nowrap}
.emission-puc-grid dd.puc-date{font-size:16pt;line-height:1.1}
.emission-puc-grid dd.puc-status{color:var(--vib-error)}
.emission-certificate-note{margin:10pt 0 0;font-size:9pt;line-height:1.5;color:var(--vib-secondary)}
.emission-test-heading{display:flex;flex-direction:column;align-items:flex-start;gap:4pt;margin:12pt 0 10pt;padding-top:12pt;border-top:1px solid var(--vib-line)}
.emission-test-heading h3{font-size:10.5pt;line-height:1.4;font-weight:600;margin:0}
.emission-test-heading span{font-size:8.5pt;line-height:1.4;color:var(--vib-secondary)}
.emissions-page .emission-test-table{font-size:9.5pt}
.emissions-page .emission-test-table th{padding-bottom:8pt;font-size:8.5pt}
.emissions-page .emission-test-table td{padding-top:6pt;padding-bottom:6pt}
.emission-test-table td:nth-child(2){font-weight:400}
.emission-test-table td:last-child{color:var(--vib-heading);font-weight:600}
.emission-co2 .card-heading{margin-bottom:7pt}
.emission-co2-figure{margin:0;padding-top:43pt}
.emission-co2-scale{position:relative}
.emission-co2-gradient{height:7pt;border-radius:999pt;background:linear-gradient(90deg,var(--vib-success) 0%,var(--vib-cream) 50%,var(--vib-error) 100%);print-color-adjust:exact;-webkit-print-color-adjust:exact}
.emission-co2-marker{position:absolute;top:0;left:var(--co2-position)}
.emission-co2-value{position:absolute;bottom:16pt;left:0;transform:translateX(-50%);padding:5pt 9pt;border-radius:4pt;background:var(--vib-heading);color:var(--vib-paper);font-size:11pt;line-height:1.4;font-weight:600;white-space:nowrap}
.emission-co2-value::after{content:"";position:absolute;top:100%;left:50%;transform:translateX(-50%);border:4pt solid transparent;border-top-color:var(--vib-heading);border-bottom:0}
.emission-co2-dot{position:absolute;top:3.5pt;left:0;transform:translate(-50%,-50%);width:9pt;height:9pt;border:2pt solid var(--vib-paper);border-radius:50%;background:var(--vib-heading)}
.emission-co2-labels{display:flex;justify-content:space-between;gap:12pt;margin-top:9pt;color:var(--vib-secondary);font-size:9.5pt;line-height:1.4;font-variant-numeric:tabular-nums}
'''


def render_pages():
    here = Path(__file__).resolve().parent
    source = json.loads((here / 'emissions-source.json').read_text())
    preview = json.loads((here / 'emissions-preview.json').read_text())
    specs = json.loads((here / 'spec-source.json').read_text())
    legal = json.loads((here / 'legal-source.json').read_text())
    # Read original sample fields rather than silently replacing their conflicts.
    def find_values(node, label):
        values = []
        if isinstance(node, dict):
            if node.get('label') == label:
                values.append(node['value'])
            for value in node.values():
                values.extend(find_values(value, label))
        elif isinstance(node, list):
            if len(node) == 2 and node[0] == label:
                values.append(node[1])
            for value in node:
                values.extend(find_values(value, label))
        return values

    emission_norm = find_values(specs, 'Emission Standard')[0]
    puc_expiry = find_values(legal, 'PUCC validity')[0]
    assert emission_norm == 'BSIV' and puc_expiry == '31 March, 2024'
    assert not source['vehicle_specific_lookup_performed']
    assert source['co2_g_per_km'] is None
    assert preview['illustrative']

    standard = ('<dl class="emission-standard-grid">'
                '<div><dt>Recorded in this report</dt><dd>BS-IV<small>Vehicle specification record</small></dd></div></dl>'
                f'<p class="emission-standard-note">{esc(source["new_vehicle_norm"])} is India’s new-vehicle standard, '
                f'applicable from {esc(source["new_vehicle_norm_from"])}.</p>')
    body = card('Bharat Stage emission standard', standard, cls='emission-standard')

    puc = ('<dl class="emission-puc-grid">'
           f'<div><dt>Validity recorded</dt><dd class="puc-date">{esc(puc_expiry)}</dd></div>'
           '<div><dt>Fuel type</dt><dd>Petrol</dd></div>'
           '<div><dt>Status</dt><dd class="puc-status">Expired</dd></div></dl>'
           f'<p class="emission-certificate-note">Expired as of the report date, {esc(source["report_as_of"])}. '
           'No newer certificate is included.</p>'
           '<div class="emission-test-heading"><h3>Petrol test parameters</h3>'
           f'<span>{esc(source["puc_reference_scope"])}</span></div>')
    rows = []
    for parameter in source['test_parameters']:
        assert parameter['measured'] is None, 'Never infer a measured reading from a reference limit'
        rows.append((esc(parameter['label']), esc(parameter['limit'].rstrip('*')),
                     esc(preview['test_readings'][parameter['label']])))
    puc += raw_table(('Parameter', 'Reference limit', 'This vehicle · sample'), rows,
                     widths=(49, 25, 26), cls='emission-test-table')
    body += card('Pollution Under Control (PUC)', puc, cls='emission-puc')

    co2 = preview['co2']
    minimum, maximum, value = co2['scale_min_g_per_km'], co2['scale_max_g_per_km'], co2['value_g_per_km']
    assert co2['illustrative_scale'] and minimum <= value <= maximum and maximum > minimum
    position = (value - minimum) / (maximum - minimum) * 100
    graphic = (f'<figure class="emission-co2-figure" role="img" '
               f'aria-label="Illustrative CO₂ emissions: {value} g/km on a {minimum} to {maximum}+ g/km display scale.">'
               f'<div class="emission-co2-scale" style="--co2-position:{position:.3f}%" aria-hidden="true">'
               '<div class="emission-co2-gradient"></div><div class="emission-co2-marker">'
               f'<span class="emission-co2-value">{value} g/km</span><span class="emission-co2-dot"></span></div></div>'
               f'<div class="emission-co2-labels" aria-hidden="true"><span>{minimum} g/km</span>'
               f'<span>{maximum}+ g/km</span></div></figure>')
    body += card('Your vehicle CO₂ emissions', graphic, cls='emission-co2')
    return [page(13, 'emissions', 'Emissions',
                 'Indian emission standards and recorded pollution-check information.', body,
                 section='Vehicle emissions', cls='emissions-page')]
