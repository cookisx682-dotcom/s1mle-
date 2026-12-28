import json,os,re
L=[0,4.519,10.710,17.789,24.633,30.276,36.232,41.482,47.830,53.786,59.037]
# captions: '|' splits chunks, '#' ends a sentence, *x* key word in orange box
C=["Takto poskladáš|*herný počítač*#*Osem* dielov,|*osem* krokov.",
"*Jeden.*#Základná *doska*#Polož ju|na jej *krabicu*,|prvú polovicu spravíš|*mimo skrinky*",
"*Dva.*#*Procesor*#Zlatý *trojuholník*|musí sedieť|s *rohom pätice*#*Netlač*,|len ho polož",
"*Tri.*#*Pamäte*#Dva moduly patria|do *druhého*|a *štvrtého* slotu#Zatlač,|kým *necvaknú*",
"*Štyri.*#*SSD disk*#Zasuň ho *šikmo*,|sklop|a chyť *jednou skrutkou*",
"*Päť.*#*Chladič*#Stačí kvapka pasty|ako *hrášok*#Skrutky doťahuj|*do kríža*",
"*Šesť.*#*Skrinka*#Až teraz ide|*doska* dnu,|na dištančné *stĺpiky*",
"*Sedem.*#*Zdroj*#Ide *dole*#Veľký kábel|vedú *do dosky*,|menší *k procesoru*",
"*Osem.*#*Grafická karta*#Patrí do|*horného slotu*|a potrebuje|vlastné *napájanie*",
"Monitor zapoj|*do grafiky*,|nie do dosky#Stlač *tlačidlo*|a môžeš *hrať*"]
sil=json.load(open('v/sil.json')) if os.path.exists('v/sil.json') else None
n=lambda s:len(re.sub(r'[*#|]','',s))
# measured from pauses in the voice: per sentence, list of (start,end,number of caption chunks)
G=[[[(.08,1.99,2)],[(2.26,4.36,2)]],
[[(4.58,5.02,1)],[(5.38,6.43,1)],[(6.90,8.29,2),(8.46,10.5,2)]],
[[(10.77,11.19,1)],[(11.56,12.3,1)],[(12.66,15.49,3)],[(15.9,16.6,1),(16.79,17.66,1)]],
[[(17.9,18.19,1)],[(18.56,19.06,1)],[(19.47,22.58,3)],[(22.93,24.44,2)]],
[[(24.7,25.17,1)],[(25.41,26.39,1)],[(26.82,28.54,2),(28.74,30.13,1)]],
[[(30.37,30.67,1)],[(31.0,31.56,1)],[(31.99,34.13,2)],[(34.44,36.01,2)]],
[[(36.28,36.77,1)],[(37.09,37.75,1)],[(38.22,39.73,2),(39.98,41.31,1)]],
[[(41.54,42.04,1)],[(42.34,42.91,1)],[(43.29,43.89,1)],[(44.39,46.21,2),(46.35,47.64,1)]],
[[(47.91,48.35,1)],[(48.69,49.74,1)],[(50.2,53.63,4)]],
[[(53.89,55.37,2),(55.6,56.45,1)],[(56.85,58.82,2)]]]
caps=[];S=[]
for l,g in zip(C,G):
    S.append([q[0][0] for q in g])
    for s,q in zip(l.split('#'),g):
        ch=s.split('|');assert len(ch)==sum(x[2] for x in q),s
        for p,e,m in q:
            u,ch=ch[:m],ch[m:];tot=sum(n(c)+1 for c in u);t=p
            for c in u:
                d=(e-p)*(n(c)+1)/tot;caps.append([round(t,3),round(t+d,3),c]);t+=d
for i in range(len(caps)-1):
    if caps[i+1][0]-caps[i][1]<.45: caps[i][1]=caps[i+1][0]
json.dump(dict(L=L,S=S,caps=caps,end=60.5),open('timing.json','w'),ensure_ascii=False)
for s in S:print(s)
