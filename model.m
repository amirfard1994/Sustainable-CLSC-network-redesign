function model = model()
clc;
clear all; 
%% Selection of the size of test problems:

S=100;      %Number of suppliers 
G=8;      %Number of capacity configuration levels
ML=10;     %Number of existing manufacturing centers 
MNL=140;     %Number of potential manufacturing centers 
M=ML+MNL;  %Set of all the manufacturing centers
T=8;      %Number of manufacturing technologies
DL=14;     %Number of existing retailers
DNL=300;     %Number of potential retailers
D=DL+DNL;  %Set of retailers
O=20;      %Number of secondary markets
CL=10;     %Number of existing collection centers
CNL=90;     %Number of potential collection centers
C=CL+CNL;  %Set of collection centers
RL=10;     %Number of existing recycling centers
RNL=100;     %Number of potential recycling centers
R=RL+RNL;  %Set of recycling centers
N=8;      %Number of recycling technologies
K=500;      %Number of demand markets


model.S=S; 
model.G=G;
model.ML=ML;
model.MNL=MNL;
model.M=M;
model.T=T;
model.DL=DL; 
model.DNL=DNL; 
model.D=D; 
model.CL=CL; 
model.CNL=CNL; 
model.C=C; 
model.RL=RL; 
model.RNL=RNL; 
model.R=R;
model.O=O;
model.N=N;
model.K=K;


% Specify the filename and sheet name
filename = 'Testinstance.xlsx'; % Name of the Excel file
%% Parameters

%location of suppliers 
X_s=randi([1, 10000],1,S); 
Y_s=randi([1, 10000],1,S);

%location of manufacturing centers 
X_m=randi([1, 10000],1,M); 
Y_m=randi([1, 10000],1,M);

%Distance between suppliers and manufacturing ceneters 

dis_sm=zeros(S,M); 
for s = 1:S
    for m = 1:M
        dis_sm(s,m) = sqrt((X_s(s) - X_m(m))^2 + (Y_s(s) - Y_m(m))^2);
    end
end

model.dis_sm=dis_sm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, dis_sm, 'dis_sm');

%location of retailers 
X_d=randi([1, 10000],1,D); 
Y_d=randi([1, 10000],1,D);

%Distance between suppliers and manufacturing ceneters 

dis_md=zeros(M, D); 
for m = 1:M
    for d=1:D
        dis_md(m, d) = sqrt((X_d(d) - X_m(m))^2 + (Y_d(d) - Y_m(m))^2);
    end
end

model.dis_md=dis_md; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, dis_md, 'dis_md');

%location of markets 
X_k=randi([1, 10000],1,K); 
Y_k=randi([1, 10000],1,K);

%location of collection centers 
X_c=randi([1, 10000],1,C); 
Y_c=randi([1, 10000],1,C);

%Distance between markets and collection ceneters 

dis_kc=zeros(K,C); 
for k = 1:K
    for c = 1:C
        dis_kc(k, c) = sqrt((X_k(k) - X_c(c))^2 + (Y_k(k) - Y_c(c))^2);
    end
end
model.dis_kc=dis_kc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, dis_kc, 'dis_kc');

%Distance between retailers and markets

dis_dk=zeros(D,K); 
for k = 1:K
    for d = 1:D
        dis_dk(d, k) = sqrt((X_k(k) - X_d(d))^2 + (Y_k(k) - Y_d(d))^2);
    end
end
model.dis_dk=dis_dk; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, dis_dk, 'dis_dk');

%location of recycling centers 
X_r=randi([1, 10000],1,R); 
Y_r=randi([1, 10000],1,R);

%location of secondary markets 
X_o=randi([1, 10000],1,O); 
Y_o=randi([1, 10000],1,O);

%Distance between recycling centers and manufacturing centers

dis_rm=zeros(R, M); 
for r = 1:R
    for m = 1:M
        dis_rm(r, m) = sqrt((X_r(r) - X_m(m))^2 + (Y_r(r) - Y_m(m))^2);
    end
end
model.dis_rm=dis_rm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, dis_rm, 'dis_rm');

%Distance between collection and recycling centers 

dis_cr=zeros(C, R); 
for r = 1:R
    for c = 1:C
        dis_cr(c,r) = sqrt((X_r(r) - X_c(c))^2 + (Y_r(r) - Y_c(c))^2);
    end
