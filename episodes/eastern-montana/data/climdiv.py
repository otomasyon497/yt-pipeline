import sys
D={}
for l in open(sys.argv[1]):
    # state(2) division(2) element(2) year(4) then 12 x 7
    st,dv,yr=l[0:2],l[2:4],int(l[6:10])
    if st=="24" and dv in("06","07"):
        v=[float(l[10+7*i:17+7*i]) for i in range(12)]
        if min(v)>-9: D[(dv,yr)]=sum(v)
Y=range(1900,1930); a={y:(D[("06",y)]+D[("07",y)])/2 for y in Y}
print("NE+SE Montana, inches a year:"," ".join(f"{y}:{a[y]:.1f}" for y in Y))
full={y:(D[("06",y)]+D[("07",y)])/2 for y in range(1895,2026) if ("06",y) in D and ("07",y) in D}
import statistics as s
m=lambda p,q:round(s.mean(full[y] for y in range(p,q+1)),2)
print("1895-1908",m(1895,1908),"1906-1916",m(1906,1916),"1909-1916",m(1909,1916),"1917-1921",m(1917,1921),"1917-1940",m(1917,1940),"1991-2020",m(1991,2020),"all",round(s.mean(full.values()),2))
