"""Package one representative image per named Hall interior part type."""
import base64
import json
import re
import shutil
import sys
import zipfile
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
from components import addresses

root = Path(__file__).resolve().parent.parent
out = root / 'renders' / 'component_catalog'
images = out / 'representatives'
images.mkdir(parents=True, exist_ok=True)
scene_path = root / 'build' / 'scene.json'
scene = json.loads(scene_path.read_text())
groups = ('龙井柱', '金柱', '檐柱', '井口梁与环枋', '四根井口梁', '四根弧形梁',
          '八根童柱', '内圈上枋', '藻井', '殿心', '神台', '隔扇 · 槛墙')
classes = OrderedDict()
for it, uid in zip(scene['items'], addresses(scene['items'])):
    mesh, name, group, matrix, life = it[:5]
    if not group.startswith('祈年殿 · ') or not any(x in group for x in groups):
        continue
    if not any(start <= 120 < end for start, end in life):
        continue
    label = re.sub(r'\s+\d{1,3}$', '', name)
    key = (group, label)
    if key not in classes:
        classes[key] = dict(name=label, group=group, prototype=mesh+1,
                            ids=[], prototypes=set(), instances=[])
    part = classes[key]
    part['ids'].append(uid)
    part['prototypes'].add(mesh+1)
    part['instances'].append(dict(id=uid, name=name, prototype=mesh+1,
                                  matrix=matrix))
rows = []
for i, part in enumerate(classes.values(), 1):
    src = out / 'prototypes' / f"{part['prototype']-1:04d}.png"
    if not src.exists():
        raise FileNotFoundError(src)
    if src.stat().st_mtime < scene_path.stat().st_mtime:
        raise RuntimeError(f'Prototype photo predates scene geometry; rerender: {src}')
    part['prototypes'] = sorted(part['prototypes'])
    part['count'] = len(part['ids'])
    part['image'] = f'representatives/{i:02d}.png'
    shutil.copy2(src, out / part['image'])
    rows.append(part)
current_images = {Path(row['image']).name for row in rows}
for stale in images.glob('*.png'):
    if stale.name not in current_images:
        stale.unlink()
manifest = dict(state='光绪落成态；工序时钟 120 秒', units='m', type_count=len(rows),
                instance_count=sum(row['count'] for row in rows),
                note='每种具名构件只展示一个代表性原型。并非每个实例或几何差异都单独渲染；全部实例的 ID、安装矩阵及变体原型编号在各条目中。组合网格内部仍不可逐件拆解。',
                types=rows)
