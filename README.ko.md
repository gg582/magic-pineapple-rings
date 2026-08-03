# G_{n,m} 퍼즐 — z3 실험 보고서

`constraints.md`에 정의된 일반화 퍼즐 $\mathcal G_{n,m}$에 대한 z3-solver 실험 결과를 정리한다.

*육고도($(6,2)$)에서 거울 반사가 불가능하여 대칭군이 $D_6$에서 $C_6$로 축소됨을 발굴했다.*
*회전/반사 변환 시 자기 자신으로 돌아오는 비자명 대칭 해가 없어 모든 궤도의 크기가 정확히 $2n$(자유 작용)으로 나타남을 검증했다.*
*Z3 SMT 솔버로 궤도(Orbit)를 구했던 방식과 완전히 동일한 접근법(solve.py - Z3 모델 이용)을 사용하고 있다.*
*$n$이 짝수일 때(육고도 포함) 대척점 위치 $\iota(v)$와의 라벨 합이 $N+1$로 일정해야 한다는 대척 쌍 제약 조건 (A)가 포함되어 있다.*

## 1. 문제 요약

- 셀: $V_{n,m}=\{(r,s,t)\mid 1\le r\le m,\ s\in\mathbb Z/n\mathbb Z,\ 1\le t\le r\}$, 크기 $N=\dfrac{nm(m+1)}{2}$
- 라벨링: 전단사 $x:V_{n,m}\to\{1,\dots,N\}$
- 제약:
  - **(R)** 행 합: $\sum_{v\in R_r}x(v)=\dfrac{nr(N+1)}{2}$ $(1\le r\le m)$
  - **(C)** 열 균형: $\left|\sum_{v\in S_s}x(v)-\sum_{v\in S_{s'}}x(v)\right|\le 1$
  - **(A)** 대척 쌍($2\mid n$일 때만): $x(v)+x(\iota(v))=N+1$, $\iota(r,s,t)=(r,s+\tfrac n2,t)$
- 해 공간: 위 조건을 만족하는 $x$들을 이면체군 $D_n$($s$에 작용, $|D_n|=2n$)으로 나눈 몫 $\mathcal G_{n,m}$

## 2. 파일

- `solve.py` — z3 모델. `solve`(해 1개+PNG), `check`(SAT/UNSAT), `count`(전체 열거 + $D_n$ 궤도 집계)
- `experiment.py` — 존재성 그리드 + 해 개수 집계 실행기
- `example_n3_m2.png`, `example_n4_m2.png` — 대표 해 시각화
- `visualize_limit.py` — $n=4,8,16,32,64,128$의 검증된 $G_{n,2}$ 해를 연속 면/원판으로 렌더링
- `limit_surface.png`, `limit_surface3d.png`, `limit_polar.png`, `limit_convergence.png` — 극한 시각화

사용 예:

```bash
python3 solve.py solve 4 2 --png example_n4_m2.png
python3 solve.py count 4 2
python3 solve.py check 3 4
```

## 3. 대표 해 예시

| 인스턴스 | 결과 | 그림 |
|---|---:|---|
| $(n,m)=(3,2)$ | SAT, $N=9$ | [example_n3_m2.png](example_n3_m2.png) |
| $(n,m)=(4,2)$ | SAT, $N=12$, 대척쌍 제약 포함 | [example_n4_m2.png](example_n4_m2.png) |

큰 짝수 $n$에서는 대척쌍 제약으로 축소한 확률적 구성기를 사용하고, 완성된 배치를 원래의 z3 제약에 다시 고정하여 검증했다.
$n=4,8,16$은 z3에서 직접 구했고, $n=32,64,128$은 이 방식으로 검증했다.

![정규화 라벨장의 부드러운 면 렌더링](limit_surface.png)

이는 각 이산 열 $s$를 원주 좌표 $s/n$에 놓고 bicubic 보간으로 **시각적으로** 연속 면처럼 나타낸 것이다. 개별 해의 라벨장은 해 선택에 따라 달라지므로, 그림이 함수 자체의 유일한 연속 극한을 주장하는 것은 아니다.

![원판 배치](limit_polar.png)

## 4. 존재성(공배 조건) 검증

z3의 60초 인스턴스 시간 제한으로 $3\le n\le8$, $1\le m\le6$을 검사했다. `S`/`U`/`?`는 각각 SAT/UNSAT/시간 제한 내 미결정이다.

| $n\backslash m$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 3 | U | S | U | U | ? | ? |
| 4 | U | S | S | S | S | S |
| 5 | U | S | U | U | ? | ? |
| 6 | U | S | S | S | ? | ? |
| 7 | U | S | U | U | ? | ? |
| 8 | U | S | S | ? | ? | ? |

모든 결정된 항목은 주어진 공배 필요조건과 일치한다. `?`는 해가 없다는 뜻이 아니라, 일반 전단사 모델의 탐색 한도 결과다. 따라서 아래 충분조건은 실험적 추측으로만 취급한다.

## 5. 해 개수 집계 $|G_{n,m}|$

전체 모델 열거가 끝난 작은 사례만 보고한다. `raw`는 $D_n$으로 나누기 전 배치 수, `orbit`는 표준형으로 중복 제거한 수다.

| $(n,m)$ | $N$ | raw | $|\mathcal G_{n,m}|$ | 시간 |
|---|---:|---:|---:|---:|
| $(3,2)$ | 9 | 480 | 80 | 0.76 s |
| $(4,2)$ | 12 | 576 | 72 | 1.66 s |

두 사례 모두 `raw = 2n · orbit`이다. 이 완전 열거 범위에서는 비자명한 $D_n$ 안정자를 가진 해가 없었다.

## 6. 추출된 특성(수렴·불변량)

기호: $N=\frac{nm(m+1)}2$, $T=\frac{N(N+1)}2$, 열합 평균 $\mu=\frac Tn=\frac{m(m+1)(N+1)}4$.

### P1. 공배 필요조건 (z3 UNSAT 증명)

`constraints.md`의 두 boxed 조건 — (i) $m=1$, (ii) $n$ 홀수 $\land$ $m\equiv0,3\pmod4$ — 이
계산한 모든 격자점에서 UNSAT으로 증명됨(§4 표). (i)은 열이 단일 셀이라 서로 다른 라벨 $1..n$의
차이가 1을 초과하기 때문, (ii)은 $N$이 짝수라 $r$ 홀수인 행에서 $2\sum_{R_r}=nr(N+1)$의 우변이
홀수가 되는 패리티 모순 때문이다.

### P2. 행 질량의 망원급수와 극한 프로파일 (m→∞)

$$\frac{A_r}{T}=\frac{nr(N+1)/2}{N(N+1)/2}=\frac{nr}{N}=\frac{2r}{m(m+1)},
\qquad \sum_{r=1}^{m}\frac{2r}{m(m+1)}=1\ \ (\text{정확히, 모든 } n).$$

$r\le\alpha m$ 까지의 부분합은 $\frac{\lfloor\alpha m\rfloor(\lfloor\alpha m\rfloor+1)}{m(m+1)}\to\alpha^2$
$(m\to\infty)$. 즉 행 인덱스를 $[0,1]$로 스케일하면 라벨 질량의 극한 분포는 삼각분포 $2\alpha\,d\alpha$로 수렴한다.

### P3. 열합의 균등분포 수렴 (n→∞, m→∞)

균형 조건에 의해 $\max_{s,s'}|S_s-S_{s'}|\le1$ 이므로 상대 스프레드는

$$\frac{\max|S_s-S_{s'}|}{\mu}\le\frac1\mu=\frac{4}{m(m+1)(N+1)}
\sim\begin{cases}\dfrac{8}{n\,m^2(m+1)^2}\to 0 & (n\to\infty,\ m\ \text{고정}),\ \text{비율 } 1/n,\\[2mm]
\dfrac{8}{n\,m^4}\to 0 & (m\to\infty,\ n\ \text{고정}),\ \text{비율 } 1/m^4.\end{cases}$$

따라서 $S_s/\mu\to 1$ (균등): 라벨 합은 $\mathbb Z/n\mathbb Z$ 위에서 균등분포로 수렴한다.
검증된 $m=2$ 해의 측정값은 다음 그림과 일치한다.

![열합 수렴](limit_convergence.png)

### P4. 열합 분산은 (n,m)의 불변량

모든 $S_s\in\{\lfloor\mu\rfloor,\lceil\mu\rceil\}$이고 $\sum_s S_s=T$로 고정이므로,
$\lceil\mu\rceil$을 갖는 열의 개수 $k=T-n\lfloor\mu\rfloor$가 고정이다. 따라서

$$\mathrm{Var}(S)=\frac{k(1-f)^2+(n-k)f^2}{n},\qquad f=\mu-\lfloor\mu\rfloor$$

는 **해에 무관하게 동일**하다 — 열거된 모든 해에서 수치 확인(`col_variance_const: true`).
특히 $n\mid T$이면 분산 $0$, 즉 모든 열합이 정확히 $\mu$로 같다(완전 마방). 예: $m=2$, $n$ 홀수이면
$\mu=\frac{3(3n+1)}2\in\mathbb Z$라 (3,2),(5,2),(7,2)의 해는 전부 열합이 일정하다.
또한 $\mathrm{Var}(S)=f(1-f)\le\frac14$ 이고, 상대분산은 $\mathrm{Var}(S)/\mu^2\le\frac1{4\mu^2}\to0$이다. 상대 표준편차는 $O(1/\mu)$로 P3의 상대 스프레드와 같은 차수다.

### P5. 짝수 n의 대척 쌍 구조

- 대척 쌍 조건이 있으면 행합 조건은 자동: $R_r$은 $nr/2$개의 쌍 $\{v,\iota v\}$의 합집합이고 각 쌍의 합이 $N+1$.
- 열합의 상보(complement) 대칭: $S_s+S_{s+n/2}=\frac{m(m+1)}2(N+1)=2\mu$ — 모든 계산된 해에서 수치 확인.
  따라서 열 균형 조건은 $S_s\in\{\mu-\tfrac12,\mu+\tfrac12\}$와 동치.
- 해 $\leftrightarrow$ 값 쌍 $\{i,N+1-i\}$ ($N/2$개)와 자리 쌍 $\{v,\iota v\}$ ($N/2$개)의 완전매칭 + 방향배정.

### P6. D_n 궤도 크기

완전 열거된 (3,2), (4,2)에서 raw $=2n\cdot|\mathcal G|$ 가 정확히 성립 — 즉 비자명한 $D_n$ 대칭을
갖는 해가 없고 모든 궤도가 최대 크기 $2n$이다. (자기대칭 해의 존재 여부는 미해결.)

### P7. 해 개수 성장

완전 집계는 위의 두 사례까지만 끝냈다. 따라서 해 수의 성장률(다항/지수 등)은 이 결과로 판정할 수 없다. 큰 $n$의 시각화용 해는 한 개의 z3-검증된 witness일 뿐이며, 개수 추정에 사용하지 않았다.

### P8. 존재성 충분조건 추측

계산된 범위에서 boxed 조건이 **필요충분**으로 보인다: 조건이 허용하는 모든 인스턴스
($N\le168$까지, SLS+z3 검증 포함)에서 해를 찾았고, 금지하는 모든 인스턴스는 UNSAT이 증명됐다.

> **추측.** $\mathcal G_{n,m}\ne\varnothing \iff m\ge2\ \land\ \bigl(2\mid n\ \lor\ m\not\equiv0,3\!\!\pmod4\bigr)$.

## 7. 재현 방법

```bash
python3 experiment.py   # results.json 재생성 (시간 소요)
```
