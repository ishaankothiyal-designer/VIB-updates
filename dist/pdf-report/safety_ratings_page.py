"""Safety assessment, illustrative overall rating and sample recall record."""
import json
from pathlib import Path

from reportlib import card, esc, page


CSS = r'''
/* Capture the root border-grey role before cards soften their divider colour. */
.safety-ratings-page{--vib-rating-star-empty:var(--vib-line)}
.safety-ratings-page .report-body{gap:12pt}
.safety-ratings-page .report-card{padding:20pt 22pt}
.rating-applicability .card-heading{margin-bottom:9pt}
.rating-applicability .rating-vehicle{font-size:10pt;line-height:1.5;font-weight:400;color:var(--vib-secondary);margin:0 0 5pt}
.overall-rating-line{display:flex;align-items:center;gap:15pt;margin-top:14pt}
.overall-rating-line .rating-stars{gap:6pt}
.overall-rating-line .rating-star{width:24pt;height:24pt}
.overall-rating-line strong{font-size:22pt;line-height:1.3;font-weight:600;color:var(--vib-heading);white-space:nowrap}
.rating-applicability .rating-applicability-note{margin:14pt 0 0;padding:10pt 12pt;border-radius:calc(6pt + 4px);font-size:9.5pt;line-height:1.5;background:var(--vib-attention-bg);color:var(--vib-attention)}
.rating-assessment .card-heading{margin-bottom:16pt}
.occupant-ratings{display:grid;grid-template-columns:1fr 1fr;gap:24pt}
.occupant-rating+.occupant-rating{border-left:1px solid var(--vib-line);padding-left:24pt}
.occupant-rating h3{font-size:10pt;line-height:1.4;margin:0 0 8pt;font-weight:600}
.occupant-rating-line{display:flex;align-items:center;gap:9pt}
.rating-stars{display:flex;gap:4pt;flex:none}
.rating-star{width:17pt;height:17pt;stroke-width:1.3;stroke-linejoin:round;fill:var(--vib-rating-star-empty);stroke:none}
.rating-star.filled{fill:var(--vib-cream);stroke:var(--vib-attention)}
.occupant-rating-line strong{color:var(--vib-heading);font-size:10pt;line-height:1.3;white-space:nowrap}
.rating-metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:19pt 0 0;padding-top:17pt;border-top:1px solid var(--vib-line)}
.rating-metrics>div{min-width:0;padding-right:12pt}
.rating-metrics>div+div{padding-left:14pt;border-left:1px solid var(--vib-line)}
.rating-metrics>div:last-child{padding-right:0}
.rating-metrics dt{color:var(--vib-secondary);font-size:9pt;line-height:1.4;margin-bottom:5pt}
.rating-metrics dd{font-size:22pt;line-height:1.25;font-weight:600;color:var(--vib-heading);margin:0;white-space:nowrap}
.rating-metrics dd.bodyshell-result{font-size:18pt;color:var(--vib-attention)}
.rating-metrics small{display:block;font-size:8.5pt;line-height:1.4;color:var(--vib-secondary);font-weight:400;margin-top:4pt}
.rating-recall .card-heading{margin-bottom:8pt}
.rating-recall p{font-size:10pt;line-height:1.5;color:var(--vib-secondary);margin:0}
.recall-record-grid{display:grid;grid-template-columns:1fr 1fr .8fr;gap:18pt;margin:15pt 0 0;padding-top:13pt;border-top:1px solid var(--vib-line)}
.recall-record-grid>div+div{padding-left:18pt;border-left:1px solid var(--vib-line)}
.recall-record-grid dt{font-size:9pt;line-height:1.4;color:var(--vib-secondary);margin-bottom:5pt}
.recall-record-grid dd{font-size:10.5pt;line-height:1.4;font-weight:600;color:var(--vib-heading);margin:0;white-space:nowrap}
.recall-record-grid .recall-status{color:var(--vib-success)}
'''


def _stars(value, maximum):
    points = '12,2 15.09,8.26 22,9.27 17,14.14 18.18,21.02 12,17.77 5.82,21.02 7,14.14 2,9.27 8.91,8.26'
    return '<span class="rating-stars" aria-hidden="true">' + ''.join(
        f'<svg class="rating-star{" filled" if index < value else ""}" viewBox="0 0 24 24"><polygon points="{points}"/></svg>'
        for index in range(maximum)
    ) + '</span>'


def render_pages():
    source = json.loads(Path(__file__).with_name('safety-ratings-source.json').read_text())
    preview = json.loads(Path(__file__).with_name('safety-ratings-preview.json').read_text())
    test = source['assessment']
    assert source['exact_variant_rating_status'] == 'Not verified'
    assert not source['recall']['vin_specific_result_available']
    assert preview['illustrative']
    overall = preview['overall_rating']
    assert 0 <= overall['stars'] <= overall['maximum_stars']

    body = card('Overall safety rating',
                f'<p class="rating-vehicle">{esc(source["report_vehicle"])}</p>'
                '<div class="overall-rating-line">'
                + _stars(overall['stars'], overall['maximum_stars'])
                + f'<strong>{overall["stars"]} / {overall["maximum_stars"]} stars</strong></div>'
                '<p class="rating-applicability-note">The earlier two-airbag model’s test result has not been confirmed for this model year and variant.</p>',
                cls='rating-applicability')

    ratings = []
    for key, label in (('adult', 'Adult occupant protection'), ('child', 'Child occupant protection')):
        rating = test[key]
        assert 0 <= rating['stars'] <= rating['maximum_stars']
        ratings.append(f'<div class="occupant-rating"><h3>{label}</h3><div class="occupant-rating-line">'
                       + _stars(rating['stars'], rating['maximum_stars'])
                       + f'<strong>{rating["stars"]} / {rating["maximum_stars"]} stars</strong></div></div>')
    assessment = '<div class="occupant-ratings">' + ''.join(ratings) + '</div>'
    assessment += ('<dl class="rating-metrics">'
                   f'<div><dt>Adult occupant</dt><dd>{test["adult"]["score"]}<small>out of {test["adult"]["maximum_score"]} points</small></dd></div>'
                   f'<div><dt>Child occupant</dt><dd>{test["child"]["score"]}<small>out of {test["child"]["maximum_score"]} points</small></dd></div>'
                   f'<div><dt>Frontal test</dt><dd>{test["frontal_test_speed_kmh"]}<small>km/h</small></dd></div>'
                   f'<div><dt>Bodyshell</dt><dd class="bodyshell-result">{esc(test["bodyshell_integrity"])}<small>integrity assessment</small></dd></div></dl>')
    body += card('Global NCAP safety rating', assessment, cls='rating-assessment')

    recall = preview['recall_record']
    recall_copy = recall['title'] + ': ' + recall['action'][0].lower() + recall['action'][1:]
    recall_body = (f'<p class="recall-record-copy">{esc(recall_copy)}</p>'
                   '<dl class="recall-record-grid">'
                   f'<div><dt>Record ID</dt><dd>{esc(recall["record_id"])}</dd></div>'
                   f'<div><dt>Completed on</dt><dd>{esc(recall["completed_on"])}</dd></div>'
                   f'<div><dt>Status</dt><dd class="recall-status">{esc(recall["status"])}</dd></div></dl>')
    body += card('Safety recall status',
                 recall_body, cls='rating-recall')
    return [page(12, 'safety-ratings', 'Safety ratings', 'Crash-test results and model-year applicability.', body,
                 section='Vehicle safety', cls='safety-ratings-page')]
