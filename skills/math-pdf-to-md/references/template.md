---
title: "Titolo del capitolo"
tags:
  - probabilità
---

# Titolo del capitolo

```mermaid
flowchart TD
    A["Definizione"] --> B["Lemma 1.2"]
    B --> C["Teorema"]
```

## Prima sezione tematica

- $X$, $Y$ insiemi
- $X$ **finito** se $X = \varnothing$ oppure $\exists\, n \in \mathbb{N}_+ :\ X \sim I_n$

**Oss. 1.1.** $X$ finito e $X \neq \varnothing$ $\Rightarrow$

$$
\begin{cases}
X = \{x_1, x_2, \dots, x_n\} \\[6pt]
\text{ove } x_m = \varphi(m),\ m = 1, \dots, n
\end{cases}
$$

### Lemma 1.2

*Per ogni $n \ge 1$ di $\mathbb{N}$*

**(a)** $X \subset I_n$ e $X \neq \varnothing$ $\Rightarrow$ $\exists\, m \in I_n :\ X \sim I_m$;

**(b)** $I_n$ non è equipotente ad alcun suo sottoinsieme proprio.

**Dim. (a).** Testo della dimostrazione, con i rinvii come link:
per la [[#Lemma 1.2|ipotesi del lemma]], ...

$$
\begin{aligned}
\#(E_1 \cup E_2) &= \#(E_1 \setminus E_2) + \#(E_2 \setminus E_1) + \#(E_1 \cap E_2) = \\[12pt]
&= \#(E_1) + \#(E_2) - \#(E_1 \cap E_2).
\end{aligned}
$$

**Esempi.**

**(a)** Domanda dell'esempio, poi i passaggi in elenco.

![[fig-esempio.svg]]
