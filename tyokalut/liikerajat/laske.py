# Pools groups of the SAME study and method. Output = ROM values used in korjaa.mjs
from math import sqrt
from scipy.stats import t
def pool(g):  # [(n, mean, sd)]
    N=sum(n for n,_,_ in g); m=sum(n*x for n,x,_ in g)/N
    return N, round(m,1), round(sqrt((sum((n-1)*s*s for n,_,s in g)+sum(n*(x-m)**2 for n,x,_ in g))/(N-1)),1)
sd=lambda n,lo,hi:(hi-lo)/2/t.ppf(.975,n-1)*sqrt(n)      # SD from 95 % CI of the mean
Z={'koukistus':[(33,151,149,153),(27,150,147,152)],'ojennus':[(33,-3,-5,-2),(27,-2,-4,-1)],'sisakierto':[(33,86,84,87),(27,83,80,86)],'ulkokierto':[(33,94,92,96),(27,92,89,95)]}
print('Zwerus 2019, men 18-39, passive, dominant side (PMC6555111)')
for k,g in Z.items(): print(' ',k,pool([(n,m,sd(n,a,b)) for n,m,a,b in g]))
print('Dreischarf 2014 men 20-39 (PMC4280226)'); print('  eteen',pool([(49,54.1,9.0),(30,55.9,9.2)])); print('  taakse',pool([(49,25.7,8.8),(30,23.5,10.2)]))
r=lambda a,b:round(sqrt((a*a+b*b)/2),1)
print('PMC4339156 117 men sitting, both sides: ER',(43.2+43.1)/2,r(8.1,9.1),'IR',(40.6+42.1)/2,r(8,7))
print('PMC6692155 15 men, both hands, forearm neutral: UD',(33+37.2)/2,r(12.6,10.2),'RD',(23.6+23.2)/2,r(8.2,11.6))
print('Kanavaros 2010: n implied by SE = SD/sqrt(n):',[ (a,round((s/e)**2)) for a,s,e in [('athletes "83"',17,3.8),('others "217"',15.4,1.7),('manual "38"',20.2,11.7),('not manual "262"',7.6,.77)]])
