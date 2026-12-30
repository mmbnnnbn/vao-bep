import glob,os,sys
from PIL import Image
f=sorted(glob.glob('rawware/*.png')); n=5; s=Image.new('RGB',(n*300,300*-(-len(f)//n)),(176,150,120))
for i,p in enumerate(f): im=Image.open(p).convert('RGBA').resize((300,300)); s.paste(im,(i%n*300,i//n*300),im)
s.save('ware.png'); print([os.path.basename(x) for x in f])
