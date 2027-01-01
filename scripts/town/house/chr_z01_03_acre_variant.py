import numpy as np, matplotlib, textwrap; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
# ---- cotes prises sur les assets de l'auteur (document 69)
BAY=3.26; ARW,ARH=2.99,4.08; PILE=0.90; QUO=0.85
W=QUO+BAY+ARW+PILE            # 8.00
D=PILE+ARW+BAY                # 7.15
T=0.6; L1=4.10; L2=7.50; L3=10.90; PT=12.90
DX0=QUO; AX0=QUO+BAY          # door bay starts 0.85 ; arch starts 4.11
ACRE=False; ST='#d9c7a3'; WD='#8a5a2b'; OP='#3b3b3b'; CL='#f3ead7'; BL='#1565c0'
def dim(ax,p0,p1,txt,off=(0,0),fs=7):
    ax.annotate('',p0,p1,arrowprops=dict(arrowstyle='<->',lw=.6,color=BL)); ax.text((p0[0]+p1[0])/2+off[0],(p0[1]+p1[1])/2+off[1],txt,fontsize=fs,color=BL,ha='center',va='center',backgroundcolor='white')
def arch(ax,x0,w,h,z0=0,fc=OP):
    r=w/2; t=np.linspace(0,np.pi,24); ax.add_patch(Polygon(np.r_[[(x0,z0)],np.c_[x0+r+r*np.cos(t[::-1]),z0+h-r+r*np.sin(t[::-1])],[(x0+w,z0)]],fc=fc,ec='k',lw=.6))
def win(ax,x0,z0,w,h,sh=True):
    ax.add_patch(Rectangle((x0,z0),w,h,fc=OP,ec='k',lw=.6))
    if sh:
        for s in (-0.4,w): ax.add_patch(Rectangle((x0+s,z0),0.4,h,fc=WD,ec='k',lw=.4))
def body(ax,w,title,blind=False):
    if ACRE:
        ax.add_patch(Rectangle((0,0),w,L3+1.56,fc=ST,ec='k',lw=1)); ax.plot([0,w],[L3+0.35,L3+0.35],color='k',lw=.4)
        for cx in np.arange(0.55,w-0.3,1.15): ax.plot([cx-0.22,cx+0.22],[L3+0.95,L3+0.95],color='k',lw=2.2); ax.plot([cx,cx],[L3+0.62,L3+1.28],color='k',lw=2.2)
    else:
        ax.add_patch(Rectangle((0,0),w,L3+1.3,fc=ST,ec='k',lw=1)); n=int(round(w/1.2))
        for i in range(n):
            if i%2==0: ax.add_patch(Rectangle((i*w/n,L3+1.3),w/n,0.7,fc=ST,ec='k',lw=.8))
    for z in (L1,L2,L3): ax.plot([0,w],[z,z],color='#9c8a66',lw=.5,ls=':')
    ax.plot([-3.4,w+2.4],[0,0],'k',lw=1.2); ax.set_title(title,fontsize=9); ax.set_xlim(-4.2,w+3.6); ax.set_ylim(-1.4,16.2); ax.set_aspect('equal'); ax.axis('off')
    if blind: ax.text(w/2,6,'mur mitoyen aveugle\n(aucune ouverture,\naucun relief)',ha='center',va='center',fontsize=8,color='#6b5a3a')
def levels(ax,w):
    for z,t in ((0,'±0,00'),(L1,'+4,10'),(L2,'+7,50'),(L3,'+10,90 terrasse'),(L3+1.56,'+12,46 parapet à croix n° 11') if ACRE else (PT,'+12,90 merlons n° 61')): ax.text(w+0.25,z,t,fontsize=6.5,va='center',color=BL)
def pergola(ax,x0,x1):
    for x in (x0,x1): ax.add_patch(Rectangle((x-0.09,L3),0.18,4.0,fc=WD,ec='k',lw=.4))
    ax.add_patch(Rectangle((x0-0.3,L3+3.9),x1-x0+0.6,0.16,fc=WD,ec='k',lw=.4)); ax.plot(np.linspace(x0,x1,20),L3+3.85-0.25*np.sin(np.linspace(0,np.pi,20)),color='#b9a27a',lw=2)
