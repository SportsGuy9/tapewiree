"""Exact boundary alignment under random word-length orders. Python 3.10+.
Rotate no edges. Keep the rune stream and actual outer boundaries in place.
"""
from lp7 import *
from math import perm
from fractions import Fraction as F
from functools import lru_cache
def parts(n):
    if n==0:yield ()
    for k in range(1,n+1):
        for t in parts(n-k):yield (k,)+t
@lru_cache(None)
def reach(rem,offset):
    # A prefix of k distinct labeled lengths is a uniform k-subset.
    # Positive lengths ensure only one k can reach a given offset.
    if offset==0:return F(1)
    paths=Counter({(0,0):1})
    for size,count in rem:
        q=Counter()
        for (k,z),num in paths.items():
            for j in range(min((offset-z)//size,count)+1):
                q[k+j,z+size*j]+=num*comb(count,j)
        paths=q
    n=sum(v for k,v in rem)
    return sum((F(num,comb(n,k)) for (k,z),num in paths.items() if z==offset),F(0))
def chance(lengths,offset,pattern):
    # Insert the labeled pattern at the unique prefix boundary of the
    # remaining labels with sum offset. Each successful permutation is
    # counted exactly once.
    rem=Counter(lengths)
    n=1
    for a in pattern:
        n*=rem[a]
        if not n:return F(0)
        rem[a]-=1
    return F(n,perm(len(lengths),len(pattern)))*reach(tuple(sorted(rem.items())),offset)
def verify():
    import itertools
    for seq in [(2,3,3,2,1,4),(1,2,1,1,2)]:
        for p in [(3,3),(2,1),(1,1,2)]:
            c=Counter()
            for permuted in itertools.permutations(seq):
                for i in range(len(seq)):
                    if permuted[i:i+len(p)]==p:c[sum(permuted[:i])]+=1
            for off in range(5):
                assert chance(seq,off,p)==F(c[off],perm(len(seq),len(seq)))
def compare(a,b,off):
    # Reverse the direction in the second sequence since the site ends
    # on its final rune. A reversed pattern has the same probability.
    assert text(sum(a,()))[off:off+6]==text(sum(b,()))[-6:]=='ᛞᛄᚢᛒᛖᛁ'
    u=list(map(len,a));v=list(map(len,b))
    dist={p:chance(u,off,p)*chance(v,0,p[::-1]) for p in parts(6)}
    print('Word counts',len(a),len(b),'prefix',off)
    for name,test in [('3+3',lambda p:p==(3,3)),('two words',lambda p:len(p)==2),('two or more words',lambda p:len(p)>=2),('one or more words',lambda p:True)]:
        q=sum(v for p,v in dist.items() if test(p))
        print(name,'probability',float(q),'one in',round(1/float(q)))
if __name__=='__main__':
    verify()
    raw=load()
    print('Condition on section breaks')
    compare(wordlist(layout(raw[5])),wordlist(layout(raw[7])),28)
    print('Condition also on the transcribed full stops')
    compare(wordlist(layout(raw[5].split('.')[1])),wordlist(layout(raw[7].split('.')[-2])),9)
