"""组装 41 类彩画与材质贴图，alpha 通道给出表面明度或枝梢覆盖率。"""
from textures import *
def combine():
    with (OUT/'tex.bin').open('wb') as f:
        for key in tex:
            p=D/(key+'.png')
            ar=np.array(Image.open(p).convert('RGBA'))[::-1].copy()
            h=cv2.cvtColor(ar,cv2.COLOR_RGBA2GRAY)
            ar[:,:,3]=h
            f.write(ar.tobytes())
    (OUT/'tex.json').write_text(json.dumps(tex))
if __name__=="__main__":
    import xuanzi,evergreen,frieze
    xuanzi.panel()
    evergreen.make(D/'spray.png')
    frieze.build()
    combine()
