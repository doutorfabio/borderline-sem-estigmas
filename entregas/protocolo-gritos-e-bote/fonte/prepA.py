import json,subprocess
S='/tmp/claude-0/-workspace-borderline-sem-estigmas/07a47727-8b19-5425-9c1f-6a3f8d3d04f6/scratchpad'
cuts=[(3.40,3.80),(10.85,11.35),(14.40,14.80),(20.60,21.00),(23.25,23.70)]
VEND=25.15
sel='+'.join(f'between(t,{a},{b})' for a,b in cuts)
subprocess.run(['ffmpeg','-v','error','-y','-i',S+'/audio/narA2.wav','-af',f"atrim=0:{VEND},aselect='not({sel})',asetpts=N/SR/TB",S+'/audio/narA2_cut.wav'],check=True)
def sh(t): return t-sum(min(max(t-a,0),b-a) for a,b in cuts)
old=json.load(open('wordsA_old.json'))
new=[[0.0,0.32,"Na"],[0.32,0.62,"crise"],[0.62,0.84,"do"],[0.84,1.46,"borderline,"],[1.9,2.0,"você"],[2.0,2.56,"respondeu"],[2.56,2.68,"no"],[2.68,2.86,"mesmo"],[2.86,3.14,"tom,"],[3.92,4.44,"e"],[4.44,4.56,"a"],[4.56,4.74,"briga"],[4.74,4.92,"só"],[4.92,5.24,"cresceu."],[6.02,6.2,"Quando"],[6.2,6.44,"você"],[6.44,6.72,"deixa"],[6.72,6.86,"de"],[6.86,7.3,"discutir"],[7.3,7.48,"no"],[7.48,7.74,"auge"],[7.74,7.88,"da"],[7.88,8.2,"crise,"],[8.62,8.74,"a"],[8.74,9.22,"gritaria"],[9.22,9.86,"costuma"],[9.86,10.12,"perder"],[10.12,10.56,"força."],[12.12,12.36,"Aí,"],[12.6,12.76,"uma"],[12.76,13.0,"frase"],[13.0,13.42,"curta"],[13.42,13.8,"consegue"],[13.8,14.1,"chegar."],[15.54,15.86,"Esse"],[15.86,16.1,"é"],[16.1,16.16,"um"],[16.16,16.26,"dos"],[16.26,16.96,"procedimentos"],[16.96,17.16,"do"],[17.16,17.68,"protocolo"],[17.68,18.02,"sete"],[18.02,18.22,"dias"],[18.22,18.68,"para"],[18.68,18.82,"quem"],[18.82,19.18,"mora"],[19.18,19.28,"com"],[19.28,19.58,"alguém"],[19.58,19.76,"com"],[19.76,20.38,"borderline."],[21.12,21.44,"Para"],[21.44,21.74,"receber,"],[22.3,22.5,"comenta"],[22.5,22.62,"a"],[22.62,22.94,"palavra."],[24.0,24.6,"Começar."]]
assert len(old)==len(new)==56
o=[];n=[]
for a,b in zip(old,new):
    for k in (0,1):
        x,y=a[k],round(sh(b[k]),3)
        if o and x<=o[-1]: continue
        if n and y<=n[-1]: y=n[-1]+0.001
        o.append(x);n.append(y)
open('remapA.js','w').write('window.REMAP='+json.dumps({'o':o,'n':n})+';')
W={w[2].lower().strip('.,')+str(i):round(sh(w[0])+0.25,2) for i,w in enumerate(new)}
print({k:v for k,v in W.items() if k[:4] in('deix','no19','perd','aí,2','uma2','prot','come')})
print('fim da voz (saida):',round(sh(24.73)+0.25,2),'dur corte:',round(sh(VEND),2))
