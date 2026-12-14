---
# GENERATED from index.qmd by tools/qmd2hugo.py. Edit index.qmd, not this file.
title: 'Finding the Lowest Point: A Picture Guide to Optimisation'
date: 2026-11-10T00:00:00.000Z
draft: true
tags:
  - optimization
  - simulated annealing
  - dual annealing
  - replica exchange
  - metadynamics
  - quantum annealing
  - machine learning
categories:
  - Optimization
  - Primers
series:
  - Optimisation through physics
summary: >-
  Why optimisers get stuck, how momentum, noise and step-size schedules help,
  why wide valleys beat narrow ones, and how replica exchange, metadynamics and
  quantum annealing map a landscape.
math: true
ShowToc: true
TocOpen: false
cover:
  image: convex-vs-nonconvex.gif
  alt: Gradient descent on a convex bowl and on a rugged landscape
  relative: true
  hiddenInSingle: true
---


Look at any problem hard enough, and it turns out to be an optimisation problem. Sometimes we do not know what to optimise, for example when the goal is not clear yet. But for many research and engineering problems we do know. We have a clear cost function, which machine learning calls the loss function. The cost function measures how bad our current settings (parameters) are, whether they belong to a model, the route of a delivery van or something else. It returns one number. The job is to find the choices with the smallest cost.

Think of the cost function as a landscape. The goal of optimisation is then to find the lowest point in it, or the highest point if we want to maximise. Optimisation algorithms are recipes that help us find our way to that treasure point. When the cost is one smooth bowl, which we call convex, the job is easy. Every downhill path leads to the same bottom. Gradient descent takes small steps down the steepest slope,

$$\mathbf x \leftarrow \mathbf x - \eta\,\nabla f(\mathbf x),$$

and it reaches the bottom from anywhere (<a href="#fig-convex" class="quarto-xref">Figure 1a</a>). Here $\mathbf x$ holds the parameters, which I also call the inputs, and $f$ is the cost. The gradient $\nabla f$ points in the direction in which the cost climbs fastest, and $\eta$ is the step size. Most real costs are non-convex. They have many valleys. A method that only goes downhill stops in the first valley it meets. That valley can be a small local minimum, a point lower than everything near it, far from the best answer (<a href="#fig-convex" class="quarto-xref">Figure 1b</a>).

<figure id="fig-convex" class="post-fig">
<img src="convex-vs-nonconvex.gif" alt="Gradient descent reaching the bottom of a bowl, next to gradient descent stuck in a local minimum of a rugged landscape" loading="lazy" style="max-width:100%;height:auto"/>
<figcaption class="fig-cap"><strong>Figure 1.</strong> Gradient descent from the same start (square) on two costs. <strong>(a)</strong> A convex bowl has one minimum, and the path ends there. <strong>(b)</strong> The test landscape used in this article has a wide basin (white ring, <em>f</em> ≈ −1.19), a narrow, deeper well with the global minimum (star, <em>f</em> ≈ −1.49) and four small local minima (grey dots). Gradient descent stops in the small local minimum at (−1.67, −0.56), where <em>f</em> ≈ 0.03. The slope there is zero and the cost curves upward in every direction. The dip is only about 0.05 deep, less than the spacing of the contour lines, so the colours alone do not show it.</figcaption>
</figure>

Some costs are smooth, so we can compute their slope, the gradient. Other costs jump. This happens when a choice is a whole number or a yes-or-no, or when each cost comes from a simulation. For these costs we compare the costs at nearby points. Both kinds of method do the same thing. They look for a direction that goes downhill.

When we look at a picture of the cost, we see the lowest point at once. A computer has no picture. It can only ask for the cost at one point at a time. It is like a hiker in thick fog who can feel only the ground under their feet. In this article I call this hiker the walker. The brute-force answer is to check every point on a grid. With 10 values per input, that is 10 cost evaluations for one input, $10^{10}$ for ten inputs and $10^{100}$ for a hundred. No computer can do that when each evaluation is a simulation or a model fit. So every practical method is a strategy for walking in fog.

## Walking downhill

The simplest walkers follow the slope. They differ in two things, how they remember their past steps and how far they step.

<a href="#fig-walk" class="quarto-xref">Figure 2</a> compares four gradient methods on one landscape. All four start from the same point. Plain gradient descent stops in the first local minimum it meets. **Momentum** gives the walker a memory of its last steps. Think of a heavy ball. Its speed carries it through small dips, so it rolls on into a deep valley. That memory works as a filter. The velocity adds up past gradients, $\mathbf v \leftarrow \beta\,\mathbf v - \eta\,\nabla f(\mathbf x)$, and $\beta$, a number just below 1, sets how much of the old velocity the walker keeps. A slope that keeps the same direction grows to $1/(1-\beta)$ times its size, 12.5 times for the $\beta = 0.92$ used here. The slope over small bumps changes sign from step to step and shrinks to $1/(1+\beta)$, about half. Hamiltonian Monte Carlo adds random kicks to the heavy ball, so it can also climb out of valleys.

