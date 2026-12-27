import os
from PIL import Image
E=os.path.expanduser
n=['054f9862','0fe608e6','1a091045','450a616a','895ec0ae','aaab31e9','236bd9ce','982b9803']
S=Image.new('RGB',(4*130,2*130),(60,60,60))
for i,h in enumerate(n):
    im=Image.open(E('~/tex_gtpk0/%s.dds'%h)).convert('RGBA').resize((128,128))
    S.paste(im,((i%4)*130,(i//4)*130),im)
S.save('/storage/emulated/0/Download/MW_tex/sheet5.png')
