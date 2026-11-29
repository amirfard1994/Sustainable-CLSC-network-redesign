Set
S        Set of suppleirs/1*16/
G        Set of capacity configurations/1*4/
M        Set of manufacturing centers / 1*52/
M1(M)    Set of located manufacturing centers/1*2/
M2(M)    Set of candidate manufacturing centers/3*52/
T        Set of manufacturing technolgies/1*4/
D        Set of retailers/1*74/
D1(D)    Set of located retailers/1*4/
D2(D)    Set of candidate retailers/5*74/
O        Set of secondary markets/1*10/
K        Set of markets/1*120/
C        Set of collectors/1*42/
C1(C)    Set of located collectors/1*2/
C2(C)    Set of candidate collectors/3*42/
R        Set of recyclers /1*42/
R1(R)    Set of located recyclers/1*2/
R2(R)    Set of candidate recyclers/3*42/
N        Set of recycling technologies/1*4/
;


parameters
q_k(k)
DIS_SM(s,m)
DIS_MD(m,d)
DIS_DK(d,k)
DIS_KC(k,c)
DIS_CR(c,r)
DIS_RM(r,m)
DIS_RO(r,o)
TR_sm(s,m)
TR_md(m,d)
TR_dk(d,k)
TR_kc(k,c)
TR_cr(c,r)
TR_rm(r,m)
TR_RO(r,o)
Fm(m)
Fd(d)
alpha(k)
Fc(c)
Fr(r)
Fjr(r)
Fjm(m)
Fjd(d)
Fjc(c)
ftm(t)
gtm(t)
Ps(s)
lc(c)
lr(r)
Us(s)
Uo(o)
Um(m)
Ud(d)
Uc(c)
Ur(r)
Umg(m,g)
Udg(d,g)
Urg(r,g)
Ucg(c,g)
fumg(m,g)
fudg(d,g)
furg(r,g)
fucg(c,g)
fnr(n)
gnr(n)
cr_sm(s,m)
cr_md(m,d)
cr_dk(d,k)
cr_kc(k,c)
cr_cr(c,r)
cr_rm(r,m)
cr_ro(r,o)
vm(m)
vbarm(m)
vd(d)
vc(c)
vr(r)
wm(m)
wd(d)
wc(c)
wr(r)
pro(r)
;


parameter q_k(k) ;
$call gdxxrw T25.xlsx par=q_k rng=q_k!a1 cdim=1
$gdxin  T25.gdx
$load q_k
$gdxin

parameter DIS_SM(s,m) ;
$call gdxxrw  T25.xlsx par=DIS_SM rng=DIS_SM!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load DIS_SM
$gdxin

parameter DIS_MD(m,d);
$call gdxxrw  T25.xlsx par=DIS_MD rng=DIS_MD!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load DIS_MD
$gdxin

parameter DIS_DK(d,k) ;
$call gdxxrw  T25.xlsx par=DIS_DK rng=DIS_DK!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load DIS_DK
$gdxin

parameter DIS_KC(k,c);
$call gdxxrw  T25.xlsx par=DIS_KC rng=DIS_KC!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load DIS_KC
$gdxin

parameter DIS_CR(c,r);
$call gdxxrw  T25.xlsx par=DIS_CR rng=DIS_CR!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load DIS_CR
$gdxin

parameter DIS_RM(r,m);
$call gdxxrw  T25.xlsx par=DIS_RM rng=DIS_RM!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load DIS_RM
$gdxin

parameter DIS_RO(r,o);
$call gdxxrw  T25.xlsx par=DIS_RO rng=DIS_RO!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load DIS_RO
$gdxin

parameter TR_SM(s,m) ;
$call gdxxrw  T25.xlsx par=TR_SM rng=TR_SM!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load TR_SM
$gdxin

parameter TR_MD(m,d);
$call gdxxrw  T25.xlsx par=TR_MD rng=TR_MD!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load TR_MD
$gdxin