<figure id="fig-walk" class="post-fig">
<div class="fig-grid">
<div class="subfig" id="fig-walk-gd"><video autoplay loop muted playsinline preload="metadata" aria-label="Gradient descent stops in a local minimum"><source src="walk-gd.mp4" type="video/mp4"></video><div class="subcap">(a) Gradient descent</div></div>
<div class="subfig" id="fig-walk-mo"><video autoplay loop muted playsinline preload="metadata" aria-label="Momentum rolls into the wide basin"><source src="walk-momentum.mp4" type="video/mp4"></video><div class="subcap">(b) Momentum (heavy ball)</div></div>
<div class="subfig" id="fig-walk-adam"><video autoplay loop muted playsinline preload="metadata" aria-label="Adam with step size 0.1 reaches the wide basin"><source src="walk-adam.mp4" type="video/mp4"></video><div class="subcap">(c) Adam (step size 0.1)</div></div>
<div class="subfig" id="fig-walk-cos"><video autoplay loop muted playsinline preload="metadata" aria-label="Noisy gradient steps with a cosine schedule and restarts move between basins"><source src="walk-cosine.mp4" type="video/mp4"></video><div class="subcap">(d) Noisy steps, cosine schedule with restarts</div></div>
</div>
<figcaption class="fig-cap"><strong>Figure 2.</strong> Four gradient methods on the test landscape, all from the same start. <strong>(a)</strong> Gradient descent stops in a local minimum (<em>f</em> ≈ 0.03). <strong>(b)</strong> Momentum rolls past the small local minima into the wide basin (<em>f</em> ≈ −1.19). <strong>(c)</strong> Adam with step size 0.1 also reaches the wide basin (<em>f</em> ≈ −1.19). <strong>(d)</strong> Noisy gradient descent with a cosine step-size schedule restarted every 300 steps. The large steps after each restart move it between basins, and this run ends in the global well (<em>f</em> ≈ −1.48). With other noise, 19 of 100 runs end in the global well and the other 81 in the wide basin. Panel (d) shows only the recent part of the path. In every panel the white square is the start, the pink dot the current point, the star the global minimum (narrow well), the white ring the wide-basin minimum and the grey dots the small local minima.</figcaption>
</figure>

