"""Render public atlas HTML and the sitemap from verified Pages assets."""
from html import escape
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = 'https://kelaocai.github.io/tiantan/'
URLS = ('?lang=zh', 'en.html')
LANGS = ('zh-CN', 'en')
COVER = BASE + 'images/E119.webp'
TITLES = ('北京天坛祈年殿图像考据｜历史照片、建筑细节与测绘图 · 天坛营造记',
          'Temple of Heaven, Beijing | Hall of Prayer Photo Atlas')
SUMMARY = ('对照1900年旧影与2024年实拍，细看北京天坛祈年殿的三重檐、斗栱彩画、藻井和龙凤出水口。按建筑部位检索历史照片与测绘图，放大对比，逐图查阅作者、馆藏出处与许可。',
           'Compare 1900 and 2024 views of Beijing’s Hall of Prayer for Good Harvests. Explore roof brackets, painted dragons and carved spouts with source credits.')
ALT = (('1900年北京天坛祈年殿南面旧影', '2024年北京天坛祈年殿正面实拍'),
       ('South front of the Hall of Prayer in 1900', 'Hall of Prayer at the Temple of Heaven in 2024'))
SECTIONS = {
    'motifs': '对照祈年殿实拍与展开画稿，按建筑部位查阅龙凤纹样、彩画与藻井的图像依据。',
    'research': '核对天坛祈年殿复原中的尺寸、构件和档案，查看尚存争议的问题并提供证据。',
    'community': '浏览共建者分享的天坛建筑照片，查看作品署名，提交自己拍摄的祈年殿照片。',
    'assemble': 'Explore the assembly of the Hall of Prayer for Good Harvests at the Temple of Heaven in Beijing.',
    'explore': 'Inspect the roof and structural components of Beijing’s Hall of Prayer for Good Harvests in a 3D assembly studio.',
    'director': '在天坛祈年殿三维场景中调整摄影机视角，探索建筑构图。',
    'daylight': '对比不同光照下的天坛祈年殿三维模型，观察建筑材质与阴影变化。',
}


def metadata(i):
    url = BASE + URLS[i]
    tags = {'description': SUMMARY[i], 'robots': 'max-image-preview:large',
            'og:type': 'website', 'og:locale': ('zh_CN', 'en_US')[i],
            'og:url': url, 'og:title': TITLES[i], 'og:description': SUMMARY[i],
            'og:image': COVER, 'og:image:alt': ALT[i][1],
            'twitter:card': 'summary_large_image', 'twitter:title': TITLES[i],
            'twitter:description': SUMMARY[i], 'twitter:image': COVER, 'twitter:image:alt': ALT[i][1]}
    parts = [f'<title>{TITLES[i]}</title>', f'<link rel="canonical" href="{url}">']
    parts.append(f'<link rel="sitemap" type="application/xml" href="{BASE}sitemap.xml">')
    for lang, path in zip((*LANGS, 'x-default'), (*URLS, URLS[0])):
        parts.append(f'<link rel="alternate" hreflang="{lang}" href="{BASE}{path}">')
    for k, v in tags.items():
        attr = 'property' if k.startswith('og:') else 'name'
        parts.append(f'<meta {attr}="{k}" content="{escape(v)}">')
    data = {'@context': 'https://schema.org', '@type': 'CollectionPage',
            'name': TITLES[i], 'description': SUMMARY[i], 'url': url,
            'inLanguage': LANGS[i], 'image': COVER,
            'about': {'@type': 'LandmarksOrHistoricalBuildings',
                      'name': ('北京天坛祈年殿', 'Hall of Prayer for Good Harvests')[i]}}
    parts.append('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>')
    return '\n  '.join(parts)


def cards(items, i):
    photos, refs = [], []
    for row in items:
        ident = row['id']
        title, note = escape(row['title'][i]), escape(row['note'][i])
        src = escape(row['source'])
        if row.get('image'):
            im = row['image']
            photos.append(f'<article class="card"><a class="photo" href="images/{ident}.webp">'
                          f'<img loading="lazy" src="thumbs/{ident}.webp" alt="{title}"></a>'
                          f'<div class="info"><h2 class="topicTitle">{title}</h2><p>{note}</p>'
                          f'<a href="{src}" rel="noreferrer">{escape(im["author"])}</a> · '
                          f'<a href="{escape(im["licenseUrl"])}">{escape(im["license"])}</a></div></article>')
        else:
            refs.append(f'<article class="ref"><span class="idx">{ident}</span><section>'
                        f'<a href="{src}" rel="noreferrer">{title}</a><p>{note}</p></section></article>')
    return '\n'.join(photos), '\n'.join(refs)