parameter TR_DK(d,k) ;
$call gdxxrw  T25.xlsx par=TR_DK rng=TR_DK!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load TR_DK
$gdxin

parameter TR_KC(k,c);
$call gdxxrw  T25.xlsx par=TR_KC rng=TR_KC!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load TR_KC
$gdxin

parameter TR_CR(c,r);
$call gdxxrw  T25.xlsx par=TR_CR rng=TR_CR!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load TR_CR
$gdxin

parameter TR_RM(r,m);
$call gdxxrw  T25.xlsx par=TR_RM rng=TR_RM!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load TR_RM
$gdxin

parameter TR_RO(r,o);
$call gdxxrw  T25.xlsx par=TR_RO rng=TR_RO!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load TR_RO
$gdxin

parameter Fm(m) ;
$call gdxxrw T25.xlsx par=Fm rng=Fm!a1 cdim=1
$gdxin  T25.gdx
$load Fm
$gdxin

parameter Fd(d) ;
$call gdxxrw T25.xlsx par=Fd rng=Fd!a1 cdim=1
$gdxin  T25.gdx
$load Fd
$gdxin

parameter alpha(k) ;
$call gdxxrw T25.xlsx par=alpha rng=alpha!a1 cdim=1
$gdxin  T25.gdx
$load alpha
$gdxin

parameter Fc(c);
$call gdxxrw T25.xlsx par=Fc rng=Fc!a1 cdim=1
$gdxin  T25.gdx
$load Fc
$gdxin

parameter Fr(r) ;
$call gdxxrw T25.xlsx par=Fr rng=Fr!a1 cdim=1
$gdxin  T25.gdx
$load Fr
$gdxin

parameter Fjr(r) ;
$call gdxxrw T25.xlsx par=Fjr rng=Fjr!a1 cdim=1
$gdxin  T25.gdx
$load Fjr
$gdxin

parameter Fjm(m) ;
$call gdxxrw T25.xlsx par=Fjm rng=Fjm!a1 cdim=1
$gdxin  T25.gdx
$load Fjm
$gdxin

parameter Fjd(d) ;
$call gdxxrw T25.xlsx par=Fjd rng=Fjd!a1 cdim=1
$gdxin  T25.gdx
$load Fjd
$gdxin

parameter Fjc(c) ;
$call gdxxrw T25.xlsx par=Fjc rng=Fjc!a1 cdim=1
$gdxin  T25.gdx
$load Fjc
$gdxin

parameter ftm(t) ;
$call gdxxrw T25.xlsx par=ftm rng=ftm!a1 cdim=1
$gdxin  T25.gdx
$load ftm
$gdxin

parameter gtm(t) ;
$call gdxxrw T25.xlsx par=gtm rng=gtm!a1 cdim=1
$gdxin  T25.gdx
$load gtm
$gdxin

parameter Ps(s) ;
$call gdxxrw T25.xlsx par=Ps rng=Ps!a1 cdim=1
$gdxin  T25.gdx
$load Ps
$gdxin

parameter lc(c) ;
$call gdxxrw T25.xlsx par=lc rng=lc!a1 cdim=1
$gdxin  T25.gdx
$load lc
$gdxin

parameter lr(r) ;
$call gdxxrw T25.xlsx par=lr rng=lr!a1 cdim=1
$gdxin  T25.gdx
$load lr
$gdxin

parameter Us(s) ;
$call gdxxrw T25.xlsx par=Us rng=Us!a1 cdim=1
$gdxin  T25.gdx
$load Us
$gdxin

parameter Uo(o) ;
$call gdxxrw T25.xlsx par=Uo rng=Uo!a1 cdim=1
$gdxin  T25.gdx
$load Uo
$gdxin

parameter Um(m) ;
$call gdxxrw T25.xlsx par=Um rng=Um!a1 cdim=1
$gdxin  T25.gdx
$load Um
$gdxin

parameter Ud(d) ;
$call gdxxrw T25.xlsx par=Ud rng=Ud!a1 cdim=1
$gdxin  T25.gdx
$load Ud
$gdxin

