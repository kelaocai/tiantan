"""Create one offline Three.js building game from the generated Temple of Heaven scene.

Run after `python3 tt.py world`. The playable HTML is generated media, not a
source scene and not a measured architectural survey.
"""
from __future__ import annotations
import base64
import gzip
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SCENE = ROOT / 'build' / 'scene.json'
BINARY = ROOT / 'build' / 'scene.bin'
TEMPLATE = ROOT / 'tools' / 'temple_game.template.html'
THREE = ROOT / 'tools' / 'assets' / 'three-r150.min.js'
FONT = ROOT / 'tools' / 'assets' / 'temple-game-cjk.ttf'
OUTPUT = ROOT / 'renders' / '祈年殿_古建拼装游戏.html'


def active(item):
    return any(start <= 120 < end for start, end in item[4])


def build():
    scene = json.loads(SCENE.read_text(encoding="utf-8"))
    items = scene['items']
    phases = []

    def center_of(obj):
        x, y, z = scene['meshes'][obj[0]][3]
        m = obj[3]
        return (m[0]*x+m[1]*y+m[2]*z+m[3],
                m[4]*x+m[5]*y+m[6]*z+m[7],
                m[8]*x+m[9]*y+m[10]*z+m[11])

    def phase(title, tag, lead, fact, rule, groups):
        stages = []
        for label, objects in groups:
            if not objects:
                continue
            coords = [v for obj in objects for v in center_of(obj)]
            center = [round(sum(coords[j::3]) / len(objects), 3) for j in range(3)]
            stages.append([label, [[obj[0], obj[3]] for obj in objects], center])
        assert stages, title
        phases.append([title, tag, lead, fact, rule, stages])

    def take(group, *, name=None):
        return [obj for obj in items if obj[2] == group and active(obj)
                and (name is None or obj[1] == name)]

    for g, title, fact in [
        ('祈谷坛 · 下成', '第一层坛基', '三层圆坛构成祈谷坛的礼制空间。'),
        ('祈谷坛 · 中成', '第二层坛基', '层层抬升的台基为殿宇提供轴线与仪式性的高度。'),
        ('祈谷坛 · 上成', '第三层坛基', '上层坛面到殿心铺地仍有高差；铺地承接二十八根主柱的柱础。'),
    ]:
        phase(title, '台基', '先立台，后起殿。', fact, '顺序装配',
              [(title, take(g, name='坛基') + (take('祈年殿 · 殿心') if g.endswith('上成') else []))])
    for kind, title, count, fact in [
        ('龙井柱', '四根龙井柱柱础', 4, '四根内柱的柱础定位内圈承重体系。'),
        ('金柱', '十二金柱柱础', 12, '十二金柱环绕中心，形成内圈空间。'),
        ('檐柱', '十二檐柱柱础', 12, '十二檐柱支撑外圈檐下空间。'),
    ]:
        phase(title, '柱础', '柱础先定位，再竖起柱身。', fact, '同圈定位',
              [(f'{kind}柱础 {i+1:02d}', [obj]) for i, obj in enumerate(take('祈年殿 · '+kind, name='柱础'))])
    for kind, title, fact in [
        ('龙井柱', '四根龙井柱', '四根龙井柱立于中心，原模型以约 19.2 米为柱身参考值。'),
        ('金柱', '十二金柱', '十二金柱与四根龙井柱构成内圈柱网。'),
        ('檐柱', '十二檐柱', '十二檐柱形成外圈，柱网体现中国木构的模数与向心布局。'),
    ]:
        obj = take('祈年殿 · '+kind)
        obj = [x for x in obj if x[1] != '柱础' and '绳' not in x[1] and '索' not in x[1]]
        phase(title, '柱网', '点选构件，再点亮起的安装位。', fact, '立柱入础',
              [(x[1], [x]) for x in obj])
    for layer, title, fact in [
        ('下檐', '下层额枋', '额枋连接檐柱，将分散的柱网联成稳定的环形框架。'),
        ('中檐', '中层额枋', '梁、枋、檩分层传递屋面荷载，并非靠砖墙承重。'),
        ('上檐', '上层额枋', '三层梁架逐层向内收，形成三重檐的承托关系。'),
    ]:
        phase(title, '梁架', '横向木构锁住柱网。', fact, '梁枋搭接',
              [(f'{layer}额枋 {i+1:02d}', [x]) for i,x in enumerate(take(f'祈年殿 · {layer} · 额枋'))])
    for layer, title, fact in [
        ('下檐', '下檐斗栱', '斗栱由斗与栱层叠，过渡柱头与挑出的檐部；这里按攒组合装。'),
        ('中檐', '中檐斗栱', '层层出跳的斗栱为深远的屋檐提供结构支承。'),
        ('上檐', '上檐斗栱', '上层斗栱继续承接屋面，也呈现中国木构的秩序和节奏。'),
    ]:
        posts = take(f'祈年殿 · {layer} · 光绪斗栱')
        clusters = {}
        for obj in posts:
            key = (round(obj[3][3],1), round(obj[3][7],1))
            clusters.setdefault(key, []).append(obj)
        sites = sorted(clusters, key=lambda k: math.atan2(k[1],k[0]))
        # Keep twelve complete bracket sets, not stray individual bracket pieces.
        selected = [sites[round(i*len(sites)/12) % len(sites)] for i in range(12)]
        phase(title, '斗栱', '每攒由原模型若干小构件组成。', fact, '层层出跳',
              [(f'{layer}斗栱 {i+1:02d}', clusters[k]) for i,k in enumerate(selected)])
    for layer, title, fact in [
        ('下檐', '下檐蓝瓦', '蓝色琉璃与圆形、三重檐是祈年殿醒目的外观语言。'),
        ('中檐', '中檐蓝瓦', '上层屋面覆盖下层的木构接缝；本游戏以四片原模型檐面为一块拼装。'),
        ('上檐', '上檐蓝瓦', '多层屋檐向上收束，轴心处留待宝顶压轴。'),
    ]:
        roof = take(f'祈年殿 · {layer} · 灰背')
        # Source has 48 curved backing sectors per eave. Use them as a
        # lightweight roof proxy; individual glazed tiles are omitted.
        assert len(roof)==48, (layer, len(roof))
        roof.sort(key=lambda x: math.atan2(center_of(x)[1], center_of(x)[0]))
        phase(title, '屋面', '旋转视角，检查檐面是否合拢。', fact, '扇区拼接',
              [(f'{layer}檐面 {i+1:02d}', roof[i*4:(i+1)*4]) for i in range(12)])
    doors = take('祈年殿 · 隔扇 · 槛墙')
    phase('隔扇与槛窗', '围护', '门窗挂接在木构框架之间。',
          '隔扇能分隔室内外，采光与开合并不等同于承重墙。', '围护装配',
          [(x[1]+f' {i+1:02d}', [x]) for i,x in enumerate(doors)])
    caisson = take('祈年殿 · 藻井')
    phase('殿内藻井', '内檐', '从顶部观察层层向心的井格。',
          '藻井在殿内向中心层层收拢；本版省略了极高精度的中央贴金雕刻。', '层层叠涩',
          [('外层井格', [x for x in caisson if x[1]=='外檐井格']),
           ('中层井格', [x for x in caisson if x[1]=='中层格井 · 两进']),
           ('内层井格', [x for x in caisson if x[1]=='内层井格'])])
    phase('鎏金宝顶', '收顶', '最后安装殿顶的收束构件。',
          '宝顶强调建筑中轴；这只是现有程序模型的复原，不代表逐件测绘已完成。', '收束中轴',
          [(x[1], [x]) for x in take('祈年殿 · 宝顶')])

    used = {obj[0] for p in phases for piece in p[5] for obj in piece[1]}
    offsets = []
    offset = 0
    for _, n, l, _, _ in scene['meshes']:
        offsets.append(offset)
        offset += n*40+l*4
    shapes = {}
    with BINARY.open('rb') as source:
        for i in sorted(used):
            name, n, l, _, _ = scene['meshes'][i]
            assert n < 100000, name
            source.seek(offsets[i])
            arr = np.fromfile(source, dtype='<f4', count=n*10).reshape(n,10)
            faces = np.fromfile(source, dtype='<i4', count=l)
            assert faces.min()>=0 and faces.max()<n and l%3==0
            # Centimetre scale reduces download size but retains the actual mesh
            # silhouette and each instance's source transform.
            coords = np.round(arr[:,:3]*100).astype('int16')
            shapes[str(i)] = [coords.ravel().tolist(), faces.tolist()]
    payload = {'meshes':shapes,'phases':phases,'source':'build/scene.json + build/scene.bin',
               'counts':{'source_objects':len(items),'source_prototypes':len(scene['meshes']),
                         'playable_prototypes':len(used),
                         'playable_units':sum(len(p[5]) for p in phases)}}
    packed = base64.b64encode(gzip.compress(json.dumps(payload,ensure_ascii=False,
                    separators=(',',':')).encode(), compresslevel=9)).decode()
    template = TEMPLATE.read_text(encoding="utf-8")
    assert template.count('<!-- THREE_BUNDLE -->')==1 and template.count('<!-- SCENE_DATA -->')==1
    font_style = '@font-face{font-family:TempleCJK;src:url(data:font/ttf;base64,' + base64.b64encode(FONT.read_bytes()).decode() + ') format(\"truetype\");font-display:swap}\n'
    result = (template.replace('/* FONT_STYLE */', font_style)
             .replace('<!-- THREE_BUNDLE -->', THREE.read_text(encoding="utf-8"))
             .replace('<!-- SCENE_DATA -->', packed))
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(result, encoding="utf-8")
    print(f'{OUTPUT}: {len(result)/1048576:.2f} MiB; {len(phases)} phases; '
          f'{payload["counts"]["playable_units"]} units; {len(used)} mesh prototypes')


if __name__=='__main__':
    build()
