#!/usr/bin/env python3
"""Build the lab website using only Python's standard library."""
import argparse
import html
import hashlib
import json
from pathlib import Path
import re
import shutil
from string import Template
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]

def rooted_links(markup, base):
    return re.sub(r'((?:href|src|poster)=([\"\']))/(?!/)', lambda m: m[1] + base + '/', markup)

def build(base='', origin='https://sapienzalab.org'):
    base = '/' + base.strip('/') if base.strip('/') else ''
    parsed = urlsplit(origin)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc or parsed.path not in ('', '/') or parsed.query or parsed.fragment:
        raise ValueError('--site-url must be an absolute http(s) origin')
    origin = origin.rstrip('/')
    config = json.loads((ROOT / 'content/site.json').read_text())
    template = Template((ROOT / 'templates/page.html').read_text())
    destination = ROOT / 'dist'
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir()
    shutil.copytree(ROOT / 'assets', destination / 'assets')
    # Changed styles and navigation scripts get fresh URLs instead of cached responses.
    versioned_asset_urls = {}
    for kind in ('css', 'js'):
        for asset in sorted((ROOT / 'assets' / kind).glob('*.' + kind)):
            digest = hashlib.sha256(asset.read_bytes()).hexdigest()[:12]
            versioned_name = asset.stem + '.' + digest + asset.suffix
            shutil.copy2(asset, destination / 'assets' / kind / versioned_name)
            versioned_asset_urls['/assets/' + kind + '/' + asset.name] = '/assets/' + kind + '/' + versioned_name
    for directory in ('wp-content', 's'):
        if (ROOT / directory).exists():
            shutil.copytree(ROOT / directory, destination / directory)
    canonical_urls = []
    for page in config['pages']:
        path = page['path'].strip('/')
        url_path = '/' + path + '/' if path else '/'
        canonical = origin + base + ('/' if page['path']=='/home' else url_path)
        content = (ROOT / 'content/pages' / page['file']).read_text()
        hero = ''
        image = page.get('image', '')
        if image:
            image_tag = '<img class="hero-image" src="' + html.escape(image, quote=True) + '" alt="' + html.escape(page.get('image_alt', ''), quote=True) + '" fetchpriority="high">'
            video = page.get('video')
            video_control = ''
            if video:
                poster = html.escape(video['poster'], quote=True)
                clips = [{**clip, 'src': base + clip['src'], 'poster': base + clip['poster']} for clip in video.get('clips', [video])]
                clip_data = html.escape(json.dumps(clips, ensure_ascii=False), quote=True)
                image_tag = '<img class="hero-image hero-poster" src="' + poster + '" alt="' + html.escape(video['poster_alt'], quote=True) + '" fetchpriority="high">'
                image_tag += '<video id="home-background-video" class="hero-video" muted loop playsinline preload="none" data-clips="' + clip_data + '" poster="' + poster + '" width="1280" height="720" aria-hidden="true" tabindex="-1"><source src="' + html.escape(video['src'], quote=True) + '" type="video/mp4"></video>'
                video_control = '<button class="hero-video-toggle" type="button" aria-controls="home-background-video" aria-label="Pause background video" data-paused="false" hidden><svg class="video-control-icon video-pause-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14" fill="none" stroke="currentColor" stroke-width="3"/></svg><svg class="video-control-icon video-play-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z" fill="currentColor"/></svg></button>'
            hero_copy = page.get('hero_html') or '<h1>' + html.escape(page['label']) + '</h1>'
            hero = '<section class="hero' + (' hero-home' if page.get('home') else '') + (' has-background-video' if video else '') + '" aria-label="' + html.escape(page['label'], quote=True) + '">' + image_tag + '<div class="hero-copy">' + hero_copy + '</div>' + video_control + '</section>'
        body = template.substitute(title=html.escape(page['title']), description=html.escape(page['description'], quote=True), canonical=html.escape(canonical, quote=True), image_meta='<meta property="og:image" content="' + html.escape(origin + base + (image or config['share_image']), quote=True) + '">', favicon=config['favicon'], body_class=('has-hero' if image else 'no-hero') + ' page-' + ('home' if not path else ('home-alias' if path == 'home' else path.replace('/', '-'))), hero=hero, content=content)
        for source_url, versioned_url in versioned_asset_urls.items():
            body = body.replace('"' + source_url + '"', '"' + versioned_url + '"')
        body = rooted_links(body, base)
        output = destination / path / 'index.html'
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(body)
        canonical_urls.append(canonical)
    # Old addresses keep working: each gets a small page that forwards to the new one.
    for old, new in config.get('redirects', {}).items():
        target = base + new
        page_html = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved — Complex Nanophotonics Research Group</title>'
                     '<meta name="robots" content="noindex"><link rel="canonical" href="' + html.escape(origin + target, quote=True) + '">'
                     '<meta http-equiv="refresh" content="0; url=' + html.escape(target, quote=True) + '">'
                     '<script>location.replace(' + json.dumps(target) + '+location.search+location.hash)</script></head>'
                     '<body><p>This page has moved to <a href="' + html.escape(target, quote=True) + '">' + html.escape(origin + new) + '</a>.</p></body></html>')
        output = destination / old.strip('/') / 'index.html'
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(page_html)
    not_found = template.substitute(title='Page not found — Complex Nanophotonics Research Group', description='Find research, people and publications from the Complex Nanophotonics Research Group.', canonical=origin+base+'/', image_meta='', favicon=config['favicon'], body_class='no-hero', hero='', content='<div class="not-found"><h1>Page not found</h1><p>The page may have moved. Explore our research, team or publications using the navigation above.</p><a href="/">Return to the homepage</a></div>')
    for source_url, versioned_url in versioned_asset_urls.items():
        not_found = not_found.replace('"' + source_url + '"', '"' + versioned_url + '"')
    (destination/'404.html').write_text(rooted_links(not_found, base))
    (destination/'.nojekyll').touch()
    (destination/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+origin+base+'/sitemap.xml\n')
    (destination/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join('<url><loc>'+escape(url)+'</loc></url>' for url in canonical_urls)+'\n</urlset>\n')
    print('Built '+str(len(config['pages']))+' pages in '+str(destination))
    print('Base path: '+(base or '/')+'; canonical origin: '+origin)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-path', default='')
    parser.add_argument('--site-url', default='https://sapienzalab.org')
    options = parser.parse_args()
    build(options.base_path, options.site_url)
