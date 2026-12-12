import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import interp1d


def double_pendulum_ode(t, y, L1, L2, m1, m2, g, damping=0.06):
    """
    Equations of motion for a double pendulum with angles theta1, theta2
    measured clockwise from the downward vertical.
    State vector y = [theta1, omega1, theta2, omega2]
    """
    theta1, omega1, theta2, omega2 = y
    delta = theta1 - theta2

    denom = 2.0 * m1 + m2 - m2 * np.cos(2.0 * delta)
    d1 = L1 * denom
    d2 = L2 * denom

    dtheta1 = omega1
    dtheta2 = omega2

    num1 = (
        -g * (2.0 * m1 + m2) * np.sin(theta1)
        - m2 * g * np.sin(theta1 - 2.0 * theta2)
        - 2.0 * np.sin(delta) * m2 * (omega2**2 * L2 + omega1**2 * L1 * np.cos(delta))
        - damping * denom * omega1
    )
    domega1 = num1 / d1

    num2 = (
        2.0
        * np.sin(delta)
        * (
            omega1**2 * L1 * (m1 + m2)
            + g * (m1 + m2) * np.cos(theta1)
            + omega2**2 * L2 * m2 * np.cos(delta)
        )
        - damping * denom * omega2
    )
    domega2 = num2 / d2

    return [dtheta1, domega1, dtheta2, domega2]


def wrap_angle(angle):
    """Wraps angle(s) in radians into (-pi, pi]."""
    return (angle + np.pi) % (2.0 * np.pi) - np.pi


def simulate_double_pendulum(
    m1=1.5,
    m2=1.0,
    L1=1.25,
    L2=1.15,
    g=9.81,
    damping=0.06,
    y0=(1.65, 0.0, 1.35, 0.0),
    t_max=12.0,
    samples=1800,
):
    """
    Solves the coupled double pendulum ODEs and returns cubic interpolators
    for continuous angles, wrapped angles, and Cartesian bob coordinates.
    """
    t_eval = np.linspace(0.0, t_max, samples)
    sol = solve_ivp(
        fun=lambda t, y: double_pendulum_ode(t, y, L1, L2, m1, m2, g, damping=damping),
        t_span=(0.0, t_max),
        y0=list(y0),
        t_eval=t_eval,
        method="DOP853",
        rtol=1e-9,
        atol=1e-11,
    )

    th1, w1, th2, w2 = sol.y
    th1_wrapped = wrap_angle(th1)
    th2_wrapped = wrap_angle(th2)

    x1 = L1 * np.sin(th1)
    y1 = -L1 * np.cos(th1)
    x2 = x1 + L2 * np.sin(th2)
    y2 = y1 - L2 * np.cos(th2)

    return {
        "t": sol.t,
        "t_max": t_max,
        "th1_raw": th1,
        "th2_raw": th2,
        "th1_wrapped_raw": th1_wrapped,
        "th2_wrapped_raw": th2_wrapped,
        "th1": interp1d(sol.t, th1, kind="cubic", fill_value="extrapolate"),
        "th2": interp1d(sol.t, th2, kind="cubic", fill_value="extrapolate"),
        "th1_wrapped": interp1d(sol.t, th1_wrapped, kind="linear", fill_value="extrapolate"),
        "th2_wrapped": interp1d(sol.t, th2_wrapped, kind="linear", fill_value="extrapolate"),
        "pos1": interp1d(sol.t, np.vstack([x1, y1]), axis=1, kind="cubic", fill_value="extrapolate"),
        "pos2": interp1d(sol.t, np.vstack([x2, y2]), axis=1, kind="cubic", fill_value="extrapolate"),
    }


def simulate_pendulum(t_max=10.0, fps=30):
    """Backward-compatible wrapper returning (t, y)."""
    samples = max(2, int(t_max * fps))
    sim = simulate_double_pendulum(
        m1=1.0,
        m2=1.0,
        L1=1.0,
        L2=1.0,
        g=9.81,
        damping=0.0,
        y0=(np.pi / 2, 0.0, np.pi / 2, 0.0),
        t_max=t_max,
        samples=samples,
    )
    th1 = sim["th1_raw"]
    th2 = sim["th2_raw"]
    w1 = np.gradient(th1, sim["t"])
    w2 = np.gradient(th2, sim["t"])
    return sim["t"], np.vstack([th1, w1, th2, w2])
    