end
model.dis_cr=dis_cr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, dis_cr, 'dis_cr');

%Distance between recycling centers and secondary markets

dis_ro=zeros(R, O); 
for r = 1:R
    for o = 1:O
        dis_ro(r, o) = sqrt((X_r(r) - X_o(o))^2 + (Y_r(r) - Y_o(o))^2);
    end
end
model.dis_ro=dis_ro; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, dis_ro, 'dis_ro');

% Transportation cost from suppliers to manufacturing centers
tr_sm=randi([1, 4],S, M)/1000; 
model.tr_sm=tr_sm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, tr_sm, 'tr_sm');

% Transportation cost from manufacturing centers to retailers
tr_md=randi([1, 4],M, D)/1000; 
model.tr_md=tr_md; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, tr_md, 'tr_md');

% Transportation cost from retailers to markets
tr_dk=randi([1, 4],D, K)/1000; 
model.tr_dk=tr_dk; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, tr_dk, 'tr_dk');

% Transportation cost from markets to collection centers
tr_kc=randi([1, 4], K, C)/1000; 
model.tr_kc=tr_kc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, tr_kc, 'tr_kc');

% Transportation cost from collection centers to recycling centers
tr_cr=randi([1, 4], C, R)/1000; 
model.tr_cr=tr_cr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, tr_cr, 'tr_cr');

% Transportation cost from recycling centers to manufacturing centers
tr_rm=randi([1, 4], R, M)/1000; 
model.tr_rm=tr_rm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, tr_rm, 'tr_rm');

% Transportation cost from recycling centers to secondary markets
tr_ro=randi([1, 4], R, O)/1000; 
model.tr_ro=tr_ro; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, tr_ro, 'tr_ro');

% Demand markets 
q_k=randi([100000, 2000000], 1, K); 
model.q_k=q_k; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, q_k, 'q_k');

betta=1000000; %Shortage cost
model.betta=betta; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, betta, 'betta');

%Fixed cost of manufacturing centers 
fm=zeros(1,M); 
for m=1:M
    fm(m)=fm(m)+(sum(q_k)/2)*(sum(tr_md(m,:))+sum(tr_rm(:,m))+sum(tr_sm(:,m))); 
end
for m=(ML+1):M
    fm(m)=2*fm(m); 
end
model.fm=fm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fm, 'fm');

%Fixed cost of recycling centers 
fr=zeros(1, R); 
for r=1:R
    fr(r)=fr(r)+(sum(q_k)/2)*( sum(tr_rm(:,m)) + sum(tr_cr(:,r))+sum(tr_ro(r,:))); %% add the secondary markets 
end

for r=(RL+1):R
    fr(r)=2*fr(r); 
end
model.fr=fr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fr, 'fr');

%Fixed cost of retailers
fd=zeros(1, D); 
for d=1:D
    fd(d)=fd(d)+(sum(q_k)/2)*( sum(tr_md(:,d))+sum(tr_dk(d,:))); 
end

for d=(DL+1):D
    fd(d)=2*fd(d); 
end
model.fd=fd; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fd, 'fd');

%Fixed cost of collection centers
fc=zeros(1, C); 
for c=1:C
    fc(c)=fc(c)+(sum(q_k)/2)*( sum(tr_kc(:,c))+sum(tr_cr(c,:))); 
end

for c=(CL+1):C
    fc(c)=2*fc(c); 
end
model.fc=fc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fc, 'fc');


%Fixed jobs of manufacturing centers 
fjm=randi([2, 5], 1, M); 
model.fjm=fjm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fjm, 'fjm');

%Fixed jobs of recycling centers 
fjr=randi([2, 5], 1, R); 
model.fjr=fjr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fjr, 'fjr');

%Fixed jobs of retailers
fjd=randi([2, 5],1,D); 
model.fjd=fjd; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fjd, 'fjd');

%Fixed jobs of collection centers
fjc=randi([2, 5], 1, C); 
model.fjc=fjc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fjc, 'fjc');

%Fixed cost of manufacturing technologies
ftm=randi([100000000, 350000000], 1, T); 
model.ftm=ftm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, ftm, 'ftm');


% Rank technologies according to installation cost
[~,idx] = sort(ftm,'ascend');


%Carbon emissions of manufacturing technologies
emissions = linspace(40,20,T);

% add small random perturbation
emissions = emissions + randn(1,T)*0.5;

% Keep values within bounds
emissions = max(20,min(40,emissions));

