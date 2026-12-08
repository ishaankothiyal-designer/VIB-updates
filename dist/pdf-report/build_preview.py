from pathlib import Path
import re
import importlib
import base64
from report_navigation import add_navigation
from report_refinements import apply_refinements
from report_contents import add_contents_links
import timeline_pages
import safety_ratings_page
import emissions_page

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
base=(HERE.parent/'v2/index.html').read_text()
parts=[]
css=(HERE/'interior.css').read_text()
for module in ('legal_pages','service_pages','spec_pages'):
    mod=importlib.import_module(module)
    rendered=mod.render_pages()
    assert isinstance(rendered,list), module
    parts.extend(rendered)
    css+='\n'+getattr(mod,'CSS','')
assert len(parts)==14, f'Expected 14 continuation pages, got {len(parts)}'
safety_index=next(i for i,part in enumerate(parts) if 'id="safety"' in part)
parts[safety_index:safety_index]=safety_ratings_page.render_pages()+emissions_page.render_pages()
css+='\n'+safety_ratings_page.CSS
css+='\n'+emissions_page.CSS
timeline=timeline_pages.render_pages()
assert 'id="disclaimer"' in parts[-1], 'Insert the timeline immediately before the closing sheet'
assert len(timeline)==len(timeline_pages.PAGE_IDS)
parts[-1:-1]=timeline
css+='\n'+timeline_pages.CSS
sheet_count=4+len(parts)
numbered_count=sheet_count-1
logo=re.search(r'<footer class="footer"><img src="([^"]+)"',base).group(1)
continuation='\n'.join(parts).replace('__LOGO__',logo)
damage_car='data:image/png;base64,'+base64.b64encode((HERE/'assets/damage-car-top-view.png').read_bytes()).decode()
continuation=continuation.replace('__DAMAGE_CAR__',damage_car)
thankyou_car='data:image/png;base64,'+base64.b64encode((HERE/'assets/thank-you-vehicle.png').read_bytes()).decode()
continuation=continuation.replace('__THANKYOU_CAR__',thankyou_car)
base=base.replace('</style>',css+'\n</style>',1)
base=base.replace('</main><script>',continuation+'\n</main><script>',1)
base=base.replace('4 pages · A4',f'{sheet_count} pages · A4').replace('four A4 pages',f'{sheet_count} A4 pages')
base=base.replace('Light editorial · Version 02','Light editorial · Full preview')
base=apply_refinements(base,logo)
sheet_ids=re.findall(r'<article\b[^>]*\bid="([^"]+)"',base)
page_numbers={page_id:index for index,page_id in enumerate(sheet_ids) if page_id!='cover'}
timeline_range=f'{page_numbers[timeline_pages.PAGE_IDS[0]]}–{page_numbers[timeline_pages.PAGE_IDS[-1]]}'
base=add_contents_links(base, timeline_range=timeline_range, closing_page=numbered_count, page_numbers=page_numbers)
base=add_navigation(base, timeline_ids=timeline_pages.PAGE_IDS)

# One numbering pass keeps the inserted timeline, closing page and all totals aligned.
numbered_pages=0
def number_sheet(match):
    global numbered_pages
    article=match.group(0)
    if re.search(r'\bid="cover"',article):
        return article
    numbered_pages+=1
    article,count=re.subn(r'(<span class="page-number"><b>)\d+(</b> / )\d+(</span>)',
                         lambda m:f'{m[1]}{numbered_pages}{m[2]}{numbered_count}{m[3]}',article)
    assert count==1, 'Each numbered sheet needs exactly one page counter'
    return article
base=re.sub(r'<article\b[^>]*>[\s\S]*?</article>',number_sheet,base)
assert numbered_pages==numbered_count
assert len(re.findall(r'<article\b',base))==sheet_count
assert not re.search(r'__[A-Z_]+__',base)
(HERE/'web-preview.html').write_text(base)
(HERE.parent/'v1/index.html').write_text(base)
print(f'Built web preview: {sheet_count} A4 sheets, {len(base.encode()):,} bytes. Download snapshot unchanged.')
