/* Localización de la interfaz de CUSA55994. Las cadenas fuente no se modifican. */
typedef unsigned char byte;
typedef unsigned short unit;
typedef unsigned int word;
typedef struct { void *klass,*monitor; int len; unit c[]; } String;
typedef struct { void *klass,*monitor,*bounds; unsigned long long n; void *items[]; } Objects;
typedef unsigned long long Hash;
#include "catalog.h"
extern String *NewString(int);
extern String *ReadPref(String*,void*);
extern int WritePref(String*,String*,void*);
extern void SavePrefs(void*);
extern void *RuntimeType(void*);
extern Objects *FindObjects(void*,int,void*);
extern void Dirty(void*,void*);
typedef struct {float x, y, width, height;} Rect;
extern void *NavigationCanvas(void*);
extern unsigned char IsLive(void*,void*);
extern void SetCompassUV(void*,Rect,void*);

static String *copy(const unit *s, unsigned n) {
    String *v=NewString(n);
    if (v) for (unsigned i=0;i<n;i++) v->c[i]=s[i];
    return v;
}
static String *localeKey(void) {
    static const unit k[]=u"JesusSimulator.CUSA55994.TextLocale";
    return copy(k,sizeof(k)/2-1);
}

static const unit tags[7][7]={u"en",u"es-419",u"pt-BR",u"fr",u"de",u"pl",u"it"};
static const byte lens[7]={2,6,5,2,2,2,2};
static int language(void) {
    String *k=localeKey(), *v=k ? ReadPref(k,0) : 0;
    if(v) for(int i=0;i<7;i++) {
        if(v->len!=lens[i]) continue;
        int j=0;
        while(j<v->len && tags[i][j]==v->c[j])j++;
        if(j==v->len)return i;
    }
    return 1;
}
/* La textura contiene cuatro franjas. La posición horizontal pertenece a Unity. */
static float compassY(int lang) {
    if(lang==0||lang==5) return .25f;
    if(lang==2) return .50f;
    if(lang==4) return .75f;
    return 0.f;
}
static Rect compassRect(void *bar) {
    return *(const Rect*)((const byte*)bar+0xe0);
}
void panCompass(void *bar,Rect incoming,void *info) {
    Rect current=compassRect(bar);
    incoming.y=current.height==.25f?current.y:compassY(language());
    incoming.height=.25f;
    SetCompassUV(bar,incoming,info);
}
static void chooseCompass(int lang) {
    void *canvas=NavigationCanvas(0);
    if (!canvas || !IsLive(canvas,0)) return;
    void *refs=*(void **)((byte*)canvas+0x28);
    if (!refs) return;
    void *bar=*(void **)((byte*)refs+0x18);
    if (!bar || !IsLive(bar,0)) return;
    Rect pos=compassRect(bar);
    pos.y=compassY(lang);
    pos.height=.25f;
    SetCompassUV(bar,pos,0);
}
void changeLanguage(void *settings,int step) {
    int next=language()+step;
    if(next<0)next=6;
    else if(next>6)next=0;
    String *k=localeKey(),*v=copy(tags[next],lens[next]);
    if (!k || !v || !(WritePref(k,v,0)&255)) return;
    SavePrefs(0);
    chooseCompass(next);
    /* El Text del valor de cámara solo se usa para obtener el tipo de UI. */
    void *example=*(void **)((byte*)settings+0x58);
    if (!example) return;
    void *type=RuntimeType(example);
    if (!type) return;
    Objects *texts=FindObjects(type,0,0);
    if (!texts || texts->n>65535) return;
    for (unsigned i=0;i<texts->n;i++) if (texts->items[i]) Dirty(texts->items[i],0);
}

static int space(unit c){return c==' '||c=='\r'||c=='\n'||c=='\t'||c==160;}
static int findText(const unit *v,int n) {
    if(n<=0||n>2048)return -1;
    Hash h=14695981039346656037ULL;
    unsigned count=0,gap=0;
    for(int j=0;j<n;j++){
        if(space(v[j])) {gap=count!=0;continue;}
        if(gap){h=(h^32)*1099511628211ULL;gap=0;}
        h=(h^v[j])*1099511628211ULL;count++;
    }
    unsigned lo=0,hi=sizeof(keys)/sizeof(*keys);
    while(lo<hi){
        unsigned mid=(lo+hi)>>1;
        if(keys[mid]<h)lo=mid+1;else hi=mid;
    }
    return lo<sizeof(keys)/sizeof(*keys)&&keys[lo]==h?(int)lo:-1;
}
/* Descompresión bajo demanda. La pila solo contiene los símbolos de esta cadena. */
static int expand(unit *out,unsigned len,unsigned pos) {
    unsigned n=0,top=0;
    unit stack[28];
    while(n<len) {
        unsigned code=0;
        unsigned symbol;
        if(top)symbol=stack[--top];
        else {
            unsigned k=1;
            for(;k<sizeof(limit)/sizeof(*limit);k++){
                if(pos>=8*sizeof(stream))return 0;
                code=(code<<1)|((stream[pos>>3]>>(7-(pos&7)))&1);pos++;
                if(code<limit[k])break;
            }
            if(k==sizeof(limit)/sizeof(*limit) || code+index0[k]>=sizeof(order)/sizeof(*order))return 0;
            symbol=order[code+index0[k]];
        }
        while(symbol>=sizeof(abc)/sizeof(*abc)){
            unsigned p=2*(symbol-sizeof(abc)/sizeof(*abc));
            if(p+1>=sizeof(tree)/sizeof(*tree)||top>=28)return 0;
            stack[top++]=tree[p+1];
            symbol=tree[p];
        }
        out[n++]=abc[symbol];
    }
    return !top;
}
static int digit(unit c){return c>='0'&&c<='9';}
static int decoration(unit c){
    return space(c)||c=='*'||c=='"'||c==0x201c||c==0x201d||c=='('||c==')'||c=='['||c==']'||c==':'||c=='-'||c==0x2014||c==0x2022;
}
static String *localized(String *s, int allowMixed) {
    if(!s||s->len<=0||s->len>2048)return s;
    const unit *v=s->c;
    int n=s->len,l=0,r=n;
    int e=findText(v,n);
    if(e<0 && allowMixed){
        /* Adornos, etiquetas y contadores de objetivos. */
        while(l<r && decoration(v[l]))l++;
        if(l<r && v[l]=='<'){
            int j=l;while(j<r && v[j]!='>')j++;
            if(j<r)l=j+1;
        }
        while(r>l && (decoration(v[r-1])||digit(v[r-1])||v[r-1]=='/'))r--;
        if(r>l && v[r-1]=='>'){
            int j=r-1;while(j>l&&v[j]!='<')j--;
            if(j>l&&v[j+1]=='/')r=j;
        }
        if(l||r!=n)e=findText(v+l,r-l);
    }

    if(e<0)return s;
    int lang=language();
    if(!lang){
        if(keys[e]==CANA_WRONG)return copy(u"John 2:1-2",10);
        return s;
    }
    word entry=locs[e*6+lang-1],m=entry>>20;
    String *out=NewString(l+m+n-r);
    if(!out)return s;
    for(int i=0;i<l;i++)out->c[i]=v[i];
    if(!expand(out->c+l,m,entry&0xfffff))return s;
    for(int i=r;i<n;i++)out->c[l+m+i-r]=v[i];
    return out;
}
String *translate(String *s){return localized(s,1);}