def edic(ax,x0,w=2.4): ax.add_patch(Rectangle((x0,L3),w,3.2,fc=ST,ec='k',lw=.8)); ax.text(x0+w/2,L3+2.5,'édicule\n+14,10',fontsize=6,ha='center',va='center')
def loggia(ax,x0,z0):     # asset n° 71 : 2,90 de large, 5,44 de haut consoles comprises
    w=2.90
    for cx in (x0+0.25,x0+w-0.25): ax.add_patch(Polygon([(cx-0.12,z0),(cx+0.12,z0),(cx+0.12,z0-2.04)],fc=WD,ec='k',lw=.4)); ax.add_patch(Rectangle((cx-0.1,z0-2.04),0.2,2.04,fc='none',ec='none'))
    ax.add_patch(Rectangle((x0,z0),w,3.40,fc='#9a6a3a',ec='k',lw=.9)); ax.add_patch(Rectangle((x0,z0),w,1.0,fc='#7d5227',ec='k',lw=.5,hatch='xx'))
    for bx in (x0+0.25,x0+w/2+0.1): ax.add_patch(Rectangle((bx,z0+1.15),w/2-0.35,1.5,fc=OP,ec='k',lw=.5,hatch='++'))
    ax.add_patch(Rectangle((x0-0.1,z0+3.0),w+0.2,0.4,fc='#7d5227',ec='k',lw=.5))
def banner(ax,x,ztop):    # assets n° 74, 75, 78 : 1,30 × 3,42
    ax.plot([x-0.75,x+0.75],[ztop,ztop],color='k',lw=1.2); ax.add_patch(Polygon([(x-0.65,ztop),(x+0.65,ztop),(x+0.65,ztop-2.9),(x,ztop-3.42),(x-0.65,ztop-2.9)],fc='white',ec='k',lw=.5)); ax.plot([x,x],[ztop-0.5,ztop-2.5],color='#b22',lw=1.8); ax.plot([x-0.4,x+0.4],[ztop-1.2,ztop-1.2],color='#b22',lw=1.8)
def front(ax,title,corner=True):
    body(ax,W,title); arch(ax,DX0+BAY/2-0.6,1.2,2.6,z0=0.3,fc='#5a3b1e'); ax.add_patch(Rectangle((DX0+BAY/2-0.95,0),1.9,0.15,fc=ST,ec='k',lw=.5)); ax.add_patch(Rectangle((DX0+BAY/2-0.8,0.15),1.6,0.15,fc=ST,ec='k',lw=.5))
    arch(ax,AX0,ARW,ARH); ax.text(AX0+ARW/2,1.5,'arche n° 84\n2,99 × 4,28',fontsize=6,ha='center',color='white')
    if corner: ax.add_patch(Rectangle((AX0+ARW,0),PILE,ARH+0.3,fc='none',ec='#b22',lw=1.2,ls='--')); ax.text(W+0.15,2.0,'pile d\'angle 0,90\n2e arche sur\nle côté droit',fontsize=6,color='#b22',va='center')
    for x in (DX0,DX0+BAY): ax.plot([x,x],[0,L3],color='#b59f72',lw=.5,ls='--')
    bx=DX0+BAY/2-1.45                                            # balcon n° 6 : 2,90 de large, saillie 2,74
    ax.add_patch(Rectangle((bx,L1-0.2),2.90,0.2,fc=WD,ec='k',lw=.5)); ax.add_patch(Rectangle((bx,L1),2.90,1.1,fc='none',ec=WD,lw=1.2,hatch='|||'))
    for px in (bx,bx+2.78): ax.add_patch(Rectangle((px,L1),0.12,2.95,fc=WD,ec='k',lw=.4))
    arch(ax,DX0+BAY/2-0.55,1.1,2.4,z0=L1); ax.text(bx+1.45,L1+3.15,'balcon n° 6 : 2,90 × 2,95, saillie 2,74',fontsize=6,ha='center')
    win(ax,AX0+ARW/2-1.0,L1+0.5,2.0,2.58,sh=False); ax.text(AX0+ARW/2,L1+3.3,'fenêtre n° 91\n2,00 × 2,58',fontsize=6,ha='center')
    win(ax,DX0+BAY/2-0.64,L2+0.9,1.28,1.65,sh=False); ax.text(DX0+BAY/2,L2+2.8,'n° 98 : 1,28 × 1,65',fontsize=6,ha='center')
    if corner and not ACRE: ax.add_patch(Rectangle((W,L2),2.04,3.4,fc='#9a6a3a',ec='k',lw=.6,alpha=.6)); ax.text(W+1.02,L2+1.7,'loggia\ndu côté\ndroit,\nprofil',fontsize=5.5,va='center',ha='center')
    pergola(ax,1.5,6.5); levels(ax,W); dim(ax,(0,-0.9),(W,-0.9),'8,00'); dim(ax,(-1.4,0),(-1.4,L3+1.56 if ACRE else PT),'12,46' if ACRE else '12,90',off=(-0.6,0))
    ax.text(DX0+BAY/2,-0.35,'travée 3,26',fontsize=6,ha='center',color='#8a7a55')
