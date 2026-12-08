"""Print-friendly SVG charts and editable annotations for the report."""
from reportlib import card, esc

CSS = r'''
.odometer-chart-card.report-card{padding:24pt}
.odometer-chart{width:100%;height:auto;display:block;margin-top:18pt}
.odometer-chart text{font-family:Plex,Arial,sans-serif;fill:var(--vib-secondary);font-size:10px}
.odometer-chart .chart-label{font-weight:600;fill:var(--vib-heading)}
.odometer-chart .plot-grid{stroke:var(--vib-line);stroke-width:.7}
.odometer-chart .diagonal-guide{stroke:var(--vib-secondary);stroke-opacity:.3;stroke-width:1;fill:none}
.odometer-chart .mileage-curve{fill:none;stroke:var(--vib-focus);stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}
.odometer-chart .lower-curve{stroke:var(--vib-error)}
.odometer-chart .reading-point{fill:var(--vib-focus);stroke:white;stroke-width:2.4}
.odometer-chart .lower-point{fill:var(--vib-error);stroke:white;stroke-width:2.6}
.odometer-chart .point-name{font-size:9.5px;font-weight:600;fill:var(--vib-heading)}
.odometer-chart .pattern-label{font-size:8.8px;fill:var(--vib-heading)}
.odometer-chart .callout-title{font-size:11px;font-weight:600;fill:var(--vib-error)}
.odometer-chart .callout-copy{font-size:10px;fill:var(--vib-secondary)}
.odometer-chart .callout-leader{stroke:var(--vib-error);stroke-width:1;stroke-dasharray:3 4;fill:none}
.odometer-chart-card .card-heading{margin-bottom:7pt}
.odometer-chart-card .chart-subtitle{font-size:9.5pt;color:var(--vib-secondary);margin:0}
.odometer-chart-card .status-pill.critical{color:var(--vib-error);background:var(--vib-error-bg)}
.odometer-legend{display:flex;flex-wrap:wrap;gap:10pt 20pt;margin-top:14pt;font-size:8.5pt;color:var(--vib-secondary)}
.odometer-legend>span{display:flex;align-items:center;gap:6pt}
.legend-mileage{display:block;flex:none;width:20pt;height:12pt;overflow:visible}
.legend-mileage line{stroke:var(--vib-focus);stroke-width:2.4}
.legend-mileage circle{fill:var(--vib-focus);stroke:var(--vib-paper);stroke-width:1.5}
.legend-flat{width:13pt;height:10pt;background:var(--vib-attention-bg);border-radius:2pt}
.legend-lower{width:7pt;height:7pt;background:var(--vib-error);border-radius:50%;outline:2pt solid var(--vib-error-bg)}
.odometer-findings{display:grid;grid-template-columns:1fr 1fr;gap:12pt}
.odometer-findings .report-card{padding:17pt 18pt}
.odometer-finding-heading{display:flex;align-items:center;gap:8pt;margin-bottom:8pt}
.odometer-findings h2{font:600 11pt/1.4 Plex,Arial,sans-serif;letter-spacing:0;margin:0}
.odometer-finding-icon{display:grid;place-items:center;flex:none;width:26pt;height:26pt;border-radius:50%;background:var(--vib-attention-bg);color:var(--vib-attention)}
.odometer-finding-icon svg{display:block;width:18pt;height:18pt;stroke-width:1.8}
.lower-finding .odometer-finding-icon{background:var(--vib-error-bg);color:var(--vib-error)}
.odometer-findings p{font-size:9.5pt;line-height:1.55;color:var(--vib-secondary)}
.odometer-findings .lower-finding h2{color:var(--vib-error)}
.damage-map{width:100%;height:auto;display:block}
.damage-map text{font-family:Plex,Arial,sans-serif;fill:var(--vib-heading);font-size:10px;dominant-baseline:middle}
.damage-map .part-name{font-weight:600;font-size:10px}
.damage-map .damage-status rect{fill:var(--vib-base)}
.damage-map .damage-status text{fill:var(--vib-heading);font-size:9px;font-weight:600}
.damage-map .damage-status.repaired rect{fill:var(--vib-success-bg)}
.damage-map .damage-status.repaired text{fill:var(--vib-success)}
.damage-map .leader{stroke:var(--vib-secondary);stroke-width:1;fill:none;stroke-linejoin:round}
.damage-map .location-dot{fill:var(--vib-heading);stroke:white;stroke-width:1.5}
.damage-map-card .card-heading{margin-bottom:12pt}
.accidents-page .accident-table td{padding-top:10pt;padding-bottom:10pt;font-size:9.5pt;line-height:1.5}
.accidents-page .accident-table th{padding-bottom:10pt;font-size:8pt}
'''


