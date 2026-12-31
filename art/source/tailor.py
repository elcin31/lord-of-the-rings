"""Original 64px Classic designs. All decorations are authored on named faces.
The player atlas contains only the two standard UV sets, never NPC swatches.
"""
from PIL import Image
from dataclasses import dataclass

# x,y of each unfolded box, w,h,d (in texels).
CUT = {
    'head': ((0,0),(32,0),8,8,8), 'coat': ((16,16),(16,32),8,12,4),
    'right_arm': ((40,16),(40,32),4,12,4), 'left_arm': ((32,48),(48,48),4,12,4),
    'right_leg': ((0,16),(0,32),4,12,4), 'left_leg': ((16,48),(0,48),4,12,4)
}

@dataclass(frozen=True)
class Costume:
    ru:str
    en:str
    skin:str
    hair:str
    eye:str
    coat:str
    sleeve:str
    lining:str
    trim:str
    trousers:str
    boots:str
    fringe:str
    hem:str

CAST = {
    'gardener':Costume('Садовница','Gardener','f0b37c','77391d','527842','406047','e2c491','859044','f6b449','684331','79412a','23212134','frond'),
    'baker':Costume('Пекарь','Baker','dfa173','a05428','65442d','922f30','dbb185','edd9b2','f6bd61','554039','5d3529','43222223','bread'),
    'miller':Costume('Мельничиха','Miller','c78459','41202a','397d78','235968','99b4ac','428c8c','ffd483','374454','6a3821','33321024','wheel'),
    'host':Costume('Трактирщик','Innkeeper','e7a572','75341b','75502b','83344b','f2ce90','a26332','ffd077','44322f','4f2c1f','32211223','ale'),
    'watch':Costume('Дозорный','Watchman','d79765','392222','55768e','34455b','77818a','4c6754','c8d6dd','453833','452821','32211223','tower'),
    'smith':Costume('Кузнец','Smith','aa6748','342021','a75e21','523739','5e5552','98502d','ef9854','423d43','452a24','31122112','iron'),
    'merchant':Costume('Торговка','Merchant','bb7551','291d29','477568','672945','a24e66','8f4164','f3bf64','362741','5e322c','43111234','coin'),
    'hobbit':Costume('Хоббит с холмов','Hill hobbit','fac18b','8e4021','6e7c39','793b20','edd3ae','52622c','fbc35e','583a2b','8c4a2d','34231323','hill'),
    'elf':Costume('Вышивальщица долины','Vale embroiderer','ffd1ad','d2c2b6','317675','164b40','265648','d5c7ac','e6b964','1d403b','75472c','42102334','vine'),
    'dwarf':Costume('Гном-литейщик','Dwarven founder','dc8557','b24b18','774625','44434a','555860','7c3821','efaf49','4b4243','583520','32112223','rune'),
    'gondor':Costume('Страж Гондора','Gondor guard','efb488','402622','3b6780','1f3866','81899a','293c60','d4e0ea','343946','525968','33211323','tree'),
    'mage':Costume('Седой звездочёт','Grey stargazer','dda377','cbc3bf','55778a','494353','554d5c','383546','c5aaa0','554f60','493330','42100233','star'),
    'orc':Costume('Орк с перевала','Pass orc','95934e','2c2223','ffb51f','66312a','67534c','8d3428','c68750','4b3737','573626','21011024','scar')
}

def rgb(h):return tuple(bytes.fromhex(h))
def mix(a,b,t):return tuple(round(i+(j-i)*t) for i,j in zip(a,b))
def ramp(h):
    c=rgb(h)
    dark=tuple(int(a*b) for a,b in zip(c,(.36,.27,.39)))
    return [dark,mix(c,dark,.68),mix(c,dark,.37),mix(c,dark,.16),c,
            mix(c,(255,233,199),.26),mix(c,(255,248,225),.59),(255,246,214)]