def side_corner(ax,title):
    body(ax,D,title); arch(ax,PILE,ARW,ARH); ax.text(PILE+ARW/2,1.5,'2e arche n° 84\n2,99 × 4,28',fontsize=6,ha='center',color='white')
    ax.add_patch(Rectangle((0,0),PILE,ARH+0.3,fc='none',ec='#b22',lw=1.2,ls='--')); ax.text(-0.15,2.0,'pile\nd\'angle',fontsize=6,color='#b22',ha='right',va='center')
    ax.plot([0.45,0.45],[4.0,3.2],color='k',lw=1); ax.add_patch(Rectangle((0.15,2.5),0.6,0.7,fc='#3a2a1a',ec='k',lw=.5))
    ax.add_patch(Rectangle((-2.74,L1-0.2),2.74,3.15,fc='#b98b5e',ec='k',lw=.6,alpha=.5)); ax.text(-1.37,L1+1.4,'balcon de\nla façade\navant, profil',fontsize=5.5,ha='center',va='center')
    if ACRE:
        x0=D/2-2.485; t=np.linspace(0,np.pi,30); r=2.485; ax.add_patch(Polygon(np.r_[[(x0,L2+0.15)],np.c_[D/2+r*np.cos(t[::-1]),L2+0.75+2.3*np.sin(t[::-1])],[(x0+4.97,L2+0.15)]],fc='#2f2f2f',ec='k',lw=.8))
        ax.add_patch(Rectangle((x0+0.07,L2+0.15),4.83,1.57,fc='#d9d6cf',ec='k',lw=.6))
        for bx in np.arange(x0+0.35,x0+4.8,0.42): ax.add_patch(Rectangle((bx,L2+0.35),0.16,1.1,fc='#8f8c85',ec='k',lw=.3))
        ax.text(D/2,L2+2.3,'loggia en creux\narc n° 85 : 4,97 × 2,69\nbalustrade n° 12 : 4,83 × 1,57',fontsize=6,ha='center',color='white'); banner(ax,D/2,L2-0.15)
    else:
        lx=D/2-1.45; loggia(ax,lx,L2); ax.text(D/2,L2+0.5,'loggia n° 71 : 2,90 × 5,44, saillie 2,04',fontsize=6,ha='center',color='white'); banner(ax,(lx)/2,L3-0.2)
    edic(ax,D-T-2.4); pergola(ax,0.8,3.8); levels(ax,D); dim(ax,(0,-0.9),(D,-0.9),'7,15'); ax.text(0.0,-0.45,'angle',fontsize=6,ha='center'); ax.text(D+0.2,-0.4,'cour',fontsize=6)
RN,RH,RG=20,0.205,0.26; RUN=(RN-1)*RG       # 20 hauteurs de 0,205 = 4,10 ; 19 girons de 0,26 = 4,94
def rear(ax,title):
    body(ax,W,title); m=lambda x: W-x; pts=[(m(0.1),0)]
    for i in range(RN-1): pts+= [(m(0.1+i*RG),(i+1)*RH),(m(0.1+(i+1)*RG),(i+1)*RH)]
    pts+=[(m(0.1+RUN),L1),(m(0.1+RUN+1.2),L1),(m(0.1+RUN+1.2),0)]; ax.add_patch(Polygon(pts,fc='#cbb892',ec='k',lw=.7)); ax.text(m(3.4),0.7,'escalier maçonné\n20 hauteurs de 0,205,\ngirons de 0,26',fontsize=6,ha='center')
    arch(ax,m(7.3),0.9,2.2,fc='#5a3b1e'); arch(ax,m(0.1+RUN+1.1),1.0,2.2,z0=L1,fc='#5a3b1e'); win(ax,m(2.9),L2+0.9,1.28,1.65,sh=False)
    edic(ax,m(T+2.4)); levels(ax,W); dim(ax,(0,-0.9),(W,-0.9),'8,00'); ax.text(m(0.1+RUN+0.6),L1+2.5,'porte\nétage 1',fontsize=6,ha='center'); ax.text(m(6.85),2.5,'porte\ncour',fontsize=6,ha='center')