def _smooth_segments(points):
    """Monotone cubic interpolation: preserve each point and every flat interval."""
    dx = [b[0]-a[0] for a,b in zip(points, points[1:])]
    slopes = [(b[1]-a[1])/h for a,b,h in zip(points, points[1:], dx)]
    tangents = [slopes[0]]
    for i in range(1, len(points)-1):
        left, right = slopes[i-1:i+1]
        if left*right <= 0:
            tangents.append(0)
        else:
            w1, w2 = 2*dx[i]+dx[i-1], dx[i]+2*dx[i-1]
            tangents.append((w1+w2)/(w1/left+w2/right))
    tangents.append(slopes[-1])
    return [f'C {a[0]+h/3:.3f},{a[1]+tangents[i]*h/3:.3f} {b[0]-h/3:.3f},{b[1]-tangents[i+1]*h/3:.3f} {b[0]:.3f},{b[1]:.3f}'
            for i,(a,b,h) in enumerate(zip(points, points[1:], dx))]


def odometer_chart(chart):
    # Source line vertices, not inferred odometer figures. Reconcile the tiny
    # gaps between the original separate paths using their recorded endpoints.
    segments = chart['source_line_segments']
    source_points = segments[0]['points'][:4] + [
        segments[1]['points'][0], segments[1]['points'][1],
        segments[2]['points'][1], segments[3]['points'][1],
    ]
    grid = chart['grid']
    px = lambda x: 52+(x-grid['x'])*453/grid['width']
    py = lambda y: 70+(y-grid['y'])*1.15
    points = [(px(x),py(y)) for x,y in source_points]
    # User-directed preview adjustment: put S7 on the 04 scale line.
    s7_row = next(i for i, label in enumerate(chart['axis_y_labels']) if int(label) == 4)
    points[6] = (points[6][0], py(grid['y']+grid['row_gap']*s7_row))
    curves = _smooth_segments(points)
    line = f'M {points[0][0]:.3f},{points[0][1]:.3f} '+' '.join(curves)
    flat_start, flat_end, lower = points[4], points[5], points[6]
    plot_bottom = py(grid['y']+grid['row_gap']*grid['row_count'])
    parts = [f'''<svg class="odometer-chart" viewBox="0 0 523 366" role="img" aria-labelledby="odo-title odo-desc" xmlns="http://www.w3.org/2000/svg">
    <title id="odo-title">Odometer readings, service records S1 to S8</title>
    <desc id="odo-desc">Readings rise from S1 to S5, remain unchanged between S5 and S6, decrease at S7, and rise again at S8. Year axis spans 2022 to 2025; the vertical axis is in thousands of kilometres. The driving-pattern strip lists Normal driving, Unrated driving, Limited driving and Intense driving in chronological order.</desc>
    <defs><linearGradient id="mileage-area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--vib-focus)" stop-opacity=".07"/><stop offset="1" stop-color="var(--vib-focus)" stop-opacity="0"/></linearGradient></defs>
    <text x="12" y="{(70+plot_bottom)/2:.3f}" text-anchor="middle" transform="rotate(-90 12 {(70+plot_bottom)/2:.3f})" class="axis-title">ODOMETER (000s km)</text>
    <rect x="{flat_start[0]:.3f}" y="70" width="{flat_end[0]-flat_start[0]:.3f}" height="{plot_bottom-70:.3f}" fill="var(--vib-attention-bg)"/>
    <rect x="{flat_end[0]:.3f}" y="70" width="{lower[0]-flat_end[0]:.3f}" height="{plot_bottom-70:.3f}" fill="var(--vib-error-bg)" fill-opacity=".65"/>''']
    for i,label in enumerate(chart['axis_y_labels']):
        # Keep only the source's even-numbered scale labels and their guides.
        if int(label) % 2:
            continue
        y = py(grid['y']+grid['row_gap']*i)
        parts.append(f'<line x1="52" x2="505" y1="{y:.3f}" y2="{y:.3f}" class="plot-grid"/>')
        parts.append(f'<text x="38" y="{y+3.5:.3f}" text-anchor="end" class="axis-reading">{esc(label)}</text>')
    for label,x,anchor in [('2022',46.451171875,'start'),('2023',228.88671875,'middle'),('2024',396.546875,'middle'),('2025',515.2754821777344,'end')]:
        x=px(x)
        parts.append(f'<text x="{x:.3f}" y="336" text-anchor="{anchor}">{label}</text>')
    parts.append(f'<path d="{line} L {points[-1][0]:.3f},{plot_bottom:.3f} L {points[0][0]:.3f},{plot_bottom:.3f} Z" fill="url(#mileage-area)"/>')
    parts.append(f'<line x1="52" y1="{plot_bottom:.3f}" x2="505" y2="70" class="diagonal-guide" aria-hidden="true"/>')
    parts.append(f'<path d="{line}" class="mileage-curve"/>')
    parts.append(f'<path d="M {flat_end[0]:.3f},{flat_end[1]:.3f} {curves[5]}" class="mileage-curve lower-curve"/>')
    for i,(x,y) in enumerate(points):
        lower_point=i==6
        parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{5 if lower_point else 4.4}" class="{"lower-point" if lower_point else "reading-point"}"><title>S{i+1}{": decreased reading" if lower_point else ": unchanged reading" if i==5 else ""}</title></circle>')
        parts.append(f'<text x="{x:.3f}" y="{y+(19 if i in [6,7] else -12):.3f}" text-anchor="middle" class="point-name">S{i+1}</text>')
    # User-specified driving categories sit below the plot, separately from
    # unchanged/lower-reading annotations. Wrap the two short intervals.
    for x1,x2,label,color in [
        (52,flat_start[0],'Normal driving','var(--vib-base)'),
        (flat_start[0],flat_end[0],'Unrated driving','var(--vib-base)'),
        (flat_end[0],lower[0],'Limited driving','var(--vib-base)'),
        (lower[0],505,'Intense driving','var(--vib-attention-bg)'),
    ]:
        centre = (x1+x2-2)/2
        parts.append(f'<rect x="{x1:.3f}" y="288" width="{x2-x1-2:.3f}" height="32" rx="3" fill="{color}"/>')
        if x2-x1 < 80:
            first,last = label.split(' ',1)
            parts.append(f'<text text-anchor="middle" class="pattern-label" aria-label="{label}"><tspan x="{centre:.3f}" y="300">{first}</tspan><tspan x="{centre:.3f}" y="311"> {last}</tspan></text>')
        else:
            parts.append(f'<text x="{centre:.3f}" y="307" text-anchor="middle" class="pattern-label">{label}</text>')
    # Add 4 CSS px to the highlight's existing radius at its fixed 499pt A4 width.
    callout_radius = 7 + 4 * 523 / (499 * 4 / 3)
    parts.append(f'''<path d="M {lower[0]:.3f},{lower[1]-8:.3f} V 48" class="callout-leader"/>
    <rect class="odometer-callout-panel" x="318" y="0" width="187" height="48" rx="{callout_radius:.4f}" fill="var(--vib-error-bg)"/>
    <circle cx="331" cy="15" r="3" fill="var(--vib-error)"/>
    <text x="341" y="19" class="callout-title">Odometer tampering detected</text>
    <text x="331" y="36" class="callout-copy">Recorded below S6</text>
    <text x="278" y="361" text-anchor="middle">SERVICE RECORDS OVER TIME</text></svg>''')
    return ''.join(parts)