<span id="t-adam"></span>**Adam** ([Kingma and Ba 2015](#ref-kingma2015)) is the most popular optimiser for training neural networks today. If you have trained a network, you have probably used it. Adam keeps two running averages for every input, $m$ for the gradient and $s$ for the squared gradient. It steps by $-\eta\, m/(\sqrt{s}+\epsilon)$, with a small correction for the first steps. Here $\epsilon$ is a tiny number that prevents a division by zero. The $m$ part is momentum. The division by $\sqrt s$ gives each input its own step size. An input with large, steady gradients takes steps of about $\eta$, and an input with tiny gradients does the same. So Adam often works well with its default settings, even on networks with millions of parameters whose gradients differ in size by many orders of magnitude. AdamW, its usual form for large models, also shrinks the weights a little at each step.

On the test landscape, Adam acts like a walker with a fixed stride, and its step size still matters. With a step size of 0.05 it stops in the same local minimum as gradient descent ($f$ ≈ 0.03). With 0.1 its steps are long enough to pass the small local minima and reach the wide basin ($f$ ≈ −1.19, <a href="#fig-walk-adam" class="quarto-xref">Figure 2c</a>).

<span id="t-sgd"></span>Real training adds its own noise. The cost of a neural network is an average over all its training examples, often millions of them. The exact gradient would need every example before each step. **Stochastic gradient descent** (SGD) uses a small random batch instead, for example 32 or 256 examples, and steps along the gradient of that batch. It is like asking a few people in the street for directions, in place of the whole town. Each answer is a little off. It is also cheap, and on average it points the right way. So each step follows the true slope plus noise. Smaller batches give cheaper steps and more noise, and this noise can help the walker leave a narrow valley.

SGD and Adam work together. The batch decides which gradient the walker sees, and the optimiser decides how to step with it. Momentum and Adam both run on these noisy batch gradients, and Kingma and Ba ([2015](#ref-kingma2015)) describe Adam as a method for stochastic optimisation. In a training library, "SGD" usually means a plain or momentum step on batch gradients, and "Adam" means the Adam step on the same batch gradients.

The step size is as important as the direction. A common schedule starts with large steps and shrinks them along a cosine curve during the run. A restart of the schedule brings the large steps back (<a href="#fig-walk-cos" class="quarto-xref">Figure 2d</a>). With the noise of real training data, these large steps throw the walker out of its valley. It can then settle somewhere new, and sometimes somewhere better.

## Without a slope, or with curvature

Gradient methods use the slope. Some methods use less. When the cost comes from a lab experiment, a long simulation or a choice between whole numbers, we can only compare costs. Other methods use more. For a simple formula, such as the squared error of a curve fit, we can also compute the curvature, the second derivative. The curvature tells us how the slope changes, so it shows the shape of the valley.

Two classic tools sit at the two ends of this range (<a href="#fig-nm-lm" class="quarto-xref">Figure 3</a>). **Nelder--Mead** uses only costs. It keeps a triangle of points, or a simplex in more dimensions, and compares the cost at the corners. The ranking tells it roughly which way is uphill. It reflects the worst corner through the others, and this step usually goes downhill, like a slope estimated across the whole triangle. The triangle stretches when a step works well and shrinks when a step fails, so its shape also follows the valley. These properties make Nelder--Mead a good choice for small problems where the slope is hard to compute.

<figure id="fig-nm-lm" class="post-fig">
<img src="nelder-mead-lm.gif" alt="A Nelder-Mead triangle moving across the landscape, next to Levenberg-Marquardt and gradient descent paths in a curved valley" loading="lazy" style="max-width:100%;height:auto"/>
<figcaption class="fig-cap"><strong>Figure 3.</strong> <strong>(a)</strong> Nelder–Mead on the test landscape, starting from a triangle of side 0.6 at the same start. The white line follows its best corner, which reaches the global minimum (<em>f</em> ≈ −1.49). The result depends strongly on the starting triangle. Of ten sizes from 0.3 to 2.0, only side 0.6 reaches the global minimum. Sides 0.3 and 0.4 stop in the same local minimum as gradient descent, and the other sizes end in the wide basin. <strong>(b)</strong> The Rosenbrock cost ½[(10(<em>x</em>₂ − <em>x</em>₁²))² + (1 − <em>x</em>₁)²], whose minimum (1, 1) lies in a curved valley. The step counter runs on a log scale. Levenberg–Marquardt (orange) reaches the minimum in 34 steps. Gradient descent (white) creeps along the valley floor.</figcaption>
</figure>

<span id="t-newton"></span>Methods that use curvature sit at the other end. **Newton's method** uses the second derivatives of the cost. It fits a bowl to the cost at the current point and jumps straight to the bottom of that bowl. Near a minimum it needs very few steps. For $n$ inputs, the curvature is a table of $n^2$ numbers, and this table is too large for big models. **Gauss--Newton** builds the bowl from first derivatives only, when the cost is a sum of squared errors. <span id="t-lbfgs"></span>**Quasi-Newton** methods such as BFGS and L-BFGS (named after their inventors, with L for limited memory) learn the curvature from how the gradient changed over recent steps. L-BFGS keeps only the last few steps, so it works with many inputs. Dual annealing, described later, uses it as its local search.

**Levenberg--Marquardt** is made for curve fitting, where the cost is a sum of squared errors. If you have used SciPy's `curve_fit` without bounds, Levenberg--Marquardt did the work. It uses the shape of the valley as well as its slope. A damping number $\lambda$ moves it between a careful gradient step (large $\lambda$) and a bold Gauss--Newton step (small $\lambda$). On the curved Rosenbrock valley, it reaches the minimum in 34 steps (<a href="#fig-nm-lm" class="quarto-xref">Figure 3b</a>). Plain gradient descent is still far away after 4,000 steps.

## Simulated annealing

Noise helps a walker leave a valley. The classic way to control the noise is a temperature that falls over time.

Simulated annealing imitates an old craft. A blacksmith heats metal and then cools it slowly, and this process is called annealing. Heat lets the atoms move. Slow cooling lets them settle into an ordered crystal with low energy. Fast cooling, called quenching, freezes them in disorder. The algorithm needs only costs. Each step has two parts (<a href="#fig-sa-steps" class="quarto-xref">Figure 4a</a>). First, the walker proposes a small random move. Second, it uses the Metropolis rule to decide whether to take the move. It always takes a move downhill. It takes a move uphill by $\Delta f$ with probability

$$p = e^{-\Delta f/T}.$$

At high temperature the walker accepts most uphill moves. At low temperature it accepts almost none. The walker proposes moves in every direction and keeps downhill moves more often, so on average it drifts downhill. For very small moves of spread $\sigma$, on a cost whose slope changes little across one move, the average step is $-\tfrac{\sigma^2}{2T}\nabla f$. This is a gradient step, and each real step adds noise to it. Relatives of simulated annealing use the same trick. Evolution strategies, such as CMA-ES, try a cloud of random moves and shift towards the better ones. Nelder--Mead ranks the corners of its triangle (<a href="#fig-nm-lm" class="quarto-xref">Figure 3</a>). In each case, the decision to accept, reject or rank turns plain cost comparisons into an estimate of the slope.

At a fixed temperature, this rule makes the walker spend time at each point $x$ in proportion to the Boltzmann density $e^{-f(x)/T}$ (<a href="#fig-sa-steps" class="quarto-xref">Figure 4b</a>). When $T$ is high, this density is almost flat, so the walker goes everywhere. As $T$ falls, the density collects in the deep wells. At $T=0$ all of it sits on the global minimum.

<figure id="fig-sa-steps" class="post-fig">
<video autoplay loop muted playsinline preload="metadata" style="max-width:100%;height:auto" aria-label="Simulated annealing on a one-dimensional cost with four wells. Each proposed move, the Boltzmann density at the current temperature, and the cooling schedule">

<source src="sa-mechanism.mp4" type="video/mp4">

</video>
<figcaption class="fig-cap"><strong>Figure 4.</strong> Simulated annealing on a one-dimensional cost <em>h</em>(<em>x</em>) with four wells. The global minimum (star) is at <em>x</em> ≈ 1.0, and the walker starts in the left well at <em>x</em> = −3.2. Each proposal adds a normal move of spread 0.3, and the temperature falls by a fixed factor each step, from 1 to 0.01 over 3,000 steps. <strong>(a)</strong> Each frame shows one proposal (green if accepted, red if rejected), the cost change Δ<em>h</em> and the Metropolis probability <em>p</em>. <strong>(b)</strong> The last 300 positions of the walker and the Boltzmann density at the current temperature. <strong>(c)</strong> The temperature (blue, log scale) and the share of accepted moves (orange), which falls from 85% in the first 300 steps to 17% in the last 300. This run ends in the global well, and so do 72% of 200 runs.</figcaption>
</figure>

The cooling schedule decides whether the walker gets there (<a href="#fig-sa-steps" class="quarto-xref">Figure 4c</a>). The walker must keep up with the density as it becomes sharper, so the cooling must be slow. Hajek ([1988](#ref-hajek1988)) studied a temperature that falls as $c/\log k$ at step $k$. He proved that this schedule reaches the global minimum in the limit if $c$ is at least the depth of the deepest trap. This schedule is far too slow for real use. In practice, $T$ shrinks by a fixed factor at each step. On the four-well cost of <a href="#fig-sa-steps" class="quarto-xref">Figure 4</a>, we started 200 runs from the left well. A walker at almost zero temperature never left its first well. Cooling over 300 steps found the global well in 18% of runs. Cooling over 3,000 steps found it in 72%, and cooling over 30,000 steps in 92%. Patience pays here. Slower cooling costs more steps and finds better answers.

On the two-dimensional test landscape, classic annealing starts from the same point as before (<a href="#fig-sa" class="quarto-xref">Figure 5</a>). It goes everywhere while it is hot and settles as it cools. Early on it accepts almost every move, and at the end it accepts almost none. This run first reaches the global well after about 240 steps. While it is still hot, it is thrown out again, and it stays in the well for good after about 830 steps. We repeated the run 100 times with the same settings. Of these runs, 25% ended in the global well and 75% in the wide basin. The wide basin has much more room at low cost, so a random walker finds it more easily.

<figure id="fig-sa" class="post-fig">
<video autoplay loop muted playsinline preload="metadata" style="max-width:100%;height:auto" aria-label="Classic simulated annealing on the test landscape. The walker roams while hot and settles in the global well as the temperature falls">

<source src="sa-landscape.mp4" type="video/mp4">

</video>
<figcaption class="fig-cap"><strong>Figure 5.</strong> Classic simulated annealing on the test landscape, from the same start. Each step proposes a normal move of spread 0.25 and accepts it by the Metropolis rule. The temperature falls by a fixed factor from 1 to 0.005 over 3,000 steps. <strong>(a)</strong> The walker and its last 300 steps. <strong>(b)</strong> The cost of the current point (pink) and the temperature (blue, log scale). This run ends in the global well (<em>f</em> ≈ −1.49). Over 100 runs, 25% end there and 75% in the wide basin.</figcaption>
</figure>

## Long jumps and a local search

Small random moves cross a landscape slowly. Dual annealing adds long jumps to explore and a gradient search to finish.

**Dual annealing** changes simulated annealing in two ways. <span id="t-gsa"></span>The first change is the size of its moves. It takes them from **generalised simulated annealing** ([Tsallis and Stariolo 1996](#ref-tsallis1996)). Classic annealing draws its random moves from a normal distribution, so almost every move is short. Fast annealing ([Szu and Hartley 1987](#ref-szu1987)) draws them from the Cauchy distribution, which has a much heavier tail. With a heavy tail, most moves are tiny and a few are very long, and this lets the temperature fall faster. Generalised annealing joins both in one family. One parameter, $q_v$, sets how heavy the tail is. With $q_v = 1$ the moves are normal, with $q_v = 2$ they are Cauchy, and larger values give even heavier tails. A second parameter changes the acceptance rule in a similar way.

A long move lets the walker jump from one valley straight into a distant valley. It does not need to climb the barrier between them (<a href="#fig-da" class="quarto-xref">Figure 6</a>). While the temperature is high, the jumps cross the whole search space. As it falls, the typical jump becomes shorter, and the walker stays near its best valley. Now and then a long jump still looks somewhere else.

The second change is a local search. When the walker finds a new best point, a gradient method such as L-BFGS starts from that point. It runs straight down to the floor of its valley (orange paths in <a href="#fig-da" class="quarto-xref">Figure 6</a>). The two parts divide the work. The jumps explore, and the local search finishes. It is a little like a search for lost keys. You look quickly into distant rooms, and when one room looks promising, you search it carefully.

This small two-dimensional box is an easy test. With the roughly 4,000 cost evaluations of this run, even random sampling finds the global well almost every time. So the figure shows how dual annealing moves, and it says little about how well it does on harder problems.

<figure id="fig-da" class="post-fig">
<video autoplay loop muted playsinline preload="metadata" style="max-width:100%;height:auto" aria-label="Dual annealing on the test landscape. The walker jumps across the box while hot, then settles in the global minimum, with local searches in orange">

<source src="dual-annealing.mp4" type="video/mp4">

</video>
<figcaption class="fig-cap"><strong>Figure 6.</strong> Dual annealing on the test landscape, from the same start (the SciPy version with its default settings). The pink walker is the point the search holds after each accepted move, and the white line shows its last moves. While the temperature is high, the walker jumps across the whole box. In the first half of the run, 64% of its moves are longer than 1. As the temperature falls, its moves shrink, and in the second half only 7% are longer than 1. Moves that change one coordinate at a time make right-angled steps. The orange paths are the three local searches, each running downhill to the floor of a valley. The walker reaches the global minimum (<em>f</em> ≈ −1.49) at its 120th move, after 385 cost evaluations. The whole run takes 4,067 evaluations.</figcaption>
</figure>

## Wide valleys and generalisation

So far the goal was the lowest point. For a model trained on data, the shape of the valley is also important.

For a model, the lowest point is not always the best answer. In <a href="#fig-wide" class="quarto-xref">Figure 7</a> the deepest point lies in a narrow well, next to a wide basin that is a little shallower. Here 600 walkers follow Langevin dynamics. Each walker steps downhill and gets a random kick, and the temperature $T$ sets the size of the kicks. At $T = 0.3$, 73% of the walkers settle in the wide basin, which has far more room at low cost. Physics calls this the minimisation of the free energy, $F = \bar f - TS$. Here $\bar f$ is the average cost, $T$ the temperature and $S$ the entropy, a measure of how much room there is at low cost. A wide basin has high entropy. The preference needs heat. At a low temperature, such as $T = 0.05$, the Boltzmann density puts only 9% in the wide basin, and the walkers sink into the deeper narrow well.

<figure id="fig-wide" class="post-fig">
<video autoplay loop muted playsinline preload="metadata" style="max-width:100%;height:auto" aria-label="Particles with noise spreading over a narrow deep well and a wide shallow basin, and the cost of each minimum on shifted data">

<source src="wide-vs-narrow.mp4" type="video/mp4">

</video>
<figcaption class="fig-cap"><strong>Figure 7.</strong> A one-dimensional cost <em>u</em>(<em>x</em>) with a narrow well at <em>x</em> ≈ −1.6 (<em>u</em> ≈ −1.15) and a wide basin at <em>x</em> ≈ 0.93 (<em>u</em> ≈ −0.94). <strong>(a)</strong> 600 walkers follow Langevin dynamics (downhill steps with random kicks) at temperature <em>T</em> = 0.30. <strong>(b)</strong> Their histogram approaches the Boltzmann density ∝ e<sup>−<em>u</em>/<em>T</em></sup>, which puts 74% of the probability in the wide basin. The walkers end at 73%. <strong>(c)</strong> The same cost seen as training cost (black) and as the cost on slightly different data, shifted by 0.15 (dashed red). The narrow minimum, best on the training data, rises from −1.15 to −0.63. The wide minimum stays near −0.93.</figcaption>
</figure>

Wide minima also give a simple picture of generalisation and overfitting. Generalisation means working well on new data. Overfitting means doing well only on the training data. Training a neural network minimises a cost on the training data. New data comes from the same source with small differences. In this toy picture, the cost on new data is the training landscape, shifted a little (<a href="#fig-wide" class="quarto-xref">Figure 7c</a>). A model at the bottom of a narrow well fits the training data very closely. After the shift, its cost jumps. In this picture, that is overfitting. It is like a student who memorised the answers to last year's exam and then meets slightly different questions.

A model in a wide basin keeps a low cost after the shift, so it generalises better. In <a href="#fig-wide" class="quarto-xref">Figure 7c</a>, a shift of 0.15 raises the cost of the narrow minimum from −1.15 to −0.63. This is worse than the wide minimum, which barely moves (−0.94 to −0.93). The shift here is about as large as the narrow well is wide. For a smaller shift, such as 0.05, the narrow minimum stays the better answer.

Deep learning calls a wide basin a flat minimum, and many researchers link flat minima with good generalisation. Flatness is only a rough hint. A rescale of a network's weights can make a flat minimum look sharp, and the network still computes the same thing.

## Many walkers and memory

One walker sees one place at a time. Several walkers, or one walker with a memory, can map much more of the landscape.

Much of the work in hard optimisation goes into mapping the landscape, and parallel runs help. **Replica exchange**, also called parallel tempering, runs several copies (replicas) of the search at different temperatures (<a href="#fig-re" class="quarto-xref">Figure 8a</a>). Each copy makes Metropolis moves at its own temperature. Hot copies roam the landscape like scouts. Cold copies stay and refine the valley they sit in. From time to time, two neighbouring copies swap places, with a probability that keeps the statistics correct. So a good valley that a hot copy finds passes down to the cold copies. In this run the coldest copy ends in the narrow well, the global minimum.

Annealing and replica exchange also work together. In **annealed replica exchange**, the whole ladder of temperatures cools over time (<a href="#fig-re" class="quarto-xref">Figure 8b</a>). Early in the run every copy explores. Late in the run every copy refines, and the swaps continue to pass good valleys down the ladder. We compared five separate annealing runs, replica exchange and annealed replica exchange on this small test landscape. All three found the global well in most of 50 trials, and the differences between them were small. The annealed ladder settles a little deeper than the fixed one, because its coldest copy ends colder.

<figure id="fig-re" class="post-fig">
<video autoplay loop muted playsinline preload="metadata" style="max-width:100%;height:auto" aria-label="Replica exchange with a fixed and with a cooling temperature ladder on the test landscape">

<source src="replica-exchange.mp4" type="video/mp4">

</video>
<figcaption class="fig-cap"><strong>Figure 8.</strong> <strong>(a)</strong> Replica exchange with five copies on a fixed ladder of temperatures from 0.02 (blue, coldest) to 0.80 (red, hottest). Each copy makes Metropolis moves at its temperature, and neighbouring copies try to swap every 20 steps. In 4,000 steps 81 swaps are accepted, and the coldest copy ends in the narrow well at <em>f</em> ≈ −1.48. <strong>(b)</strong> In annealed replica exchange the ladder, with temperatures spread evenly on a log scale from 0.02 to 0.80, cools as (1 − <em>k</em>/<em>N</em>)² at step <em>k</em> of <em>N</em> = 4,000. It stops cooling at 5% of its starting temperatures. The coldest copy ends at <em>f</em> ≈ −1.49, the floor of the global well.</figcaption>
</figure>

**Metadynamics** takes another route (<a href="#fig-metad" class="quarto-xref">Figure 9</a>). Laio and Parrinello ([2002](#ref-laio2002)) introduced the method to study slow changes in molecules, which a plain simulation would take far too long to see. The walker remembers where it was. At each place it visits, it adds a small hill of extra cost. The hills fill the valley until the walker spills over into the next valley, so it keeps moving to new ground. <span id="t-mwmtd"></span>In multiple-walker metadynamics ([Raiteri et al. 2006](#ref-raiteri2006)), several walkers share one memory, so each walker is pushed away from places that any of them has visited. Turned upside down, the sum of all the hills gives a map of the landscape.

<figure id="fig-metad" class="post-fig">
<video autoplay loop muted playsinline preload="metadata" style="max-width:100%;height:auto" aria-label="A metadynamics walker filling the valleys of a double well with hills of extra cost">

<source src="metadynamics.mp4" type="video/mp4">

</video>
<figcaption class="fig-cap"><strong>Figure 9.</strong> Metadynamics on the tilted double well <em>g</em>(<em>x</em>) = 1.5(<em>x</em>² − 1)² + 0.3<em>x</em>. The walker adds a Gaussian hill (orange) every 40 steps. The hills fill its first valley, and it crosses the barrier after about 1,000 steps.</figcaption>
</figure>

## Yes-or-no problems and quantum annealing

The landscapes so far were smooth. The next problems are built from bits, and quantum physics offers a new way to search them.

Many decisions are yes-or-no choices. Which assets do we hold? Which machines do we run today? A common form for such problems is the **QUBO**, a quadratic unconstrained binary optimisation. Each choice is a bit $x_i\in\{0,1\}$. The cost is a quadratic score $\mathbf x^{\top}Q\,\mathbf x$, where $Q$ rewards some bits and penalises pairs of bits that clash. With $n$ bits there are $2^n$ answers. <a href="#fig-qubo" class="quarto-xref">Figure 10a</a> lists all 16 answers for four bits. Portfolio selection, scheduling and graph partitioning all fit this form.

**Quantum annealing** uses physics to solve a QUBO. Four ideas explain how it works.

First, the bits become qubits. A qubit can hold a mix of 0 and 1. The state of $n$ qubits has one amplitude for each of the $2^n$ answers. The squared size of an amplitude is the probability of that answer. A measurement of the qubits at the end picks one answer with that probability.

Second, the machine uses two energies. The mixing energy $H_{\mathrm{mix}}$ has a lowest state that spreads the probability evenly over every answer. The lowest state is the state with the least energy, and this one is easy to prepare. The problem energy $H_{\mathrm{QUBO}}$ gives each answer its QUBO cost. Its lowest state is the best answer, the one we want and do not know yet.

Third, the anneal moves slowly from the first energy to the second,

$$H(s) = (1-s)\,H_{\mathrm{mix}} + s\,H_{\mathrm{QUBO}},\qquad s: 0 \to 1.$$

A theorem of quantum mechanics, the adiabatic theorem, says that a system stays in its lowest state if it changes slowly enough. So the qubits start in the even spread and end in the best answer. In <a href="#fig-qubo" class="quarto-xref">Figure 10b</a> the slow run ends with probability 0.88 on the best answer, 1010. The speed limit comes from the smallest gap between the two lowest energy levels, the allowed energies of $H(s)$ (<a href="#fig-qubo" class="quarto-xref">Figure 10d</a>). A run 13 times faster gets kicked up to higher levels at that gap, and its energy leaves the lowest curve. It ends with only 0.26 on the best answer (<a href="#fig-qubo" class="quarto-xref">Figure 10c</a>). The rest of the probability is spread over many wrong answers.

<figure id="fig-qubo" class="post-fig">
<video autoplay loop muted playsinline preload="metadata" style="max-width:100%;height:auto" aria-label="A slow and a fast quantum anneal on a 4-bit QUBO, with the probabilities of each answer and the energy levels">

<source src="qubo-quantum.mp4" type="video/mp4">

</video>
<figcaption class="fig-cap"><strong>Figure 10.</strong> Quantum annealing simulated exactly on four qubits. <strong>(a)</strong> The cost <strong>x</strong><sup>⊤</sup><em>Q</em><strong>x</strong> of all 16 answers. The best, 1010 (cost −2.60), is gold, and the runner-up is 0101 (cost −2.10). <strong>(b)</strong> In a slow anneal the probability starts even and gathers on the best answer, ending at 0.88. <strong>(c)</strong> An anneal 13 times faster ends at 0.26. <strong>(d)</strong> The four lowest energy levels of <em>H</em>(<em>s</em>) and the energy of each run. The slow run (green) rides the lowest level. The fast run (orange) leaves it near the smallest gap (0.29, at <em>s</em> ≈ 0.68).</figcaption>
</figure>

Fourth, the system can tunnel. Simulated annealing escapes a valley when heat carries it over the barrier, and its chance depends on the height of the barrier. A quantum wave can also pass through a barrier, and its chance depends mostly on the width of the barrier. <a href="#fig-tunnel" class="quarto-xref">Figure 11</a> shows the difference. Heat almost never climbs a thin, tall barrier, and the wave tunnels through it quickly. Heat climbs a wide, low barrier easily, and the wave leaks through it slowly. Quantum annealing can help most on landscapes with many tall, thin barriers. Classical computers that simulate quantum annealing can also cross thin barriers, so how much real quantum hardware helps is still an open research question. Quantum-inspired methods, such as simulated bifurcation, bring some of these ideas to ordinary hardware.

<figure id="fig-tunnel" class="post-fig">
<img src="tunnelling.gif" alt="A quantum wave crossing a thin tall barrier quickly and a wide low barrier slowly" loading="lazy" style="max-width:100%;height:auto"/>
<figcaption class="fig-cap"><strong>Figure 11.</strong> A quantum particle in a double well, starting in the left well, computed exactly from the Schrödinger equation. <strong>(a)</strong> A thin, tall barrier (height 3.0, width 0.25). The wave tunnels across and reaches 96% in the right well. Heat at <em>T</em> = 0.3 climbs over it with a Boltzmann weight e<sup>−Δ<em>E</em>/<em>T</em></sup> of only 0.00015, where Δ<em>E</em> is the barrier height above the particle’s lowest energy level. <strong>(b)</strong> A wide, low barrier (height 1.2, width 2.0). Heat climbs over it about 500 times more easily (weight 0.078). The wave reaches only 8% in the same time. <strong>(c)</strong> The share of the wave in the right well over time. The heat weight and the wave’s share measure different things, so compare each one across the two barriers.</figcaption>
</figure>

## Evolution and learning

Living things solve an optimisation problem too, and they use two of the ideas above at once.

<span id="t-memetic"></span>Nature runs a similar search on two clocks. Evolution is the slow clock. Mutation proposes a change to the genes, and selection keeps or drops it. A whole population searches at once, much like a genetic algorithm, which keeps a population of answers, mixes and changes them, and keeps the best. Learning is the fast clock, and it is the one we live through. During one lifetime the genes stay fixed, and the brain adjusts inside the valley that the genes put it in, like a local search. Selection then judges each animal by how well it does after learning. So a set of genes gets the score of the valley floor that learning reaches. Basin hopping, which jumps at random and then runs a local search to the floor of the new valley, scores its jumps in the same way.

Hinton and Nowlan ([1987](#ref-hinton1987)) used a small simulation to show why this helps. Without learning, only one exact set of genes paid off. This was a needle in a haystack, and evolution almost never found it. With learning, genes close to that set could still reach it within a lifetime. The needle became a wide basin, and the population found it within about 20 generations. Biologists call this the Baldwin effect. Optimisers that pair a genetic algorithm with a local search are called memetic algorithms.

## Putting it together

Every method here helps a walker go downhill in fog without getting trapped. Most of them are recipes built from a few ingredients. Each ingredient solves one problem, and a method mixes the ingredients it needs.

| Ingredient | What it does | Methods in this article |
|------------------------|------------------------|------------------------|
| Slope | shows which way is downhill | gradient descent, momentum, Adam, SGD |
| Curvature | shows the shape of the valley | Newton, L-BFGS, Levenberg--Marquardt |
| Cost comparisons only | works when there is no slope | Nelder--Mead, simulated annealing |
| Momentum | carries the walker through small dips | momentum, Adam, Hamiltonian Monte Carlo |
| A step size for each input | evens out large and small gradients | Adam |
| Noise | shakes the walker out of valleys | SGD, Langevin dynamics, simulated annealing |
| A schedule | explores first, then settles | simulated annealing, cosine restarts |
| Long jumps | crosses barriers without climbing them | dual annealing |
| Many walkers | searches several places and shares what they find | replica exchange |
| Memory | pushes the walker away from places it has visited | metadynamics |
| Tunnelling | passes through thin barriers | quantum annealing |

Noise is one ingredient with two sources. We can add it on purpose, as random kicks or random moves, and the temperature sets their size. Langevin dynamics and simulated annealing do this. Noise can also come from the data. SGD uses a random batch of examples at each step, so its gradient is noisy, and the batch size sets how strong the noise is. Both kinds of noise shake the walker, and both can help it leave small valleys.

The ingredients also stack. SGD with momentum gives the heavy ball a noisy push from each batch. Adam joins momentum with a step size for each input, and it usually runs on batch gradients, so it uses three ingredients at once. Hamiltonian Monte Carlo joins momentum with random kicks. Dual annealing joins long jumps with a local search. <a href="#fig-tree" class="quarto-xref">Figure 12</a> shows these methods and a few more in one family tree, grouped by what each method uses.

Wide valleys can give answers that still work on new data, and a good recipe helps the walker find them. The next time a training run stalls or a solver returns a strange answer, picture the walker in the fog. Ask which valley it is in, and which ingredient could help it out.

<figure id="fig-tree" class="post-fig">
{{< method-tree />}}
<figcaption class="fig-cap"><strong>Figure 12.</strong> A family tree of optimisation methods, grouped by what each method uses. Click a method to see how it works, what it is good at and where it is weak. Grey notes give a short tag, often the kind of noise. Methods with an outlined dot appear in this article, with their figure numbers. Coloured tags on each combined method name its ingredients, and its card links to the methods it takes ideas from.</figcaption>
</figure>

## References


<div id="refs" class="references csl-bib-body hanging-indent" data-entry-spacing="0" role="list">
<div id="ref-hajek1988" class="csl-entry" role="listitem">
Hajek, Bruce. 1988. <span>“Cooling Schedules for Optimal Annealing.”</span> <em>Mathematics of Operations Research</em> 13 (2): 311–29. <a href="https://doi.org/10.1287/moor.13.2.311">https://doi.org/10.1287/moor.13.2.311</a>.
</div>
<div id="ref-hinton1987" class="csl-entry" role="listitem">
Hinton, Geoffrey E., and Steven J. Nowlan. 1987. <span>“How Learning Can Guide Evolution.”</span> <em>Complex Systems</em> 1 (3): 495–502. <a href="https://www.complex-systems.com/abstracts/v01_i03_a06/">https://www.complex-systems.com/abstracts/v01_i03_a06/</a>.
</div>
<div id="ref-kingma2015" class="csl-entry" role="listitem">
Kingma, Diederik P., and Jimmy Ba. 2015. <span>“Adam: A Method for Stochastic Optimization.”</span> In <em>3rd International Conference on Learning Representations (ICLR)</em>. <a href="https://arxiv.org/abs/1412.6980">https://arxiv.org/abs/1412.6980</a>.
</div>
<div id="ref-laio2002" class="csl-entry" role="listitem">
Laio, Alessandro, and Michele Parrinello. 2002. <span>“Escaping Free-Energy Minima.”</span> <em>Proceedings of the National Academy of Sciences</em> 99 (20): 12562–66. <a href="https://doi.org/10.1073/pnas.202427399">https://doi.org/10.1073/pnas.202427399</a>.
</div>
<div id="ref-raiteri2006" class="csl-entry" role="listitem">
Raiteri, Paolo, Alessandro Laio, Francesco Luigi Gervasio, Cristian Micheletti, and Michele Parrinello. 2006. <span>“Efficient Reconstruction of Complex Free Energy Landscapes by Multiple Walkers Metadynamics.”</span> <em>The Journal of Physical Chemistry B</em> 110 (8): 3533–39. <a href="https://doi.org/10.1021/jp054359r">https://doi.org/10.1021/jp054359r</a>.
</div>
<div id="ref-szu1987" class="csl-entry" role="listitem">
Szu, Harold, and Ralph Hartley. 1987. <span>“Fast Simulated Annealing.”</span> <em>Physics Letters A</em> 122 (3–4): 157–62. <a href="https://doi.org/10.1016/0375-9601(87)90796-1">https://doi.org/10.1016/0375-9601(87)90796-1</a>.
</div>
<div id="ref-tsallis1996" class="csl-entry" role="listitem">
Tsallis, Constantino, and Daniel A. Stariolo. 1996. <span>“Generalized Simulated Annealing.”</span> <em>Physica A</em> 233 (1–2): 395–406. <a href="https://doi.org/10.1016/S0378-4371(96)00271-3">https://doi.org/10.1016/S0378-4371(96)00271-3</a>.
</div>
</div>
