from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import struct,hashlib,mmap
from compass_asset import parse, digest
wd=Path(__file__).resolve().parent
src=wd/'selector/Media/sharedassets3.assets'
assert digest(src)=='67f5a65bcf0dce7d50dc6d27166411dfe0b27220ed32fa9f6f4e4e068d7ad89f'
out=wd/'translated'/src.name
out.parent.mkdir(exist_ok=True)
def offset(x,y):
    x//=4;y//=4
    return 16*((y//8*64+x//8)*64+sum(((x>>i&1)+(y>>i&1)*2)<<(2*i) for i in range(3)))
def pal(a,b):
    n=7 if a>b else 5
    return [a,b]+[round(((n-i)*a+i*b)/n)for i in range(1,n)]+([0,255] if n==5 else [])
def encode(arr):
    a,b=max(arr),min(arr)
    t=pal(a,b)
    bits=sum(min(range(8),key=lambda j:abs(t[j]-x))<<(3*i) for i,x in enumerate(arr))
    return bytes([a,b])+bits.to_bytes(6,'little')+bytes.fromhex('ffffffff00000000')
def decode(row):
    img=Image.new('L',(2048,64))
    for i in range(0,2048,4):
        for j in range(0,64,4):
            k=offset(i,j)
            t=pal(*row[k:k+2])
            bits=int.from_bytes(row[k+2:k+8],'little')
            for a in range(16):img.putpixel((i+a%4,63-j-a//4),t[bits>>(a*3)&7])
    return img
def atlas(buf):
    assert buf[:16]==b'\x0c\x00\x00\x00Compas_Jesus'
    assert struct.unpack_from('<III',buf,20)==(2048,256,524288)
    assert struct.unpack_from('<II',buf,36)==(12,1)
    es,en=buf[108:108+131072],buf[108+131072:108+262144]
    pt,de=bytearray(es),bytearray(en)
    # En alemán, tres grupos de letras ya se encuentran en la franja española.
    for x0,x1 in [(256,1792),(512,1536),(768,1280)]:
        for dx in range(-48,48,4):
            for y in range(0,64,4):
                a,b=offset(x0+dx,y),offset(x1+dx,y)
                de[a:a+16]=es[b:b+16]
    # Leste de Brasil, con la tipografía del juego.
    if not (wd/'L.a8').exists():
        assert digest(wd/'eagle.ttf')=='353e916e8bbdc832c53eae12b525a7c2397a544d946d52ff68e7bfe714e3213d'
        font=ImageFont.truetype(str(wd/'eagle.ttf'),360)
        c=Image.new('L',(900,760));ImageDraw.Draw(c).text((80,20),'L',font=font,fill=255)
        img=c.crop(c.getbbox()).resize((45,35),Image.Resampling.LANCZOS)
        new=Image.new('L',(96,64));new.paste(img,(30,15))
        (wd/'L.a8').write_bytes(new.tobytes())
    mask=(wd/'L.a8').read_bytes()
    assert len(mask)==6144
    for y in range(0,64,4):
        for x in range(0,96,4):
            pos=offset(464+x,y)
            pt[pos:pos+16]=encode([mask[(63-y-n//4)*96+x+n%4]for n in range(16)])
    pixels=es+en+pt+de
    t=bytearray(buf[:108])
    struct.pack_into('<II',t,24,256,len(pixels))
    struct.pack_into('<I',t,104,len(pixels))
    return t+pixels+bytes(16)
def build():
    with src.open('rb')as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as data,out.open('xb')as final:
        base,rows=parse(data)
        header=bytearray(data[:base]);final.write(header)
        for start,size,pid,table,typ in rows:
            final.write(bytes(-final.tell()%16))
            p=final.tell()
            buf=data[start:start+size]
            if pid==290:buf=atlas(buf)
            struct.pack_into('<QI',header,table+8,p-base,len(buf))
            final.write(buf)
        struct.pack_into('>Q',header,24,final.tell())
        final.seek(0);final.write(header)
def verify(dst):
    with src.open('rb') as f,dst.open('rb')as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)as a,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ)as b:
        oa,old=parse(a);ob,new=parse(b)
        assert oa==ob and len(old)==len(new)==6480
        for (i,n,k,p,t),(j,m,l,q,h) in zip(old,new):
            assert (k,p,t)==(l,q,h) and j%16==0
            if k!=290:assert a[i:i+n]==b[j:j+m];continue
            assert t==28 and b[j:j+m]==atlas(a[i:i+n])
            rows=[b[j+108+z*131072:j+108+(z+1)*131072] for z in range(4)]
            pics=list(map(decode,rows))
            for img in pics[1:]:
                assert img.crop((1000,0,1232,64)).tobytes()==pics[0].crop((1000,0,1232,64)).tobytes()
            preview=Image.new('RGB',(1332,392),'#161a22')
            for r,img in enumerate(pics):
                strip=Image.new('L',(2048,64));strip.paste(img, (110,0));strip.paste(img,(-1938,0))
                strip=strip.resize((1300,64),Image.Resampling.LANCZOS)
                preview.paste('#fff6ea',(16,28+r*96,1316,92+r*96),strip)
                ImageDraw.Draw(preview).text((24,10+r*96),['ES / FR / IT','EN / PL','PT-BR','DE'][r],fill='#e8bc64',font_size=16)
            preview.save(wd/'compass-7.png')
    print('6480 objects, compass OK',digest(dst))
if __name__=='__main__':
    if not out.exists():build()
    verify(out)