def odometer_legend():
    return '<div class="odometer-legend"><span><svg class="legend-mileage" viewBox="0 0 28 16" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"><line x1="1" x2="27" y1="8" y2="8"/><circle cx="14" cy="8" r="4"/></svg>Recorded mileage</span><span><i class="legend-flat" aria-hidden="true"></i>Unchanged interval</span><span><i class="legend-lower" aria-hidden="true"></i>Lower reading</span></div>'


def odometer_notes(icons):
    findings = [
        ('Unchanged reading · S5–S6', 'It seems this vehicle wasn’t being used for a while. Ask the owner for more details.', 'GAUGE', ''),
        ('Lower reading · S7', 'Odometer rollback detected. Ask the owner to explain the discrepancy.', 'ALERT', 'lower-finding'),
    ]
    return '<div class="odometer-findings">'+''.join(
        card('', f'<div class="odometer-finding-heading"><span class="odometer-finding-icon" aria-hidden="true">{icons[icon]}</span><h2>{esc(title)}</h2></div><p>{esc(copy)}</p>', cls=cls)
        for title,copy,icon,cls in findings
    )+'</div>'


def damage_diagram():
    # For a front-left-facing top view, the vehicle's left is at the bottom.
    # Labels do not infer a door position or lamp side absent from the records.
    annotations = [
        ('Bonnet', 140, 21, 'Repaired', 'end'),
        ('Right-side door', 305, 16, 'Repaired', 'start'),
        ('Bumper & grille', 96, 92, 'Replaced', 'end'),
        ('Rear bumper', 432, 96, 'Repaired', 'start'),
        ('Left fender', 140, 202, 'Repaired', 'end'),
        ('Tail light', 432, 202, 'Replaced', 'start'),
    ]
    labels = []
    for part,x,y,status,anchor in annotations:
        left = x-60 if anchor == 'end' else x
        labels.append(f'''<g class="damage-annotation" data-part="{esc(part)}">
          <text x="{x}" y="{y}" text-anchor="{anchor}" class="part-name">{esc(part)}</text>
          <g class="damage-status {status.lower()}"><rect x="{left}" y="{y+9}" width="60" height="18" rx="3"/>
          <text x="{left+30}" y="{y+18}" text-anchor="middle">{status}</text></g></g>''')
    return '''<svg class="damage-map" viewBox="0 0 523 232" role="img" aria-labelledby="damage-title damage-desc" xmlns="http://www.w3.org/2000/svg">
    <title id="damage-title">Recorded vehicle damage and repairs</title>
    <desc id="damage-desc">Bonnet, left fender, right-side door and rear bumper repaired. Front bumper and grille replaced. Tail light replaced. Front of vehicle faces left.</desc>
    <image href="__DAMAGE_CAR__" x="111" y="59" width="301" height="137" preserveAspectRatio="xMidYMid meet"/>
    <g class="leader"><path d="M 177 110 V 39 H 152"/><path d="M 277 80 V 34 H 293"/><path d="M 135 133 H 116 V 110 H 108"/><path d="M 386 132 H 417 V 114 H 420"/><path d="M 163 173 V 220 H 152"/><path d="M 386 151 H 417 V 220 H 420"/></g>
    <g class="location-dot"><circle cx="177" cy="110" r="3"/><circle cx="277" cy="80" r="3"/><circle cx="135" cy="133" r="3"/><circle cx="386" cy="132" r="3"/><circle cx="163" cy="173" r="3"/><circle cx="386" cy="151" r="3"/></g>
    '''+''.join(labels)+'</svg>'
