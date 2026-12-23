"""Enumerate word pair matches under transformations preserving the local rules."""
from lp7 import *
from collections import defaultdict
def run(rows):
    shapes=defaultdict(list)
    for j,row in enumerate(rows):
        words=wordlist(row)
        for i,(a,b) in enumerate(zip(words,words[1:])):
            if len(a)+len(b)<6:continue
            z=tuple((int(x)-8)%29 for x in a+b)
            v=next((t for t in z if t),0)
            unit=pow(v,-1,29) if v else 1
            key=(len(a),tuple(t*unit%29 for t in z))
            shapes[key].append((j+1,i+1,text(a),text(b),v))
    s=[r for r in shapes.values() if len(r)>1]
    print('All complete word pairs of six or more runes',sum(map(len,shapes.values())),'repeated shapes',len(s))
    for r in s:print(r)
    if len(s)==1 and len(s[0])==2 and s[0][0][0]!=s[0][1][0] and all(t[-1] for t in s[0]):
        print('One cross-section pair with compatible labels. Exact conditional probability',1/28)
if __name__=='__main__':run(list(map(layout,load())))
