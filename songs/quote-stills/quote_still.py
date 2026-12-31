"""Yael's line cut into the Attention tree block. Needs lyrics.py, woodcut.py, expr.py and Rubik 700 from the project files (yekke/video/maslow), and tree-color-1.png."""
import numpy as np, cv2, sys
from PIL import Image
from lyrics import type_line
D='/mnt/project-files/yekke/site/attention-draft/stills/tree-color-1.png'
CREAM=np.array([238,229,207],np.float32); OCHRE=np.array([199,154,69],np.float32)
base=np.array(Image.open(D).convert('RGB').resize((1920,1080),Image.LANCZOS))
LINES=['“If you leave','feeling more','confused than','when you came,','I did my job.”']
def put(img,text,x,y,size,col,seed):
    SS=2   # cut at double size, print down: crisp knife edges
    m,_=type_line(text,'rubik700.ttf',size*SS,2400,seed=seed,knife=True)
    m=cv2.resize(m,(1200,m.shape[0]//SS),interpolation=cv2.INTER_AREA)
    hang=int(size*.5) if text[0]=='“' else 0
    x-=hang; h=m.shape[0]; w=min(1200,img.shape[1]-max(x,0)); sx=max(0,-x); x=max(0,x); w=min(w,1200-sx)
    a=m[:,sx:sx+w,None]; img[y:y+h,x:x+w]=img[y:y+h,x:x+w]*(1-a)+col*a
def make(img,x,y,size,lead,yx,yy,seed):
    img=img.astype(np.float32).copy()
    for i,l in enumerate(LINES): put(img,l,x,y+i*lead,size,CREAM,seed+i*3)
    put(img,'Yael',yx,yy,int(size*.56),OCHRE,seed+40)
    return img
wide=make(base,120,80,98,122,122,712,20)
up=np.zeros((1604,900,3),np.uint8); X=860
up[524:]=base[:,X:X+900]; up[:524]=base[:524,0:900][::-1]
up=make(up,84,52,94,108,86,606,20)
for n,i in (('attention_still_quote',wide),('attention_still_quote_vertical',up)):
    Image.fromarray(np.clip(i,0,255).astype(np.uint8)).save(n+'.jpg',quality=90)
