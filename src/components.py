"""跨镜头引用同一个构件。新增无关对象不会改变已有地址。
ID 由部位、名称、最初安装变换和同一基准上的序号组成，改造型或落位时间不会改变 ID。
"""
from collections import Counter
import json,hashlib
def addresses(items):
    repeats=Counter()
    for mesh,name,group,rest,*_ in items:
        key=[group,name,[round(q,5) if abs(q)>.000005 else 0 for q in rest]]
        base=hashlib.sha256(json.dumps(key,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()[:14]
        repeats[base]+=1
        yield 'p-'+base+'-%02d'%repeats[base]
def browse(data,needle='',group='',clock=None):
    for index,(it,key) in enumerate(zip(data['items'],addresses(data['items'])),1):
        mesh,name,part,rest,life=it[:5]
        if needle and needle.casefold() not in (key+name+data['meshes'][mesh][0]).casefold():continue
        if group and group.casefold() not in part.casefold():continue
        if clock is not None and not any(a<=clock<b for a,b in life):continue
        yield {'id':key,'index':index,'name':name,'group':part,'mesh':data['meshes'][mesh][0],
               'location':[round(rest[k],4) for k in (3,7,11)],'life':life}
