# QUBO Formulation Discipline

This guide describes the mathematical formulations and discipline enforced by `qtachyon` for variables and constraints.

## 1. Variable Encodings

Integer variables $x \in \{L, \dots, U\}$ are mapped to binary variables $y_i \in \{0, 1\}$.

### 1.1 One-Hot Encoding
Maps $x$ to $K = U - L + 1$ binary variables:
$$x = L + \sum_{i=0}^{K-1} i \cdot y_i$$
with the equality constraint:
$$\sum_{i=0}^{K-1} y_i = 1$$

### 1.2 Binary Encoding
Maps $x$ to $K = \lceil \log_2(U - L + 1) \rceil$ binary variables. To avoid representing values larger than $U$ when the range is not a power of two, the final weight is adjusted:
$$x = L + \sum_{i=0}^{K-2} 2^i \cdot y_i + \left( (U-L) - (2^{K-1} - 1) \right) y_{K-1}$$

### 1.3 Unary Encoding
Maps $x$ to $K = U - L$ binary variables:
$$x = L + \sum_{i=1}^K y_i$$
with ordering constraints to preserve feasibility:
$$y_i \ge y_{i+1} \quad \forall i \in \{1, \dots, K-1\}$$

### 1.4 Domain Wall Encoding
Representationally identical to Unary, but violates of $y_i \ge y_{i+1}$ are penalized directly via 2-local quadratic terms:
$$P(y) = \sum_{i=1}^{K-1} y_{i+1}(1 - y_i)$$
This requires zero slack variables and behaves stably on physical hardware.

---

## 2. Constraint Penalties

Inequality constraints $g(y) \le 0$ are incorporated into the objective function.

### 2.1 Quadratic Slack
Converts inequality to equality by adding a binary-encoded slack variable $s \ge 0$:
$$P_q(y) = \lambda (g(y) + s)^2$$

### 2.2 Slack-Free Exponential
Approximates the exponential penalty function $e^{\beta g(y)} - 1$ using a second-order Taylor expansion:
$$P_e(y) = \lambda \left( \beta g(y) + \frac{\beta^2}{2} g(y)^2 \right)$$

### 2.3 Slack-Free Heaviside
Step function approximation:
$$P_h(y) = \lambda (g(y)^2 + \alpha g(y))$$

### 2.4 Augmented Lagrangian
Iterative multipliers setup:
$$P_{al}(y) = \mu g(y) + \frac{\lambda}{2} g(y)^2$$
where $\mu$ is the estimated Lagrange multiplier.