% Assign emissions according to inverse ranking
gtm = zeros(1,T);
gtm(idx) = emissions;

%saving the value of the parameter 
model.gtm=gtm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, gtm, 'gtm');

%Purchasing costs for suppliers
ps=randi([25, 45], 1, S); 
model.ps=ps; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, ps, 'ps');

%Market share 
alpha=randi([50, 100],1,K)/100; 
model.alpha=alpha; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, alpha, 'alpha');

%Collection share 
lc=randi([80, 100],1,C)/100; 
model.lc=lc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, lc, 'lc');

%Recycling share 
lr=randi([40, 60],1,R)/100; 
model.lr=lr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, lr, 'lr');

%Supplier capacity 
base=round(sum(q_k)); 
us=randi([round(0.3*base), round(0.6*base)],1,S); 
model.us=us; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, us, 'us');

%Secondary markets capacity
baseq=round(sum(q_k.*alpha)); 
uo=randi([round(0.3*baseq), round(0.6*baseq)],1,O);
model.uo=uo; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, uo, 'uo');

%Manufacturing centers capacity
um=zeros(1,M); 
for m=1:M
    if m<=ML
    um(m)=randi([round(0.05*base), round(0.1*base)]); 
    else
       um(m)=randi([round(0.3*base), round(0.5*base)]); 
    end
end
model.um=um; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, um, 'um');

%Retailers capacity
ud=zeros(1,D); 
for d=1:D
    if d<=DL
    ud(d)=randi([round(0.05*base), round(0.1*base)]); 
    else
       ud(d)=randi([round(0.3*base), round(0.5*base)]); 
    end
end
model.ud=ud; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, ud, 'ud');

%Collection centers capacity
uc=zeros(1,C); 
for c=1:C
    if c<=CL
    uc(c)=randi([round(0.05*baseq), round(0.1*baseq)]); 
    else
       uc(c)=randi([round(0.3*baseq), round(0.5*baseq)]); 
    end
end
model.uc=uc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, uc, 'uc');

%Recycling centers capacity
ur=zeros(1,R); 
for r=1:R
    if r<=RL
    ur(r)=randi([round(0.05*baseq), round(0.1*baseq)]); 
    else
       ur(r)=randi([round(0.3*baseq), round(0.5*baseq)]); 
    end
end
model.ur=ur; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, ur, 'ur');


%Manufacturing centers capacity expansion levels
umg=randi([round(0.2*min(um(1:ML))), round(0.5*max(um(1:ML)))], ML, G);
model.umg=umg; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, umg, 'umg');

%Retailers capacity expansion levels
udg=randi([round(0.2*min(ud(1:DL))), round(0.5*max(ud(1:DL)))], DL, G);
model.udg=udg; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, udg, 'udg');

%Recycling centers capacity expansion levels
urg=randi([round(0.2*min(ur(1:RL))), round(0.5*max(ur(1:RL)))], RL, G); 
model.urg=urg; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, urg, 'urg');

%Collection centers capacity expansion levels
ucg=randi([round(0.2*min(uc(1:CL))), round(0.5*max(uc(1:CL)))], CL, G); 
model.ucg=ucg; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, ucg, 'ucg');


%Fixed cost for Manufacturing centers capacity expansion levels

cost_min = round(2*min(fm(1:ML)));
cost_max = round(2*max(fm(1:ML)));

% Convert matrix into vector
cap = umg(:);

% Sort capacities
[sortedCap, idx] = sort(cap);

% Linear interpolation between lower and upper bounds
sortedCost = linspace(cost_min, cost_max, numel(cap));

% Optional: small random variation (±2%)
sortedCost = sortedCost .* (0.98 + 0.04*rand(size(sortedCost)));

% Keep costs inside bounds
sortedCost = max(cost_min, min(cost_max, sortedCost));

% Restore original ordering
cost = zeros(size(cap));
cost(idx) = sortedCost;

% Reshape back into ML × G matrix
fumg = round(reshape(cost, size(umg)));

model.fumg=fumg; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fumg, 'fumg');




%Fixed cost for Retailers capacity expansion levels

cost_min = round(2*min(fd(1:DL)));
cost_max = round(2*max(fd(1:DL)));

% Convert matrix into vector
cap = udg(:);

% Sort capacities
[sortedCap, idx] = sort(cap);

