"""Shared HTML primitives for the light VIB report continuation."""
from html import escape

def esc(value):
    return escape(str(value), quote=True)

def badge(text, tone='neutral'):
    return f'<span class="status-pill {esc(tone)}">{esc(text)}</span>'

def card(title, body, cls='', aside=''):
    head = f'<div class="card-heading"><h2>{esc(title)}</h2>{aside}</div>' if title else ''
    return f'<section class="card report-card {esc(cls)}">{head}{body}</section>'

def paragraph(text, cls=''):
    return f'<p class="report-copy {esc(cls)}">{esc(text)}</p>'

def kv(rows, columns=2, cls=''):
    return f'<dl class="kv-grid cols-{columns} {esc(cls)}">' + ''.join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k,v in rows) + '</dl>'

def table(headers, rows, widths=None, cls=''):
    colgroup = '<colgroup>'+''.join(f'<col style="width:{w}%">' for w in widths)+'</colgroup>' if widths else ''
    return f'<table class="report-table {esc(cls)}">{colgroup}<thead><tr>'+''.join(f'<th scope="col">{esc(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{esc(c)}</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table>'

def raw_table(headers, rows, widths=None, cls=''):
    colgroup = '<colgroup>'+''.join(f'<col style="width:{w}%">' for w in widths)+'</colgroup>' if widths else ''
    return f'<table class="report-table {esc(cls)}">{colgroup}<thead><tr>'+''.join(f'<th scope="col">{esc(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table>'

def page(number, page_id, title, description, body, section='Vehicle history', cls=''):
    return f'''<article class="sheet interior-page {esc(cls)}" id="{esc(page_id)}" aria-label="{esc(title)}">
    <header class="report-header"><span class="eyebrow">{esc(section)}</span><h1>{esc(title)}</h1>{paragraph(description) if description else ''}</header>
    <div class="report-body">{body}</div>
    <footer class="footer"><img src="__LOGO__" width="44" height="44" alt="VIB"><span>Vehicle Information Bureau</span><span class="page-number"><b>{number}</b> / 17</span></footer></article>'''