(out / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
(out / 'README.txt').write_text(
    '祈年殿落成态殿内构件分类图册\n一类构件一张代表图；清单记录各类全部实例 ID、安装矩阵与原型差异。'
    '相同类的若干变体不保证与代表图形状完全一致。组合网格内部没有另行拆件；缺少测绘证据的尺寸不是实测 1:1。\n'
    '打开 index.html 可按名称、部位或 ID 检索。\n', encoding='utf-8')
assets = out / 'assets'
assets.mkdir(parents=True, exist_ok=True)
for name in ('catalog-cjk.otf', 'NotoSansCJK-LICENSE'):
    shutil.copy2(root / 'tools' / 'assets' / name, assets / name)
photos = {i:base64.b64encode((out / row['image']).read_bytes()).decode()
          for i, row in enumerate(rows)}
data = json.dumps([dict(name=r['name'], group=r['group'], count=r['count'],
                        image=r['image'], ids=r['ids'], prototypes=r['prototypes'],
                        representative=r['prototype'], photo=i)
                   for i, r in enumerate(rows)], ensure_ascii=False)
styles = '''*{box-sizing:border-box}body{margin:0;background:#e8eef1;color:#172f3c;font:15px/1.5 system-ui,sans-serif}header{position:sticky;top:0;z-index:2;padding:20px 4vw;background:#153043;color:#f4f2e9;box-shadow:0 4px 14px #14283633}h1{margin:0;font-size:27px}p{margin:7px 0;color:#c5d3d9}.tools{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}input,select{padding:9px 13px;border:1px solid #90a9b4;border-radius:6px;font:inherit;min-width:230px}.count{padding:9px}.grid{padding:22px 4vw;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px}.card{background:white;border:1px solid #d5e0e4;border-radius:10px;overflow:hidden;box-shadow:0 3px 12px #20364412}.card img{display:block;width:100%;aspect-ratio:1;object-fit:cover;background:#dce6eb}.meta{padding:11px 13px}.meta b{display:block;font-size:17px}.meta small{color:#617a84}code{font-size:11px;color:#236083;word-break:break-all}footer{padding:20px 4vw;font-size:12px;color:#5b737d}'''
script = '''const shots=__DATA__,photos=__PHOTOS__,sel=document.getElementById('groups'),q=document.getElementById('q');for(let g of [...new Set(shots.map(x=>x.group))].sort()){let o=document.createElement('option');o.value=g;o.textContent=g.replace('祈年殿 · ','');sel.append(o)}let grid=document.getElementById('grid');function update(){let text=q.value.trim().toLowerCase(),g=sel.value,a=shots.filter(x=>(!g||x.group===g)&&(!text||(x.name+x.group+x.ids.join(' ')).toLowerCase().includes(text)));document.getElementById('count').textContent=`${a.length} / ${shots.length} 类`;grid.replaceChildren();for(let x of a){let c=document.createElement('article');c.className='card';let img=document.createElement('img');img.loading='lazy';img.src=__IMGSRC__;img.alt=x.name;let box=document.createElement('div');box.className='meta';let b=document.createElement('b');b.textContent=x.name;let sm=document.createElement('small');sm.textContent=x.group.replace('祈年殿 · ','')+' · '+x.count+' 件 · '+x.prototypes.length+' 种几何';let id=document.createElement('code');id.textContent='代表 ID: '+x.ids[0];box.append(b,sm,document.createElement('br'),id);c.append(img,box);grid.append(c)}}q.addEventListener('input',update);sel.addEventListener('change',update);update();'''
font_css='@font-face{font-family:CatalogCJK;src:url(__FONT__) format("opentype")}body{font-family:CatalogCJK,system-ui,sans-serif}'
header = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>祈年殿 · 可拆构件分类图册</title><style>'+styles+'</style><header><h1>祈年殿 · 可拆构件分类图册</h1><p>光绪落成态殿内木构、藻井与隔扇。一类一张代表图；同类的安装实例不重复展示，ID 与位置见清单。</p><div class="tools"><input id="q" placeholder="搜索名称、部位或构件 ID"><select id="groups"><option value="">全部部位</option></select><span id="count" class="count"></span></div></header><main class="grid" id="grid"></main><footer>按现有场景对象的名称分类，同类可能存在尺寸或纹样差异。代表图不等于所有实例实测同形；缺测细节不应视为实测 1:1。</footer>'
embedded = script.replace('__DATA__', data).replace('__PHOTOS__', json.dumps(photos)).replace('__IMGSRC__', "'data:image/png;base64,'+photos[x.photo]")
font_data=base64.b64encode((assets/'catalog-cjk.otf').read_bytes()).decode()
(root / 'renders' / '祈年殿_殿内构件分类图册.html').write_text(header.replace('</style>',font_css.replace('__FONT__','data:font/otf;base64,'+font_data)+'</style>')+'<script>'+embedded+'</script></html>', encoding='utf-8')
offline = script.replace('__DATA__', data).replace('__PHOTOS__', '{}').replace('__IMGSRC__', 'x.image')
(out / 'index.html').write_text(header.replace('</style>',font_css.replace('__FONT__','assets/catalog-cjk.otf')+'</style>')+'<script>'+offline+'</script></html>', encoding='utf-8')
archive = root / 'renders' / '祈年殿_殿内构件分类图包.zip'
with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=4) as z:
    for path in [out / 'README.txt', out / 'manifest.json', out / 'index.html', *sorted(assets.iterdir()), *(out / row['image'] for row in rows)]:
        z.write(path, path.relative_to(out))
print('PACKAGED', len(rows), 'types,', manifest['instance_count'], 'instances:', archive)