% Linear interpolation between lower and upper bounds
sortedCost = linspace(cost_min, cost_max, numel(cap));

% Optional: small random variation (±2%)
sortedCost = sortedCost .* (0.98 + 0.04*rand(size(sortedCost)));

% Keep costs inside bounds
sortedCost = max(cost_min, min(cost_max, sortedCost));

% Restore original ordering
cost = zeros(size(cap));
cost(idx) = sortedCost;

% Reshape back into DL × G matrix
fudg = round(reshape(cost, size(udg)));

model.fudg=fudg; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fudg, 'fudg');



%Fixed cost for Recycling centers capacity expansion levels

cost_min = round(2*min(fr(1:RL)));
cost_max = round(2*max(fr(1:RL)));

% Convert matrix into vector
cap = urg(:);

% Sort capacities
[sortedCap, idx] = sort(cap);

% Linear interpolation between lower and upper bounds
sortedCost = linspace(cost_min, cost_max, numel(cap));

% Optional: small random variation (±2%)
sortedCost = sortedCost .* (0.98 + 0.04*rand(size(sortedCost)));

% Keep costs inside bounds
sortedCost = max(cost_min, min(cost_max, sortedCost));

% Restore original ordering
cost = zeros(size(cap));
cost(idx) = sortedCost;

% Reshape back into DL × G matrix
furg = round(reshape(cost, size(urg)));

model.furg=furg; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, furg, 'furg');



%Fixed cost for Collection centers capacity expansion levels

cost_min = round(2*min(fc(1:CL)));
cost_max = round(2*max(fc(1:CL)));

% Convert matrix into vector
cap = ucg(:);

% Sort capacities
[sortedCap, idx] = sort(cap);

% Linear interpolation between lower and upper bounds
sortedCost = linspace(cost_min, cost_max, numel(cap));

% Optional: small random variation (±2%)
sortedCost = sortedCost .* (0.98 + 0.04*rand(size(sortedCost)));

% Keep costs inside bounds
sortedCost = max(cost_min, min(cost_max, sortedCost));

% Restore original ordering
cost = zeros(size(cap));
cost(idx) = sortedCost;

% Reshape back into DL × G matrix
fucg = round(reshape(cost, size(ucg)));

model.fucg=fucg; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fucg, 'fucg');


%Fixed cost of recycling technologies
fnr=randi([2000000, 50000000], 1, N); 
model.fnr=fnr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, fnr, 'fnr'); 


% Rank technologies according to installation cost
[~,idx] = sort(fnr,'ascend');


%Carbon emissions of recycling technologies
emissions = linspace(20,5,N);

% add small random perturbation
emissions = emissions + randn(1,N)*0.5;

% Keep values within bounds
emissions = max(5,min(20,emissions));

% Assign emissions according to inverse ranking
gnr = zeros(1,N);
gnr(idx) = emissions;

%saving the value of the parameter 
model.gnr=gnr; 

% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, gnr, 'gnr');




% Carbon emissions of Transportation from suppliers to manufacturing centers
cr_sm=randi([100, 175],S, M)/100; 
model.cr_sm=cr_sm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, cr_sm, 'cr_sm');

% Carbon emissions of Transportation from manufacturing centers to retailers
cr_md=randi([100, 175],M, D)/100; 
model.cr_md=cr_md; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, cr_md, 'cr_md');

% Carbon emissions of Transportation from retailers to markets
cr_dk=randi([100, 175],D, K)/100; 
model.cr_dk=cr_dk; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, cr_dk, 'cr_dk');

% Carbon emissions of Transportation from markets to collection centers
cr_kc=randi([100, 175], K, C)/100; 
model.cr_kc=cr_kc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, cr_kc, 'cr_kc');

% Carbon emissions of Transportation from collection centers to recycling centers
cr_cr=randi([100, 175], C, R)/100; 
model.cr_cr=cr_cr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, cr_cr, 'cr_cr');

% Carbon emissions of Transportation from recycling centers to manufacturing centers
cr_rm=randi([100, 175], R, M)/100; 
model.cr_rm=cr_rm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, cr_rm, 'cr_rm');

% Carbon emissions of Transportation from recycling centers to secondary markets
cr_ro=randi([100, 175], R, O)/100; 
model.cr_ro=cr_ro; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, cr_ro, 'cr_ro');




%Varibale cost for manufacturing centers 
vm=randi([15, 35], 1, M); %for manufacturing 
model.vm=vm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, vm, 'vm');