def blind(ax,title):
    g='gauche' in title; a_=g and 'ANGLE' in title; body(ax,D,title,blind=not a_)
    if a_: win(ax,D-3.4,L1+1.0,0.8,1.1,sh=False); win(ax,D-2.0,L2+1.2,0.6,0.9,sh=False); ax.text(D/2,2.4,'deux petites fenêtres à fleur de mur,\nsans volets ni appui saillant\n(cachées si une voisine se colle)',ha='center',va='center',fontsize=7,color='#6b5a3a')
    edic(ax,T if g else D-T-2.4); pergola(ax,D-3.8,D-0.8) if g else pergola(ax,0.8,3.8); levels(ax,D); dim(ax,(0,-0.9),(D,-0.9),'7,15')
    ax.text(-0.2,-0.4,'cour' if g else 'rue',fontsize=6,ha='right'); ax.text(D+0.2,-0.4,'rue' if g else 'cour',fontsize=6)
def plan(ax,title,lvl):
    ax.add_patch(Rectangle((0,0),W,D,fc=ST,ec='k',lw=1.2)); ax.add_patch(Rectangle((T,T),W-2*T,D-2*T,fc=CL,ec='k',lw=.6))
    ax.set_xlim(-2.4,W+3.2); ax.set_ylim(-4.2,D+2.6); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title,fontsize=9)
    ax.text(W/2,-3.9,'RUE 1 (façade avant)',ha='center',fontsize=7); ax.text(W/2,D+2.2,'COUR (façade arrière)',ha='center',fontsize=7)
    op=lambda x0,x1,side: ax.add_patch(Rectangle((x0,0 if side=='f' else D-T),x1-x0,T,fc='white',ec='k',lw=.6))
    ops=lambda y0,y1: ax.add_patch(Rectangle((W-T,y0),T,y1-y0,fc='white',ec='k',lw=.6))
    if lvl<3: ax.add_patch(Rectangle((T,D-T-2.4),2.4,2.4,fc='#e7dcc4',ec='k',lw=.5,ls='--')); ax.text(T+1.2,D-T-1.2,'escalier\nintérieur',fontsize=6,ha='center',va='center')
    if lvl==0:
        op(DX0+BAY/2-0.6,DX0+BAY/2+0.6,'f'); op(AX0,AX0+ARW,'f'); op(6.4,7.3,'r'); ops(PILE,PILE+ARW)
        ax.add_patch(Rectangle((W-PILE,0),PILE,PILE,fc='#b9a27a',ec='#b22',lw=1.4)); ax.text(W+0.15,0.3,'pile d\'angle\n0,90 × 0,90',fontsize=6,color='#b22',va='center'); ax.text(W+0.15,PILE+ARW/2,'2e arche\n2,99',fontsize=6,va='center'); ax.text(W+2.3,D/2+1.6,'RUE 2',fontsize=7,rotation=90,va='center')
        ax.text(DX0+BAY/2,-0.45,'porte 1,20',fontsize=6,ha='center'); ax.text(AX0+ARW/2,-0.45,'arche 2,99',fontsize=6,ha='center')
        ax.add_patch(Rectangle((0.1,D),RUN,1.0,fc='#cbb892',ec='k',lw=.6)); [ax.plot([0.1+i*RG]*2,[D,D+1.0],'k',lw=.3) for i in range(RN)]; ax.add_patch(Rectangle((0.1+RUN,D),1.2,1.0,fc='#cbb892',ec='k',lw=.6)); ax.text(2.6,D+1.3,'escalier arrière, 20 hauteurs',fontsize=6,ha='center'); ax.text(0.7+RUN,D+0.5,'palier',fontsize=5.5,ha='center',va='center')
        ax.text(W/2,-1.3,'8,00  =  0,85 + 3,26 + 2,99 + 0,90',fontsize=7,color=BL,ha='center'); ax.annotate('',(0,-1.0),(W,-1.0),arrowprops=dict(arrowstyle='<->',lw=.6,color=BL)); dim(ax,(-1.5,0),(-1.5,D),'7,15')
        ax.text(5.4,2.4,'boutique d\'angle',fontsize=7,ha='center'); ax.text(2.3,2.8,'entrée',fontsize=6.5,ha='center')
    if lvl==1:
        bx=DX0+BAY/2-1.45; op(DX0+BAY/2-0.55,DX0+BAY/2+0.55,'f'); op(AX0+ARW/2-1.0,AX0+ARW/2+1.0,'f'); ax.add_patch(Rectangle((bx,-2.74),2.90,2.74,fc='#b98b5e',ec='k',lw=.6)); ax.text(bx+1.45,-1.37,'balcon n° 6\n2,90 × 2,74',fontsize=6,ha='center',va='center')
        op(0.1+RUN+0.1,0.1+RUN+1.1,'r'); ax.add_patch(Rectangle((0,2.6),T,0.8,fc='white',ec='k',lw=.6))
        ax.add_patch(Rectangle((0.1+RUN,D),1.2,1.0,fc='#cbb892',ec='k',lw=.6)); ax.text(0.7+RUN,D+0.5,'palier\n+4,10',fontsize=5.5,ha='center',va='center'); ax.text(W/2+0.6,D/2,'habitation',fontsize=7,ha='center')
    if lvl==2:
        op(DX0+BAY/2-0.64,DX0+BAY/2+0.64,'f'); op(1.6,2.9,'r'); ax.add_patch(Rectangle((0,1.4),T,0.6,fc='white',ec='k',lw=.6))
        ly=D/2-1.45; ops(ly+0.7,ly+2.2); ax.add_patch(Rectangle((W,ly),2.04,2.90,fc='#9a6a3a',ec='k',lw=.6)); ax.text(W+1.02,ly+1.45,'loggia n° 71\n2,90 × 2,04',fontsize=6,ha='center',va='center',color='white'); ax.text(W/2+0.2,D/2,'habitation',fontsize=7,ha='center')
    if lvl==3:
        ax.add_patch(Rectangle((T,T),W-2*T,D-2*T,fc='#e9e2d0',ec='k',lw=.6)); ax.add_patch(Rectangle((T,D-T-2.4),2.4,2.4,fc=ST,ec='k',lw=1)); ax.text(T+1.2,D-T-1.2,'édicule\n2,40 × 2,40',fontsize=6,ha='center',va='center',backgroundcolor=ST)
        ax.add_patch(Rectangle((1.5,T+0.2),5.0,3.0,fc='none',ec=WD,lw=1.2)); [ax.plot([1.5+i,1.5+i],[T+0.2,T+3.2],color=WD,lw=.6) for i in range(1,5)]; ax.text(4.0,T+1.7,'pergola 5,00 × 3,00',fontsize=6.5,ha='center',va='center',color=WD); ax.text(5.6,D-1.6,'terrasse +10,90\nparapet n° 61 : 2,00',fontsize=6.5,ha='center')

