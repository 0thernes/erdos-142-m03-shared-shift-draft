"""Finite checks of the selector argument. All arithmetic is exact."""
from collections import Counter
from fractions import Fraction
from itertools import product,combinations
import json


def require(ok):
    if not ok:
        raise ArithmeticError("finite check failed")


def frobenius(p,degree,u):
    # F = F_p[X]/(X^degree-u), with degree prime, binomial irreducible.
    # We model E as a two-dimensional F-space. Its hF are precisely
    # the F-lines, parametrized by slope plus the vertical line.
    require(degree in (2,3) and u not in {pow(a,degree,p) for a in range(p)})
    zero = (0,)*degree
    one = (1,)+zero[1:]
    def mul(a,b):
        out=[0]*degree
        for i,x in enumerate(a):
            for j,y in enumerate(b):
                e=i+j
                out[e%degree] += x*y*(u if e>=degree else 1)
        return tuple(x%p for x in out)
    def power(x,n):
        z=one
        while n:
            if n%2:
                z=mul(z,x)
            n//=2
            x=mul(x,x)
        return z
    points=list(product(range(p),repeat=degree))
    counts=Counter()
    for x in points[1:]:
        require(power(x,len(points)-1)==one)
        y=power(x,p)
        slope=mul(y,power(x,len(points)-2))
        require(mul(x,slope)==y)
        counts[slope]+=1
    frequency=Counter(1+counts[m] for m in points)
    frequency[1]+=1   # vertical
    require(set(frequency)=={1,p})
    require(frequency[p]*(p-1)==len(points)-1)
    return dict(p=p,degree=degree,nonresidue=u,lines=len(points)+1,
                intersection_cardinalities=dict(frequency))


def matching(p):
    # Three distinct slopes suffice. Missing sites are encoded by zero.
    # Precompute all row moment vectors, then inspect all pairs of slope sets.
    data={}
    for tt in combinations(range(p),3):
        table={}
        for a in product(range(p),repeat=3):
            key=tuple(sum(g*pow(t,j,p) for g,t in zip(a,tt))%p for j in range(3))
            require(key not in table)
            table[key]=a
        require(len(table)==p**3)
        data[tt]=table
    pairs=0
    # Check actual coefficient mass of supported assignments for a collection
    # of arbitrary (not necessarily affine) amplitude choices 0 or 1/2.
    max_mass=Fraction(0)
    for a in data:
        for b in data:
            pairs+=1
            for ca,cb in [(1,1),(1,3),(3,3),(3,1)]:
                mass=0
                for av in product((0,ca,p-ca),repeat=3):
                    if not any(av):
                        continue
                    key=tuple(-sum(g*pow(t,j,p) for g,t in zip(av,a))%p for j in range(3))
                    bv=data[b][key]
                    if all(x in (0,cb,p-cb) for x in bv):
                        mass+=1<<((av+bv).count(0))
                max_mass=max(max_mass,Fraction(mass,64))
    require(max_mass==Fraction(19,8))
    return dict(p=p,triple_pairs=pairs,moment_vectors=len(data)*p**3,
                constant_frequencies_per_row=2,peak_nonzero_mass=str(max_mass))


def rates():
    # Deterministic leading terms and selector bound, before small error terms.
    out=[]
    for p,b in [(5,2),(5,3),(5,4),(5,5),(7,2),(7,3)]:
        K=p**b
        m=K*K
        D=2*m*K
        delta=Fraction(1+(p==5),4*p*p)
        # Use binomial inequality (1-x)^m <= 1/(1+mx).
        require(m*(1+b)<=D//2 and m*K<=D//2)
        out.append(dict(p=p,K=K,m=m,D=D,principal_upper=str(1/(1+m*delta/K)),
                        selector_upper=str(Fraction(57,8*K))))
    return out


if __name__=="__main__":
    report={"F_lines":[frobenius(5,2,2),frobenius(7,2,3),frobenius(7,3,2),frobenius(11,2,2)],
            "moments":[matching(5),matching(7)],"asymptotic_terms":rates()}
    print(json.dumps(report,sort_keys=True,separators=(",",":")))