def colors(c):
    return {k:ramp(h) for k,h in dict(s=c.skin,h=c.hair,e=c.eye,a=c.coat,w=c.sleeve,
        v=c.lining,g=c.trim,p=c.trousers,b=c.boots,l='84482b',m='8e93a3',t='c5b298',
        i='39303b',n='e6d9bb',r='a24334',f='587a41',o='b96a31',u='62acac').items()}

def faces(part,layer):
    base,over,w,h,d=CUT[part]
    x,y=(base,over)[layer]
    return dict(front=(x+d,y+d,w,h),back=(x+2*d+w,y+d,w,h),
                right=(x,y+d,d,h),left=(x+d+w,y+d,d,h),
                top=(x+d,y,w,d),bottom=(x+d+w,y,w,d))

# Woven motifs. Lower-case denotes cloth or timber, upper-case means polished edge.
# The designs run from collar to hem. Periods are open panels showing the base.
FRONTS={
'frond':"""vvv..vvv vvGnnGvv vGlaalGv .l.aa.l. l..G..l. .f.ag.l. fGf...l. ..f...L. bLLGGLbb l..ll.Ll Llg.aa.. llb.aa.v""",
'bread':"""aa.nnaa. aGn..nGa .n.aa.n. .n.aa.n. .nnnnnn. .nNNNNn. .nnnnnn. lLnnnnLl bbbGGbbb .nGnnGn. .nnnttn. .TnnnnT.""",
'wheel':"""vv.nn.vv vGv..vGv .vvGGvv. ..vvvv.. ...va..L .g.a..L. ..Ga.L.. ...aL... bbLggLLb l..GG..l lG.aa.G. .v.aa.v.""",
'ale':"""aa.nn.aa .aGnnGa. .aannaa. .a.naa.. .a.G.a.. .a...a.. .a.G.a.. .a...a.. LlLGGllL bbbllbbb na....an .aa..aa.""",
'tower':"""vv....vv vvgMMgvv vvvLLvv. v.G..Ll. .A..L.a. .a.L..a. .aL.G.a. .L....a. llLGGlll BBBllBBB vl.aa.l. v..aa..v""",
'iron':"""mL....Lm .l....l. .l....l. .llllll. .LllllL. .l.ii.l. .l.Mm.l. .l....l. BllGGllB bbbllbbb .lGG.lL. .Lll.ll.""",
'coin':"""vv.nn.vv .vvGGvv. G.vGGv.G .G.vv.G. .a.Gg.a. .a.gG.a. .a.gg.a. .a....a. llLGGlll bbbllbbb .gGaa.G. g..gg..g""",
'hill':"""vvvvvvvv vvGnnGvv vGlaalGv v.ln.l.v .a.G.a.. .a.l.a.. .a.G.a.. .a.l.a.. llLGGlll bbbllbbb .a.G.a.. .al..la.""",
'vine':"""vv.nn.vv GvGnnGvG .GagGaG. g.GggG.g Gg.aa.gG .gGaaGg. g..ag..g ..gg..Lg lLLGGlll bbblLbbb g.agnag. Ggaa.agG""",
'rune':"""mMh..hMm MMMhhMMM GmHhhHmG b.hHHh.b mGHhhHGm M.hHHh.M lgHhhHgl .g.GG.g. lLLGGLLl bbbllbbb m.l..l.m GgmllmgG""",
'tree':"""MMnnnnMM mGa..aGm .a.GG.a. g.GggG.g .G.gg.G. .ggGGgg. .a.gg.a. .aGggGa. LlLGGllL bbbllbbb g.aa.a.g G.aa.a.G""",
'star':"""vvHHHHvv v.hHHh.v v.HhhH.v .vHhhHv. .g.hh.g. .a.hh.L. .a..aL.. .a.gL.a. lllGGlll bbbllbbb a.G..G.a .g.aa.g.""",
'scar':"""ttb..Lmt t.l.LmMM .l.Lm..m ..Ll..m. .Lm.l... Lm...l.m m...r.l. .a.rr..L bLmlGllb llbLlbbl ..r.Rr.a .rR.ra.."""
}
BACKS={
'frond':"""vvvvvvvv VvvvvvvV .VvvvvV. ..VvvV.. l..VV..l .l....l. ..l..l.. ...ll... bblGGlbb f.LllL.f .f.aa.f. ff....ff""",
'bread':"""aaannaaa .nnnnnn. nn....nn .n....n. ..n..n.. ...nn... ..n..n.. .n....n. nnnNNnnn ...nn... ..n..n.. .n....n.""",
'wheel':"""vvvhhvvv vvHhhHvv .VvhHvv. ..VhhV.. ...GG... ...hH... ....h... .a....a. llLggLll bbbllbbb a..vv..a .vG..Gv.""",
'ale':"""aannnnaa aAannAaA .aa..aa. .a....a. .a.G..a. .a....a. .a....a. .a....a. lLLggLLl bbbllbbb .v....v. .V....V.""",
'tower':"""vvvvvvvv VvvvvvvV vVvvvvVv .vVvvVv. .v.VV.v. .v....v. .v.GG.v. .v.GG.v. .v....v. .v....v. .v.vv.v. .v.vv.v.""",
'iron':"""l......l .l....l. ..l..l.. ...ll... ...lL... ..l..l.. .l....l. l......l lllGGlll bbbllbbb .a....a. a......a""",
'coin':"""vvvvvvvv GvvhhvvG .VhHHhV. ..vhhv.. .v.GG.v. .v.hH.v. .v..h.v. .v....v. .v....v. .v..v.v. .v.v..v. .v.v..v.""",
'hill':"""vvvvvvvv VVvvvvVV vvVvvVvv v.vVVv.v VvvvvvvV vVvvvvVv v.VvvV.v v..VV..v v.v..v.v v.v..v.v v.v..v.v v..vv..v""",
'vine':"""hhHhhHhh hHHhhHHh hHhGGhHh vhHhhHhv v.hHHh.v v.hhhH.v v..hh..v v...H..v v.v..v.v v.v..v.v v..vv..v v.v..v.v""",
'rune':"""hHhhhhHh mhhHHhhm m.hhhh.m M..hH..M g..HH..g ...hH... .m.GG.m. .m.hH.m. lLLhhLLl bbb..bbb m..ll..m Gg.mM.gG""",
'tree':"""MMnnnnMM .GGggGG. .g....g. .g....g. .g....g. .g.aa.g. .g.aa.g. .g....g. lllGGlll bbbllbbb g..aa..g g..aa..g""",
'star':"""vvhhhhvv vHhHHhHv vvhhhhvv Vv.hH.vV vV.hh.Vv vvVhhVvv v.vVVv.v vVvvvvVv v.VvvV.v v..VV..v v.v..v.v v.v..v.v""",
'scar':"""tthHHhtt Tt.hH.tt .l.hh.L. ..lGGm.. ..Lhhl.. .Ll..ll. Lm....l. m..r...L bllmLLlb llbblbbl .rR..r.. r.rR.r.r"""
}

