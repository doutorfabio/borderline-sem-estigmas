import sys; sys.argv=['x','npy']; sys.path.insert(0,'v2')
import vox; from PIL import Image
v=vox.v; c=v.CENAS[0]; v.CENAS[0]=c[:-5]      # sem legenda da fala
print(len(c),len(v.CENAS[0]))
W=Image.new('RGB',(360*6,640))
for j,t in enumerate((.1,1.2,1.9,2.6,3.2,3.6)):
    m=Image.fromarray(v.render(t)); m.save(f'v2/th{j}.png'); W.paste(m.resize((360,640),Image.LANCZOS),(360*j,0))
W.save('v2/th.jpg',quality=90)
