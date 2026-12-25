---
title: "Why PCA Finds Cosines in Pure Noise"
date: 2026-12-26T01:30:00+09:00
draft: false
tags: ["PCA", "random walk", "protein dynamics", "molecular dynamics", "time series", "machine learning"]
categories: ["Primers"]
summary: "Run PCA on a high-dimensional random walk and you get smooth cosines and a neat curve, although the data has no structure. Why it happens, and how to check your own data for it."
math: true
ShowToc: false
cover:
  image: "pc1-pc2-curve.png"
  alt: "The first two principal components of a random walk form a smooth U-shaped curve"
  relative: true
  hiddenInSingle: true
---

Principal component analysis (PCA) is often the first thing we try on high-dimensional data. We plot the first two components, see a clean curve, and start to explain it. In protein simulations, for example, such a curve can look like a protein moving from one shape to another.

But a random walk, which has no structure to discover, gives the same clean curve. This article shows the effect in a short simulation, explains where it comes from, and gives a simple check for your own data.

## The experiment

Take a walker in 1,000 dimensions. At each step, add an independent random number to every coordinate. After 10,000 steps we have a table with one row per step and one column per dimension. Then we run PCA on it.

```python
import numpy as np

steps, dims = 10_000, 1_000
rng = np.random.default_rng(0)

walk = rng.standard_normal((steps, dims)).cumsum(axis=0)
walk -= walk.mean(axis=0)                       # PCA works on centred data

U, S, Vt = np.linalg.svd(walk, full_matrices=False)
pcs = U * S                                     # projections: one column per component
explained = S**2 / np.sum(S**2)
print(explained[:2].sum())                      # about 0.76
```

Two components out of 1,000 explain 76% of the variance. For most datasets we would call that a strong low-dimensional signal. Here it is noise.

Plotted against time, the components are almost perfect cosines. The first completes half a period, the second a full period, the third one and a half, and so on.

![The first four principal components of a random walk plotted against the step number, each lying close to a dashed cosine](pcs-over-time.png)

If we plot the first component against the second, the half cosine and the full cosine together draw a smooth U shape. Curves made from two cosines in this way are called Lissajous curves.

![The first principal component against the second, coloured by step number, forming a U shape from start to end](pc1-pc2-curve.png)

## Where the cosines come from

PCA has two equivalent views. We can compare dimensions with each other, or we can compare time steps with each other. In the second view, the values of a component over time form an eigenvector of the table of dot products between every pair of time steps. This view explains the cosines.

**Step 1: compare two moments of the walk.** Let the walk run from time 0 to time 1. In one dimension, the positions at times $s$ and $t$ share all the random steps up to the earlier of the two times, and nothing after it. So their covariance is $\min(s,t)$, up to a constant factor.

**Step 2: average over many dimensions.** PCA uses the similarity between times $s$ and $t$, summed over all dimensions. Each dimension is an independent walk, so with many dimensions the randomness averages out and only $\min(s,t)$ is left. This is why the result is so regular.

**Step 3: write the equation for a component.** Let $f(t)$ be a principal component as a function of time. From the second view, it is an eigenfunction of the similarity $\min(s,t)$. PCA also subtracts the mean from the data. This makes the mean of $f$ zero and subtracts a constant $c$ on the right:

$$\lambda f(s) = \int_0^1 \min(s,t)\, f(t)\, dt - c = \int_0^s t\, f(t)\, dt + s\int_s^1 f(t)\, dt - c.$$

**Step 4: differentiate twice.** In the first derivative, the two terms $s f(s)$ from the moving limits cancel:

$$\lambda f'(s) = \int_s^1 f(t)\, dt, \qquad \lambda f''(s) = -f(s).$$

The second equation is the one for a vibrating string, so its solutions are sines and cosines. The first equation fixes the ends. At $s=1$ the integral is empty, so $f'(1)=0$. At $s=0$ it is the integral of $f$ over the whole walk, which is zero because $f$ has mean zero, so $f'(0)=0$. Waves that are flat at both ends are cosines with a whole number of half periods:

$$f_k(t) = \cos(k\pi t), \qquad \lambda_k = \frac{1}{k^2\pi^2}, \qquad k = 1, 2, 3, \dots$$

**Step 5: get the explained variance.** The share of component $k$ is $\lambda_k$ divided by the sum of all of them. Since $\sum 1/k^2 = \pi^2/6$, the share is $6/(\pi^2 k^2)$. The simulation agrees:

