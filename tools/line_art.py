# 箱のホーム（boxhome.css）用の線画。黒ペン1本＋白い紙＋差し色だけ、が決まり（影・テープ・ざらざら・木目は使わない）。
# 位置と大きさは元の絵とそろえてある（押す所がずれないように）。 python3 tools/line_art.py
import io,math,os,random
from playwright.sync_api import sync_playwright
from PIL import Image
R=os.path.join(os.path.dirname(__file__),'..','img','box','')
INK,PAPER,RED,BLUE,YEL,KRAFT='#25211c','#fffdf8','#d8402f','#2f62b5','#f6cf4b','#d9bd94'
random.seed(8)
j=lambda n=2.2:random.uniform(-n,n)
def curve(P,close=False):
  n=len(P);g=(lambda i:P[i%n]) if close else (lambda i:P[max(0,min(n-1,i))])
  d=f'M{P[0][0]:.1f} {P[0][1]:.1f}'
  for i in range(n if close else n-1):
    a,b,c,e=g(i-1),g(i),g(i+1),g(i+2)
    d+=f'C{b[0]+(c[0]-a[0])/6:.1f} {b[1]+(c[1]-a[1])/6:.1f} {c[0]-(e[0]-b[0])/6:.1f} {c[1]-(e[1]-b[1])/6:.1f} {c[0]:.1f} {c[1]:.1f}'
  return d+('Z' if close else '')
