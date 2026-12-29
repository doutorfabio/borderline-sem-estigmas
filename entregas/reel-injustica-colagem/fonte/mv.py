import numpy as np,onnxruntime as ort,glob,cv2,sys,time
o=ort.SessionOptions();o.enable_cpu_mem_arena=False;o.intra_op_num_threads=4
s=ort.InferenceSession('../bi.onnx',o);n=s.get_inputs()[0].name
for p in sorted(glob.glob(sys.argv[1]+'/*.png'))[int(sys.argv[2])::int(sys.argv[3])]:
    if glob.glob('cut/'+p.replace('/','_')):continue
    t=time.time();im=cv2.imread(p)[...,::-1];x=((cv2.resize(im,(1024,1024)).astype(np.float32)/255-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    m=s.run(None,{n:x})[-1].squeeze()
    if m.min()<-.01 or m.max()>1.01:m=1/(1+np.exp(-m))
    m=cv2.resize(m,(im.shape[1],im.shape[0]))*255
    im=cv2.copyMakeBorder(im,40,0,40,40,cv2.BORDER_REPLICATE);m=cv2.copyMakeBorder(m,40,0,40,40,cv2.BORDER_CONSTANT,value=0)
    g=cv2.createCLAHE(2.0,(6,6)).apply(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY)).astype(float)
    yy,xx=np.mgrid[:g.shape[0],:g.shape[1]];c=.70710678;k=2*np.pi/4.7
    g=np.clip((g-118)*1.18+132+(np.cos((xx+yy)*c*k)+np.cos((yy-xx)*c*k))*18,0,255)
    d=cv2.dilate((m>110).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)))
    q=cv2.approxPolyDP(max(cv2.findContours(d,0,2)[0],key=cv2.contourArea),4,True);a=np.zeros_like(d);cv2.fillPoly(a,[q],255,cv2.LINE_AA)
    al=(m/255.)[...,None];out=np.stack([g*.93+4,g*.965+4,g*.99+5],-1)*al+np.array([228,240,246.])*(1-al)
    cv2.imwrite('cut/'+p.replace('/','_'),np.dstack([np.clip(out,0,255).astype(np.uint8),a]));print(p,round(time.time()-t,1),flush=True)
