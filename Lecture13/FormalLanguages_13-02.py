from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_13_02(Slide):
    def construct(self):
        # =====================================================================
        # ГЛОБАЛЬНАЯ НАСТРОЙКА ТЕКСТА (ровный кернинг и межбуквенный интервал)
        # =====================================================================
        import re
        import manim as mn

        class Text(mn.Text):
            def __init__(
                    self,
                    text,
                    font_size=48,
                    letter_spacing=0.0,
                    oversample=4,
                    **kwargs
            ):
                cleaned_lines = []
                for line in str(text).split("\n"):
                    leading = len(line) - len(line.lstrip(" "))
                    body = re.sub(r" {2,}", " ", line[leading:])
                    cleaned_lines.append(" " * leading + body)
                cleaned_text = "\n".join(cleaned_lines)

                self._raw_text = cleaned_text
                self._base_font_size = font_size
                self._oversample = oversample

                super().__init__(
                    cleaned_text,
                    font_size=font_size * oversample,
                    **kwargs
                )
                self.scale(1.0 / oversample)

                if abs(letter_spacing) > 1e-6 and len(self.submobjects) > 1:
                    glyphs = [m for m in self.submobjects if m.width > 1e-4 or m.height > 1e-4]
                    if len(glyphs) > 1:
                        lines = [[glyphs[0]]]
                        for g in glyphs[1:]:
                            if g.get_center()[0] < lines[-1][-1].get_center()[0] - 0.2:
                                lines.append([g])
                            else:
                                lines[-1].append(g)
                        step = letter_spacing * (font_size / 24.0)
                        for line_glyphs in lines:
                            orig_center_x = 0.5 * (
                                    line_glyphs[0].get_left()[0] + line_glyphs[-1].get_right()[0]
                            )
                            for idx, g in enumerate(line_glyphs):
                                g.shift(RIGHT * (idx * step))
                            new_center_x = 0.5 * (
                                    line_glyphs[0].get_left()[0] + line_glyphs[-1].get_right()[0]
                            )
                            for g in line_glyphs:
                                g.shift(LEFT * (new_center_x - orig_center_x))

        # Кеш точных смещений базовой линии (delta_y, ref_height) относительно 'H'
        baseline_cache = {}

        # Точное вычисление базовой линии (baseline) для Text и MathTex при любом размере шрифта
        def get_baseline_y(item):
            if isinstance(item, MathTex):
                tex_parts = tuple(s for s in getattr(item, "tex_strings", [item.tex_string]) if s)
                fs = getattr(item, "font_size", DEFAULT_FONT_SIZE)
                key = ("math", tex_parts, fs)
                if key not in baseline_cache:
                    try:
                        probe = MathTex(r"\mathrm{H}", *tex_parts, font_size=fs)
                        if len(probe) > 1:
                            probe_h = probe[0]
                            rest_probe = VGroup(*probe[1:])
                            baseline_cache[key] = (
                                probe_h.get_bottom()[1] - rest_probe.get_bottom()[1],
                                rest_probe.height
                            )
                        else:
                            baseline_cache[key] = None
                    except Exception:
                        baseline_cache[key] = None

                cached = baseline_cache[key]
                if cached is not None:
                    delta_y, ref_h = cached
                    scale_y = (item.height / ref_h) if ref_h > 1e-4 else 1.0
                    return item.get_bottom()[1] + scale_y * delta_y
                return item[0][0].get_bottom()[1]

            elif isinstance(item, Text):
                first_line = item._raw_text.split("\n")[0].strip()
                visible_item = [m for m in item.submobjects if m.width > 1e-4 or m.height > 1e-4]
                if visible_item and first_line:
                    key = ("text", first_line, item._base_font_size)
                    if key not in baseline_cache:
                        probe = mn.Text(
                            "H " + first_line,
                            font_size=item._base_font_size * item._oversample
                        ).scale(1.0 / item._oversample)
                        visible_probe = [m for m in probe.submobjects if m.width > 1e-4 or m.height > 1e-4]
                        if len(visible_probe) > 1:
                            probe_h = visible_probe[0]
                            rest_probe = VGroup(*visible_probe[1:])
                            baseline_cache[key] = (
                                probe_h.get_bottom()[1] - rest_probe.get_bottom()[1],
                                rest_probe.height
                            )
                        else:
                            baseline_cache[key] = None

                    cached = baseline_cache[key]
                    if cached is not None:
                        delta_y, ref_h = cached
                        item_box = VGroup(*visible_item)
                        scale_y = (item_box.height / ref_h) if ref_h > 1e-4 else 1.0
                        return item_box.get_bottom()[1] + scale_y * delta_y
                return item.get_bottom()[1]

            return item.get_bottom()[1]

        # Вспомогательная функция для ровной базовой линии в строках с Text и MathTex
        def align_inline_row(items, buff=0.12):
            group = VGroup(*items)
            ref_y = get_baseline_y(items[0])
            for i in range(1, len(items)):
                prev_item = items[i - 1]
                curr_item = items[i]
                curr_buff = 0.04 if (
                        isinstance(curr_item, Text)
                        and curr_item.text.lstrip().startswith(("-", ":", ",", ".", ";", ")"))
                ) else buff
                curr_item.next_to(prev_item, RIGHT, buff=curr_buff)
                dy = ref_y - get_baseline_y(curr_item)
                curr_item.shift(UP * dy)
            return group

        def build_labeled_triangle(top_x, top_y, base_y, half_width, label_str="r", opacity=1.0):
            top_pt = np.array([top_x, top_y, 0])
            bl_pt = np.array([top_x - half_width, base_y, 0])
            br_pt = np.array([top_x + half_width, base_y, 0])
            tri = Polygon(top_pt, bl_pt, br_pt, color=BLUE_C, stroke_width=2, stroke_opacity=opacity)
            lbl_pos = np.array([
                top_x,
                base_y + 0.38 * (top_y - base_y),
                0
            ])
            lbl = MathTex(label_str, font_size=18, color=WHITE).move_to(lbl_pos).set_opacity(opacity)
            return tri, lbl

        def build_half_box(left_x, right_x, top_y, height=0.15, color=WHITE):
            bot_y = top_y - height
            box = VMobject(color=color, stroke_width=2)
            box.set_points_as_corners([
                np.array([left_x, top_y, 0]),
                np.array([left_x, bot_y, 0]),
                np.array([right_x, bot_y, 0]),
                np.array([right_x, top_y, 0]),
            ])
            return box

        # =====================================================================
        # СЛАЙД 1: По центру появляется "Глава 6. LR(k)-грамматики"
        # =====================================================================
        chapter_title = Text(
            "Глава 6. LR(k)-грамматики",
            font_size=48,
            color=BLUE_C
        )
        chapter_title.move_to(ORIGIN)
        self.play(Write(chapter_title), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 2: Надпись исчезает
        # =====================================================================
        self.play(FadeOut(chapter_title), run_time=0.8)
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3: Снизу слева появляется "ФЯиТ"
        # =====================================================================
        short_title = Text("ФЯиТ", font_size=20, color=BLUE)
        short_title.move_to(np.array([-6, -3, 0]))
        self.play(Write(short_title), run_time=0.8)
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 4: Сверху надпись "Задача"
        # =====================================================================
        task_header = Text("Задача", font_size=32, color=BLUE_C)
        task_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)
        self.play(Write(task_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: "Располагая ограниченными ресурсами на шаг детерминировать восходящий разбор"
        # =====================================================================
        slide5_text = Text(
            "Располагая ограниченными ресурсами на шаг детерминировать восходящий разбор.",
            font_size=18,
            color=WHITE
        )
        slide5_text.next_to(task_header, DOWN, buff=0.25, aligned_edge=LEFT)
        self.play(Write(slide5_text), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Деление экрана 2 : 1 : 3
        # Часть 1 (2/6): автомат перенос-свёртка в общем виде
        # Часть 2 (1/6): дерево разбора (сверху полупрозрачное до \alpha_{j+1})
        # =====================================================================
        sr_q0_pos = np.array([-5.35, 0.20, 0])
        sr_qf_pos = np.array([-3.55, 0.20, 0])
        tree_x = -1.45
        right_col_x = 0.05
        max_right_col_w = 6.60

        r_inner = 0.30
        r_outer = 0.36
        start_dir = np.array([1.0, -0.35, 0.0])
        start_dir = start_dir / np.linalg.norm(start_dir)

        # --- Часть 1: Автомат перенос-свёртка в общем виде (как в 12-01) ---
        sr_q0_circle = Circle(radius=r_inner, color=BLUE_C, stroke_width=3).move_to(sr_q0_pos)
        sr_q0_label = MathTex("q_0", font_size=24, color=BLUE_C).move_to(sr_q0_pos)

        sr_qf_inner = Circle(radius=r_inner, color=BLUE_C, stroke_width=3).move_to(sr_qf_pos)
        sr_qf_outer = Circle(radius=r_outer, color=BLUE_C, stroke_width=3).move_to(sr_qf_pos)
        sr_qf_label = MathTex("q_f", font_size=24, color=BLUE_C).move_to(sr_qf_pos)

        sr_start_arrow = Arrow(
            sr_q0_pos - start_dir * 0.95,
            sr_q0_pos - start_dir * r_inner,
            color=BLUE_C,
            stroke_width=3,
            tip_length=0.15,
            max_tip_length_to_length_ratio=10,
            buff=0
        )

        sr_mid_arrow = Arrow(
            sr_q0_pos + RIGHT * r_inner,
            sr_qf_pos + LEFT * r_outer,
            color=BLUE_C,
            stroke_width=3,
            tip_length=0.15,
            max_tip_length_to_length_ratio=10,
            buff=0
        )
        sr_mid_label = MathTex(r"\varepsilon : S : \varepsilon", font_size=20, color=BLUE_C)
        sr_mid_label.next_to(sr_mid_arrow, UP, buff=0.08)

        sr_top_loop = Arrow(
            sr_q0_pos + np.array([-0.15, r_inner - 0.03, 0]),
            sr_q0_pos + np.array([0.15, r_inner - 0.03, 0]),
            path_arc=-4.3,
            color=BLUE_C,
            stroke_width=3,
            tip_length=0.15,
            max_tip_length_to_length_ratio=10,
            buff=0
        )
        sr_top_generic = VGroup(
            MathTex(r"\forall (A \to \alpha) \in P", font_size=19, color=BLUE_C),
            MathTex(r"\varepsilon : \alpha : A", font_size=19, color=BLUE_C)
        ).arrange(DOWN, buff=0.08).next_to(sr_top_loop, UP, buff=0.1)

        sr_bot_loop = Arrow(
            sr_q0_pos + np.array([-0.15, -r_inner + 0.03, 0]),
            sr_q0_pos + np.array([0.15, -r_inner + 0.03, 0]),
            path_arc=4.3,
            color=BLUE_C,
            stroke_width=3,
            tip_length=0.15,
            max_tip_length_to_length_ratio=10,
            buff=0
        )
        sr_bot_generic = VGroup(
            MathTex(r"\forall a \in \Sigma", font_size=19, color=BLUE_C),
            MathTex(r"a : \varepsilon : a", font_size=19, color=BLUE_C)
        ).arrange(DOWN, buff=0.08).next_to(sr_bot_loop, DOWN, buff=0.1)

        sr_states_group = VGroup(
            sr_q0_circle, sr_q0_label,
            sr_qf_inner, sr_qf_outer, sr_qf_label
        )
        sr_edges_group = VGroup(
            sr_start_arrow, sr_mid_arrow, sr_top_loop, sr_bot_loop
        )
        sr_labels_group = VGroup(
            sr_mid_label, sr_top_generic, sr_bot_generic
        )

        # --- Часть 2: Дерево разбора (полупрозрачное до \alpha_{j+1}) ---
        ghost_op = 0.35

        y_Sp = 1.78
        y_dots = 0.80
        y_alphaj = -0.24
        y_alphaj1 = -1.32

        node_Sp = MathTex("S'", font_size=26, color=YELLOW).move_to(
            np.array([tree_x, y_Sp, 0])
        ).set_opacity(ghost_op)
        tri1, lbl1 = build_labeled_triangle(
            tree_x, 1.58, 1.10, half_width=0.30, label_str="r", opacity=ghost_op
        )
        dots_vert = MathTex(r"\vdots", font_size=26, color=BLUE_C).move_to(
            np.array([tree_x, y_dots, 0])
        ).set_opacity(ghost_op)
        tri2, lbl2 = build_labeled_triangle(
            tree_x, 0.50, 0.00, half_width=0.52, label_str="r", opacity=ghost_op
        )
        node_alphaj = MathTex(r"\alpha_j", font_size=26, color=BLUE_C).move_to(
            np.array([tree_x, y_alphaj, 0])
        ).set_opacity(ghost_op)
        tri3, lbl3 = build_labeled_triangle(
            tree_x, -0.44, -1.04, half_width=0.72, label_str="r", opacity=ghost_op
        )
        node_alphaj1 = MathTex(r"\alpha_{j+1}", font_size=26, color=BLUE_C).move_to(
            np.array([tree_x, y_alphaj1, 0])
        )

        self.play(
            Create(sr_states_group),
            Create(sr_edges_group),
            Write(sr_labels_group),
            FadeIn(node_Sp),
            FadeIn(tri1), FadeIn(lbl1),
            FadeIn(dots_vert),
            FadeIn(tri2), FadeIn(lbl2),
            FadeIn(node_alphaj),
            FadeIn(tri3), FadeIn(lbl3),
            Write(node_alphaj1),
            run_time=1.5
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Текст в третьей части + проявление \alpha_j и треугольника под ним
        # =====================================================================
        def fit_right_block(mob):
            if mob.width > max_right_col_w:
                mob.scale_to_fit_width(max_right_col_w)
            return mob

        s7_l1 = align_inline_row([
            Text("· Зная, какой был", font_size=20, color=BLUE_C),
            MathTex(r"j+1", font_size=23, color=WHITE),
            Text("-ый шаг вывода,", font_size=20, color=BLUE_C),
        ], buff=0.08)
        s7_l2 = Text(
            "  необходимо детерминированно уметь",
            font_size=20,
            color=BLUE_C
        )
        s7_l3 = align_inline_row([
            Text("  определять, какой был", font_size=20, color=BLUE_C),
            MathTex(r"j", font_size=23, color=WHITE),
            Text("-тый шаг.", font_size=20, color=BLUE_C),
        ], buff=0.08)

        slide7_group = VGroup(s7_l1, s7_l2, s7_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_right_block(slide7_group)
        slide7_group.move_to(np.array([right_col_x, 1.55, 0]), aligned_edge=UL)

        self.play(
            Write(slide7_group),
            node_alphaj.animate.set_opacity(1.0),
            tri3.animate.set_stroke(opacity=1.0),
            lbl3.animate.set_opacity(1.0),
            run_time=1.2
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: Уточнение про выделение основы и свёртку +
        #          превращение \alpha_{j+1} -> \alpha \beta u, \alpha_j -> \alpha A u,
        #          подгонка треугольника и полупрозрачные белые линии от \alpha и u
        # =====================================================================
        s8_l1 = Text(
            "· То есть, в правом выводе необходимо уметь",
            font_size=20,
            color=BLUE_C
        )
        s8_l2 = Text(
            "  выделять основу (правую часть правила):",
            font_size=20,
            color=BLUE_C
        )
        s8_l3 = align_inline_row([
            MathTex(r"\alpha_{j+1} = \alpha \beta u,", font_size=23, color=WHITE),
            Text("и знать, по какому правилу", font_size=20, color=BLUE_C),
        ], buff=0.10)
        s8_l4 = align_inline_row([
            Text("  необходимо совершить свёртку в", font_size=20, color=BLUE_C),
            MathTex(r"\alpha_j = \alpha A u.", font_size=23, color=WHITE),
        ], buff=0.10)
        s8_l3.shift(RIGHT * 0.18)

        slide8_group = VGroup(s8_l1, s8_l2, s8_l3, s8_l4).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_right_block(slide8_group)
        slide8_group.next_to(slide7_group, DOWN, buff=0.40, aligned_edge=LEFT)

        # Новые строки \alpha A u (на месте \alpha_j) и \alpha \beta u (на месте \alpha_{j+1})
        tok_A = MathTex("A", font_size=26, color=WHITE).move_to(np.array([tree_x, y_alphaj, 0]))
        ref_y_top = get_baseline_y(tok_A)

        tok_alpha_top = MathTex(r"\alpha", font_size=26, color=BLUE_C).move_to(
            np.array([tree_x - 0.38, y_alphaj, 0])
        )
        tok_alpha_top.shift(UP * (ref_y_top - get_baseline_y(tok_alpha_top)))

        tok_u_top = MathTex("u", font_size=26, color=BLUE_C).move_to(
            np.array([tree_x + 0.38, y_alphaj, 0])
        )
        tok_u_top.shift(UP * (ref_y_top - get_baseline_y(tok_u_top)))
        alpha_A_u_group = VGroup(tok_alpha_top, tok_A, tok_u_top)

        tok_beta = MathTex(r"\beta", font_size=26, color=WHITE).move_to(np.array([tree_x, y_alphaj1, 0]))
        ref_y_bot = get_baseline_y(tok_beta)

        tok_alpha_bot = MathTex(r"\alpha", font_size=26, color=BLUE_C).move_to(
            np.array([tree_x - 0.68, y_alphaj1, 0])
        )
        tok_alpha_bot.shift(UP * (ref_y_bot - get_baseline_y(tok_alpha_bot)))

        tok_u_bot = MathTex("u", font_size=26, color=BLUE_C).move_to(
            np.array([tree_x + 0.68, y_alphaj1, 0])
        )
        tok_u_bot.shift(UP * (ref_y_bot - get_baseline_y(tok_u_bot)))
        alpha_beta_u_group = VGroup(tok_alpha_bot, tok_beta, tok_u_bot)

        # Полупрозрачные белые линии от \alpha и u на уровне \alpha_j к ним же на уровне \alpha_{j+1}
        alpha_link_line = Line(
            np.array([tok_alpha_top.get_center()[0], tok_alpha_top.get_bottom()[1] - 0.05, 0]),
            np.array([tok_alpha_bot.get_center()[0], tok_alpha_bot.get_top()[1] + 0.05, 0]),
            color=WHITE,
            stroke_width=2,
            stroke_opacity=0.5
        )
        u_link_line = Line(
            np.array([tok_u_top.get_center()[0], tok_u_top.get_bottom()[1] - 0.05, 0]),
            np.array([tok_u_bot.get_center()[0], tok_u_bot.get_top()[1] + 0.05, 0]),
            color=WHITE,
            stroke_width=2,
            stroke_opacity=0.5
        )

        # Треугольник подгоняется: верхняя вершина строго под A,
        # две нижние — симметрично над \beta на одинаковом расстоянии
        tri3_target, lbl3_target = build_labeled_triangle(
            top_x=tok_A.get_center()[0],
            top_y=tok_A.get_bottom()[1] - 0.08,
            base_y=tok_beta.get_top()[1] + 0.08,
            half_width=0.28,
            label_str="r",
            opacity=1.0
        )

        self.play(
            Write(slide8_group),
            ReplacementTransform(node_alphaj, alpha_A_u_group),
            ReplacementTransform(node_alphaj1, alpha_beta_u_group),
            Transform(tri3, tri3_target),
            Transform(lbl3, lbl3_target),
            Create(alpha_link_line),
            Create(u_link_line),
            run_time=1.3
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: В третьей части экрана всё пропадает
        # =====================================================================
        self.play(
            FadeOut(slide7_group),
            FadeOut(slide8_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Исчезают S', верхний треугольник и вертикальное троеточие;
        #           всё под ним сдвигается не так высоко и немного влево
        # =====================================================================
        shift_tree_vec = UP * 0.85 + LEFT * 0.50
        upper_tree_part = VGroup(node_Sp, tri1, lbl1, dots_vert)
        rising_tree_part = VGroup(
            tri2, lbl2,
            alpha_A_u_group,
            alpha_link_line, u_link_line,
            tri3, lbl3,
            alpha_beta_u_group
        )

        self.play(
            FadeOut(upper_tree_part, shift=UP * 0.85),
            rising_tree_part.animate.shift(shift_tree_vec),
            run_time=1.0
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Справа "Предложение:"
        # =====================================================================
        prop_header = Text("Предложение:", font_size=24, color=WHITE)
        prop_header.move_to(np.array([right_col_x, 1.55, 0]), aligned_edge=UL)

        self.play(Write(prop_header), run_time=0.7)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: "Зафиксируем k."
        # =====================================================================
        s12_line = align_inline_row([
            Text("Зафиксируем", font_size=20, color=BLUE_C),
            MathTex(r"k.", font_size=24, color=GREEN),
        ], buff=0.10)
        s12_line.next_to(prop_header, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(s12_line), run_time=0.8)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: "Для принятия решения о свёртке будем опираться на:"
        # =====================================================================
        s13_line = Text(
            "Для принятия решения о свёртке будем опираться на:",
            font_size=19,
            color=BLUE_C
        )
        fit_right_block(s13_line)
        s13_line.next_to(s12_line, DOWN, buff=0.20, aligned_edge=LEFT)

        self.play(Write(s13_line), run_time=0.9)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 14: "· первые k символов неразобранной части слова — u"
        #           u -> "u_1 ... u_k ... u_{|u|}", окошко |____| только под зелёным "u_1 ... u_k"
        # =====================================================================
        s14_line = align_inline_row([
            Text("· первые", font_size=19, color=BLUE_C),
            MathTex(r"k", font_size=23, color=GREEN),
            Text("символов неразобранной части слова —", font_size=19, color=BLUE_C),
            MathTex(r"u", font_size=23, color=GREEN),
        ], buff=0.08)
        fit_right_block(s14_line)
        s14_line.next_to(s13_line, DOWN, buff=0.20, aligned_edge=LEFT)

        tok_u_expanded = MathTex(
            r"u_1 \dots u_k",
            r"\,\dots u_{|u|}",
            font_size=20
        )
        tok_u_expanded[0].set_color(GREEN)
        tok_u_expanded[1].set_color(BLUE_C).set_opacity(0.45)

        tok_u_expanded.move_to(tok_u_bot.get_center())
        tok_u_expanded.align_to(tok_u_bot, LEFT)
        dy_u_exp = tok_u_bot.get_bottom()[1] - tok_u_expanded[0][0].get_bottom()[1]
        tok_u_expanded.shift(UP * dy_u_exp)

        u_link_line_target = Line(
            np.array([tok_u_top.get_center()[0], tok_u_top.get_bottom()[1] - 0.05, 0]),
            np.array([tok_u_expanded.get_center()[0], tok_u_expanded.get_top()[1] + 0.05, 0]),
            color=WHITE,
            stroke_width=2,
            stroke_opacity=0.5
        )

        bot_row_bottom_y = min(
            tok_alpha_bot.get_bottom()[1],
            tok_beta.get_bottom()[1],
            tok_u_expanded.get_bottom()[1]
        )
        bracket_top_y = bot_row_bottom_y - 0.12

        u_half_box = build_half_box(
            left_x=tok_u_expanded[0].get_left()[0] - 0.06,
            right_x=tok_u_expanded[0].get_right()[0] + 0.06,
            top_y=bracket_top_y,
            height=0.14,
            color=WHITE
        )
        u_box_lbl = align_inline_row([
            MathTex(r"k", font_size=19, color=GREEN),
            Text("-lookahead", font_size=15, color=WHITE),
        ], buff=0.03)
        u_box_lbl.next_to(u_half_box, DOWN, buff=0.12)

        self.play(
            Write(s14_line),
            ReplacementTransform(tok_u_bot, tok_u_expanded),
            Transform(u_link_line, u_link_line_target),
            Create(u_half_box),
            Write(u_box_lbl),
            run_time=1.0
        )
        alpha_beta_u_group.remove(tok_u_bot)
        alpha_beta_u_group.add(tok_u_expanded)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: "· то, что находится в стеке — \alpha \beta"
        #           + в дереве под \alpha \beta полу-рамочка |____| и надпись "Стек"
        # =====================================================================
        s15_line = align_inline_row([
            Text("· то, что находится в стеке —", font_size=19, color=BLUE_C),
            MathTex(r"\alpha\beta", font_size=23, color=WHITE),
        ], buff=0.08)
        fit_right_block(s15_line)
        s15_line.next_to(s14_line, DOWN, buff=0.20, aligned_edge=LEFT)

        stk_half_box = build_half_box(
            left_x=tok_alpha_bot.get_left()[0] - 0.08,
            right_x=tok_beta.get_right()[0] + 0.08,
            top_y=bracket_top_y,
            height=0.14,
            color=WHITE
        )
        stk_box_lbl = Text("Стек", font_size=16, color=WHITE)
        stk_box_lbl.next_to(stk_half_box, DOWN, buff=0.12)

        self.play(
            Write(s15_line),
            tok_alpha_bot.animate.set_color(RED),
            tok_beta.animate.set_color(RED),
            Create(stk_half_box),
            Write(stk_box_lbl),
            run_time=0.9
        )
        self.play(
            tok_alpha_bot.animate.set_color(BLUE_C),
            tok_beta.animate.set_color(WHITE),
            run_time=0.4
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: Разбиение состояний стека на классы эквивалентности
        # =====================================================================
        s16_l1 = Text(
            "· Поскольку длина стека неограничена, необходимо,",
            font_size=19,
            color=BLUE_C
        )
        s16_l2 = Text(
            '  чтобы множество всех "состояний" стека разбивалось',
            font_size=19,
            color=BLUE_C
        )
        s16_l3 = align_inline_row([
            Text("  на конечное число ", font_size=19, color=BLUE_C),
            Text("классов,", font_size=19, color=WHITE),
            Text("в которых парсер будет ", font_size=19, color=BLUE_C),
        ], buff=0.08)
        s16_l4 = Text(
            ' действовать одинаково.',
            font_size=19,
            color=BLUE_C
        )

        slide16_group = VGroup(s16_l1, s16_l2, s16_l3, s16_l4).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        fit_right_block(slide16_group)
        slide16_group.next_to(s15_line, DOWN, buff=0.26, aligned_edge=LEFT)

        self.play(Write(slide16_group), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Конкретизация автомата под грамматику S' -> S, S -> SaSb, S -> \varepsilon
        #           и два примера конфигураций с одинаковым действием под автоматом
        # =====================================================================
        sr_mid_specific = MathTex(r"\varepsilon : S' : \varepsilon", font_size=19, color=BLUE_C)
        sr_mid_specific.move_to(sr_mid_label.get_center())

        sr_rule0_lbl = MathTex(r"(0)\ \varepsilon : S : S'", font_size=18, color=BLUE_C)
        sr_rule1_lbl = MathTex(r"(1)\ \varepsilon : SaSb : S", font_size=18, color=BLUE_C)
        sr_rule2_lbl = MathTex(r"(2)\ \varepsilon : \varepsilon : S", font_size=18, color=BLUE_C)
        sr_top_specific = VGroup(
            sr_rule0_lbl, sr_rule1_lbl, sr_rule2_lbl
        ).arrange(DOWN, buff=0.06).next_to(sr_top_loop, UP, buff=0.08)

        sr_shift_a_lbl = MathTex(r"a : \varepsilon : a", font_size=18, color=BLUE_C)
        sr_shift_b_lbl = MathTex(r"b : \varepsilon : b", font_size=18, color=BLUE_C)
        sr_bot_specific = VGroup(
            sr_shift_a_lbl, sr_shift_b_lbl
        ).arrange(DOWN, buff=0.06).next_to(sr_bot_loop, DOWN, buff=0.08)

        # Под автоматом: "Например:" и две конфигурации разной глубины стека
        ex_title = Text("Например:", font_size=19, color=YELLOW)

        ex_cfg1 = MathTex(
            r"\langle SaSa", r"SaSb", r",\, ", r"a", r"abb,\, \pi \rangle \vdash_r \langle SaSa",
            r"S", r",\, ", r"a", r"abb,\, \pi ", r"1", r"\rangle",
            font_size=22,
            color=WHITE
        )
        ex_cfg2 = MathTex(
            r"\langle SaSaSa", r"SaSb", r",\, ", r"a", r"abb,\, \pi \rangle \vdash_r \langle SaSaSa",
            r"S", r",\, ", r"a", r"abb,\, \pi ", r"1", r"\rangle",
            font_size=22,
            color=WHITE
        )

        # Подсвечиваем первый символ предпросмотра 'a' зелёным
        for cfg in (ex_cfg1, ex_cfg2):
            cfg[3].set_color(GREEN)
            cfg[7].set_color(GREEN)

        ex_group = VGroup(ex_title, ex_cfg1, ex_cfg2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        max_ex_w = (right_col_x - 0.25) - (-6.35)
        if ex_group.width > max_ex_w:
            ex_group.scale_to_fit_width(max_ex_w)
        ex_group.move_to(np.array([-6.35, -1.42, 0]), aligned_edge=UL)

        self.play(
            FadeOut(sr_mid_label),
            FadeIn(sr_mid_specific),
            FadeOut(sr_top_generic),
            FadeIn(sr_top_specific),
            FadeOut(sr_bot_generic),
            FadeIn(sr_bot_specific),
            run_time=1.0
        )
        self.play(
            Write(ex_title),
            Write(ex_cfg1),
            Write(ex_cfg2),
            run_time=1.2
        )

        # Синхронная подсветка красным правила (1) на автомате и основы SaSb -> S в обеих конфигурациях
        self.play(
            sr_top_loop.animate.set_color(RED),
            sr_rule1_lbl.animate.set_color(RED),
            ex_cfg1[1].animate.set_color(RED),
            ex_cfg2[1].animate.set_color(RED),
            ex_cfg1[5].animate.set_color(RED),
            ex_cfg2[5].animate.set_color(RED),
            ex_cfg1[9].animate.set_color(RED),
            ex_cfg2[9].animate.set_color(RED),
            run_time=0.6
        )
        self.wait(0.8)
        self.play(
            sr_top_loop.animate.set_color(BLUE_C),
            sr_rule1_lbl.animate.set_color(BLUE_C),
            run_time=0.4
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 18: Неформальное определение LR(k)-грамматик в правой нижней части
        # =====================================================================
        s18_l1 = Text(
            "Грамматики, в которых с такой информацией",
            font_size=19,
            color=BLUE_C
        )
        s18_l2 = Text(
            "можно детерминированно проводить восходящий",
            font_size=19,
            color=BLUE_C
        )
        s18_l3 = align_inline_row([
            Text("разбор, называются", font_size=19, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=23, color=WHITE),
            Text("-грамматиками.", font_size=19, color=WHITE),
        ], buff=0.08)
        s18_l3[1][1].set_color(GREEN)

        slide18_group = VGroup(s18_l1, s18_l2, s18_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        fit_right_block(slide18_group)
        slide18_group.next_to(slide16_group, DOWN, buff=0.30, aligned_edge=LEFT)

        self.play(Write(slide18_group), run_time=1.2)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: Всё кроме "ФЯиТ" исчезает
        # =====================================================================
        self.play(
            FadeOut(task_header),
            FadeOut(slide5_text),
            FadeOut(sr_states_group),
            FadeOut(sr_edges_group),
            FadeOut(sr_mid_specific),
            FadeOut(sr_top_specific),
            FadeOut(sr_bot_specific),
            FadeOut(rising_tree_part),
            FadeOut(u_half_box),
            FadeOut(u_box_lbl),
            FadeOut(stk_half_box),
            FadeOut(stk_box_lbl),
            FadeOut(prop_header),
            FadeOut(s12_line),
            FadeOut(s13_line),
            FadeOut(s14_line),
            FadeOut(s15_line),
            FadeOut(slide16_group),
            FadeOut(ex_group),
            FadeOut(slide18_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: Сверху надпись "Пример."
        # =====================================================================
        ex_header = Text("Пример.", font_size=32, color=BLUE_C)
        ex_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(ex_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Постановка примера, правила грамматики G и слово \omega = aaaaa
        #           с жёлтыми указателями предпросмотра (как в 12-02)
        # =====================================================================
        orig_color_map = {}

        def reg(mob, col):
            orig_color_map[mob] = col
            return mob

        ex_intro = align_inline_row([
            Text("Неформально покажем, что грамматика", font_size=21, color=WHITE),
            MathTex(r"G", font_size=25, color=BLUE_C),
            Text("является", font_size=21, color=WHITE),
            MathTex(r"LR(1)", font_size=25, color=WHITE),
            Text("-грамматикой:", font_size=21, color=WHITE),
        ], buff=0.10)
        ex_intro.next_to(ex_header, DOWN, buff=0.18, aligned_edge=LEFT)

        ex_rule0 = MathTex(r"(0)\ S' \rightarrow S", font_size=23, color=BLUE_C)
        ex_rule1 = MathTex(r"(1)\ S \rightarrow aS", font_size=23, color=BLUE_C)
        ex_rule2 = MathTex(r"(2)\ S \rightarrow \varepsilon", font_size=23, color=BLUE_C)

        ex_grammar_rules = VGroup(ex_rule0, ex_rule1, ex_rule2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        ex_grammar_rules.next_to(ex_intro, DOWN, buff=0.20, aligned_edge=LEFT)
        ex_grammar_rules.shift(RIGHT * 0.10)

        # Строка \omega = aaaaa с жёлтыми вертикальными указателями (как в 12-02)
        ex_omega_prefix = MathTex(r"\omega =", font_size=23, color=WHITE)
        ex_omega_prefix.next_to(ex_grammar_rules, DOWN, buff=0.22, aligned_edge=LEFT)

        word_char_dx = 0.26
        first_char_x = ex_omega_prefix.get_right()[0] + 0.28
        word_y = ex_omega_prefix.get_center()[1]

        ex_omega_chars = VGroup()
        for idx in range(5):
            ch_color = GREEN if idx == 0 else BLUE_C
            ch_mob = MathTex("a", font_size=23, color=ch_color)
            ch_mob.move_to(np.array([first_char_x + idx * word_char_dx, word_y, 0]))
            ex_omega_chars.add(ch_mob)

        boundary_x = [
            first_char_x + (i - 0.5) * word_char_dx
            for i in range(6)
        ]

        ptr_left = Line(
            np.array([boundary_x[0], word_y - 0.18, 0]),
            np.array([boundary_x[0], word_y + 0.18, 0]),
            color=YELLOW,
            stroke_width=2.5
        )
        ptr_right = Line(
            np.array([boundary_x[1], word_y - 0.18, 0]),
            np.array([boundary_x[1], word_y + 0.18, 0]),
            color=YELLOW,
            stroke_width=2.5
        )

        self.play(Write(ex_intro), run_time=1.0)
        self.play(Write(ex_grammar_rules), run_time=1.0)
        self.play(
            Write(ex_omega_prefix),
            Write(ex_omega_chars),
            Create(ptr_left),
            Create(ptr_right),
            run_time=1.0
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 22: Комментарий 1 слева (красная зона) + состояния T_0..T_3 по центру (зелёная зона)
        # =====================================================================
        red_left_x = -6.00
        red_right_x = -1.55
        max_red_w = red_right_x - red_left_x

        green_state_x = -1.12
        green_right_x = 3.20

        def fit_red_box(mob):
            if mob.width > max_red_w:
                mob.scale_to_fit_width(max_red_w)
            return mob

        # Комментарий 1 в красном прямоугольнике
        s22_l1 = Text(
            "1) Разобьём возможное содержимое стека",
            font_size=15,
            color=BLUE_C
        )
        cls_eps = MathTex(r"\varepsilon", font_size=20, color=WHITE)
        cls_c1 = Text(",", font_size=15, color=WHITE)
        cls_S = MathTex(r"S", font_size=20, color=WHITE)
        cls_c2 = Text(",", font_size=15, color=WHITE)
        cls_aplus = MathTex(r"a^+", font_size=20, color=WHITE)
        cls_c3 = Text(",", font_size=15, color=WHITE)
        cls_aplusS = MathTex(r"a^+ S", font_size=20, color=WHITE)

        s22_l2 = align_inline_row([
            Text("на 4 класса:", font_size=15, color=BLUE_C),
            cls_eps, cls_c1, cls_S, cls_c2, cls_aplus, cls_c3, cls_aplusS
        ], buff=0.09)

        s22_text_group = VGroup(s22_l1, s22_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        fit_red_box(s22_text_group)
        s22_text_group.move_to(np.array([red_left_x, 0.16, 0]), aligned_edge=UL)

        # Вертикальный столбец состояний T_0..T_3 в зелёном прямоугольнике
        state_ys = [1.88, 0.78, -0.32, -1.42]
        state_mobs = VGroup(*[
            reg(
                MathTex(rf"T_{i}", font_size=23, color=YELLOW).move_to(
                    np.array([green_state_x, state_ys[i], 0])
                ),
                YELLOW
            )
            for i in range(4)
        ])

        self.play(Write(s22_text_group), run_time=1.1)

        class_tokens = [cls_eps, cls_S, cls_aplus, cls_aplusS]
        for st_mob, cls_tok in zip(state_mobs, class_tokens):
            self.play(
                Write(st_mob),
                cls_tok.animate.set_color(RED),
                run_time=0.55
            )
            self.play(
                cls_tok.animate.set_color(WHITE),
                run_time=0.30
            )

        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 23: Комментарий 2 в красной зоне + описание действий T_0..T_3 в зелёной зоне
        # =====================================================================
        s23_l1 = Text(
            "2) В каждом состоянии в зависимости от",
            font_size=15,
            color=BLUE_C
        )
        s23_l2 = align_inline_row([
            Text("lookahead распишем, что делать (", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{shift}", font_size=17, color=WHITE),
            Text("/", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{reduce}", font_size=17, color=WHITE),
            Text(")", font_size=15, color=BLUE_C),
        ], buff=0.05)
        s23_l3 = Text(
            "и в какое состояние после действия переходить:",
            font_size=15,
            color=BLUE_C
        )

        s23_text_group = VGroup(s23_l1, s23_l2, s23_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        fit_red_box(s23_text_group)
        s23_text_group.next_to(s22_text_group, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(Write(s23_text_group), run_time=1.1)

        desc_left_x = state_mobs[0].get_right()[0] + 0.10
        max_desc_w = green_right_x - desc_left_x

        def position_state_desc(desc_group, anchor_mob):
            if desc_group.width > max_desc_w:
                desc_group.scale_to_fit_width(max_desc_w)
            desc_group.next_to(anchor_mob, RIGHT, buff=0.09, aligned_edge=UP)
            first_line = desc_group[0]
            first_el = first_line if isinstance(first_line, (Text, MathTex)) else first_line[0]
            dy = get_baseline_y(anchor_mob) - get_baseline_y(first_el)
            desc_group.shift(UP * dy)
            return desc_group

        fs_txt = 14
        fs_tex = 17

        # --- T_0 ---
        t0_l1 = reg(Text(": Стек пустой", font_size=fs_txt + 1, color=WHITE), WHITE)
        t0_l2 = align_inline_row([
            reg(Text("lookahead =", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("a", font_size=fs_tex, color=GREEN), GREEN),
            reg(Text(":", font_size=fs_txt, color=WHITE), WHITE),
            reg(MathTex(r"\mathrm{shift}(a)", font_size=fs_tex, color=WHITE), WHITE),
            reg(Text("и переходим в", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("T_2", font_size=fs_tex, color=YELLOW), YELLOW),
        ], buff=0.06)
        t0_l3 = align_inline_row([
            reg(Text("lookahead =", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex(r"\varepsilon", font_size=fs_tex, color=GREEN), GREEN),
            reg(Text(":", font_size=fs_txt, color=WHITE), WHITE),
            reg(MathTex(r"\mathrm{reduce}(S \rightarrow \varepsilon)", font_size=fs_tex, color=WHITE), WHITE),
            reg(Text("и переходим в", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("T_1", font_size=fs_tex, color=YELLOW), YELLOW),
        ], buff=0.06)
        desc_T0 = position_state_desc(
            VGroup(t0_l1, t0_l2, t0_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.07),
            state_mobs[0]
        )

        # --- T_1 ---
        t1_l1 = align_inline_row([
            reg(Text(": Стек состоит только из", font_size=fs_txt + 1, color=WHITE), WHITE),
            reg(MathTex("S", font_size=fs_tex + 1, color=WHITE), WHITE),
        ], buff=0.07)
        t1_l2 = align_inline_row([
            reg(Text("lookahead =", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("a", font_size=fs_tex, color=GREEN), GREEN),
            reg(Text(":", font_size=fs_txt, color=WHITE), WHITE),
            reg(Text("Ошибка разбора.", font_size=fs_txt, color=RED), RED),
        ], buff=0.06)
        t1_l3 = align_inline_row([
            reg(Text("lookahead =", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex(r"\varepsilon", font_size=fs_tex, color=GREEN), GREEN),
            reg(Text(":", font_size=fs_txt, color=WHITE), WHITE),
            reg(MathTex(r"\mathrm{reduce}(S' \rightarrow S)", font_size=fs_tex, color=WHITE), WHITE),
            reg(Text("и завершаем разбор.", font_size=fs_txt, color=BLUE_C), BLUE_C),
        ], buff=0.06)
        desc_T1 = position_state_desc(
            VGroup(t1_l1, t1_l2, t1_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.07),
            state_mobs[1]
        )

        # --- T_2 ---
        t2_l1 = align_inline_row([
            reg(Text(": Стек состоит из", font_size=fs_txt + 1, color=WHITE), WHITE),
            reg(MathTex(r"a^n\ (n > 0)", font_size=fs_tex + 1, color=WHITE), WHITE),
        ], buff=0.07)
        t2_l2 = align_inline_row([
            reg(Text("lookahead =", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("a", font_size=fs_tex, color=GREEN), GREEN),
            reg(Text(":", font_size=fs_txt, color=WHITE), WHITE),
            reg(MathTex(r"\mathrm{shift}(a)", font_size=fs_tex, color=WHITE), WHITE),
            reg(Text("и переходим в", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("T_2", font_size=fs_tex, color=YELLOW), YELLOW),
        ], buff=0.06)
        t2_l3 = align_inline_row([
            reg(Text("lookahead =", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex(r"\varepsilon", font_size=fs_tex, color=GREEN), GREEN),
            reg(Text(":", font_size=fs_txt, color=WHITE), WHITE),
            reg(MathTex(r"\mathrm{reduce}(S \rightarrow \varepsilon)", font_size=fs_tex, color=WHITE), WHITE),
            reg(Text("и переходим в", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("T_3", font_size=fs_tex, color=YELLOW), YELLOW),
        ], buff=0.06)
        desc_T2 = position_state_desc(
            VGroup(t2_l1, t2_l2, t2_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.07),
            state_mobs[2]
        )

        # --- T_3 ---
        t3_l1 = align_inline_row([
            reg(Text(": Стек состоит из", font_size=fs_txt + 1, color=WHITE), WHITE),
            reg(MathTex(r"a^n S\ (n > 0)", font_size=fs_tex + 1, color=WHITE), WHITE),
        ], buff=0.07)
        t3_l2 = align_inline_row([
            reg(Text("lookahead =", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("a", font_size=fs_tex, color=GREEN), GREEN),
            reg(Text(":", font_size=fs_txt, color=WHITE), WHITE),
            reg(Text("Ошибка разбора.", font_size=fs_txt, color=RED), RED),
        ], buff=0.06)
        t3_l3 = align_inline_row([
            reg(Text("lookahead =", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex(r"\varepsilon", font_size=fs_tex, color=GREEN), GREEN),
            reg(Text(":", font_size=fs_txt, color=WHITE), WHITE),
            reg(MathTex(r"\mathrm{reduce}(S \rightarrow aS).", font_size=fs_tex, color=WHITE), WHITE),
        ], buff=0.06)
        t3_l4 = align_inline_row([
            reg(Text("Если в стеке ещё есть", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("a", font_size=fs_tex, color=WHITE), WHITE),
            reg(Text("— переходим в", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("T_3;", font_size=fs_tex, color=YELLOW), YELLOW),
        ], buff=0.06)
        t3_l5 = align_inline_row([
            reg(Text("если в стеке только", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("S", font_size=fs_tex, color=WHITE), WHITE),
            reg(Text("— переходим в", font_size=fs_txt, color=BLUE_C), BLUE_C),
            reg(MathTex("T_1.", font_size=fs_tex, color=YELLOW), YELLOW),
        ], buff=0.06)
        desc_T3 = position_state_desc(
            VGroup(t3_l1, t3_l2, t3_l3, t3_l4, t3_l5).arrange(DOWN, aligned_edge=LEFT, buff=0.07),
            state_mobs[3]
        )

        all_state_descs = [desc_T0, desc_T1, desc_T2, desc_T3]
        for st_mob, desc_mob in zip(state_mobs, all_state_descs):
            self.play(
                st_mob.animate.set_color(RED),
                Write(desc_mob),
                run_time=1.0
            )
            self.play(
                st_mob.animate.set_color(YELLOW),
                run_time=0.30
            )
            self.wait(0.35)

        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 24: В голубом прямоугольнике автомат перенос-свёртка (крупнее и левее)
        # =====================================================================
        sr24_q0_pos = np.array([-2.98, 1.05, 0])
        sr24_qf_pos = np.array([-1.72, 1.05, 0])
        r24_in = 0.24
        r24_out = 0.29

        sr24_q0_circle = reg(Circle(radius=r24_in, color=BLUE_C, stroke_width=3.0).move_to(sr24_q0_pos), BLUE_C)
        sr24_q0_label = reg(MathTex("q_0", font_size=19, color=BLUE_C).move_to(sr24_q0_pos), BLUE_C)

        sr24_qf_inner = reg(Circle(radius=r24_in, color=BLUE_C, stroke_width=3.0).move_to(sr24_qf_pos), BLUE_C)
        sr24_qf_outer = reg(Circle(radius=r24_out, color=BLUE_C, stroke_width=3.0).move_to(sr24_qf_pos), BLUE_C)
        sr24_qf_label = reg(MathTex("q_f", font_size=19, color=BLUE_C).move_to(sr24_qf_pos), BLUE_C)

        sr24_start_arrow = reg(Arrow(
            sr24_q0_pos - start_dir * 0.62,
            sr24_q0_pos - start_dir * r24_in,
            color=BLUE_C,
            stroke_width=3.0,
            tip_length=0.13,
            max_tip_length_to_length_ratio=10,
            buff=0
        ), BLUE_C)

        sr24_mid_arrow = reg(Arrow(
            sr24_q0_pos + RIGHT * r24_in,
            sr24_qf_pos + LEFT * r24_out,
            color=BLUE_C,
            stroke_width=3.0,
            tip_length=0.13,
            max_tip_length_to_length_ratio=10,
            buff=0
        ), BLUE_C)
        sr24_mid_lbl = reg(MathTex(r"\varepsilon : S' : \varepsilon", font_size=14, color=BLUE_C), BLUE_C)
        sr24_mid_lbl.next_to(sr24_mid_arrow, UP, buff=0.06)

        sr24_top_loop = reg(Arrow(
            sr24_q0_pos + np.array([-0.12, r24_in - 0.02, 0]),
            sr24_q0_pos + np.array([0.12, r24_in - 0.02, 0]),
            path_arc=-4.1,
            color=BLUE_C,
            stroke_width=3.0,
            tip_length=0.13,
            max_tip_length_to_length_ratio=10,
            buff=0
        ), BLUE_C)
        sr24_rule0 = reg(MathTex(r"(0)\ \varepsilon : S : S'", font_size=14, color=BLUE_C), BLUE_C)
        sr24_rule1 = reg(MathTex(r"(1)\ \varepsilon : aS : S", font_size=14, color=BLUE_C), BLUE_C)
        sr24_rule2 = reg(MathTex(r"(2)\ \varepsilon : \varepsilon : S", font_size=14, color=BLUE_C), BLUE_C)
        sr24_top_labels = VGroup(sr24_rule0, sr24_rule1, sr24_rule2).arrange(
            DOWN, buff=0.04
        ).next_to(sr24_top_loop, UP, buff=0.05)

        sr24_bot_loop = reg(Arrow(
            sr24_q0_pos + np.array([-0.12, -r24_in + 0.02, 0]),
            sr24_q0_pos + np.array([0.12, -r24_in + 0.02, 0]),
            path_arc=4.1,
            color=BLUE_C,
            stroke_width=3.0,
            tip_length=0.13,
            max_tip_length_to_length_ratio=10,
            buff=0
        ), BLUE_C)
        sr24_shift_a = reg(MathTex(r"a : \varepsilon : a", font_size=14, color=BLUE_C), BLUE_C)
        sr24_shift_a.next_to(sr24_bot_loop, DOWN, buff=0.05)

        sr24_states = VGroup(
            sr24_q0_circle, sr24_q0_label,
            sr24_qf_inner, sr24_qf_outer, sr24_qf_label
        )
        sr24_edges = VGroup(
            sr24_start_arrow, sr24_mid_arrow, sr24_top_loop, sr24_bot_loop
        )
        sr24_labels = VGroup(sr24_mid_lbl, sr24_top_labels, sr24_shift_a)

        self.play(
            Create(sr24_states),
            Create(sr24_edges),
            Write(sr24_labels),
            run_time=1.4
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 25: Комментарий 3 в красном прямоугольнике — запись состояний T_i в стек
        # =====================================================================
        s25_c3_l1 = Text(
            "3) Между каждыми символами в стеке будем",
            font_size=15,
            color=BLUE_C
        )
        s25_c3_l2 = Text(
            "записывать Состояние, в котором находимся:",
            font_size=15,
            color=BLUE_C
        )
        s25_c3_l3 = MathTex(
            r"T_0,\ T_1,\ T_2,\ T_3",
            font_size=20,
            color=YELLOW
        )
        s25_comment3_group = VGroup(s25_c3_l1, s25_c3_l2, s25_c3_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        fit_red_box(s25_comment3_group)
        s25_comment3_group.next_to(s23_text_group, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(Write(s25_comment3_group), run_time=1.2)
        self.wait(1.2)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 26: В фиолетовом прямоугольнике — размеренный пошаговый разбор
        #           \omega = aaaaa в формате <стек, входное слово, вывод>
        #           + дерево вывода снизу + жёлтые полоски и lookahead
        # =====================================================================
        la_prefix = Text("lookahead =", font_size=15, color=WHITE)
        la_prefix.next_to(ex_omega_prefix, DOWN, buff=0.20, aligned_edge=LEFT)

        def make_la_val(tex_str):
            mob = MathTex(tex_str, font_size=21, color=GREEN)
            mob.next_to(la_prefix, RIGHT, buff=0.10)
            dy = get_baseline_y(la_prefix) - get_baseline_y(mob)
            mob.shift(UP * dy)
            return mob

        la_val = make_la_val("a")
        self.play(Write(la_prefix), Write(la_val), run_time=0.8)

        purple_vdash_x = 3.55
        max_cfg_w = 6.90 - purple_vdash_x
        buf_slot_y = [1.88, 1.48, 1.08, 0.68]
        buf_row_dy = 0.40
        buf_font_sz = 17

        def build_ex_cfg(stk_tokens, la_tex, rest_in_tex, rules_s, y, has_vdash=True):
            vd = MathTex(r"\vdash", font_size=buf_font_sz, color=WHITE).move_to(
                np.array([purple_vdash_x, y, 0])
            )
            if not has_vdash:
                vd.set_opacity(0.0)

            parts = [r"\langle "]
            colors = [BLUE_C]

            # Сначала стек (состояния T_i жёлтым, нетерминалы белым, терминалы голубым)
            for tok in stk_tokens:
                parts.append(tok)
                if tok.startswith("T_"):
                    colors.append(YELLOW)
                elif tok in ("S", "S'"):
                    colors.append(WHITE)
                else:
                    colors.append(BLUE_C)

            parts.append(r",\ ")
            colors.append(BLUE_C)

            # Затем оставшееся входное слово (первый символ предпросмотра — зелёным)
            if la_tex:
                parts.append(la_tex)
                colors.append(GREEN)
            if rest_in_tex:
                parts.append(rest_in_tex)
                colors.append(BLUE_C)

            parts.append(rf",\ {rules_s} \rangle")
            colors.append(BLUE_C)

            tup = MathTex(*parts, font_size=buf_font_sz)
            for sub, col in zip(tup, colors):
                sub.set_color(col)

            tup.next_to(vd, RIGHT, buff=0.07)
            tup.shift(UP * (y - tup.get_center()[1]))

            line_grp = VGroup(vd, tup) if has_vdash else VGroup(tup)
            if line_grp.width > max_cfg_w:
                line_grp.scale_to_fit_width(max_cfg_w, about_point=line_grp.get_left())
            return line_grp

        # Геометрия дерева вывода для \omega = aaaaa (чуть левее и ниже)
        tree_top_y = 0.02
        tree_dy = 0.38
        tree_x0 = 4.15
        tree_dx = 0.29

        def make_tree_tri(parent_mob, child_mobs, rule_num):
            top_pt = np.array([parent_mob.get_center()[0], parent_mob.get_bottom()[1] - 0.04, 0])
            base_y = max(m.get_top()[1] for m in child_mobs) + 0.04
            if len(child_mobs) > 1:
                lx = child_mobs[0].get_center()[0] - 0.05
                rx = child_mobs[-1].get_center()[0] + 0.05
            else:
                cx = child_mobs[0].get_center()[0]
                lx = cx - 0.14
                rx = cx + 0.14
            bl_pt = np.array([lx, base_y, 0])
            br_pt = np.array([rx, base_y, 0])
            tri = Polygon(top_pt, bl_pt, br_pt, color=BLUE_C, stroke_width=1.8)
            num_pos = np.array([
                (top_pt[0] + bl_pt[0] + br_pt[0]) / 3.0,
                base_y + 0.36 * (top_pt[1] - base_y),
                0
            ])
            num_txt = Text(str(rule_num), font_size=11, color=WHITE).move_to(num_pos)
            return tri, num_txt

        tree_Sp = MathTex("S'", font_size=20, color=YELLOW).move_to(
            np.array([tree_x0, tree_top_y, 0])
        )
        tree_S_mobs = [
            MathTex("S", font_size=20, color=WHITE).move_to(
                np.array([tree_x0 + k * tree_dx, tree_top_y - (k + 1) * tree_dy, 0])
            )
            for k in range(6)
        ]
        tree_a_mobs = [
            MathTex("a", font_size=20, color=BLUE_C).move_to(
                np.array([tree_x0 + (k - 1) * tree_dx, tree_top_y - (k + 2) * tree_dy, 0])
            )
            for k in range(5)
        ]
        tree_eps = MathTex(r"\varepsilon", font_size=20, color=BLUE_C).move_to(
            np.array([tree_x0 + 5 * tree_dx, tree_top_y - 7 * tree_dy, 0])
        )

        tri_eps, lbl_eps = make_tree_tri(tree_S_mobs[5], [tree_eps], 2)
        tri_s_list = [
            make_tree_tri(tree_S_mobs[k], [tree_a_mobs[k], tree_S_mobs[k + 1]], 1)
            for k in range(5)
        ]
        tri_sp, lbl_sp = make_tree_tri(tree_Sp, [tree_S_mobs[0]], 0)

        def collect_hl_pairs(mobs_list):
            pairs = []
            seen = set()
            for item in mobs_list:
                sub_items = list(item) if (isinstance(item, VGroup) and item not in orig_color_map) else [item]
                for sub in sub_items:
                    if id(sub) not in seen:
                        seen.add(id(sub))
                        pairs.append((sub, orig_color_map[sub]))
            return pairs

        def make_hl_on_anims(pairs):
            anims = []
            for m, _ in pairs:
                if isinstance(m, Arrow):
                    anims.append(m.animate.set_color(RED))
                elif isinstance(m, (Polygon, Line, Circle)):
                    anims.append(m.animate.set_stroke(color=RED, opacity=1.0))
                else:
                    anims.append(m.animate.set_color(RED))
            return anims

        def make_hl_off_anims(pairs):
            anims = []
            for m, orig_c in pairs:
                if isinstance(m, Arrow):
                    anims.append(m.animate.set_color(orig_c))
                elif isinstance(m, (Polygon, Line, Circle)):
                    anims.append(m.animate.set_stroke(color=orig_c, opacity=1.0))
                else:
                    anims.append(m.animate.set_color(orig_c))
            return anims

        # 14 шагов работы автомата перенос-свёртка на слове \omega = aaaaa:
        # (has_vdash, stk_tokens, la_tex, rest_in, rules_s, hl_mobs, action_tag, action_arg)
        ex_trace_steps = [
            (
                False, ["T_0"], "a", r"aaaa\$", r"\varepsilon",
                [sr24_start_arrow, sr24_q0_circle, sr24_q0_label, state_mobs[0]],
                "init", None
            ),
            (
                True, ["T_0", "a", "T_2"], "a", r"aaa\$", r"\varepsilon",
                [sr24_bot_loop, sr24_shift_a, state_mobs[0], t0_l2],
                "shift", 0
            ),
            (
                True, ["T_0", "a", "T_2", "a", "T_2"], "a", r"aa\$", r"\varepsilon",
                [sr24_bot_loop, sr24_shift_a, state_mobs[2], t2_l2],
                "shift", 1
            ),
            (
                True, ["T_0", "a", "T_2", "a", "T_2", "a", "T_2"], "a", r"a\$", r"\varepsilon",
                [sr24_bot_loop, sr24_shift_a, state_mobs[2], t2_l2],
                "shift", 2
            ),
            (
                True, ["T_0", "a", "T_2", "a", "T_2", "a", "T_2", "a", "T_2"], "a", r"\$", r"\varepsilon",
                [sr24_bot_loop, sr24_shift_a, state_mobs[2], t2_l2],
                "shift", 3
            ),
            (
                True, ["T_0", "a", "T_2", "a", "T_2", "a", "T_2", "a", "T_2", "a", "T_2"], "", r"\$", r"\varepsilon",
                [sr24_bot_loop, sr24_shift_a, state_mobs[2], t2_l2],
                "shift", 4
            ),
            (
                True, ["T_0", "a", "T_2", "a", "T_2", "a", "T_2", "a", "T_2", "a", "T_2", "S", "T_3"], "", r"\$", "2",
                [sr24_top_loop, sr24_rule2, state_mobs[2], t2_l3],
                "red_eps", None
            ),
            (
                True, ["T_0", "a", "T_2", "a", "T_2", "a", "T_2", "a", "T_2", "S", "T_3"], "", r"\$", "21",
                [sr24_top_loop, sr24_rule1, state_mobs[3], t3_l3, t3_l4],
                "red_aS", 4
            ),
            (
                True, ["T_0", "a", "T_2", "a", "T_2", "a", "T_2", "S", "T_3"], "", r"\$", "211",
                [sr24_top_loop, sr24_rule1, state_mobs[3], t3_l3, t3_l4],
                "red_aS", 3
            ),
            (
                True, ["T_0", "a", "T_2", "a", "T_2", "S", "T_3"], "", r"\$", "2111",
                [sr24_top_loop, sr24_rule1, state_mobs[3], t3_l3, t3_l4],
                "red_aS", 2
            ),
            (
                True, ["T_0", "a", "T_2", "S", "T_3"], "", r"\$", "21111",
                [sr24_top_loop, sr24_rule1, state_mobs[3], t3_l3, t3_l4],
                "red_aS", 1
            ),
            (
                True, ["T_0", "S", "T_1"], "", r"\$", "211111",
                [sr24_top_loop, sr24_rule1, state_mobs[3], t3_l3, t3_l5],
                "red_aS", 0
            ),
            (
                True, ["T_0", "S'"], "", r"\$", "2111110",
                [sr24_top_loop, sr24_rule0, state_mobs[1], t1_l3],
                "red_Sp", None
            ),
            (
                True, [r"\varepsilon"], "", r"\$", "2111110",
                [sr24_mid_arrow, sr24_mid_lbl, sr24_qf_inner, sr24_qf_outer, sr24_qf_label, state_mobs[1], t1_l3],
                "accept", None
            ),
        ]

        cfg_buf_26 = []
        tree_built_26 = VGroup()

        for step_i, (has_vd, stk_toks, la_t, rest_t, r_s, hl_mobs, act, arg) in enumerate(ex_trace_steps):
            y_pos = buf_slot_y[step_i] if step_i < len(buf_slot_y) else buf_slot_y[-1]
            cfg_mob = build_ex_cfg(stk_toks, la_t, rest_t, r_s, y_pos, has_vdash=has_vd)

            if step_i >= len(buf_slot_y):
                oldest = cfg_buf_26.pop(0)
                self.play(
                    FadeOut(oldest, shift=UP * buf_row_dy),
                    *[m.animate.shift(UP * buf_row_dy) for m in cfg_buf_26],
                    run_time=0.40
                )

            cfg_buf_26.append(cfg_mob)
            hl_pairs = collect_hl_pairs(hl_mobs)

            # 1. Формируем и проигрываем ТОЛЬКО анимации включения подсветки (до создания step_off_anims!)
            step_on_anims = [Write(cfg_mob), *make_hl_on_anims(hl_pairs)]

            if act == "shift":
                a_node = tree_a_mobs[arg]
                a_node.set_color(RED)
                tree_built_26.add(a_node)
                step_on_anims.extend([
                    Write(a_node),
                    ex_omega_chars[arg].animate.set_color(RED),
                ])

            elif act == "red_eps":
                tree_eps.set_color(RED)
                tri_eps.set_stroke(color=RED)
                lbl_eps.set_color(RED)
                tree_S_mobs[5].set_color(RED)
                tree_built_26.add(tree_eps, tri_eps, lbl_eps, tree_S_mobs[5])
                step_on_anims.extend([
                    Write(tree_eps),
                    Create(tri_eps),
                    Write(lbl_eps),
                    Write(tree_S_mobs[5]),
                ])

            elif act == "red_aS":
                tri_k, lbl_k = tri_s_list[arg]
                tri_k.set_stroke(color=RED)
                lbl_k.set_color(RED)
                tree_S_mobs[arg].set_color(RED)
                tree_built_26.add(tri_k, lbl_k, tree_S_mobs[arg])
                step_on_anims.extend([
                    tree_a_mobs[arg].animate.set_color(RED),
                    tree_S_mobs[arg + 1].animate.set_color(RED),
                    Create(tri_k),
                    Write(lbl_k),
                    Write(tree_S_mobs[arg]),
                ])

            elif act == "red_Sp":
                tri_sp.set_stroke(color=RED)
                lbl_sp.set_color(RED)
                tree_Sp.set_color(RED)
                tree_built_26.add(tri_sp, lbl_sp, tree_Sp)
                step_on_anims.extend([
                    tree_S_mobs[0].animate.set_color(RED),
                    Create(tri_sp),
                    Write(lbl_sp),
                    Write(tree_Sp),
                ])

            elif act == "accept":
                step_on_anims.append(tree_Sp.animate.set_color(RED))

            self.play(*step_on_anims, run_time=0.80)
            self.wait(0.75)

            # 2. Только после паузы формируем и проигрываем возврат цветов и сдвиг указателей
            step_off_anims = [*make_hl_off_anims(hl_pairs)]
            new_la_val = None

            if act == "shift":
                a_node = tree_a_mobs[arg]
                if arg < len(ex_omega_chars) - 1:
                    new_la_val = make_la_val("a")
                    step_off_anims.extend([
                        a_node.animate.set_color(BLUE_C),
                        ex_omega_chars[arg].animate.set_color(BLUE_C).set_opacity(0.35),
                        ptr_left.animate.shift(RIGHT * word_char_dx),
                        ptr_right.animate.shift(RIGHT * word_char_dx),
                        ex_omega_chars[arg + 1].animate.set_color(GREEN),
                        FadeOut(la_val, run_time=0.25),
                    ])
                else:
                    new_la_val = make_la_val(r"\varepsilon")
                    step_off_anims.extend([
                        a_node.animate.set_color(BLUE_C),
                        ex_omega_chars[arg].animate.set_color(BLUE_C).set_opacity(0.35),
                        ptr_left.animate.shift(RIGHT * word_char_dx),
                        ptr_right.animate.shift(RIGHT * (word_char_dx / 3.0)),
                        FadeOut(la_val, run_time=0.25),
                    ])

            elif act == "red_eps":
                step_off_anims.extend([
                    tree_eps.animate.set_color(BLUE_C),
                    tri_eps.animate.set_stroke(color=BLUE_C),
                    lbl_eps.animate.set_color(WHITE),
                    tree_S_mobs[5].animate.set_color(WHITE),
                ])

            elif act == "red_aS":
                tri_k, lbl_k = tri_s_list[arg]
                step_off_anims.extend([
                    tree_a_mobs[arg].animate.set_color(BLUE_C),
                    tree_S_mobs[arg + 1].animate.set_color(WHITE),
                    tri_k.animate.set_stroke(color=BLUE_C),
                    lbl_k.animate.set_color(WHITE),
                    tree_S_mobs[arg].animate.set_color(WHITE),
                ])

            elif act == "red_Sp":
                step_off_anims.extend([
                    tree_S_mobs[0].animate.set_color(WHITE),
                    tri_sp.animate.set_stroke(color=BLUE_C),
                    lbl_sp.animate.set_color(WHITE),
                    tree_Sp.animate.set_color(YELLOW),
                ])

            elif act == "accept":
                step_off_anims.append(tree_Sp.animate.set_color(YELLOW))

            self.play(*step_off_anims, run_time=0.50)

            if new_la_val is not None:
                la_val = new_la_val
                self.play(Write(la_val), run_time=0.40)

            self.wait(0.20)

        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 27: 4-й комментарий в красном прямоугольнике
        # =====================================================================
        s27_c4_l1 = Text(
            "4) На каждом шаге действие определено",
            font_size=15,
            color=BLUE_C
        )
        s27_c4_l2 = align_inline_row([
            Text("однозначно, отсюда", font_size=15, color=BLUE_C),
            MathTex("G", font_size=18, color=BLUE_C),
            Text("—", font_size=15, color=BLUE_C),
            MathTex(r"LR(1)", font_size=18, color=WHITE),
            Text("-грамматика.", font_size=15, color=WHITE),
        ], buff=0.07)
        s27_comment4_group = VGroup(s27_c4_l1, s27_c4_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        fit_red_box(s27_comment4_group)
        s27_comment4_group.next_to(s25_comment3_group, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(Write(s27_comment4_group), run_time=1.1)
        self.wait(1.2)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 28: Внизу на уровне "ФЯиТ" — переход к формальному определению
        # =====================================================================
        s28_line = align_inline_row([
            Text("Теперь формально определим", font_size=21, color=WHITE),
            MathTex(r"LR(", r"k", r")", font_size=25, color=WHITE),
            Text("-грамматики.", font_size=21, color=WHITE),
        ], buff=0.10)
        s28_line[1][1].set_color(GREEN)
        s28_line.move_to(np.array([0.35, short_title.get_center()[1], 0]))
        dy_s28 = get_baseline_y(short_title) - get_baseline_y(s28_line[0])
        s28_line.shift(UP * dy_s28)

        self.play(Write(s28_line), run_time=1.1)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 29: Всё кроме "ФЯиТ" пропадает
        # =====================================================================
        self.play(
            FadeOut(ex_header),
            FadeOut(ex_intro),
            FadeOut(ex_grammar_rules),
            FadeOut(ex_omega_prefix),
            FadeOut(ex_omega_chars),
            FadeOut(ptr_left),
            FadeOut(ptr_right),
            FadeOut(s22_text_group),
            FadeOut(state_mobs),
            FadeOut(s23_text_group),
            FadeOut(VGroup(*all_state_descs)),
            FadeOut(sr24_states),
            FadeOut(sr24_edges),
            FadeOut(sr24_labels),
            FadeOut(s25_comment3_group),
            FadeOut(la_prefix),
            FadeOut(la_val),
            FadeOut(VGroup(*cfg_buf_26)),
            FadeOut(tree_built_26),
            FadeOut(s27_comment4_group),
            FadeOut(s28_line),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # Вспомогательное ограничение ширины для полноэкранных строк (x от -6 до +6.2)
        def fit_full_w(mob, max_w=12.2):
            if mob.width > max_w:
                mob.scale_to_fit_width(max_w)
            return mob

        # =====================================================================
        # СЛАЙД 30: Сверху "Определение LR(k)-грамматики"
        # =====================================================================
        lr_def_header = align_inline_row([
            Text("Определение", font_size=30, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=34, color=WHITE),
            Text("-грамматики", font_size=30, color=BLUE_C),
        ], buff=0.10)
        lr_def_header[1][1].set_color(GREEN)
        lr_def_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(lr_def_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 31: Предположение о пополненности грамматики
        # =====================================================================
        s31_intro = Text(
            "Будем предполагать, что данная нам грамматика является пополненной:",
            font_size=19,
            color=WHITE
        )
        s31_b1 = align_inline_row([
            Text("— введено правило", font_size=18, color=BLUE_C),
            MathTex(r"S' \rightarrow S,", font_size=22, color=WHITE),
            Text("чтобы стартовый нетерминал встречался только в левой части;", font_size=18, color=BLUE_C),
        ], buff=0.09)
        s31_b2 = Text(
            "— нет непорождающих и недостижимых символов.",
            font_size=18,
            color=BLUE_C
        )

        fit_full_w(s31_intro)
        fit_full_w(s31_b1, max_w=11.9)
        fit_full_w(s31_b2, max_w=11.9)

        s31_group = VGroup(s31_intro, s31_b1, s31_b2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        s31_b1.shift(RIGHT * 0.25)
        s31_b2.shift(RIGHT * 0.25)
        s31_group.next_to(lr_def_header, DOWN, buff=0.26, aligned_edge=LEFT)

        self.play(Write(s31_intro), run_time=0.9)
        self.play(Write(s31_b1), Write(s31_b2), run_time=1.1)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 32: Формальное определение LR(k)-грамматики (аналогично 12-02)
        # =====================================================================
        lrk_intro = align_inline_row([
            Text("Определение.", font_size=20, color=YELLOW),
            Text("Пополненная КС-грамматика", font_size=20, color=WHITE),
            MathTex(r"G = (N, \Sigma, P, S')", font_size=23, color=BLUE_C),
            Text("называется", font_size=20, color=WHITE),
            MathTex(r"LR(", r"k", r")", font_size=23, color=WHITE),
            Text("-грамматикой, если:", font_size=20, color=WHITE),
        ], buff=0.10)
        lrk_intro[4][1].set_color(GREEN)
        fit_full_w(lrk_intro)

        lrk_system = MathTex(
            r"\forall A, B \in N,\ \forall u, v, x \in \Sigma^*,\ \forall \alpha, \beta, \gamma \in (N \cup \Sigma)^* : \quad "
            r"\left\{\begin{aligned}"
            r"&S' \vdash_r^* \alpha A \omega \vdash_r \alpha \beta \omega, \\"
            r"&S' \vdash_r^* \gamma B x \vdash_r \alpha \beta y, \\"
            r"&\mathrm{FIRST}_k(\omega) = \mathrm{FIRST}_k(y)"
            r"\end{aligned}\right. \;\Longrightarrow\; \alpha A y = \gamma B x.",
            font_size=24,
            color=BLUE_C
        )
        fit_full_w(lrk_system, max_w=11.8)

        def_lrk_group = VGroup(lrk_intro, lrk_system).arrange(
            DOWN, aligned_edge=LEFT, buff=0.20
        )
        def_lrk_group.next_to(s31_group, DOWN, buff=0.32, aligned_edge=LEFT)
        lrk_system.shift(RIGHT * 0.30)

        self.play(Write(lrk_intro), run_time=0.9)
        self.play(Write(lrk_system), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 33: Утверждение о детерминированном LR(k)-разборе и таблице
        # =====================================================================
        s33_l1 = align_inline_row([
            Text("· Утверждается, что в любой", font_size=19, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=22, color=WHITE),
            Text("-грамматике можно совершать детерминированный", font_size=19, color=BLUE_C),
        ], buff=0.09)
        s33_l1[1][1].set_color(GREEN)

        s33_l2 = align_inline_row([
            Text("  восходящий разбор с lookahead-ом на", font_size=19, color=BLUE_C),
            MathTex(r"k", font_size=22, color=GREEN),
            Text("символов —", font_size=19, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=22, color=WHITE),
            Text("-разбор, и, соответственно,", font_size=19, color=BLUE_C),
        ], buff=0.09)
        s33_l2[3][1].set_color(GREEN)

        s33_l3 = align_inline_row([
            Text("  построить управляющую таблицу для совершения", font_size=19, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=22, color=WHITE),
            Text("-разбора.", font_size=19, color=BLUE_C),
        ], buff=0.09)
        s33_l3[1][1].set_color(GREEN)

        slide33_group = VGroup(s33_l1, s33_l2, s33_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.11
        )
        fit_full_w(slide33_group)
        slide33_group.next_to(def_lrk_group, DOWN, buff=0.30, aligned_edge=LEFT)

        self.play(Write(slide33_group), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 34: Замечание о наборе предписаний из прошлого слайда
        # =====================================================================
        s34_line = align_inline_row([
            Text("Кстати, набор предписаний из прошлого слайда — и есть управляющая таблица", font_size=18,
                 color=WHITE),
            MathTex(r"LR(1)", font_size=21, color=WHITE),
            Text("-разбора.", font_size=18, color=WHITE),
        ], buff=0.08)
        fit_full_w(s34_line)
        s34_line.next_to(slide33_group, DOWN, buff=0.26, aligned_edge=LEFT)

        self.play(Write(s34_line), run_time=1.1)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 35: Всё исчезает
        # =====================================================================
        self.play(
            FadeOut(lr_def_header),
            FadeOut(s31_group),
            FadeOut(def_lrk_group),
            FadeOut(slide33_group),
            FadeOut(s34_line),
            FadeOut(short_title),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

if __name__ == "__main__":
    scene = FormalLanguages_13_02()
    scene.render()