def sh(d,fill=PAPER,spot=None,sw=7,off=9):
  """形ひとつ：白い紙→すこしずれた色→ペンの線"""
  return (f'<path d="{d}" fill="{PAPER if spot else fill}"/>'+(f'<path d="{d}" fill="{spot}" transform="translate({off} {off})"/>' if spot else '')
    +(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>' if sw else ''))
def ln(P,sw=7,c=INK): return f'<path d="{curve(P)}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def rd(x,y,w,h,r=18):
  b=[j() for _ in range(4)]
  return (f'M{x+r} {y}Q{x+w/2} {y+b[0]:.1f} {x+w-r} {y}Q{x+w} {y} {x+w} {y+r}Q{x+w+b[1]:.1f} {y+h/2} {x+w} {y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}'
    f'Q{x+w/2} {y+h+b[2]:.1f} {x+r} {y+h}Q{x} {y+h} {x} {y+h-r}Q{x+b[3]:.1f} {y+h/2} {x} {y+r}Q{x} {y} {x+r} {y}Z')
def ci(x,y,r,ry=None):
  ry=ry or r;return curve([(x+r*math.cos(a)*(1+j(.008)),y+ry*math.sin(a)*(1+j(.008))) for a in [i/14*math.tau for i in range(14)]],True)
def slot(x,y,w,h): return f'<path d="{rd(x,y,w,h,min(14,h/2))}" fill="{INK}"/>'
def ticks(x,y,r,n,big):
  o=''
  for i in range(n):
    a=i/n*math.tau;q=r*(.80 if i%big==0 else .87)
    o+=ln([(x+r*.95*math.sin(a),y-r*.95*math.cos(a)),(x+q*math.sin(a),y-q*math.cos(a))],7 if i%big==0 else 4)
  return o
A={}
# ---- 工房：合成の機械 ----
b=''
for x in (170,730): b+=ln([(x,400),(x+j(),300),(x,232)],9)+sh(ci(x,195,38),spot=YEL)
b+=sh(rd(408,330,84,70,8))
b+=sh(curve([(410,335),(400,290),(352,235),(338,170),(366,95),(450,62),(534,95),(562,170),(548,235),(500,290),(490,335)]),spot=YEL)+ln([(428,330),(424,250),(405,205),(432,222),(450,196),(468,222),(495,205),(476,250),(472,330)],6)
for a,c in (((288,120),(248,104)),((280,190),(236,194)),((612,120),(652,104)),((620,190),(664,194))): b+=ln([a,c])
b+=sh('M838 420L868 398V1112L838 1146Z',KRAFT)+sh('M62 392L96 372H866L838 392Z',KRAFT)+sh(rd(60,392,780,756,20))
b+=ln([(62,872),(300,874),(600,870),(838,873)],5)
for x in (72,637): b+=sh(rd(x,464,194,116,16))+slot(x+22,504,150,34)
b+=sh(ci(450,585,150),sw=8)+ticks(450,585,150,24,2)
b+=sh(ci(347,796,58),spot=RED)+sh(ci(553,796,58),spot=BLUE)+sh(rd(420,780,60,32,14),spot=YEL,off=5)
b+=slot(262,912,376,120)+sh('M322 962H578L604 1112H296Z')+ln([(352,1010),(546,1010)],5)+ln([(346,1046),(500,1046)],5)
for x in (110,730): b+=sh(rd(x,1146,60,36,8),INK)
A['lab']=(900,1200,b)
def lever(down):
  y,x=(470,175) if down else (150,165)
  return sh(rd(72,392,166,226,20))+slot(136,414,38,182)+f'<path d="M155 505L{x} {y}" stroke="{INK}" stroke-width="34" stroke-linecap="round"/><path d="M155 505L{x} {y}" stroke="{PAPER}" stroke-width="20" stroke-linecap="round"/>'+sh(ci(x,y,66),spot=RED)
A['lev_up']=(310,700,lever(False));A['lev_dn']=(340,700,lever(True))
A['needle']=(151,600,f'<path d="M75 24L90 380H60Z" fill="{RED}" stroke="{RED}" stroke-width="10" stroke-linejoin="round"/><circle cx="75" cy="378" r="30" fill="{INK}"/>')
# ---- ゲームの台 ----
b=sh(rd(110,225,804,1255,14))+sh(rd(40,24,944,196,24),spot=None)+sh(rd(118,54,788,136,14),sw=5)
b+=sh(rd(150,268,724,520,26))+slot(190,304,644,448)
b+=sh('M96 806H928L972 1000H52Z',spot=KRAFT)+sh(rd(52,1000,920,40,10))
b+=ln([(298,930),(290,850)],16)+sh(ci(288,836,38),spot=RED)+sh(ci(300,936,52,16),INK)
for i,c in enumerate((RED,YEL,BLUE)): b+=sh(ci(560+i*92,866,29,24),spot=c,off=6)+sh(ci(546+i*98,944,31,26),spot=c,off=6)
b+=sh(rd(352,1096,320,300,20))+sh(rd(470,1136,84,130,16))+slot(504,1158,16,86)+slot(432,1316,160,44)
A['cab']=(1024,1536,b)
# ---- 保管庫の引き出し ----
A['crate_back']=(1430,770,sh('M96 20H1334L1410 274V740H20V274Z',KRAFT)+ln([(20,274),(715,270),(1410,274)],7)+ln([(96,20),(122,268)],5)+ln([(1334,20),(1308,268)],5))
A['crate_front']=(1430,770,sh('M34 276H500Q528 352 590 354H840Q902 352 930 276H1396Q1410 276 1410 290V726Q1410 742 1394 742H36Q20 742 20 726V290Q20 276 34 276Z'))
# ---- 出勤の打刻機（針の中心 335,212） ----
b=sh('M600 366L632 344V984L600 1008Z',KRAFT)+sh(rd(62,362,538,650,22))+sh(rd(136,42,398,322,60))+sh(ci(335,212,126),sw=8)+ticks(335,212,126,12,3)
b+=sh(rd(140,520,382,176,18))+slot(182,586,298,38)+sh('M226 440H436V604H226Z')+ln([(256,480),(400,480)],5)+ln([(256,520),(360,520)],5)
b+=ln([(150,820),(510,820)],5)+ln([(150,860),(510,860)],5)+ln([(150,900),(510,900)],5)
for x in (110,480): b+=sh(rd(x,1010,72,34,8),INK)
A['tc_rec']=(700,1064,b)
A['tc_h']=(109,320,f'<path d="M54 30V290" stroke="{INK}" stroke-width="46" stroke-linecap="round"/>')
A['tc_m']=(81,420,f'<path d="M40 24V388" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>')
# ---- キャラ誕生 ----
g=curve([(296,1090),(290,700),(292,380),(330,240),(512,170),(694,240),(732,380),(734,700),(728,1090)])
b=f'<path d="{g}" fill="{PAPER}" fill-opacity=".72" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'+ln([(350,880),(346,600),(350,410),(372,330)],12,'#cfc8ba')+ln([(352,960),(353,985)],12,'#cfc8ba')
b+=sh(rd(424,96,176,82,18),sw=9)+sh(ci(512,1092,238,34),KRAFT,sw=9)+sh(rd(252,1096,520,64,20),sw=9)+sh(rd(196,1160,632,268,28),sw=10)
b+=sh(ci(350,1294,58),sw=8)+ln([(350,1294),(376,1258)],9,RED)+slot(470,1254,280,22)+slot(470,1296,280,22)+slot(470,1338,180,22)
A['capsule']=(1024,1536,b)
A['lab_btn']=(420,398,sh(ci(210,262,184,112),sw=9)+sh(ci(210,226,184,112),sw=9)+f'<path d="M74 172V214Q92 292 210 294Q328 292 346 214V172Z" fill="{RED}" stroke="{INK}" stroke-width="9"/>'+sh(ci(210,168,136,84),RED,sw=9)+ln([(122,150),(146,118),(188,104)],10,PAPER))
b=sh(rd(24,30,1152,330,16),KRAFT)+sh(rd(12,290,1176,72,14))
for x in (192,400,600,792,984): b+=sh(ci(x,276,66,17),sw=5)
A['ui_shelf']=(1200,377,b)
# ---- 部品屋 ----
A['shop_shelf']=(1100,189,sh(rd(14,34,1072,64,14))+ln([(110,100),(110,160),(168,100)],7)+ln([(990,100),(990,160),(932,100)],7))
A['shop_tag']=(360,197,sh('M84 16H336Q350 16 350 30V166Q350 180 336 180H84L14 108V88Z',sw=6)+sh(ci(62,98,12),INK,sw=0))
A['shop_cushion']=(360,189,sh(ci(180,108,160,48),sw=6))
def merchant(eyes):
  # 頭巾と外とうはひと続き。顔は布で隠れて、目だけが見える
  b=sh(curve([(48,1210),(66,1010),(112,850),(176,740),(214,640),(206,480),(232,320),(290,190),(364,112),(450,84),(536,112),(610,190),(668,320),(694,480),(686,640),(724,740),(788,850),(834,1010),(852,1210)]),BLUE,sw=9)
  b+=f'<path d="{curve([(306,560),(286,450),(318,350),(384,296),(450,280),(516,296),(582,350),(614,450),(594,560),(450,600)],True)}" fill="{INK}"/>'
  for x in (392,508):
    if eyes=='open': b+=f'<path d="{ci(x,440,17,25)}" fill="{YEL}"/>'
    if eyes=='shut': b+=ln([(x-24,442),(x,449),(x+24,442)],10,YEL)
    if eyes=='grin': b+=ln([(x-26,454),(x,424),(x+26,454)],11,YEL)
  # 口元の布
  b+=sh(curve([(290,506),(370,528),(450,516),(530,528),(610,506),(640,640),(622,760),(540,838),(450,858),(360,838),(278,760),(260,640)],True),sw=9)
  b+=ln([(300,600),(400,642),(520,630),(600,590)],6)+ln([(290,690),(390,742),(500,738)],6)+ln([(420,800),(520,786),(600,730)],6)
  # ゴーグル
  b+=ln([(238,300),(330,232),(450,214),(570,232),(662,300)],28)
  for x in (376,524): b+=sh(ci(x,226,58),sw=9)+ln([(x-28,226),(x-14,200),(x+8,192)],8,'#cfc8ba')
  # 外とうの合わせと、ひだ
  b+=ln([(450,858),(444,1000),(452,1200)],7)+ln([(214,900),(186,1040),(178,1190)],6)+ln([(690,900),(716,1040),(722,1190)],6)
  b+=ln([(560,836),(566,900)],5)+f'<path d="{ci(566,932,30)}" fill="none" stroke="{INK}" stroke-width="24"/><path d="{ci(566,932,30)}" fill="none" stroke="{YEL}" stroke-width="12"/>'+ln([(566,966),(566,1062),(594,1062)],24)+ln([(566,966),(566,1062),(594,1062)],12,YEL)
  # 台と、手袋の手
  b+=sh(rd(20,1196,860,160,22),sw=9)+ln([(60,1250),(840,1250)],5)
  b+=sh(curve([(146,1060),(222,1040),(300,1078),(372,1100),(436,1104),(452,1126),(424,1144),(360,1146),(446,1158),(452,1184),(420,1200),(300,1206),(200,1200),(140,1150)],True),INK,sw=0)
  return b
for n,e in (('merchant','open'),('merchant_c','shut'),('merchant_g','grin')):
  random.seed(4);A[n]=(900,1380,merchant(e))
A['bell']=(420,349,sh(ci(210,58,26),spot=RED,off=5,sw=8)+ln([(210,84),(210,108)],12)+sh('M52 264Q58 110 210 106Q362 110 368 264Z',spot=YEL,sw=9)+sh(rd(28,264,364,52,20),sw=9))
def coin(): return sh(ci(50,50,42),YEL,sw=7)+ln([(50,30),(50,70)],9)
A['coin']=(100,100,coin())
if __name__=='__main__':
  with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page()
    for n,(w,h,body) in A.items():
      pg.set_viewport_size({'width':w,'height':h})
      pg.set_content(f'<style>*{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{body}</svg>')
      Image.open(io.BytesIO(pg.screenshot(omit_background=True))).save(R+n+'.webp',quality=90,method=6)
    br.close()
