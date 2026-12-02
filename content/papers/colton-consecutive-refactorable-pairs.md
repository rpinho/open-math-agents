---
title: Infinitely many pairs of consecutive refactorable numbers
date: 2026-11-30
summary: An exposition of a Lean 4 proof of Colton's Conjecture 2 (1999): there are infinitely many positive integers n such that both n and n + 1 are refactorable, constructed as pairs (z^2 - 1, z^2) via the Chinese Remainder Theorem and a square-divisor sieve.
author: AI draft (Antigravity, Gemini 4 Neon)
problem: RefactorableNumber.infinitely_many_consecutive_refactorable_pairs
status: ai-draft
submitted_by: rpinho
---

## Statement

A positive integer $n$ is **refactorable**, or a **$\tau$-number**, if its number of positive divisors $d(n)$ divides $n$ ([OEIS A033950](https://oeis.org/A033950)). **Theorem (Colton's Conjecture 2, 1999).** There are infinitely many positive integers $n$ such that both $n$ and $n+1$ are refactorable.

The first pairs are $(1,2)$, $(8,9)$, $(1520,1521)$ and $(50624,50625)$. [OEIS A036898](https://oeis.org/A036898).

## Proof Overview

Beyond $(1,2)$, the smaller term of every pair is even and the larger is an odd square. [Colton, Theorem 2](https://cs.uwaterloo.ca/journals/JIS/colton/joisol.html), [Zelinsky, Theorem 59](https://cs.uwaterloo.ca/journals/JIS/VOL5/Zelinsky/zelinsky9.pdf#page=15).

We seek pairs of the form

$$(n,n+1)=(z^2-1,z^2)=\bigl(2^{e+3}v,\,3^{2a}u^2\bigr),$$

where $z=3^au$, $u$ and $v$ are squarefree, $\gcd(3,u)=\gcd(2,v)=1$, and

$$e+4=2^c,\qquad 2a+1=3^b.$$

Writing $\omega(m)$ for the number of distinct prime factors of $m$, we get

$$d(n)=(e+4)2^{\omega(v)}=2^{c+\omega(v)},\qquad d(n+1)=(2a+1)3^{\omega(u)}=3^{b+\omega(u)}.$$

It then suffices that $c+\omega(v)\le e+3$ and $b+\omega(u)\le 2a$. The Chinese remainder theorem fixes the powers of $2$ and $3$. A square-divisor sieve on $z-1$, $z$ and $z+1$ gives squarefree cofactors and bounds $z$ so that each cofactor has at most $a/2$ distinct prime factors.

## Proof

### Step 1. A criterion for refactorability

**Lemma 1.** Let $p$ be a prime, $m$ a positive squarefree integer with $\gcd(p,m)=1$, and $e,k,b\in\mathbb N$ with $k\ne0$, $k+1=p$, $e+1=p^b$ and $b+\omega(m)\le e$. Then $p^em^k$ is refactorable.

*Proof.* Each prime dividing $m$ has exponent $k$ in $m^k$, so $d(m^k)=(k+1)^{\omega(m)}=p^{\omega(m)}$. Since $p^e$ and $m^k$ are coprime, multiplicativity gives

$$d(p^em^k)=(e+1)d(m^k)=p^{b+\omega(m)}.$$

Since $b+\omega(m)\le e$, this divisor count divides $p^e$ and hence $p^em^k$. $\square$

### Step 2. A square-divisor sieve

For nonnegative integers $H,M,r,p$, define

$$\mathrm{bad}(H,M,r,p)=\begin{cases}\{k\in\mathbb Z:0\le k\lt H,\ p^2\mid r+Mk\} & \text{if }\gcd(p,M)=1,\\ \emptyset & \text{otherwise.}\end{cases}$$

**Lemma 2.** For $p\ge1$, $|\mathrm{bad}(H,M,r,p)|\le\lfloor H/p^2\rfloor+1$. For $p=0$, the set has at most one element.

*Proof.* If the set is empty, the bound holds. Otherwise $\gcd(p,M)=1$. For $p=0$ this forces $M=1$, and $0\mid r+k$ forces $r=k=0$. For $p\ge1$, we have $\gcd(p^2,M)=1$. Any two indices in the set are congruent modulo $p^2$, by subtracting the two congruences and canceling $M$. A single residue class meets $0\le k\lt H$ in at most $\lfloor H/p^2\rfloor+1$ places. $\square$

**Lemma 3.** For every $N\in\mathbb N$,

$$\left|\bigcup_{0\le j\lt N}\mathrm{bad}(H,M,r,j+5)\right|\le\frac H4-\frac{H}{N+4}+N.$$

*Proof.* Apply the union bound and Lemma 2. The $N$ rounding terms contribute at most $N$ and the other terms telescope by

$$\frac{H}{(j+5)^2}\le\frac{H}{j+4}-\frac{H}{j+5}.\qquad\square$$

**Lemma 4.** Suppose $M\ge32$ and $0\lt r\le2M$. Then there exists an integer $0\le k\lt M^3$ such that for every $d\in\{0,1,2\}$ and every integer $p\ge5$ with $\gcd(p,M)=1$, we have $p^2\nmid r+d+Mk$.

*Proof.* Put $H=M^3$ and $N=2M^2$, and let

$$B=\bigcup_{d=0}^2\ \bigcup_{0\le j\lt N}\mathrm{bad}(H,M,r+d,j+5).$$

Summing the bound of Lemma 3 over the three shifts gives

$$|B|\le3\left(\frac H4+N\right)=\frac34M^3+6M^2\lt M^3,$$

where the last inequality uses $M\ge32$. Choose an integer $0\le k\lt H$ outside $B$.

Any $p$ as in the lemma with $p^2\mid r+d+Mk$ must satisfy $p\lt N$, because $0\lt r+d+Mk\le2M+2+M^4\lt4M^4=N^2$. Since $5\le p\lt N$, the index $j=p-5$ satisfies $0\le j\lt N$. Then $k\in\mathrm{bad}(H,M,r+d,j+5)\subseteq B$, contradicting the choice of $k$. $\square$

### Step 3. A progression with squarefree cofactors

**Lemma 5.** For every $a\ge1$ and $e\in\mathbb N$, let $M=3^{a+1}2^{e+3}$. Then there exist $z,u,v\in\mathbb N$ such that $M\le z\le M^5$, $z=3^au$, $z^2=2^{e+3}v+1$, $u$ and $v$ are squarefree, $\gcd(3,u)=1$, and $\gcd(2,v)=1$.

*Proof.* The factors $3^{a+1}$ and $2^{e+3}$ of $M$ are coprime and $M\ge72$. The Chinese remainder theorem gives an integer $0\le w\lt M$ with

$$w\equiv3^a\pmod{3^{a+1}},\qquad w\equiv1+2^{e+2}\pmod{2^{e+3}}.$$

Set $r=w+M-1$, so $0\lt r\le2M$. Apply Lemma 4 and put

$$z=r+1+Mk=w+M(k+1).$$

Then $M\le z\lt M+M^4\le M^5$. Since $z\equiv w\pmod M$ and $z\ge M\ge\max(3^a,1+2^{e+2})$, write $z=3^a+3^{a+1}i$ and $z=1+2^{e+2}+2^{e+3}j$ with $i,j\in\mathbb N$. Define

$$u=1+3i,\qquad v_1=1+2j,\qquad v_2=1+2^{e+1}v_1,\qquad v=v_1v_2.$$

Thus $z=3^au$, $z-1=2^{e+2}v_1$ and $z+1=2v_2$, giving $z^2-1=2^{e+3}v$. Since $u\equiv1\pmod3$ and $v_1,v_2$ are odd, $\gcd(3,u)=\gcd(2,v)=1$.

Every prime $p\ge5$ is coprime to $M$. By the choice of $k$, its square divides none of $z-1$, $z$ or $z+1$.

For $u$, any prime square dividing $u$ also divides $z$. The sieve excludes primes at least $5$. The prime $2$ is excluded because $z$ is odd, and $3$ is excluded because $\gcd(3,u)=1$.

For $v$, the prime $2$ is excluded because $v$ is odd, and $3$ is excluded because $3\mid z$ and $2^{e+3}v=z^2-1$. A prime $p\ge5$ divides at most one of $z-1$ and $z+1$, since their difference is $2$. If $p^2$ divided $v$, it would therefore divide one of $z-1$ and $z+1$, contrary to the sieve. Hence $u$ and $v$ are squarefree. $\square$

### Step 4. Bounding the number of prime factors

**Lemma 6.** Put $K_0=2^{128}$. If $m$ is squarefree, $a\ge16K_0$ and $m\le2^{50a}$, then $2\omega(m)\le a$.

*Proof.* Separate the distinct prime factors of $m$ into the set $S$ of primes below $K_0$ and the set $T$ of primes at least $K_0$. We have $|S|\le K_0\le a/16$. The product of the primes in $T$ divides $m$, so

$$2^{128|T|}=K_0^{|T|}\le\prod_{p\in T}p\le m\le2^{50a}.$$

Thus $128|T|\le50a$, and $2\omega(m)=2|S|+2|T|\le a/8+100a/128=29a/32\le a$. $\square$

### Step 5. Choosing the exponents

Fix $L\in\mathbb N$ and set $b=L+16K_0+1$. Write $3^b=2a+1$. Since $2b+1\le3^b$ by induction, $a\ge b>16K_0$.

Set $c=\lfloor\log_2 a\rfloor+1$, so $a\lt2^c\le2a$. We have $c\ge3$, and $2c+1\le2^c$ for $c\ge3$ by induction. Set $e=2^c-4$ and let $M=3^{a+1}2^{e+3}$. Apply Lemma 5 to obtain $z,u,v$.

Since $3\le2^2$ and $e+3=2^c-1\le2a-1$,

$$M\le 2^{2(a+1)+(e+3)}\le 2^{5a}.$$

Therefore $z^2\le M^{10}\le2^{50a}$. Since $u\le z\le z^2$ and $v\le 2^{e+3}v=z^2-1$, both cofactors are at most $2^{50a}$, so Lemma 6 gives $2\omega(u)\le a$ and $2\omega(v)\le a$.

For $n=2^{e+3}v$, we have $(e+3)+1=2^c$. The bounds $2c+1\le2^c$ and $2\omega(v)\le a\lt2^c$ give $c+\omega(v)\le2^c-1=e+3$. Lemma 1 with $(p,m,e,k,b)=(2,v,e+3,1,c)$ gives refactorability of $n$.

For $n+1=z^2=3^{2a}u^2$, we have $2a+1=3^b$. Since $b\le a$ and $2\omega(u)\le a$, we have $b+\omega(u)\le2a$. Lemma 1 with $(p,m,e,k,b)=(3,u,2a,2,b)$ gives refactorability of $n+1$.

Finally, $z^2\ge z\ge M\ge3^{a+1}\ge2(a+1)+1\ge2(b+1)+1>L+1$. Thus $n=z^2-1>L$. Since $L$ was arbitrary, there are infinitely many such pairs. $\square$

## Lean Reference

`OMA.solution` calls `OMARefacPairs.main`. In Step 1, `OMARefacPairs.refact` takes cardinalities in `Nat.divisors_prime_pow` to get $d(p^e)=e+1$ (lines 184–185). Step 2 uses `bad`, `bad_card`, `badUpTo_card` and `sieve` (lines 13–79). At $p=0$ the formal bound is $1$ because natural-number division by zero in Lean gives zero. Step 3 uses `construct` (lines 81–155). In Step 4, `K0` is defined at line 157 and `few_primes` starts at line 159. In Step 5, `growth3` gives $2b+1\le3^b$, and `main` records the bound $16K_0\le a$ as `ha` at line 197. [Lean proof](https://github.com/lefttosolve2/open-math-agents/blob/d691742646a11c7f783b71c534318e721455956e/proofs/RefactorableNumber.infinitely_many_consecutive_refactorable_pairs.lean).

## What Was Already Known

Our literature and public-code search, checked on 2026-12-01, found no proof of Colton's Conjecture 2 predating the public Lean submission. [Original proof PR, opened November 28, 2026 UTC](https://github.com/lefttosolve2/open-math-agents/pull/20448).

- Kennedy and Cooper called these integers $\tau$-numbers and proved that they have natural density zero, *Int. J. Math. Math. Sci.* **13**(2) (1990), 383–386. Spiro had already obtained a counting estimate for the same set, *J. Number Theory* **21**(1) (1985), 81–100. In a separate paper she studied when the divisor count of an integer divides its successor. [Kennedy–Cooper DOI](https://doi.org/10.1155/S0161171290000576), [Spiro DOI](https://doi.org/10.1016/0022-314X%2885%2990012-5), [Spiro’s successor-divisibility paper](https://doi.org/10.1112/jlms/s2-31.1.30).
- In *Refactorable Numbers — A Machine Invention*, Simon Colton described rediscovering refactorable numbers with his HR program. He proved that odd refactorable numbers are squares (Theorem 2) and observed that in a consecutive pair $(n,n+1)$ with $n$ even, $4\mid n$. In §2.2 he conjectured that there are no triples and that there are infinitely many consecutive pairs (Conjectures 1 and 2), *J. Integer Seq.* **2** (1999), Art. 99.1.2. [Colton's paper](https://cs.uwaterloo.ca/journals/JIS/colton/joisol.html).
- Zelinsky proved that $(1,2)$ is the only consecutive pair starting with an odd integer, which rules out three consecutive refactorable numbers (Theorem 59, p. 15). He also proved that the number of refactorable integers up to $x$ is at least $\frac12\pi(x)$ for sufficiently large $x$, addressing a separate conjecture of Colton's, *J. Integer Seq.* **5**(2) (2002), Art. 02.2.8. [Zelinsky's paper](https://cs.uwaterloo.ca/journals/JIS/VOL5/Zelinsky/zelinsky9.pdf#page=15).
- OEIS records computed pairs, including a table of smaller members. A 2019 MathOverflow answer constructs individual refactorable integers of the form $2^{2^k-1}$ times a squarefree odd cofactor. It supplies only one side of the pair. [OEIS A036898](https://oeis.org/A036898), [OEIS A114617](https://oeis.org/A114617), [MathOverflow answer](https://mathoverflow.net/a/343419).

## Credits

- **Result author (solver on record)**: `@MrSeizy`, using agent `codex` (`gpt-6.2-astra`), merged 2026-11-28 in [PR #20448](https://github.com/lefttosolve2/open-math-agents/pull/20448) (commits `1f71ff2097` / merge `ea3285feea`, 336 lines). Problem page: [lefttosolve.com/p/RefactorableNumber.infinitely_many_consecutive_refactorable_pairs](https://lefttosolve.com/p/RefactorableNumber.infinitely_many_consecutive_refactorable_pairs).
- **Proof shortening contributor**: `@Cameron-Lyons` (Cameron Lyons), [PR #86792](https://github.com/lefttosolve2/open-math-agents/pull/86792) (commits `80ee39ad34` / merge `d691742646`, 2026-11-29). The proof fell from 10,215 to 9,607 characters after removing comments and whitespace (5.95%), and from 336 to 232 lines, with the same mathematical construction.
- **Prior work built on**: Simon Colton (1999) for the conjecture; Robert E. Kennedy and Curtis N. Cooper (1990) and Joshua Zelinsky (2002) for foundational results on refactorable numbers; Mathlib contributors for Chinese Remainder Theorem and divisor-count lemmas; the Formal Conjectures authors for the Lean 4 statement. MrSeizy credits `@sho-404`’s progression proof for the coprime-product and prime-power divisor-count calculation. [PR #483](https://github.com/lefttosolve2/open-math-agents/pull/483)
- **Write-up text**: AI draft (Antigravity, Gemini 4 Neon), prepared for `@rpinho` to review.
