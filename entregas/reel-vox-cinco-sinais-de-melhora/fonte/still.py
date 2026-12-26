import sys; sys.argv=['x','img','q/q','0','0']
sys.path.insert(0,'f')
import video as v,skia,numpy as np,subprocess,onnxruntime as ort
from PIL import Image
v.INI=[0,10,20,30]
v.CENAS=[
 [v.gigante('3 DIAS',384,1,800),v.pessoa('dias',502,1420,800,0.5),v.linha('Aquela discussão que custava',318,0.1,56)],
 [v.gigante('NÃO VAI DAR',430,11,860),v.pessoa('mesa',502,1440,820,10.2),v.linha('Alguém que você ama diz que',340,10.2,56)],
 [v.gigante('INTEIRO',404,21,800),v.pessoa('cal',502,1500,880,20.2,chao=False),v.linha('Para dizer que o tratamento',318,20.2,56)]]
for i,cn in enumerate(v.CENAS):
    for *_,r in cn:
        if r and (r[0]<v.ML or r[2]>v.MR or r[1]<v.YT or r[3]>v.YB): print('fora',i,r)
    s=skia.Surface(1080,1920); t=[3,13,23][i]; Image.fromarray(v.render(t)).save(f'q/{i+2}.png')
# rosto
T=1.75; W,H=1080,1920
raw=subprocess.run(['ffmpeg','-v','error','-ss','0','-i','src.mp4','-t','4.4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=-1).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,1280,720,3)
s=ort.InferenceSession('rvm.onnx'); st=[np.zeros((1,1,1,1),np.float32)]*4
tops=[]
mm=[]
for f in fr:
    o=s.run(None,{'src':(f.transpose(2,0,1)[None]/255).astype(np.float32),'r1i':st[0],'r2i':st[1],'r3i':st[2],'r4i':st[3],'downsample_ratio':np.array([.375],np.float32)}); st=o[2:]; mm.append(o[1][0,0]);tops.append(int(np.where((o[1][0,0]>.5).any(1))[0][0]*1.5))
print('topo da cabeça por 5 quadros',tops[::5]); Q=int(T*30); m=mm[Q]; f=Image.fromarray(fr[Q]).resize((W,H),Image.LANCZOS); m=Image.fromarray((m*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
ys=np.where((np.asarray(m)>128).any(1))[0]; print('topo da cabeça',ys[0])
D=190; F=np.asarray(f); M=np.asarray(m)
F=np.vstack([F[:D][::-1],F])[:H]; M=np.vstack([np.zeros((D,W),np.uint8),M])[:H]
f,m=F,M
fg=np.dstack([np.asarray(f),np.asarray(m)])
sf=skia.Surface(W,H); c=sf.getCanvas(); im=lambda a:skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kRGBA_8888_ColorType)
c.drawImage(im(np.dstack([np.asarray(f),np.full((H,W),255,np.uint8)])),0,0)
c.drawRect(skia.Rect(0,0,W,760),skia.Paint(Dither=True,Shader=skia.GradientShader.MakeLinear([(0,120),(0,760)],[v.C((8,3,3),.86),v.C((0,0,0),0)])))
v.linha('A melhora que passa batido no',306,0,56)[1](c,3,1)
v.gigante('BORDERLINE',346,0,880)[1](c,3,1)
c.drawImage(im(fg),0,0)
c.drawRect(skia.Rect(0,1560,W,H),skia.Paint(Dither=True,Shader=skia.GradientShader.MakeLinear([(0,1560),(0,1840)],[v.C((8,5,6),0),v.C((8,5,6),.97)])))
v.linha('o borderline começa',1370,0,50)[1](c,3,1)
Image.fromarray(sf.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]).save('q/1.png')
s=Image.new('RGB',(2160,960))
for i in range(4): s.paste(Image.open(f'q/{i+1}.png').resize((540,960),Image.LANCZOS),(540*i,0))
s.save('q/todos.png')
