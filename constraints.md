\[
\boxed{
m=1,\quad n\ge 3
\;\Longrightarrow\;
\mathcal G_{n,m}=\varnothing
}
\]

\[
\boxed{
n\equiv 1 \pmod 2,
\qquad
m\equiv 0 \text{ or } 3 \pmod 4
\;\Longrightarrow\;
\mathcal G_{n,m}=\varnothing
}
\]

\[
\boxed{
\mathcal G_{n,m}=\varnothing
\quad\text{whenever}\quad
\left(m=1\right)
\;\lor\;
\left(
n\equiv1\pmod2
\;\land\;
m\equiv0,3\pmod4
\right)
}
\]

\[
\begin{gathered}
n \ge 3,\qquad m \ge 1,\\[2mm]
V_{n,m}
=
\left\{
(r,s,t)
\;\middle|\;
1\le r\le m,\;
s\in\mathbb Z/n\mathbb Z,\;
1\le t\le r
\right\},
\\[2mm]
N
=
|V_{n,m}|
=
\sum_{r=1}^{m} nr
=
\frac{nm(m+1)}{2}.
\end{gathered}
\]

\[
\rho(r,s,t)
=
(r,s+1,t),
\qquad
\sigma(r,s,t)
=
(r,-s,t),
\]

\[
D_n
=
\left\langle
\rho,\sigma
\;\middle|\;
\rho^n=\sigma^2=1,\;
\sigma\rho\sigma=\rho^{-1}
\right\rangle.
\]

\[
x:V_{n,m}\longrightarrow\{1,2,\ldots,N\},
\qquad
x\ \text{is bijective}.
\]

\[
R_r
=
\left\{
(r,s,t)\in V_{n,m}
\right\},
\qquad
|R_r|=nr.
\]

\[
S_s
=
\left\{
(r,s,t)\in V_{n,m}
\right\},
\qquad
|S_s|
=
\sum_{r=1}^{m}r
=
\frac{m(m+1)}{2}.
\]

\[
\sum_{v\in R_r}x(v)=A_r,
\qquad
1\le r\le m,
\]

\[
\left|
\sum_{v\in S_s}x(v)
-
\sum_{v\in S_{s'}}x(v)
\right|
\le 1,
\qquad
s,s'\in\mathbb Z/n\mathbb Z.
\]

\[
\sum_{v\in V_{n,m}}x(v)
=
\frac{N(N+1)}{2}.
\]

\[
\frac{1}{n}
\sum_{v\in V_{n,m}}x(v)
=
\frac{N(N+1)}{2n}
\]

\[
\sum_{v\in S_s}x(v)
\in
\left\{
\left\lfloor
\frac{N(N+1)}{2n}
\right\rfloor,
\left\lceil
\frac{N(N+1)}{2n}
\right\rceil
\right\}.
\]

\[
\text{If }2\mid n,\qquad
\iota(r,s,t)
=
\left(r,s+\frac n2,t\right),
\]

\[
x(v)+x(\iota(v))=N+1,
\qquad
v\in V_{n,m}.
\]

\[
A_r
=
\frac{|R_r|}{2}(N+1)
=
\frac{nr(N+1)}{2},
\qquad
1\le r\le m.
\]

\[
x\sim y
\iff
\exists g\in D_n
\quad
y(v)=x(g^{-1}v)
\quad
\text{for all }v\in V_{n,m}.
\]

\[
\boxed{
\begin{aligned}
\mathcal G_{n,m}
=
\Bigl\{
x:V_{n,m}\overset{\sim}{\longrightarrow}\{1,\ldots,N\}
\ \Bigm|\ &
\sum_{v\in R_r}x(v)
=
\frac{nr(N+1)}{2},
\\
&
\left|
\sum_{v\in S_s}x(v)
-
\sum_{v\in S_{s'}}x(v)
\right|
\le 1,
\\
&
x(v)+x(\iota(v))=N+1
\quad(2\mid n)
\Bigr\}
/D_n
\end{aligned}
}
\]