parameter Uc(c) ;
$call gdxxrw T25.xlsx par=Uc rng=Uc!a1 cdim=1
$gdxin  T25.gdx
$load Uc
$gdxin

parameter Ur(r) ;
$call gdxxrw T25.xlsx par=Ur rng=Ur!a1 cdim=1
$gdxin  T25.gdx
$load Ur
$gdxin

parameter Umg(m,g);
$call gdxxrw  T25.xlsx par=Umg rng=Umg!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load Umg
$gdxin

parameter Udg(d,g);
$call gdxxrw  T25.xlsx par=Udg rng=Udg!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load Udg
$gdxin

parameter Urg(r,g);
$call gdxxrw  T25.xlsx par=Urg rng=Urg!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load Urg
$gdxin

parameter Ucg(c,g);
$call gdxxrw  T25.xlsx par=Ucg rng=Ucg!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load Ucg
$gdxin

parameter fumg(m,g);
$call gdxxrw  T25.xlsx par=fumg rng=fumg!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load fumg
$gdxin

parameter fudg(d,g);
$call gdxxrw  T25.xlsx par=fudg rng=fudg!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load fudg
$gdxin

parameter furg(r,g) ;
$call gdxxrw  T25.xlsx par=furg rng=furg!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load furg
$gdxin

parameter fucg(c,g) ;
$call gdxxrw  T25.xlsx par=fucg rng=fucg!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load fucg
$gdxin

parameter fnr(n);
$call gdxxrw T25.xlsx par=fnr rng=fnr!a1 cdim=1
$gdxin  T25.gdx
$load fnr
$gdxin

parameter gnr(n);
$call gdxxrw T25.xlsx par=gnr rng=gnr!a1 cdim=1
$gdxin  T25.gdx
$load gnr
$gdxin

parameter cr_SM(s,m) ;
$call gdxxrw  T25.xlsx par=cr_SM rng=cr_SM!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load cr_SM
$gdxin

parameter cR_MD(m,d);
$call gdxxrw  T25.xlsx par=cR_MD rng=cR_MD!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load cR_MD
$gdxin

parameter cR_DK(d,k) ;
$call gdxxrw  T25.xlsx par=cR_DK rng=cR_DK!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load cR_DK
$gdxin

parameter cR_KC(k,c);
$call gdxxrw  T25.xlsx par=cR_KC rng=cR_KC!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load cR_KC
$gdxin

parameter cR_CR(c,r);
$call gdxxrw  T25.xlsx par=cR_CR rng=cR_CR!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load cR_CR
$gdxin

parameter cR_RM(r,m);
$call gdxxrw  T25.xlsx par=cR_RM rng=cR_RM!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load cR_RM
$gdxin

parameter cR_RO(r,o);
$call gdxxrw  T25.xlsx par=cR_RO rng=cR_RO!a1 rdim=1 cdim=1
$gdxin  T25.gdx
$load cR_RO
$gdxin

parameter vm(m);
$call gdxxrw T25.xlsx par=vm rng=vm!a1 cdim=1
$gdxin  T25.gdx
$load vm
$gdxin

parameter vbarm(m);
$call gdxxrw T25.xlsx par=vbarm rng=vbarm!a1 cdim=1
$gdxin  T25.gdx
$load vbarm
$gdxin

parameter vd(d);
$call gdxxrw T25.xlsx par=vd rng=vd!a1 cdim=1
$gdxin  T25.gdx
$load vd
$gdxin

parameter vc(c);
$call gdxxrw T25.xlsx par=vc rng=vc!a1 cdim=1
$gdxin  T25.gdx
$load vc
$gdxin

parameter vr(r);
$call gdxxrw T25.xlsx par=vr rng=vr!a1 cdim=1
$gdxin  T25.gdx
$load vr
$gdxin

parameter wm(m);
$call gdxxrw T25.xlsx par=wm rng=wm!a1 cdim=1
$gdxin  T25.gdx
$load wm
$gdxin