def render(out):
    out = Path(out)
    template = (out / 'index.html').read_text()
    catalog = json.loads((out / 'catalog.json').read_text())
    if catalog != json.loads((out / 'records.js').read_text().split('=', 1)[1].strip().rstrip(';')):
        raise ValueError('Atlas data differs from the static catalog')
    items = catalog['items']
    for i, lang in enumerate(LANGS):
        page = re.sub(r'<meta name="description"[^>]*>', '', template)
        page = re.sub(r'<title>.*?</title>', lambda _: metadata(i), page, count=1)
        config = json.dumps([dict(title=TITLES[j], description=SUMMARY[j], alt=ALT[j]) for j in range(2)], ensure_ascii=False)
        page = page.replace('</head>', f'<script id="atlasMeta" type="application/json">{config}</script></head>')
        page = page.replace('<html lang="zh-CN">', f'<html lang="{lang}">')
        page = re.sub(r'(<[\w]+ [^>]*data-z="([^"]*)" data-e="([^"]*)"[^>]*>)[^<]*(?=</)',
                      lambda m: m[1] + m[2+i], page)
        if i:
            head, body = page.split('</head>')
            body = body.replace('?lang=zh', '?lang=en').replace('>English</button>', '>简体中文</button>')
            page = head + '</head>' + body
        code = ('zh', 'en')[i]
        page = page.replace('href="community/"', f'href="community/?lang={code}"')
        page = page.replace('href="https://rightos.cn/cobuild/"', f'href="https://rightos.cn/cobuild/?lang={code}"')
        page = page.replace('id="research" class="motif-link" href="research/index.html?lang='+code+'" hidden></a>',
                            'id="research" class="motif-link" href="research/?lang='+code+'">'+('开放考据', 'Open research')[i]+'</a>')
        for j, year in enumerate(('1900', '2024')):
            page = page.replace(f'alt="{year}"', f'alt="{ALT[i][j]}"' + (' fetchpriority="high"' if j else ''))
        switch = ('<a href="en.html" hreflang="en">English</a>',
                  '<a href="./?lang=zh" hreflang="zh-CN">简体中文</a>')[i]
        page = page.replace('<p id="links">', '<p id="links">'+switch)
        photos, refs = cards(items, i)
        page = page.replace('id="images" class="grid"></div>', f'id="images" class="grid">{photos}</div>')
        page = page.replace('id="references"></div>', f'id="references">{refs}</div>')
        if page.count('<article ') != len(items) or '<h1 ' not in page:
            raise ValueError('Incomplete static atlas')
        (out / ('index.html', 'en.html')[i]).write_text(page)
    for name, desc in SECTIONS.items():
        path = out / name / 'index.html'
        page = path.read_text()
        tags = f'<link rel="canonical" href="{BASE}{name}/">'
        if 'name="description"' not in page:
            tags += f'\n<meta name="description" content="{escape(desc)}">'
        path.write_text(page.replace('<title>', tags+'\n<title>', 1))

    root = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9',
                      **{'xmlns:image': 'http://www.google.com/schemas/sitemap-image/1.1'})
    for path in [*URLS, *(s+'/' for s in SECTIONS)]:
        node = ET.SubElement(root, 'url')
        ET.SubElement(node, 'loc').text = BASE + path
        pictures = []
        if path in URLS:
            pictures = ['images/' + r['id'] + '.webp' for r in items if r.get('image')]
        elif path == 'community/':
            credits = json.loads((out / 'community/credits.json').read_text())
            pictures = ['community/photos/' + r['id'] + '.webp' for r in credits
                        if re.fullmatch('[0-9a-f]{20}', r['id'])]
        for image in pictures[:1000]:
            if not (out / image).is_file():
                raise ValueError(image)
            ET.SubElement(ET.SubElement(node, 'image:image'), 'image:loc').text = BASE + image
    ET.indent(root)
    ET.ElementTree(root).write(out / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
