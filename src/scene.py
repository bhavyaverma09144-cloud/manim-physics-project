import numpy as np
from manim import *
from physics import simulate_double_pendulum
from components import create_ceiling_pivot

config.background_color = "#F4F1EA"


class DoublePendulumScene(Scene):
    def construct(self):
        t_max = 12.0
        sim = simulate_double_pendulum(
            m1=1.5,
            m2=1.0,
            L1=1.25,
            L2=1.15,
            g=9.81,
            damping=0.06,
            y0=(0.8, 0.0, 0.5, 0.0),
            t_max=t_max,
            samples=1800,
        )

        # 1. Exam Header & Lagrangian Typography
        header = Tex(
            r"\textbf{Problem 1.} \textit{Find the equations of motion $q(t)$ for the 2-DOF system below.}",
            color="#1A1A1A",
            font_size=26,
        ).to_edge(UP, buff=0.3)

        sub_header = Tex(
            r"\textit{Light damping included for realistic coupled motion.}",
            color="#555555",
            font_size=20,
        ).next_to(header, DOWN, buff=0.1, aligned_edge=LEFT)

        lagrangian = MathTex(
            r"L = T - V = \frac{1}{2}(m_1+m_2)L_1^2\dot{\theta}_1^2 + \frac{1}{2}m_2 L_2^2\dot{\theta}_2^2 "
            r"+ m_2 L_1 L_2 \dot{\theta}_1\dot{\theta}_2\cos(\theta_1-\theta_2) "
            r"+ (m_1+m_2)g L_1\cos\theta_1 + m_2 g L_2\cos\theta_2",
            color="#1A1A1A",
            font_size=19,
        ).shift(DOWN * 0.65)

        step_label = Tex(
            r"\textbf{Solution.} $\therefore q(t) =$",
            color="#1A1A1A",
            font_size=22,
        ).next_to(lagrangian, DOWN, buff=0.25, aligned_edge=LEFT)

        self.add(header, sub_header, lagrangian, step_label)

        # 2. Pendulum Assembly
        pivot = np.array([0.0, 2.35, 0.0])
        ceiling = create_ceiling_pivot(pivot)
        ref_line = DashedLine(
            pivot, pivot + DOWN * 2.6, color="#888888", stroke_width=1.5, dash_length=0.08
        )
        self.add(ref_line, ceiling)

        t_tracker = ValueTracker(0.0)

        def get_p1():
            x1, y1 = sim["pos1"](t_tracker.get_value())
            return pivot + np.array([float(x1), float(y1), 0.0])

        def get_p2():
            x2, y2 = sim["pos2"](t_tracker.get_value())
            return pivot + np.array([float(x2), float(y2), 0.0])

        rod1 = always_redraw(
            lambda: Line(pivot, get_p1(), color="#1A1A1A", stroke_width=3.5)
        )
        rod2 = always_redraw(
            lambda: Line(get_p1(), get_p2(), color="#1A1A1A", stroke_width=3.5)
        )
        bob1 = always_redraw(
            lambda: Circle(
                radius=0.18,
                color="#1A1A1A",
                fill_color="#2980B9",
                fill_opacity=0.95,
                stroke_width=2.5,
            ).move_to(get_p1())
        )
        bob2 = always_redraw(
            lambda: Circle(
                radius=0.15,
                color="#1A1A1A",
                fill_color="#C0392B",
                fill_opacity=0.95,
                stroke_width=2.5,
            ).move_to(get_p2())
        )

        trace = TracedPath(
            get_p2,
            stroke_color="#C0392B",
            stroke_width=1.8,
            stroke_opacity=0.45,
            dissipating_time=3.0,
        )

        self.add(trace, rod1, rod2, bob1, bob2)

        # 3. Independent Plot Scales for theta_1(t) and theta_2(t)
        y_lim1 = max(float(np.max(np.abs(sim["th1_raw"]))) * 1.15, 0.5)
        y_lim2 = max(float(np.max(np.abs(sim["th2_raw"]))) * 1.15, 0.5)

        ax1 = Axes(
            x_range=[0, t_max, 2],
            y_range=[-y_lim1, y_lim1, y_lim1],
            x_length=5.4,
            y_length=1.45,
            axis_config={"color": "#666666", "stroke_width": 1.8, "include_tip": False},
        ).to_corner(DL, buff=0.45)

        ax2 = Axes(
            x_range=[0, t_max, 2],
            y_range=[-y_lim2, y_lim2, y_lim2],
            x_length=5.4,
            y_length=1.45,
            axis_config={"color": "#666666", "stroke_width": 1.8, "include_tip": False},
        ).to_corner(DR, buff=0.45)

        lbl1 = MathTex(r"\theta_1(t)", color="#2980B9", font_size=22).next_to(
            ax1, UP, buff=0.08, aligned_edge=LEFT
        )
        lbl2 = MathTex(r"\theta_2(t)", color="#C0392B", font_size=22).next_to(
            ax2, UP, buff=0.08, aligned_edge=LEFT
        )
        self.add(ax1, ax2, lbl1, lbl2)

        full_curve1 = ax1.plot(
            lambda tau: float(sim["th1"](tau)),
            x_range=[0, t_max],
            color="#2980B9",
            stroke_width=2.4,
            use_smoothing=False,
        )
        full_curve2 = ax2.plot(
            lambda tau: float(sim["th2"](tau)),
            x_range=[0, t_max],
            color="#C0392B",
            stroke_width=2.4,
            use_smoothing=False,
        )

        partial_curve1 = full_curve1.copy()
        partial_curve2 = full_curve2.copy()

        def update_curves(mob):
            alpha = float(np.clip(t_tracker.get_value() / t_max, 0.001, 1.0))
            partial_curve1.pointwise_become_partial(full_curve1, 0.0, alpha)
            partial_curve2.pointwise_become_partial(full_curve2, 0.0, alpha)

        partial_curve1.add_updater(update_curves)

        dot1 = always_redraw(
            lambda: Dot(
                ax1.c2p(t_tracker.get_value(), float(sim["th1"](t_tracker.get_value()))),
                color="#2980B9",
                radius=0.055,
            )
        )
        dot2 = always_redraw(
            lambda: Dot(
                ax2.c2p(t_tracker.get_value(), float(sim["th2"](t_tracker.get_value()))),
                color="#C0392B",
                radius=0.055,
            )
        )

        self.add(partial_curve1, partial_curve2, dot1, dot2)

        self.play(t_tracker.animate.set_value(t_max), run_time=t_max, rate_func=linear)


DoublePendulumExamScene = DoublePendulumScene
            