parameter wd(d);
$call gdxxrw T25.xlsx par=wd rng=wd!a1 cdim=1
$gdxin  T25.gdx
$load wd
$gdxin

parameter wc(c);
$call gdxxrw T25.xlsx par=wc rng=wc!a1 cdim=1
$gdxin  T25.gdx
$load wc
$gdxin

parameter wr(r);
$call gdxxrw T25.xlsx par=wr rng=wr!a1 cdim=1
$gdxin  T25.gdx
$load wr
$gdxin

parameter pro(r);
$call gdxxrw T25.xlsx par=pro rng=pro!a1 cdim=1
$gdxin  T25.gdx
$load pro
$gdxin

scalar betta/10000000/;
scalar delta/6061182571168.59/;
*carbon emissions bound
scalar mu/93772.972374/;
*Employment bound


variable
obj         The total cost;

Positive variables
ZCF         The total cost of closing facilities
ZOF         The total cost of opening facilities
ZVC         The total cost of varibale costs
ZTC         The total cost of transportation costs
ZCE         The total cost of capacity expansion
ZTS         The total cost of technology selection
ZSC         The total cost of shortage
ZCT         Carbon emissions from manufacturing and recycling technologies
ZCC         Carbon emissions from transportation
ZFJ         Total number of fixed jobs
ZVJ         Total number of variable jobs
NML         Number of active manufacturing ceneters from existing ones
NMNL        Number of active manufacturing ceneters from potential ones
NDL         Number of active retailers from existing ones
NDNL        Number of active retailers from potential ones
NCL         Number of active collection centers from existing ones
NCNL        Number of active collection centers from potential ones
NRL         Number of active recycling centers from existing ones
NRNL        Number of active recycling centers from potential ones;

Positive Variables
Xsm(s,m)    The flow varibales between suppleirs and manufacturing centers
Xmtd(m,t,d)    The flow variables between manufacturing centers and retailers
Xdk(d,k)    The flow variables between retailers and markets
e(k)        The shortage varibale
Xkc(k,c)    The flow variables between markets and collectors
Xcr(c,r)    The flow variables between collectors and recyclers
Xrnm(r,n,m)    The flow variables between recyclers and manufacturing centers
Xrno(r,n,o)      The flow variables between recyclers and secondary markets
EP          Environmental performance
ES          Social performance
Cost        Cost KPI
Var         Variable KPI
Fix         Fixed KPI;

binary variables
Ym(m)      Opening or closing manufacturing centers
Yd(d)      Opening or closing retailers
Yc(c)      Opening or closing collectors
Yr(r)      Opening or closing recyclers
hmg(m,g)   Capacity expansion decision for manufacturing centers
hdg(d,g)   Capacity expansion decision for retailers
hcg(c,g)   Capacity expansion decision for collection centers
hrg(r,g)   Capacity expansion decision for recycling centers
teta_mt(m,t) Manufacturing technology selection for manufacturing centers
teta_rn(r,n) Recycling technology selection for recycnling centers;

equation
objective
e2
e3
e4
e5
e6
e7
e8
e9
e10
*e11
e12
e13
*e14
e15
e16
e17
e18
e19
e20
e21
e22
e23
e24
e25
e26
e27
e28
e29
e30
e31
e32
e33
e34
e35
e36
e37
e38
e39
e40
e41
e42
e43
e44
e45
e46
e47
e48
e49
e50
e51
e52;