vbarm=randi([15, 35], 1, M); %for remanufacturing 
model.vbarm=vbarm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, vbarm, 'vbarm');

%Varibale cost for retailers 
vd=randi([15, 35], 1, D);
model.vd=vd; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, vd, 'vd');

%Varibale cost for collection centers 
vc=randi([15, 35], 1, C);
model.vc=vc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, vc, 'vc');

%Varibale cost for recycling ceneters 
vr=randi([15, 35], 1, R);
model.vr=vr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, vr, 'vr');



%Varibale jobs for manufacturing centers 
wm=randi([1, 5], 1, M)/10000; 
model.wm=wm; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, wm, 'wm');

%Varibale jobs for retailers 
wd=randi([1, 5], 1, D)/10000;
model.wd=wd; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, wd, 'wd');

%Varibale jobs for collection centers 
wc=randi([1, 5], 1, C)/10000;
model.wc=wc; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, wc, 'wc');

%Varibale jobs for recycling ceneters 
wr=randi([1, 5], 1, R)/10000;
model.wr=wr; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, wr, 'wr');



%Price of recycmling tires 
pro=randi([2, 4], 1, R); 
model.pro=pro; 
% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, pro, 'pro');

% Upper bound for carbon emissions
A=0; 
B=0; 

A=min(gtm)*base+A; %Minimum carbon emissions from manufacturing technologies % remove M
A=A+min(gnr)*baseq*0.9; %Minimum carbon emissions from recycling technologies  % remove R
for s=1:S
    for m=1:M
        A=dis_sm(s,m)*1*(base/(M*S))+A; 
    end
end
for m=1:M
    for d=1:D
       A=A+ dis_md(m, d)*1*(base/(M*D)); 
    end
end

for d=1:D
    for k=1:K
       A=A+dis_dk(d, k)*1*(base/(K*D)); 
    end
end

for k=1:K
    for c=1:C
        A=A+dis_kc(k, c)*1*(baseq/(C*D));
    end
end

for c=1:C
    for r=1:R
      A=A+dis_cr(c,r)*1*((baseq*0.9)/(C*R));
    end
end
for r=1:R
    for o=1:O
      A=A+dis_ro(r, o)*1*((baseq*0.9*0.5)/(O*R));
    end
end
for r=1:R
    for m=1:M
        
      A=A+dis_rm(r, m)*3*((baseq*0.9*0.5)/(M*R));
    end
end


B=max(gtm)*base+B; %Minimum carbon emissions from manufacturing technologies 
B=B+max(gnr)*baseq*0.9; %Minimum carbon emissions from recycling technologies
for s=1:S
    for m=1:M
        B=dis_sm(s,m)*1.75*(base/(M*S))+B; 
    end
end
for m=1:M
    for d=1:D
       B=B+ dis_md(m, d)*1.75*(base/(M*D)); 
    end
end

for d=1:D
    for k=1:K
       B=B+dis_dk(d, k)*1.75*(base/(K*D)); 
    end
end

for k=1:K
    for c=1:C
        B=B+dis_kc(k, c)*1.75*(baseq/(C*D));
    end
end

for c=1:C
    for r=1:R
      B=B+dis_cr(c,r)*1.75*((baseq*0.9)/(C*R));
    end
end
for r=1:R
    for o=1:O
      B=B+dis_ro(r, o)*1.75*((baseq*0.9*0.5)/(O*R));
    end
end
for r=1:R
    for m=1:M
        
      B=B+dis_rm(r, m)*1.75*((baseq*0.9*0.5)/(M*R));
    end
end
delta=A+0.8*(B-A); %Upper bound
model.delta=delta; 

% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, delta, 'delta');

% Lower bound for the job opportunities 
A=0; 
B=0; 
A=min(fjm)*M+min(fjd)*D+min(fjc)*C+min(fjr)*R+ min(wm)*base+min(wd)*base+min(wc)*baseq+min(wr)*baseq*0.9; 
B=max(fjm)*M+max(fjd)*D+max(fjc)*C+max(fjr)*R+ max(wm)*base+max(wd)*base+max(wc)*baseq+max(wr)*baseq*0.9;

mu=A+0.3*(B-A); %Lower bound
model.mu=mu; 

% Write the matrix to the specified sheet in the Excel file
xlswrite(filename, mu, 'mu');



end