fig=plt.figure(figsize=(22,15),dpi=95); gs=fig.add_gridspec(2,4,height_ratios=[1.3,0.42])
ACRE=False; ST='#d9c7a3'
front(fig.add_subplot(gs[0,0]),'JÉRUSALEM — façade avant (rue 1)'); side_corner(fig.add_subplot(gs[0,1]),'JÉRUSALEM — côté droit (rue 2)')
ACRE=True; ST='#cfcdc6'
front(fig.add_subplot(gs[0,2]),'ACRE — façade avant (rue 1)'); side_corner(fig.add_subplot(gs[0,3]),'ACRE — côté droit (rue 2)')
ax=fig.add_subplot(gs[1,:]); ax.axis('off')
txt="""PROPOSITION — CHR-Z01-03 en variante ACRE, à côté de la version Jérusalem (version 7). Même corps, mêmes niveaux, même boutique d'angle à deux arches. Rien n'est modélisé.

Trois échanges, tous faits avec tes assets (numéros du catalogue) :
1) Parapet : le parapet ajouré de croix n° 11 (4,63 × 1,56) remplace les merlons n° 61 (2,00). Le sommet passe de +12,90 à +12,46.
2) Loggia : une loggia en creux remplace la loggia de bois en saillie n° 71. Elle est faite de l'arc n° 85 (4,97 × 2,69) et de la balustrade n° 12 (4,83 × 1,57), centrée sur le côté droit à l'étage 2. Elle ne dépasse plus dans la rue ; elle prend en revanche sa place dans l'étage (profondeur du creux à choisir, 1,5 m proposé).
3) Pierre : texture plus grise (ici une simple teinte, la texture reste à faire).
Inchangé : porte, les deux arches, balcon de bois n° 6, fenêtres, escalier arrière, édicule, pergola. La bannière garde l'espace qui reste : sous la loggia en creux, qui occupe presque toute la largeur de l'étage 2.

Lecture des images d'Inspi\Acre, pas une mesure. À trancher : garder le balcon de bois à Acre (les planches en montrent peu), et la forme de la bannière (longues flammes rouges et blanches sur les images d'Acre)."""
txt='\n'.join('\n'.join(textwrap.wrap(l,200)) if l else '' for l in txt.split('\n')); ax.text(0.01,0.98,txt,fontsize=10.5,va='top',ha='left',linespacing=1.5)
fig.suptitle('CHR-Z01-03 — variante Acre à côté de la version Jérusalem (proposition, rien n\'est modélisé)',fontsize=14,y=0.995)
plt.tight_layout(); plt.savefig('/mnt/user-data/outputs/maison_toit_plat/CHR-Z01-03_variante_acre.png',bbox_inches='tight')