objective..obj=e=ZCF+ZOF+ZVC+ZTC+ZCE+ZTS+ZSC;
e2..sum(M1(M),Fm(m)*(1-Ym(m)))+sum (D1(D),Fd(d)*(1-Yd(d)))+sum (C1(C),Fc(c)*(1-Yc(c)))+sum (R1(R), Fr(r)*(1-Yr(r)))=e=ZCF;
e3..sum(M2(M),Fm(m)*Ym(m))+sum (D2(D),Fd(d)*Yd(d))+sum (C2(C),Fc(c)*Yc(c))+sum (R2(R), Fr(r)*Yr(r))=e=ZOF;
e4..ZCE=e=sum((M1(M), G), hmg(m,g)*fumg(m,g))+sum ((D1(D),G),fudg(d,g)*hdg(d,g))
+ sum ((R1(R),G),furg(r,g)*hrg(r,g))+ sum ((C1(C),G),fucg(c,g)*hcg(c,g));
e5..sum((S,M),Ps(s)*Xsm(s,m))+ sum ((S, M), VM(m)*Xsm(s,m))+ sum ((M,T, D),Vbarm(m)*Xmtd(m,t,d))+
sum ((D,K),vd(d)*Xdk(d,k)) + sum ((C,R),vc(c) *Xcr(c,r))+
sum ((C,R),vr(r) *Xcr(c,r)) - sum ((R, N, O),pro(r)*Xrno(r,n,o))=e=ZVC;
e6..ZTS=e=sum ((m,t),teta_mt(m,t)*ftm(t)) + sum ((r,n),teta_rn(r,n)*fnr(n)) ;
e7..ZSC=e= sum(k,betta*e(k));
e8..sum ((S, M),DIS_SM(s,m)*TR_SM(s,m)*Xsm(s,m)) + sum ((M, t, D),DIS_MD(m,d)*TR_MD(m,d)*Xmtd(m,t,d))
+ sum ((D,K),DIS_DK(d,k)*TR_DK(d,k)*Xdk(d,k)) + sum ((K,C),DIS_KC(k,c)*TR_KC(k,c)*Xkc(k,c))
+ sum ((C,R),DIS_CR(c,r)*TR_CR(c,r)*Xcr(c,r)) + sum ((R, N, M), DIS_RM(r,m)*TR_RM(r,m)*Xrnm(r,n,m))
+ sum ((r,n,o),Xrno(r,n,o)*TR_RO(r,o)*DIS_RO(r,o)) =e=ZTC;
e9..ZCT=e=sum ((m,t,d),gtm(t)*Xmtd(m,t,d))+sum(n,gnr(n)*(sum((m,r),Xrnm(r,n,m))+sum((r,o),Xrno(r,n,o))));
e10..ZCC=e= sum ((S, M),DIS_SM(s,m)*CR_SM(s,m)*Xsm(s,m)) + sum ((M, t, D),DIS_MD(m,d)*CR_MD(m,d)*Xmtd(m,t,d))
+ sum ((D,K),DIS_DK(d,k)*CR_DK(d,k)*Xdk(d,k)) + sum ((K,C),DIS_KC(k,c)*CR_KC(k,c)*Xkc(k,c))
+ sum ((C,R),DIS_CR(c,r)*CR_CR(c,r)*Xcr(c,r)) + sum ((R, N, M), DIS_RM(r,m)*CR_RM(r,m)*Xrnm(r,n,m))
+ sum ((r,n,o),Xrno(r,n,o)*CR_RO(r,o)*DIS_RO(r,o));
*e11..ZCT+ZCC=l=delta;
e12..ZFJ=e=sum(M,Fjm(m)*Ym(m))+sum (D,Fjd(d) *Yd(d))+sum (C,Fjc(c) *Yc(c))+sum (R, Fjr(r)*Yr(r));
e13..ZVJ=e= sum ((M,T, D),wm(m)*Xmtd(m,t,d))+ sum ((D,K),wd(d)*Xdk(d,k)) + sum ((C,R),wc(c) *Xcr(c,r))+
sum ((C,R),wr(r) *Xcr(c,r));
*e14..ZFJ+ZVJ=g=mu;
e15(M)..sum (S, Xsm(s,m))+sum((R,N),Xrnm(r,n,m))=e=sum ((D,T), Xmtd(m,t,d));
e16(D)..sum((M,T), Xmtd(m,t,d))=e=sum (K, Xdk(d,k));
e17(C).. lc(c)*sum(K, Xkc(k,c)) =e= sum (R, Xcr(c,r));
e18(R).. sum(C, Xcr(c,r)) =e= sum ((n,m), Xrnm(r,n,m)) +sum((n,o),Xrno(r,n,o));
e19(m).. sum(t,teta_mt(m,t))=e=Ym(m);
e20(r).. sum(n, teta_rn(r,n))=e=Yr(r);
e21(M1(M))..sum(g, hmg(m,g))=e= Ym(m);
e22(D1(D))..sum(g, hdg(d,g))=e=Yd(d);
e23(C1(C))..sum(g, hcg(c,g))=e=Yc(c);
e24(R1(R))..sum(g, hrg(r,g))=e=Yr(r);
e25(k)..sum(D, Xdk(d,k))=e=q_k(k)-e(k);
e26(k)..sum (C,Xkc(k,c))=e=(q_k(k)-e(k))*alpha(k);
e27(R)..sum((m,n),Xrnm(r,n,m))=e=lr(r)*sum(c, Xcr(c,r));
e28(S)..sum(M, Xsm(s,m))=l=Us(s);
e29(M2(m))..sum((D,T), Xmtd(m,t,d))=l=Ym(m)*Um(m);
e30(M,T)..sum (d, Xmtd(m,t,d))=l= sum(k,q_k(k))*teta_mt(m,t);
e31(D2(D))..sum(k, Xdk(d,k))=l=Yd(d)*Ud(d);
e32(C2(C))..sum(K, Xkc(k,c))=l=Yc(c)*Uc(c);
e33(R2(R))..sum(C, Xcr(c,r))=l=Yr(r)*Ur(r);
e34(R,N)..sum(m,Xrnm(r,n,m))+sum(o,Xrno(r,n,o))=l=teta_rn(r,n)*sum(k,q_k(k));
e35(o)..sum((r,n),Xrno(r,n,o))=l=Uo(o);
e36(M1(M))..sum((D,T), Xmtd(m,t,d))=l=Ym(m)*Um(m)+ sum(g, Umg(m,g)*hmg(m,g));
e37(D1(D))..sum(k, Xdk(d,k))=l=Yd(d)*Ud(d)+sum(g, Udg(d,g)*hdg(d,g));
e38(C1(C)).. sum(K, Xkc(k,c))=l=Yc(c)*Uc(c)+sum (g, Ucg(c,g) *hcg(c,g));
e39(R1(R)).. sum(C, Xcr(c,r))=l=Yr(r)*Ur(r)+sum(g, Urg(r,g) *hrg(r,g));
e40..sum(M1(M),Ym(m))=e=NML;
e41..sum(M2(M),Ym(m))=e=NMNL;
e42..sum(D1(D),Yd(d))=e=NDL;
e43..sum(D2(D),Yd(d))=e=NDNL;
e44..sum(C1(C),Yc(c))=e=NCL;
e45..sum(C2(C),Yc(c))=e=NCNL;
e46..sum(R1(R),Yr(r))=e=NRL;
e47..sum(R2(R),Yr(r))=e=NRNL;
e48..EP=e= ((delta-(ZCT+ZCC))/delta)*100;
e49..ES=e=  ((ZFJ+ZVJ-mu)/mu)*100;
e50..Cost=e=obj-ZSC;
e51..Var=e=ZVC+ZTC;
e52..Fix=e=ZCF+ZOF;

model    CLSC/all/

Options
*MIP = CPLEX
RESLIM = 3600
;
option optcr = 0;
option optca = 0;
solve    CLSC using mip minimizing obj;
display  Cost.l, Var.l, Fix.l, ZSC.l, ZTS.l, ZCE.l, EP.l, ES.l, NML.l, NMNL.l, NDL.l, NDNL.l, NCL.l, NCNL.l, NRL.l, NRNL.l, Ym.l,Yd.l,Yc.l,Yr.l, hmg.l, hdg.l,hcg.l, hrg.l, teta_mt.l, teta_rn.l ;

