#!/usr/bin/env python3
"""Check generated routes, local links, assets and platform independence."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references=[]
        self.title=False
        self.ids=set()
    def handle_starttag(self, tag, pairs):
        attrs=dict(pairs)
        if tag=='title': self.title=True
        if attrs.get('id'): self.ids.add(attrs['id'])
        for key in ('href','src','poster'):
            if attrs.get(key): self.references.append((tag,key,attrs[key]))

def check(base=''):
    base='/'+base.strip('/') if base.strip('/') else ''
    destination=ROOT/'dist'
    config=json.loads((ROOT/'content/site.json').read_text())
    problems=[]
    parsed={}
    for page in destination.rglob('*.html'):
        model=Page()
        model.feed(page.read_text())
        parsed[page]=model
        if not model.title:problems.append(str(page)+': missing title')
    for route in config['pages']:
        page=destination/route['path'].strip('/')/'index.html'
        if page not in parsed:problems.append('Missing route '+route['path'])
    routes={'/'+route['path'].strip('/')+'/' if route['path'].strip('/') else '/' for route in config['pages']}
    for old,new in config.get('redirects',{}).items():
        if new not in routes:problems.append('Redirect '+old+' points to unknown route '+new)
        if not (destination/old.strip('/')/'index.html').is_file():problems.append('Missing redirect page '+old)
    count=0
    for page, model in parsed.items():
        for tag,key,reference in model.references:
            url=urlsplit(reference)
            if url.scheme in ('mailto','tel','data'):continue
            if url.netloc:
                if key=='src' and 'squarespace' in url.netloc:
                    problems.append('Squarespace dependency: '+reference)
                continue
            if url.path.startswith('/'):
                if base and not url.path.startswith(base+'/'):
                    problems.append('Missing base path: '+reference)
                    continue
                path=destination/unquote(url.path[len(base):].lstrip('/'))
            elif url.path:
                path=page.parent/unquote(url.path)
            else:
                path=page
            if path.is_dir():path=path/'index.html'
            if not path.is_file():
                problems.append(str(page.relative_to(destination))+': missing '+reference)
            elif url.fragment and path in parsed and unquote(url.fragment) not in parsed[path].ids:
                problems.append(str(page.relative_to(destination))+': unknown anchor '+reference)
            count+=1
    if problems:
        raise SystemExit('\n'.join(problems))
    print('Passed: '+str(len(config['pages']))+' routes, '+str(count)+' local references; no Squarespace runtime assets.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-path',default='')
    check(parser.parse_args().base_path)