# Side locks, shaved areas, plaits and several alternating curl rhythms.
LONG={'miller','elf','merchant','mage','orc','dwarf'}
MAIL={'gondor','watch','orc','dwarf'}
BEARDS={'watch','host','smith','dwarf','gondor','mage'}
CLOAK={'hobbit','mage','elf','watch','merchant'}
FOLD=[2,4,3,2,4,5,3,1]
CURLS=('42531423','35142531','12435142','31425341','45313254','24152431','35124315','21433241')

class Painter:
    def __init__(self,key):
        self.key=key
        self.k=list(CAST).index(key)
        self.c=CAST[key]
        self.pal=colors(self.c)
        # Dark curls catch a warm glint without turning into silver flecks.
        if key not in ('mage','elf'):
            base=self.pal['h'][4]
            for i,t in enumerate((.13,.31,.48),5):
                self.pal['h'][i]=mix(base,(247,171,93),t)
        self.out=Image.new('RGBA',(64,64))
    def pigment(self,s,q):
        return self.pal[s.lower()][max(0,min(7,q+2*s.isupper()))]+(255,)
    def hair(self,face,x,y):
        key,k=self.key,self.k
        if key in LONG:
            return [2,4,3,5,3,1,3,4][(x+k+y//4)%8]+(y==2)-(y>5)
        if key=='smith':return (x+2*y)%3+1
        return int(CURLS[(y+k)%8][(x+2*k)%8])-(y>5)
    def head(self,f,x,y):
        key,k=self.key,self.k
        q=self.hair(f,x,y)
        base=('h',q)
        extra=None
        if f in ('top','bottom'):
            if f=='bottom':
                base=('s',2) if 1<x<6 and y>=4 else ('h',1)
                if (y<2 and (key in LONG or x in (0,1,6,7))) or (key in BEARDS and y>5):extra=('h',1+x%3)
            else:
                extra=('h',q+1) if (x+y*3+k)%7 not in (0,2) else None
                if key in ('watch','baker','miller','merchant'):
                    extra=({'watch':'m','baker':'n','miller':'v','merchant':'v'}[key],2+(x+y+k)%4)
                    if key=='watch' and x in (3,4):extra=('g',4)
            return base,extra
        if f=='front':
            fringe=int(self.c.fringe[x])
            base=('s',4-(x in (0,7))-(y==7)-(y<=fringe))
            if y<fringe:base=('h',max(1,q-1))
            if y<fringe and ((x+y+k)%5 or y==fringe-1):extra=('h',q+1)
            if x in (0,7) and y in (3,4,5) and (key in LONG or x==7 and k%2):
                extra=('h',q+1)
            if y==3 and x in (1,2,5,6):
                base=('h',1 if key!='mage' else 3)
                if key in ['watch','gondor','orc','dwarf','mage','smith']:extra=('h',2 if x in (2,5) else 3)
            if y==4 and x in (1,2,5,6):
                base=('e',4 if key not in ('orc','mage') else 5) if x in (2,5) else ('n',6)
                if key=='orc':base=('e',5) if x==2 else ('i',0) if x==1 else ('m',5)
            if y==5:
                if x in (3,4):base=('s',5 if x==3 else 3)
                if x in (1,6) and key in ('gardener','hobbit','baker','merchant','miller'):
                    base=('r',4) if x==1 else ('s',2)
            if y==6 and x in (3,4):base=('r',2) if key in ('elf','merchant','miller') else ('s',1)
            if y==6 and x==2 and key in ('host','baker','gardener'):base=('s',2)
            if key in BEARDS:
                if y==7 or y>=5 and x in (0,7) or y==6 and x in (1,2,5,6):
                    base=('h',1)
                    extra=('h',2+(x+y)%3)
                if key in ('dwarf','mage') and y==5 and x not in (3,4):extra=('H',1+(x%2))
            if key=='orc':
                if (x,y) in ((6,1),(5,2),(5,3),(4,5),(3,6)):extra=('r',2)
                if y==6 and x in (1,6):extra=('n',5)
                if y==7:base=('s',2)
            if key=='elf' and y==2 and x in (3,4):extra=('g',5)
            if key=='smith' and (x,y) in [(1,2),(2,3),(2,5)]:extra=('r',2)
        elif f=='back':
            if (x+y+k)%4 or y==0:extra=('h',q+1)
            if key not in LONG and y>=6 and (x+k)%3:
                base=('s',1)
                extra=None if y==7 else ('h',1)
            if key in LONG and abs(x-3.5)==abs(y-5)+.5 and y<=5:
                extra=('H',3-y%2)
            if key in LONG and x in (3,4) and y==5:extra=('g',6 if x==3 else 3)
            if key in ('orc','dwarf') and y>=6 and 2<=x<=5:extra=('h',3+(x+y)%2)
        else:
            t=x if f=='right' else 7-x
            if (x+2*y+k)%5 or y==0:extra=('h',q+1)
            if y>=3 and t>=6:
                base=('s',3-(y==7))
                extra=('h',q) if y<5 or (key in BEARDS and t==7) else None
            if t in (4,5) and 4<=y<=5:
                base=('s',3);extra=('s',5 if y==4 else 2)
            if key in ('elf','orc') and (t,y) in ((2,3),(3,4),(4,4),(5,4)):extra=('s',5 if t%2 else 3)
            if (key in ('merchant','miller','orc','dwarf') or key=='elf' and f=='left') and t==4 and y==6:extra=('g',5)
            if key=='dwarf' and 2<=t<4 and y in (5,6,7):extra=('h' if y!=6 else 'g',4)
        if key in ('baker','watch','merchant','miller'):
            if y<=1:
                extra=({'watch':'m','baker':'n','miller':'v','merchant':'v'}[key],(3 if y else 2)+(x+k)%3)
            if y==2 and (f!='front' or key in ('baker','watch','merchant')):
                extra=('g' if key!='baker' else 'w',4 if x%3 else 3)
            if f=='front' and key=='watch' and x in (3,4) and y<=2:extra=('m' if y==0 else 'g',6-y)
            if f=='front' and key=='merchant' and x==5 and y in (1,2):extra=('u',5)
            if f!='front' and key=='watch' and x in (0,1,6,7) and y<5:extra=('m',4-x%2)
        return base,extra
    def jacket(self,f,x,y):
        key,c,k=self.key,self.c,self.k
        if f in ('top','bottom'):
            return ('a',2+x%3), ('v' if f=='top' else 'b',3) if y in (0,3) or x in (0,7) else None
        side=f in ('right','left')
        base=('a',max(1,FOLD[x]-int(y in (0,7,9))))
        if key in MAIL and side:base=('m',1+(x+y)%2)
        if y in (8,9):base=('b',2+x%2)
        if side:
            ov=None
            if y<3:ov=('v' if key not in MAIL else 'm',FOLD[x]+(y==0))
            if y in (8,9):ov=('l',4-(y==9)-x%2)
            if x==(0 if f=='right' else 3) and key in CLOAK:ov=('v',3)
            if y in (7,8,9,10) and f==('left' if k%2 else 'right') and x in (1,2):
                ov=('g',5) if y==8 and x==1 else ('l',4-(y==10))
            if y==11 and key in ('elf','watch','mage','gondor'):ov=('g',3)
            return base,ov
        symbol=(FRONTS if f=='front' else BACKS)[c.hem].split()[y][x]
        if f=='front' and y<3 and 2<=x<=5:base=('n' if key not in MAIL else 'i',3)
        if f=='back' and key in CLOAK:base=('v',max(1,FOLD[x]-1))
        if key=='dwarf' and f=='front' and x in (2,5) and 2<=y<=7:base=('h',3)
        if symbol=='.':return base,None
        if symbol=='g':q=4-(x+y)%2
        elif symbol=='m':q=3+(x+y)%2
        else:q=2+int(FOLD[x]>=3)+((x+y+k)%3==1)
        if y in (0,9):q-=1
        return base,(symbol,q)
    def sleeve(self,f,x,y,left):
        key,k=self.key,self.k
        side=(f=='left' if left else f=='right')
        metal=key in MAIL and (key!='orc' or left)
        if f in ('top','bottom'):
            if f=='top':
                m='m' if metal else 'v' if key in CLOAK else 'w'
                return ('a',2),(m,3+(x+y)%3) if y!=2 or x else None
            return ('b' if key in MAIL or key=='smith' else 's',2+x%2),('b',2) if x==int(left)*3 and y<3 else None
        q=FOLD[x]-(f=='back')-(y in (4,7,10))
        base=('w',max(1,q))
        if key in MAIL:base=('m',1+((x+y)%2)) if y<10 else ('b',3)
        elif y>=9:base=('s',3+int(x in (1,2))-(y==11))
        if key=='orc' and not left:base=('s',q)
        ov=None
        if metal:
            if y<=3:ov=('m',([2,4,5,3][x]+(y==0)-(y==3)))
            if y==3 and side:ov=('g',4+x%2)
            if y==4 and x in (0,3):ov=('m',1)
            if 7<=y<=9:ov=('m',2+(x+y)%3)
            if y in (6,10):ov=('g' if key=='dwarf' else 'b',3+left)
            if y==8 and side and x==int(left)+1:ov=('g',6)
        elif key in CLOAK or key=='miller':
            length=3+int(side)+int(f=='back')-int(left and key!='hobbit')
            if y<length:ov=('v',FOLD[x]-(y==length-1))
            if key in ('merchant','elf','mage') and y==length-1 and x!=2:ov=('g',3+side)
            if key=='elf' and (x+y+left)%4==0 and 3<=y<7:ov=('g',4)
        else:
            if y in (0,1,2) and (side or x!=2):ov=('a' if key in ('gardener','host') else 'w',FOLD[x])
            if key=='smith' and left and y<=3:ov=('m',2+(x+y)%3)
            if key=='orc' and y<3:ov=('t',2+(x+y)%3)
        if not metal:
            cuff=7-(not left and key in ('baker','gardener','smith'))
            if cuff<=y<=cuff+1:ov=('w' if key not in ('elf','merchant','smith','orc') else 'l',5-(y-cuff)-x%2)
            if y==cuff+2 and key in ('mage','miller','merchant','elf','orc'):ov=('g',3+x%2)
            if key in ('smith','orc','gardener','merchant') and left==(key in ('gardener','merchant')) and y>=9:
                ov=('b',FOLD[x]) if y<11 or x==3 else None
            if key in ('elf','mage') and f in ('front','back') and y==6 and x in (1,2):ov=('g',3+x%2)
        if side and x==1 and y==1:ov=('g',5) if left else ('v',2)
        if (f,x,y)==('front',int(left)*3,8):ov=('g',4 if left else 3)
        if f=='front' and left and x==2 and y==7:ov=('g',5)
        return base,ov
    def leg(self,f,x,y,left):
        key,k=self.key,self.k
        bare=key in ('gardener','hobbit','host','baker','miller')
        plated=key in ('watch','dwarf','gondor')
        boot=9 if bare else 6
        if f in ('top','bottom'):
            if f=='top':return ('p',2),('a',2+x%2) if y in (0,3) else None
            return ('s' if bare else 'b',2 if y<3 else 1), ('s' if bare else 'b',3) if y==3 and x<3 else None
        side=(f=='left' if left else f=='right')
        q=[2,4,3,2][x]-(y in (1,6,11))
        base=('p',q)
        outer=None
        if y>=boot:
            base=('s' if bare else 'b',q+int(bare))
            if plated and y<10:base=('m',q)
        if y in (boot-1,boot):
            outer=('w' if bare else 'm' if plated else 'b',4-(y==boot)+x%2)
        if y==boot+1 and side and x in (1,2):outer=('g',4+int(left))
        if not bare and y in (8,10):outer=('m' if plated else 'b',FOLD[x])
        if y==11 and f=='front' and bare:outer=('s',4) if x%2==left else None
        if not bare and y==11 and x in (0,3):outer=('b',1)
        if y==0 and (side or f=='back'):outer=('a',2)
        if side and y<4 and key not in ('hobbit','host'):outer=('a',FOLD[x])
        if side and left==k%2 and 1<=y<=3 and x<3:
            outer=('l',3-(y==3)) if (x,y)!=(1,2) else ('g',4)
        if f=='front' and x==(3 if left else 0) and y==boot:outer=('b',4 if left else 3)
        if f not in ('front','back'):return base,outer
        # Coordinates across the pair, indexed as seen from the relevant face.
        u=x+(4 if left==(f=='front') else 0)
        edge=min(u,7-u)
        if f=='back' and key in CLOAK:
            drop={'elf':7,'hobbit':6,'mage':8,'watch':3,'merchant':4}[key]+edge//2
            if y<drop:
                base=('v',FOLD[u]-1)
                outer=('v',FOLD[u]) if (x+y)%5!=1 else None
                if y==drop-1 or (y==drop-3 and u in (1,6)):outer=('g' if key!='elf' else 'n',4)
        if f=='front':
            if key in ('baker','smith','host','dwarf','gardener') and edge>0:
                bottom=dict(baker=4,smith=6,host=2,dwarf=4,gardener=3)[key]
                if y<bottom:
                    outer=({'baker':'n','host':'a','gardener':'v'}.get(key,'l'),FOLD[u])
                    if y==bottom-1:outer=('g' if key=='dwarf' else 'w',3)
                    if key in ('smith','dwarf') and y in (1,2) and u in (2,5):outer=('m',4+y%2)
            if key in {'elf','mage','gondor','merchant','watch','miller'}:
                limit={'elf':7,'mage':8,'gondor':5,'merchant':5,'watch':3,'miller':4}[key]
                if y<limit and (edge<3 or y<2):
                    base=('a',FOLD[u]-1)
                    outer=('g',4) if edge==2 or y==limit-1 else ('a',FOLD[u])
                    if y==limit-3 and edge==1:outer=('g',5)
            if key=='orc' and y<[1,3,5,2,4,6,3,2][u]:outer=('v',FOLD[u])
            if key=='hobbit' and (y==0 or edge==0 and y<3):outer=('a',FOLD[u])
            if y==5 and x==1+int(left) and key not in ('mage','elf'):outer=('p',5)
        return base,outer
    def create(self):
        for part in CUT:
            for layer in (0,1):
                for f,(u,v,w,h) in faces(part,layer).items():
                    for x in range(w):
                        for y in range(h):
                            if part=='head':layers=self.head(f,x,y)
                            elif part=='coat':layers=self.jacket(f,x,y)
                            elif 'arm' in part:layers=self.sleeve(f,x,y,part.startswith('left'))
                            else:layers=self.leg(f,x,y,part.startswith('left'))
                            if layers[layer]:
                                self.out.putpixel((u+x,v+y),self.pigment(*layers[layer]))
        return self.out

if __name__=='__main__':
    from pathlib import Path
    import sys
    sys.path.insert(0,'src')
    from content import SK,dump,manifests,archive,tree,BASE
    manifests()
    skins=[]
    for key,c in CAST.items():
        Painter(key).create().save(SK/(key+'.png'))
        skins.append(dict(localization_name=key,geometry='geometry.humanoid.custom',texture=key+'.png',type='free'))
    dump(SK/'skins.json',dict(serialize_name='ME3A',localization_name='ME3A',skins=skins))
    for lang in ('ru','en'):
        title='Путники Эриадора' if lang=='ru' else 'Travellers of Eriador'
        (SK/'texts'/('ru_RU.lang' if lang=='ru' else 'en_US.lang')).write_text('skinpack.ME3A='+title+'\n'+
            ''.join(f'skin.ME3A.{key}={getattr(c,lang)}\n' for key,c in CAST.items()))
    if '--pack' in sys.argv:
        Path('dist').mkdir(exist_ok=True)
        archive(Path('dist')/(BASE+'-Skins.mcpack'),tree(SK))
