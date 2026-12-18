from pathlib import Path
import collections as co,struct,json,heapq,itertools,hashlib
wd=Path(__file__).resolve().parent
langs=['es-419','pt-BR','fr','de','pl','it']
def key(text):
 h=14695981039346656037
 for ch in ' '.join(text.split()):h=((h^ord(ch))*1099511628211)&0xffffffffffffffff
 return h
def compress(lines,N):
 # La gramática se comparte entre los seis idiomas de destino.
 letters=sorted(set(''.join(lines)))
 code={c:i for i,c in enumerate(letters)}
 words=[[code[x] for x in s]for s in lines]
 stats=co.Counter()
 where=co.defaultdict(set)
 def adj(row,k,step,changed=None):
  for pair in zip(row,row[1:]):
   stats[pair]+=step
   if changed is not None:changed.add(pair)
   if step==1:where[pair].add(k)
   else:where[pair].discard(k)
 for k,r in enumerate(words):adj(r,k,1)
 queue=[(-n,p)for p,n in stats.items()]
 heapq.heapify(queue)
 merges=[]
 depth=[0]*len(letters)
 while len(merges)<N:
  neg,pair=heapq.heappop(queue)
  if stats[pair]!=-neg:continue
  if -neg<5:break
  left,right=pair
  symbol=len(depth)
  depth.append(max(depth[left],depth[right])+1)
  merges.append(pair)
  changed=set()
  for k in sorted(where[pair]):
   old=words[k]
   adj(old,k,-1,changed)
   new=[]
   for ch in old:
    if ch==right and new and new[-1]==left:new[-1]=symbol
    else:new.append(ch)
   words[k]=new
   adj(new,k,1,changed)
  for j in changed:
   if stats[j]>=5:heapq.heappush(queue,(-stats[j],j))
 weights=co.Counter(itertools.chain.from_iterable(words))
 q=[(n,(i,))for i,n in weights.items()]
 heapq.heapify(q)
 lengths=co.Counter()
 while len(q)>1:
  n,a=heapq.heappop(q);m,b=heapq.heappop(q)
  lengths.update(a+b);heapq.heappush(q,(n+m,a+b))
 ordered=sorted(weights,key=lambda i:(lengths[i],i))
 charset={};first=0;limits=[0];indices=[0]
 for width in range(1,max(lengths.values())+1):
  first*=2;indices.append(len(charset)-first)
  for item in ordered:
   if lengths[item]==width:
    charset[item]=format(first,'0%db'%width);first+=1
  limits.append(first)
 assert first==1<<width and width<=23 and max(depth)<26
 b=[];off=[];ptr=0
 for text,row in zip(lines,words):
  off.append(ptr | (len(text)<<20))
  assert ptr<1048576 and 0<len(text)<2048
  bits=''.join(charset[i]for i in row)
  b.append(bits);ptr+=len(bits)
 bits=''.join(b)+'0'*((-ptr)%8+32)
 data=int(bits,2).to_bytes(len(bits)//8,'big')
 print('alphabet',len(letters),'merges',len(merges),'depth',max(depth),'bits',ptr,'codewords',len(ordered),flush=True)
 return off,{'abc':('unit',list(map(ord,letters))),'tree':('unit',list(itertools.chain.from_iterable(merges))),'order':('unit',ordered),'limit':('word',limits),'index0':('int',indices),'stream':('byte',data)}
def catalog(items,n=1950):
 assert len(items)==607
 rows=sorted(items,key=lambda x:key(x['en']))
 assert len({key(x['en'])for x in rows})==len(rows)
 # Las cadenas idénticas se guardan una sola vez.
 texts={s:idx for idx,s in enumerate(dict.fromkeys(x[lang]for x in rows for lang in langs))}
 offsets,arr=compress(list(texts),n)
 def array(typ,nm,vals):
  return 'static const '+typ+' '+nm+'[]={\n'+',\n'.join(','.join(str(i)for i in vals[j:j+32])for j in range(0,len(vals),32))+'\n};\n'
 hdr=''.join(array(t,k,a) for k,(t,a) in arr.items())
 hdr+=array('Hash','keys',[str(key(x['en']))+'ULL' for x in rows])
 hdr+=array('word','locs',[offsets[texts[x[l]]]for x in rows for l in langs])
 hdr+='#define CANA_WRONG '+str(key('John 1:1-2'))+'ULL\n'
 print('catalog size',sum(len(v)*{'byte':1,'word':4,'int':4,'unit':2}[t] for t,v in arr.values())+len(rows)*32,flush=True)
 (wd/'catalog.h').write_text(hdr,'utf8')

def read_languages(directory=wd):
    """Join translations by stable ID, independently of file ordering."""
    ids = [f"JS{i:04d}" for i in range(1, 604)] + ["setting", "value", "cana", "general"]
    rows = {key: {"id": key} for key in ids}

    def unique(pairs):
        values = dict(pairs)
        if len(values) != len(pairs):
            raise ValueError("Duplicate translation ID")
        return values

    for lang in ["en", *langs]:
        path = directory / (lang + ".json")
        values = json.loads(path.read_text("utf8"), object_pairs_hook=unique)
        if values.keys() != rows.keys():
            raise ValueError(f"{lang} has missing or unexpected IDs: {values.keys() ^ rows.keys()}")
        for key, text in values.items():
            if not isinstance(text, str) or not text.strip() or len(text) >= 2048:
                raise ValueError(f"Invalid text at {lang}/{key}")
            if any(ord(c) > 0xffff or 0xd800 <= ord(c) <= 0xdfff or c == chr(0) for c in text):
                raise ValueError(f"Unsupported character at {lang}/{key}")
            rows[key][lang] = text
    if rows["JS0208"]["en"] != "John 1:1-2" or rows["cana"]["en"] != "John 2:1-2":
        raise ValueError("Preserve both English lookup keys for Cana")
    return list(rows.values())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    catalog(read_languages())