| Component | Theory | Simulation |
|---|---|---|
| 1 | 60.8% | 62.2% |
| 2 | 15.2% | 14.1% |
| 3 | 6.8% | 6.7% |
| 4 | 3.8% | 3.7% |
| 5 | 2.4% | 2.4% |

Hess (2000) derived these cosines for random diffusion in the context of protein simulations. Antognini and Sohl-Dickstein (2018) prove the result for long walks in high dimensions and compare it with the training paths of neural networks.

## Dimensions matter more than steps

Step 2 needs many dimensions, not many steps. To test this, I measured the absolute correlation between a component and its expected cosine, averaged over repeated walks (200 for 10 and 100 dimensions, 20 for 1,000).

| Dimensions | Steps | PC1 | PC5 |
|---|---|---|---|
| 10 | 500 | 0.94 | 0.31 |
| 10 | 8,000 | 0.94 | 0.33 |
| 100 | 500 | 1.00 | 0.85 |
| 100 | 8,000 | 1.00 | 0.85 |
| 1,000 | 500 | 1.00 | 0.99 |
| 1,000 | 8,000 | 1.00 | 0.99 |

A walk 16 times longer makes no real difference. More dimensions make the cosines cleaner, so high-dimensional data is where this effect is most convincing and most misleading.

## How to check your own data

**Measure the cosine content.** This is the squared correlation between a component and its expected cosine:

```python
def cosine_content(pc, k):
    """How much component k (1, 2, 3, ...) looks like random diffusion: 0 to 1."""
    t = (np.arange(len(pc)) + 0.5) / len(pc)
    return np.corrcoef(pc, np.cos(k * np.pi * t))[0, 1] ** 2

print([round(cosine_content(pcs[:, k - 1], k), 2) for k in range(1, 6)])
```

In the simulation above, the first five components all score 0.98 or higher. A value near 1 does not prove that your data is a random walk, because a real slow trend can also look like half a cosine. It does mean that the curve alone is not evidence of structure. For protein simulations, Hess (2002) uses the cosine content as a sign of whether the sampling has converged. A high value suggests that the simulation is too short.

**Look at the weights, not only the projections.** Each component also has one weight per original dimension. For the random walk, these weights look like noise:

![The weights of the first principal component across the 1,000 dimensions, scattered randomly around zero](pc1-weights.png)

Real structure often shows up here. In the PCA of interest-rate curves, the weights across maturities form smooth shapes that are read as the level, slope and curvature of the curve ([Bjerring, 2019](https://bjerring.github.io/bonds/2019/10/16/the-yield-curve-and-its-components.html)). Smooth weights show that neighbouring dimensions move together. They do not show that the curve over time means anything, so use both checks.

## Beyond the simple random walk

The same shapes appear elsewhere. Diaconis, Goel and Holmes (2008) study the related "horseshoes" that appear when data has a hidden ordering, using votes in the US House of Representatives. Antognini and Sohl-Dickstein also analyse walks with momentum and the Ornstein-Uhlenbeck process, a random walk that is pulled back towards a centre. Once the pull has had time to act, the clean cosines fade. I would like to try fractional Brownian motion next, where the steps are correlated over long times.

The lesson is simple. Before you explain a smooth curve in a PCA plot, ask whether a random walk would have drawn it too.

## References

- Hess, B. (2000). Similarities between principal components of protein dynamics and random diffusion. *Physical Review E*, 62, 8438–8448. [doi:10.1103/PhysRevE.62.8438](https://doi.org/10.1103/PhysRevE.62.8438)
- Hess, B. (2002). Convergence of sampling in protein simulations. *Physical Review E*, 65, 031910. [doi:10.1103/PhysRevE.65.031910](https://doi.org/10.1103/PhysRevE.65.031910)
- Diaconis, P., Goel, S., and Holmes, S. (2008). Horseshoes in multidimensional scaling and local kernel methods. *The Annals of Applied Statistics*, 2(3), 777–807. [doi:10.1214/08-AOAS165](https://doi.org/10.1214/08-AOAS165)
- Antognini, J. M., and Sohl-Dickstein, J. (2018). PCA of high dimensional random walks with comparison to neural network training. [arXiv:1806.08805](https://arxiv.org/abs/1806.08805)
- Bjerring, T. T. (2019). [The Yield Curve and its Components](https://bjerring.github.io/bonds/2019/10/16/the-yield-curve-and-its-components.html).
