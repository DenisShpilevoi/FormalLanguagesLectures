from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_13_04b(Slide):
    def construct(self):
        # =====================================================================
        # ГЛОБАЛЬНАЯ НАСТРОЙКА ТЕКСТА (ровный кернинг и точная базовая линия)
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

        baseline_cache = {}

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

        def align_inline_row(items, buff=0.09):
            group = VGroup(*items)
            ref_y = get_baseline_y(items[0])
            for i in range(1, len(items)):
                prev_item = items[i - 1]
                curr_item = items[i]
                curr_buff = 0.04 if (
                    isinstance(curr_item, Text)
                    and curr_item._raw_text.lstrip().startswith(("-", ":", ",", ";", ".", ")", "?"))
                ) else buff
                curr_item.next_to(prev_item, RIGHT, buff=curr_buff)
                dy = ref_y - get_baseline_y(curr_item)
                curr_item.shift(UP * dy)
            return group

        def fit_w(mob, max_w):
            if mob.width > max_w:
                mob.scale_to_fit_width(max_w)
            return mob

        def make_lr_item(lhs, b1, b2, la, font_size=18):
            parts = [rf"[{lhs} \rightarrow "]
            colors = [WHITE]
            if b1:
                parts.append(b1)
                colors.append(BLUE_C)
            parts.append(r"\cdot")
            colors.append(RED)
            if b2:
                parts.append(b2)
                colors.append(WHITE)
            parts.append(r",\ ")
            colors.append(WHITE)
            parts.append(la)
            colors.append(GREEN)
            parts.append(r"]")
            colors.append(WHITE)
            mob = MathTex(*parts, font_size=font_size)
            for sub, col in zip(mob, colors):
                sub.set_color(col)
            return mob

        def build_labeled_triangle(top_x, top_y, base_y, left_x, right_x, label_str="r", color=BLUE_C):
            top_pt = np.array([top_x, top_y, 0])
            bl_pt = np.array([left_x, base_y, 0])
            br_pt = np.array([right_x, base_y, 0])
            tri = Polygon(top_pt, bl_pt, br_pt, color=color, stroke_width=2.0)
            lbl_pos = np.array([
                (top_x + left_x + right_x) / 3.0,
                base_y + 0.36 * (top_y - base_y),
                0
            ])
            lbl = MathTex(label_str, font_size=15, color=WHITE).move_to(lbl_pos)
            return tri, lbl

        def build_half_box(left_x, right_x, top_y, height=0.11, color=WHITE):
            bot_y = top_y - height
            box = VMobject(color=color, stroke_width=2.0)
            box.set_points_as_corners([
                np.array([left_x, top_y, 0]),
                np.array([left_x, bot_y, 0]),
                np.array([right_x, bot_y, 0]),
                np.array([right_x, top_y, 0]),
            ])
            return box

        # =====================================================================
        # ГЕОМЕТРИЯ РАЗДЕЛЕНИЯ ЭКРАНА 3:1 (слева — текст, справа — визуализации)
        # =====================================================================
        left_x = -6.0
        left_w = 8.70      # x: -6.00 .. +2.70
        vis_cx = 4.82      # x: +3.02 .. +6.62
        vis_w = 3.60

        # =====================================================================
        # СЛАЙД 1: По центру появляется "Глава 8." / "Теория LR(k)-анализаторов"
        # =====================================================================
        ch_line1 = Text("Глава 8.", font_size=44, color=BLUE_C)
        ch_line2 = align_inline_row([
            Text("Теория", font_size=40, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=46, color=BLUE_C),
            Text("-анализаторов", font_size=40, color=BLUE_C),
        ], buff=0.12)
        ch_line2[1][1].set_color(GREEN)

        chapter_title = VGroup(ch_line1, ch_line2).arrange(DOWN, buff=0.25)
        chapter_title.move_to(ORIGIN)
        self.play(Write(chapter_title), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 2: Надпись пропадает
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
        # СЛАЙД 4: Сверху "От интуиции к определениям"
        # =====================================================================
        top_header = Text("От интуиции к определениям", font_size=28, color=BLUE_C)
        top_header.move_to(np.array([left_x, 3.30, 0]), aligned_edge=LEFT)
        self.play(Write(top_header), run_time=0.9)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: Интуиция «восходящий разбор = reversed правый вывод» и
        #          утверждение S =>*_r \alpha A w =>_r \alpha \beta w;
        #          справа (1/4) — дерево вывода и переход в конфигурациях
        # =====================================================================
        s5_l1 = Text(
            "В силу интуиции «восходящий разбор = reversed правый вывод»",
            font_size=16,
            color=WHITE
        )
        s5_l2 = align_inline_row([
            Text("можно утверждать следующее: если", font_size=16, color=BLUE_C),
            MathTex(r"S \vdash_r^* \alpha A w \vdash_r \alpha \beta w,", font_size=19, color=WHITE),
        ], buff=0.08)
        s5_l3 = align_inline_row([
            Text("то автомат перенос-свёртка выполняет", font_size=16, color=BLUE_C),
            MathTex(
                r"\langle \alpha \beta,\ w,\ \pi \rangle \vdash \langle \alpha A,\ w,\ \pi r \rangle \vdash^* \langle S,\ \varepsilon,\ \pi' \rangle .",
                font_size=18,
                color=WHITE
            ),
        ], buff=0.08)
        s5_group = VGroup(s5_l1, s5_l2, s5_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        fit_w(s5_group, left_w)
        s5_group.next_to(top_header, DOWN, buff=0.20, aligned_edge=LEFT)

        # --- Правая панель (1/4): схематическое дерево вывода и конфигурации ---
        y5_S = 2.65
        y5_M = 1.85
        y5_B = 1.00

        p1_S = MathTex("S", font_size=22, color=YELLOW).move_to(np.array([vis_cx, y5_S, 0]))
        p1_al_t = MathTex(r"\alpha", font_size=20, color=BLUE_C).move_to(np.array([vis_cx - 0.88, y5_M, 0]))
        p1_A = MathTex("A", font_size=21, color=WHITE).move_to(np.array([vis_cx, y5_M, 0]))
        p1_w_t = MathTex("w", font_size=20, color=BLUE_C).move_to(np.array([vis_cx + 0.88, y5_M, 0]))
        ref5_m = get_baseline_y(p1_A)
        p1_al_t.shift(UP * (ref5_m - get_baseline_y(p1_al_t)))
        p1_w_t.shift(UP * (ref5_m - get_baseline_y(p1_w_t)))

        p1_tri1, p1_lbl1 = build_labeled_triangle(
            vis_cx, y5_S - 0.13, y5_M + 0.14, vis_cx - 1.02, vis_cx + 1.02, label_str="r"
        )

        p1_al_b = MathTex(r"\alpha", font_size=20, color=BLUE_C).move_to(np.array([vis_cx - 0.88, y5_B, 0]))
        p1_be_b = MathTex(r"\beta", font_size=20, color=BLUE_C).move_to(np.array([vis_cx, y5_B, 0]))
        p1_w_b = MathTex("w", font_size=20, color=BLUE_C).move_to(np.array([vis_cx + 0.88, y5_B, 0]))
        ref5_b = get_baseline_y(p1_al_b)
        p1_be_b.shift(UP * (ref5_b - get_baseline_y(p1_be_b)))
        p1_w_b.shift(UP * (ref5_b - get_baseline_y(p1_w_b)))

        p1_tri2, p1_lbl2 = build_labeled_triangle(
            vis_cx, y5_M - 0.13, y5_B + 0.14, vis_cx - 0.34, vis_cx + 0.34, label_str="r"
        )
        p1_ln_al = Line(
            np.array([vis_cx - 0.88, y5_M - 0.13, 0]),
            np.array([vis_cx - 0.88, y5_B + 0.14, 0]),
            color=WHITE, stroke_width=1.6, stroke_opacity=0.45
        )
        p1_ln_w = Line(
            np.array([vis_cx + 0.88, y5_M - 0.13, 0]),
            np.array([vis_cx + 0.88, y5_B + 0.14, 0]),
            color=WHITE, stroke_width=1.6, stroke_opacity=0.45
        )

        # Полу-рамочка под \alpha\beta на дереве
        p1_br_y = y5_B - 0.20
        p1_box_ab = build_half_box(
            p1_al_b.get_left()[0] - 0.08, p1_be_b.get_right()[0] + 0.08, p1_br_y, 0.11, WHITE
        )
        p1_lbl_ab = MathTex(r"\alpha \beta", font_size=17, color=WHITE).next_to(p1_box_ab, DOWN, buff=0.06)

        # Конфигурации под деревом (в правой колонке)
        p1_cfg1 = MathTex(r"\langle ", r"\alpha ", r"\beta", r",\ ", r"w", r",\ \pi \rangle", font_size=19)
        p1_cfg1[0].set_color(WHITE)
        p1_cfg1[1].set_color(BLUE_C)
        p1_cfg1[2].set_color(BLUE_C)
        p1_cfg1[3].set_color(WHITE)
        p1_cfg1[4].set_color(BLUE_C)
        p1_cfg1[5].set_color(WHITE)
        p1_cfg1.move_to(np.array([vis_cx, 0.02, 0]))

        p1_cfg2 = MathTex(r"\vdash \langle ", r"\alpha ", r"A", r",\ ", r"w", r",\ \pi r \rangle", font_size=19)
        p1_cfg2[0].set_color(WHITE)
        p1_cfg2[1].set_color(BLUE_C)
        p1_cfg2[2].set_color(WHITE)
        p1_cfg2[3].set_color(WHITE)
        p1_cfg2[4].set_color(BLUE_C)
        p1_cfg2[5].set_color(WHITE)
        p1_cfg2.next_to(p1_cfg1, DOWN, buff=0.14)

        p1_cfg3 = MathTex(r"\vdash^* \langle ", r"S", r",\ \varepsilon,\ \pi' \rangle", font_size=19)
        p1_cfg3[0].set_color(WHITE)
        p1_cfg3[1].set_color(YELLOW)
        p1_cfg3[2].set_color(WHITE)
        p1_cfg3.next_to(p1_cfg2, DOWN, buff=0.14)

        p1_tree_grp = VGroup(
            p1_S, p1_tri1, p1_lbl1, p1_al_t, p1_A, p1_w_t,
            p1_tri2, p1_lbl2, p1_ln_al, p1_ln_w, p1_al_b, p1_be_b, p1_w_b,
            p1_box_ab, p1_lbl_ab
        )
        p1_cfgs_grp = VGroup(p1_cfg1, p1_cfg2, p1_cfg3)

        self.play(
            Write(s5_group),
            Write(p1_S), Create(p1_tri1), Write(p1_lbl1),
            Write(p1_al_t), Write(p1_A), Write(p1_w_t),
            Create(p1_tri2), Write(p1_lbl2), Create(p1_ln_al), Create(p1_ln_w),
            Write(p1_al_b), Write(p1_be_b), Write(p1_w_b),
            Create(p1_box_ab), Write(p1_lbl_ab),
            Write(p1_cfgs_grp),
            run_time=1.4
        )
        # Красная вспышка свёртки \beta -> A
        self.play(
            p1_be_b.animate.set_color(RED),
            p1_tri2.animate.set_stroke(color=RED),
            p1_lbl2.animate.set_color(RED),
            p1_A.animate.set_color(RED),
            p1_cfg1[2].animate.set_color(RED),
            p1_cfg2[2].animate.set_color(RED),
            run_time=0.55
        )
        self.play(
            p1_be_b.animate.set_color(BLUE_C),
            p1_tri2.animate.set_stroke(color=BLUE_C),
            p1_lbl2.animate.set_color(WHITE),
            p1_A.animate.set_color(WHITE),
            p1_cfg1[2].animate.set_color(BLUE_C),
            p1_cfg2[2].animate.set_color(WHITE),
            run_time=0.45
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Устройство стека — все префиксы \alpha\beta когда-то могут лежать в стеке;
        #          справа — визуализация последовательного заполнения стека
        # =====================================================================
        s6_l1 = align_inline_row([
            Text("В силу устройства стека все префиксы цепочки", font_size=16, color=BLUE_C),
            MathTex(r"\alpha \beta", font_size=19, color=WHITE),
            Text("(включая её саму)", font_size=16, color=BLUE_C),
        ], buff=0.07)
        s6_l2 = Text(
            "когда-то могут оказаться в стеке.",
            font_size=16,
            color=BLUE_C
        )
        s6_group = VGroup(s6_l1, s6_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s6_group, left_w)
        s6_group.next_to(s5_group, DOWN, buff=0.16, aligned_edge=LEFT)

        # Компактная визуализация стека справа под конфигурациями
        stk6_hdr = Text("Стек автомата:", font_size=14, color=BLUE_C).move_to(
            np.array([vis_cx, -1.25, 0])
        )
        stk6_rect = Rectangle(
            width=3.15, height=0.52, color=BLUE_C, stroke_width=2.0
        ).move_to(np.array([vis_cx, -1.68, 0]))

        stk6_x0 = stk6_rect.get_left()[0] + 0.28
        stk6_y = stk6_rect.get_center()[1]
        stk6_toks = [
            MathTex(r"\$", font_size=19, color=WHITE),
            MathTex(r"\alpha_1", font_size=19, color=BLUE_C),
            MathTex(r"\dots", font_size=19, color=WHITE),
            MathTex(r"\alpha", font_size=19, color=BLUE_C),
            MathTex(r"\beta_1", font_size=19, color=BLUE_C),
            MathTex(r"\dots", font_size=19, color=WHITE),
            MathTex(r"\beta", font_size=19, color=BLUE_C),
        ]
        stk6_dx = 0.43
        for idx_t, tm in enumerate(stk6_toks):
            tm.move_to(np.array([stk6_x0 + idx_t * stk6_dx, stk6_y, 0]))
            if idx_t > 0:
                tm.shift(UP * (get_baseline_y(stk6_toks[0]) - get_baseline_y(tm)))

        stk6_grp = VGroup(stk6_hdr, stk6_rect, *stk6_toks)

        self.play(
            Write(s6_group),
            Write(stk6_hdr),
            Create(stk6_rect),
            Write(stk6_toks[0]),
            run_time=1.0
        )
        # Пошаговое накопление префиксов \alpha\beta в стеке
        for idx_t in range(1, len(stk6_toks)):
            orig_col = stk6_toks[idx_t].get_color()
            stk6_toks[idx_t].set_color(RED)
            self.play(Write(stk6_toks[idx_t]), run_time=0.22)
            self.play(stk6_toks[idx_t].animate.set_color(orig_col), run_time=0.14)

        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Конфигурации с этими префиксами могут привести к корректному разбору
        # =====================================================================
        s7_l1 = Text(
            "Значит, конфигурации, содержащие любой из этих префиксов,",
            font_size=16,
            color=BLUE_C
        )
        s7_l2 = Text(
            "могут привести к корректному разбору.",
            font_size=16,
            color=BLUE_C
        )
        s7_group = VGroup(s7_l1, s7_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s7_group, left_w)
        s7_group.next_to(s6_group, DOWN, buff=0.15, aligned_edge=LEFT)

        p1_valid_cfg = MathTex(
            r"\langle ", r"\gamma", r",\ x w,\ \pi_0 \rangle \vdash^* \langle ", r"\alpha \beta", r",\ w,\ \pi \rangle",
            font_size=17
        )
        p1_valid_cfg[0].set_color(WHITE)
        p1_valid_cfg[1].set_color(BLUE_C)
        p1_valid_cfg[2].set_color(WHITE)
        p1_valid_cfg[3].set_color(BLUE_C)
        p1_valid_cfg[4].set_color(WHITE)
        fit_w(p1_valid_cfg, vis_w)
        p1_valid_cfg.move_to(np.array([vis_cx, -2.32, 0]))

        self.play(
            Write(s7_group),
            Write(p1_valid_cfg),
            run_time=1.0
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: "Давайте их называть активными префиксами."
        # =====================================================================
        s8_line = align_inline_row([
            Text("Давайте называть такие цепочки", font_size=16, color=BLUE_C),
            Text("активными префиксами.", font_size=16, color=WHITE),
        ], buff=0.08)
        fit_w(s8_line, left_w)
        s8_line.next_to(s7_group, DOWN, buff=0.15, aligned_edge=LEFT)

        self.play(Write(s8_line), run_time=0.9)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: Формальное определение активного префикса (Ахо — Ульман)
        #          Справа на дереве выделяется префикс \gamma \preceq \alpha\beta
        # =====================================================================
        vp_l1 = align_inline_row([
            Text("Определение.", font_size=16, color=YELLOW),
            Text("Цепочка", font_size=16, color=WHITE),
            MathTex(r"\gamma \in (N \cup \Sigma)^*", font_size=19, color=BLUE_C),
            Text("называется", font_size=16, color=WHITE),
            Text("активным префиксом", font_size=16, color=BLUE_C),
        ], buff=0.07)
        vp_l2 = align_inline_row([
            Text("грамматики", font_size=16, color=WHITE),
            MathTex(r"G,", font_size=19, color=BLUE_C),
            Text("если существует правый вывод", font_size=16, color=WHITE),
            MathTex(r"S \vdash_r^* \alpha A w \vdash_r \alpha \beta w", font_size=19, color=BLUE_C),
        ], buff=0.07)
        vp_l3 = align_inline_row([
            Text("(", font_size=16, color=WHITE),
            MathTex(r"w \in \Sigma^*", font_size=19, color=BLUE_C),
            Text("), такой что", font_size=16, color=WHITE),
            MathTex(r"\gamma", font_size=19, color=BLUE_C),
            Text("— префикс цепочки", font_size=16, color=WHITE),
            MathTex(r"\alpha \beta .", font_size=19, color=BLUE_C),
        ], buff=0.07)
        def_vp_group = VGroup(vp_l1, vp_l2, vp_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(def_vp_group, left_w)
        def_vp_group.next_to(s8_line, DOWN, buff=0.18, aligned_edge=LEFT)

        p1_lbl_g = MathTex(r"\gamma \preceq \alpha \beta", font_size=17, color=RED).next_to(
            p1_box_ab, DOWN, buff=0.06
        )

        self.play(
            Write(def_vp_group),
            p1_box_ab.animate.set_color(RED),
            ReplacementTransform(p1_lbl_ab, p1_lbl_g),
            run_time=1.3
        )
        self.play(
            p1_box_ab.animate.set_color(BLUE_C),
            p1_lbl_g.animate.set_color(BLUE_C),
            run_time=0.4
        )
        p1_tree_grp.remove(p1_lbl_ab)
        p1_tree_grp.add(p1_lbl_g)
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Примеры активных префиксов для G: S -> SaSb | \varepsilon;
        #           справа — конкретное дерево правого вывода S => SaSb => SaSaSbb
        # =====================================================================
        ex10_l1 = align_inline_row([
            Text("Пример:", font_size=16, color=BLUE_C),
            MathTex(r"(1)\ S \rightarrow SaSb,\ (2)\ S \rightarrow \varepsilon;", font_size=18, color=BLUE_C),
            MathTex(r"S \vdash_r SaSb \vdash_r SaSaSbb", font_size=18, color=WHITE),
        ], buff=0.08)
        ex10_l2 = align_inline_row([
            MathTex(r"\checkmark", font_size=19, color=GREEN),
            Text("Активные префиксы:", font_size=15, color=WHITE),
            MathTex(r"\varepsilon,\ S,\ Sa,\ SaS,\ SaSa,\ SaSaS,\ SaSaSb", font_size=18, color=BLUE_C),
        ], buff=0.07)
        ex10_group = VGroup(ex10_l1, ex10_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        fit_w(ex10_group, left_w)
        ex10_group.next_to(def_vp_group, DOWN, buff=0.18, aligned_edge=LEFT)

        # Конкретное дерево правого вывода справа: S => SaSb => SaSaSbb
        y10_0 = 2.40
        y10_1 = 1.50
        y10_2 = 0.56
        c10_toks2 = ["S", "a", "S", "a", "S", "b", "b"]
        c10_dx = 0.44
        c10_xs2 = [vis_cx + (i - 3) * c10_dx for i in range(7)]

        c10_S0 = MathTex("S", font_size=22, color=YELLOW).move_to(np.array([vis_cx, y10_0, 0]))
        c10_r1_specs = [
            ("S", c10_xs2[0], WHITE),
            ("a", c10_xs2[1], BLUE_C),
            ("S", 0.5 * (c10_xs2[2] + c10_xs2[5]), WHITE),
            ("b", c10_xs2[6], BLUE_C),
        ]
        c10_r1 = VGroup()
        for tok, xp, col in c10_r1_specs:
            m = MathTex(tok, font_size=21, color=col).move_to(np.array([xp, y10_1, 0]))
            m.shift(UP * ((y10_1 - 0.08) - get_baseline_y(m)))
            c10_r1.add(m)

        c10_tri1, c10_lbl1 = build_labeled_triangle(
            vis_cx, y10_0 - 0.13, y10_1 + 0.14, c10_xs2[0] - 0.10, c10_xs2[6] + 0.10, label_str="1"
        )

        c10_r2 = VGroup()
        for idx, tok in enumerate(c10_toks2):
            col = WHITE if tok == "S" else BLUE_C
            m = MathTex(tok, font_size=21, color=col).move_to(np.array([c10_xs2[idx], y10_2, 0]))
            m.shift(UP * ((y10_2 - 0.08) - get_baseline_y(m)))
            c10_r2.add(m)

        c10_tri2, c10_lbl2 = build_labeled_triangle(
            c10_r1[2].get_center()[0], y10_1 - 0.13, y10_2 + 0.14,
            c10_xs2[2] - 0.10, c10_xs2[5] + 0.10, label_str="1"
        )
        c10_links = VGroup(
            Line(np.array([c10_xs2[0], y10_1 - 0.13, 0]), np.array([c10_xs2[0], y10_2 + 0.14, 0]), color=WHITE, stroke_width=1.5, stroke_opacity=0.45),
            Line(np.array([c10_xs2[1], y10_1 - 0.13, 0]), np.array([c10_xs2[1], y10_2 + 0.14, 0]), color=WHITE, stroke_width=1.5, stroke_opacity=0.45),
            Line(np.array([c10_xs2[6], y10_1 - 0.13, 0]), np.array([c10_xs2[6], y10_2 + 0.14, 0]), color=WHITE, stroke_width=1.5, stroke_opacity=0.45),
        )

        c10_br_y = y10_2 - 0.22
        c10_box_a = build_half_box(c10_r2[0].get_left()[0] - 0.05, c10_r2[1].get_right()[0] + 0.05, c10_br_y, 0.10, BLUE_C)
        c10_lbl_a = MathTex(r"\alpha", font_size=17, color=BLUE_C).next_to(c10_box_a, DOWN, buff=0.06)

        c10_box_b = build_half_box(c10_r2[2].get_left()[0] - 0.05, c10_r2[5].get_right()[0] + 0.05, c10_br_y, 0.10, WHITE)
        c10_lbl_b = MathTex(r"\beta", font_size=17, color=WHITE).next_to(c10_box_b, DOWN, buff=0.06)

        c10_box_w = build_half_box(c10_r2[6].get_left()[0] - 0.06, c10_r2[6].get_right()[0] + 0.06, c10_br_y, 0.10, GREEN)
        c10_lbl_w = MathTex("w", font_size=17, color=GREEN).next_to(c10_box_w, DOWN, buff=0.06)

        ref10_br = get_baseline_y(c10_lbl_a)
        c10_lbl_b.shift(UP * (ref10_br - get_baseline_y(c10_lbl_b)))
        c10_lbl_w.shift(UP * (ref10_br - get_baseline_y(c10_lbl_w)))

        c10_note = MathTex(
            r"\alpha \beta = S a S a S b", font_size=19, color=WHITE
        ).move_to(np.array([vis_cx, -0.58, 0]))

        ex10_tree_grp = VGroup(
            c10_S0, c10_tri1, c10_lbl1, c10_r1,
            c10_tri2, c10_lbl2, c10_r2, c10_links,
            c10_box_a, c10_lbl_a, c10_box_b, c10_lbl_b, c10_box_w, c10_lbl_w,
            c10_note
        )
        fit_w(ex10_tree_grp, vis_w)

        self.play(
            FadeOut(p1_tree_grp),
            FadeOut(p1_cfgs_grp),
            FadeOut(stk6_grp),
            FadeOut(p1_valid_cfg),
            Write(ex10_group),
            FadeIn(ex10_tree_grp),
            run_time=1.3
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Контрпример неактивного префикса (выход правее основы \beta в w)
        # =====================================================================
        ex11_bad = align_inline_row([
            MathTex(r"\times", font_size=19, color=RED),
            MathTex(r"SaSaSb", r"b", font_size=18, color=WHITE),
            Text("— не активный префикс (выход за основу", font_size=15, color=RED),
            MathTex(r"\beta", font_size=18, color=WHITE),
            Text("в", font_size=15, color=RED),
            MathTex("w", font_size=18, color=GREEN),
            Text(").", font_size=15, color=RED),
        ], buff=0.07)
        ex11_bad[1][1].set_color(RED)
        fit_w(ex11_bad, left_w)
        ex11_bad.next_to(ex10_group, DOWN, buff=0.12, aligned_edge=LEFT)

        c11_bad_tag = align_inline_row([
            MathTex(r"\times", font_size=20, color=RED),
            MathTex(r"SaSaSb", r"b", font_size=19, color=WHITE),
        ], buff=0.07).move_to(np.array([vis_cx, -1.20, 0]))
        c11_bad_tag[1][1].set_color(RED)

        self.play(
            Write(ex11_bad),
            Write(c11_bad_tag),
            c10_r2[6].animate.set_color(RED),
            c10_box_w.animate.set_color(RED),
            run_time=0.9
        )
        self.wait(1.2)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: Всё кроме "ФЯиТ", "От интуиции к определениям" и определения
        #           активного префикса исчезает; определение плывёт вверх
        # =====================================================================
        vp_target_y = top_header.get_bottom()[1] - 0.18
        vp_shift_up = UP * (vp_target_y - def_vp_group.get_top()[1])
        above_vp_grp = VGroup(s5_group, s6_group, s7_group, s8_line)

        self.play(
            FadeOut(above_vp_grp, shift=vp_shift_up),
            FadeOut(ex10_group),
            FadeOut(ex11_bad),
            FadeOut(ex10_tree_grp),
            FadeOut(c11_bad_tag),
            def_vp_group.animate.shift(vp_shift_up),
            run_time=1.0
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: Детерминированный разбор — за ограниченное время нужно
        #           выбрать следующее действие; справа — схема ветвления конфигурации
        # =====================================================================
        s13_l1 = Text(
            "Поскольку разбор детерминированный, нам нужно в каждой конфигурации",
            font_size=16,
            color=BLUE_C
        )
        s13_l2 = Text(
            "за ограниченное время определять, какое действие совершить.",
            font_size=16,
            color=BLUE_C
        )
        s13_group = VGroup(s13_l1, s13_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s13_group, left_w)
        s13_group.next_to(def_vp_group, DOWN, buff=0.20, aligned_edge=LEFT)

        # Справа: схема ветвления конфигурации \langle \gamma, \omega, \pi \rangle
        d13_cfg = MathTex(r"\langle \gamma,\ \omega,\ \pi \rangle", font_size=21, color=WHITE).move_to(
            np.array([vis_cx, 1.85, 0])
        )
        d13_box = SurroundingRectangle(d13_cfg, color=BLUE_C, buff=0.14, stroke_width=2.0)

        d13_q = Text("?", font_size=24, color=RED).move_to(np.array([vis_cx, 1.05, 0]))
        d13_sh = MathTex(r"\mathrm{shift}", font_size=20, color=WHITE).move_to(np.array([vis_cx - 0.95, 0.35, 0]))
        d13_rd = MathTex(r"\mathrm{reduce}", font_size=20, color=WHITE).move_to(np.array([vis_cx + 0.95, 0.35, 0]))
        d13_sh_box = SurroundingRectangle(d13_sh, color=BLUE_C, buff=0.10, stroke_width=1.8)
        d13_rd_box = SurroundingRectangle(d13_rd, color=BLUE_C, buff=0.10, stroke_width=1.8)

        d13_arr_l = Arrow(
            d13_box.get_bottom() + LEFT * 0.25,
            d13_sh_box.get_top(),
            color=RED, stroke_width=2.0, tip_length=0.14, buff=0.06
        )
        d13_arr_r = Arrow(
            d13_box.get_bottom() + RIGHT * 0.25,
            d13_rd_box.get_top(),
            color=RED, stroke_width=2.0, tip_length=0.14, buff=0.06
        )
        d13_note = align_inline_row([
            Text("Время на шаг:", font_size=14, color=BLUE_C),
            MathTex(r"O(1)", font_size=18, color=WHITE),
        ], buff=0.07).move_to(np.array([vis_cx, -0.35, 0]))

        d13_vis_grp = VGroup(
            d13_box, d13_cfg, d13_arr_l, d13_arr_r, d13_q,
            d13_sh_box, d13_sh, d13_rd_box, d13_rd, d13_note
        )

        self.play(
            Write(s13_group),
            Create(d13_box), Write(d13_cfg),
            Create(d13_arr_l), Create(d13_arr_r), Write(d13_q),
            Create(d13_sh_box), Write(d13_sh),
            Create(d13_rd_box), Write(d13_rd),
            Write(d13_note),
            run_time=1.3
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 14: Мотивация LR(k)-ситуации — храним суффикс \beta_1 и k-предпросмотр
        # =====================================================================
        s14_l1 = align_inline_row([
            Text("Хранить весь стек", font_size=16, color=BLUE_C),
            MathTex(r"\gamma", font_size=19, color=WHITE),
            Text("нельзя — достаточно помнить суффикс", font_size=16, color=BLUE_C),
            MathTex(r"\beta_1", font_size=19, color=WHITE),
        ], buff=0.07)
        s14_l2 = align_inline_row([
            Text("собираемой основы", font_size=16, color=BLUE_C),
            MathTex(r"\beta = \beta_1 \beta_2", font_size=19, color=WHITE),
            Text("и ожидаемый", font_size=16, color=BLUE_C),
            MathTex(r"k", font_size=19, color=GREEN),
            Text("-предпросмотр", font_size=16, color=BLUE_C),
            MathTex(r"u.", font_size=19, color=GREEN),
        ], buff=0.06)
        s14_group = VGroup(s14_l1, s14_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s14_group, left_w)
        s14_group.next_to(s13_group, DOWN, buff=0.14, aligned_edge=LEFT)

        self.play(Write(s14_group), run_time=1.1)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: Определение LR(k)-ситуации и её допустимости (Ахо — Ульман);
        #           справа — схематическое дерево разбиения \alpha \beta_1 \cdot \beta_2 u...
        # =====================================================================
        it_intro = align_inline_row([
            Text("Определение.", font_size=15, color=YELLOW),
            Text("Пусть", font_size=15, color=WHITE),
            MathTex(r"G = (N, \Sigma, P, S)", font_size=18, color=BLUE_C),
            Text("— КС-грамматика и", font_size=15, color=WHITE),
            MathTex(r"k \geq 0 :", font_size=18, color=GREEN),
        ], buff=0.07)

        it_b1 = align_inline_row([
            Text("·", font_size=15, color=WHITE),
            MathTex(r"LR(", r"k", r")", font_size=18, color=BLUE_C),
            Text("-ситуацией называется пара", font_size=15, color=WHITE),
            make_lr_item("A", r"\beta_1", r"\beta_2", "u", font_size=18),
            Text(", где", font_size=15, color=WHITE),
            MathTex(r"(A \rightarrow \beta_1 \beta_2) \in P,\ u \in \Sigma^{\leq k} .", font_size=17, color=BLUE_C),
        ], buff=0.06)
        it_b1[1][1].set_color(GREEN)

        it_b2_l1 = align_inline_row([
            Text("·", font_size=15, color=WHITE),
            Text("Ситуация", font_size=15, color=WHITE),
            make_lr_item("A", r"\beta_1", r"\beta_2", "u", font_size=18),
            Text("допустима для активного префикса", font_size=15, color=WHITE),
            MathTex(r"\gamma,", font_size=18, color=BLUE_C),
            Text("если", font_size=15, color=WHITE),
        ], buff=0.06)

        it_b2_l2 = align_inline_row([
            MathTex(r"S \vdash_r^* \alpha A w \vdash_r \alpha \beta_1 \beta_2 w", font_size=18, color=BLUE_C),
            Text("(", font_size=15, color=WHITE),
            MathTex(r"w \in \Sigma^*", font_size=17, color=BLUE_C),
            Text("), где", font_size=15, color=WHITE),
            MathTex(r"\gamma = \alpha \beta_1", font_size=18, color=BLUE_C),
            Text("и", font_size=15, color=WHITE),
            MathTex(r"u \in \mathrm{FIRST}_{", r"k", r"}(w) .", font_size=18, color=GREEN),
        ], buff=0.06)

        it_b1.shift(RIGHT * 0.16)
        it_b2_l1.shift(RIGHT * 0.16)
        it_b2_l2.shift(RIGHT * 0.34)

        def_item_group = VGroup(it_intro, it_b1, it_b2_l1, it_b2_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.07
        )
        fit_w(def_item_group, left_w)
        def_item_group.next_to(s14_group, DOWN, buff=0.16, aligned_edge=LEFT)

        # Справа: схематическое дерево для допустимой LR(k)-ситуации
        y15_S = 2.65
        y15_M = 1.92
        y15_B = 1.12

        t15_S = MathTex("S", font_size=21, color=YELLOW).move_to(np.array([vis_cx, y15_S, 0]))
        t15_al_t = MathTex(r"\alpha", font_size=19, color=BLUE_C).move_to(np.array([vis_cx - 0.92, y15_M, 0]))
        t15_A = MathTex("A", font_size=20, color=WHITE).move_to(np.array([vis_cx, y15_M, 0]))
        t15_w_t = MathTex("w", font_size=19, color=GREEN).move_to(np.array([vis_cx + 0.96, y15_M, 0]))
        ref15_m = get_baseline_y(t15_A)
        t15_al_t.shift(UP * (ref15_m - get_baseline_y(t15_al_t)))
        t15_w_t.shift(UP * (ref15_m - get_baseline_y(t15_w_t)))

        t15_tri1, t15_lbl1 = build_labeled_triangle(
            vis_cx, y15_S - 0.12, y15_M + 0.13, vis_cx - 1.06, vis_cx + 1.08, label_str="r"
        )

        t15_al_b = MathTex(r"\alpha", font_size=19, color=BLUE_C).move_to(np.array([vis_cx - 1.18, y15_B, 0]))
        t15_b1 = MathTex(r"\beta_1", font_size=19, color=BLUE_C).move_to(np.array([vis_cx - 0.44, y15_B, 0]))
        t15_dot = MathTex(r"\cdot", font_size=30, color=RED).move_to(np.array([vis_cx - 0.04, y15_B - 0.02, 0]))
        t15_b2 = MathTex(r"\beta_2", font_size=19, color=WHITE).move_to(np.array([vis_cx + 0.38, y15_B, 0]))
        t15_u = MathTex(r"u", r"\,\dots", font_size=18)
        t15_u[0].set_color(GREEN)
        t15_u[1].set_color(BLUE_C).set_opacity(0.45)
        t15_u.move_to(np.array([vis_cx + 1.24, y15_B, 0]))

        ref15_b = get_baseline_y(t15_al_b)
        for mb in (t15_b1, t15_b2):
            mb.shift(UP * (ref15_b - get_baseline_y(mb)))
        t15_u.shift(UP * (ref15_b - get_baseline_y(t15_u[0])))

        t15_tri2, t15_lbl2 = build_labeled_triangle(
            vis_cx, y15_M - 0.12, y15_B + 0.13,
            t15_b1.get_left()[0] - 0.05, t15_b2.get_right()[0] + 0.05, label_str="r"
        )
        t15_links = VGroup(
            Line(np.array([vis_cx - 0.92, y15_M - 0.12, 0]), np.array([vis_cx - 1.18, y15_B + 0.13, 0]), color=WHITE, stroke_width=1.4, stroke_opacity=0.45),
            Line(np.array([vis_cx + 0.96, y15_M - 0.12, 0]), np.array([vis_cx + 1.24, y15_B + 0.13, 0]), color=WHITE, stroke_width=1.4, stroke_opacity=0.45),
        )

        t15_br_y = y15_B - 0.19
        t15_box_g = build_half_box(t15_al_b.get_left()[0] - 0.04, t15_b1.get_right()[0] + 0.04, t15_br_y, 0.10, BLUE_C)
        t15_lbl_g = MathTex(r"\gamma = \alpha \beta_1", font_size=15, color=BLUE_C).next_to(t15_box_g, DOWN, buff=0.05)

        t15_box_u = build_half_box(t15_u[0].get_left()[0] - 0.04, t15_u[0].get_right()[0] + 0.04, t15_br_y, 0.10, GREEN)
        t15_lbl_u = MathTex("u", font_size=15, color=GREEN).next_to(t15_box_u, DOWN, buff=0.05)
        t15_lbl_u.shift(UP * (get_baseline_y(t15_lbl_g) - get_baseline_y(t15_lbl_u)))

        t15_item_disp = make_lr_item("A", r"\beta_1", r"\beta_2", "u", font_size=22).move_to(
            np.array([vis_cx, 0.06, 0])
        )

        p2_tree_grp = VGroup(
            t15_S, t15_tri1, t15_lbl1, t15_al_t, t15_A, t15_w_t,
            t15_tri2, t15_lbl2, t15_links,
            t15_al_b, t15_b1, t15_dot, t15_b2, t15_u,
            t15_box_g, t15_lbl_g, t15_box_u, t15_lbl_u,
            t15_item_disp
        )
        fit_w(p2_tree_grp, vis_w)

        self.play(
            FadeOut(d13_vis_grp),
            Write(def_item_group),
            FadeIn(p2_tree_grp),
            run_time=1.4
        )
        self.wait(1.2)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: Ситуация содержит конечный набор данных
        # =====================================================================
        s16_line = align_inline_row([
            Text("Ситуация содержит конечный набор данных (число всех", font_size=15, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=18, color=WHITE),
            Text("-ситуаций конечно).", font_size=15, color=BLUE_C),
        ], buff=0.06)
        s16_line[1][1].set_color(GREEN)
        fit_w(s16_line, left_w)
        s16_line.next_to(def_item_group, DOWN, buff=0.14, aligned_edge=LEFT)

        p2_fin_l1 = Text("Конечные компоненты:", font_size=14, color=BLUE_C)
        p2_fin_l2 = align_inline_row([
            Text("· правило", font_size=13, color=WHITE),
            MathTex(r"\in P", font_size=15, color=BLUE_C),
            Text("+ позиция", font_size=13, color=WHITE),
            MathTex(r"\cdot", font_size=20, color=RED),
        ], buff=0.05)
        p2_fin_l3 = align_inline_row([
            Text("· предпросмотр", font_size=13, color=WHITE),
            MathTex(r"u \in \Sigma^{\leq k}", font_size=15, color=GREEN),
        ], buff=0.05)
        p2_fin_grp = VGroup(p2_fin_l1, p2_fin_l2, p2_fin_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.05
        )
        fit_w(p2_fin_grp, vis_w)
        p2_fin_grp.move_to(np.array([vis_cx, -0.78, 0]))

        self.play(
            Write(s16_line),
            Write(p2_fin_grp),
            run_time=1.0
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Допустимость ситуации сигнализирует о shift или reduce;
        #           справа — наглядные примеры положения точки для S -> SaSb
        # =====================================================================
        s17_l1 = Text(
            "Допустимость ситуации для активного префикса сигнализирует о совершении",
            font_size=15,
            color=BLUE_C
        )
        s17_l2 = align_inline_row([
            Text("конкретного действия —", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{shift}", font_size=18, color=WHITE),
            Text("или", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{reduce}.", font_size=18, color=WHITE),
        ], buff=0.07)
        s17_group = VGroup(s17_l1, s17_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        fit_w(s17_group, left_w)
        s17_group.next_to(s16_line, DOWN, buff=0.13, aligned_edge=LEFT)

        p2_ex_hdr = Text("Положение точки:", font_size=14, color=BLUE_C)
        p2_ex_sh = align_inline_row([
            make_lr_item("S", "SaS", "b", "a", font_size=16),
            MathTex(r"\Rightarrow \mathrm{shift}", font_size=16, color=WHITE),
        ], buff=0.06)
        p2_ex_rd = align_inline_row([
            make_lr_item("S", "SaSb", "", "a", font_size=16),
            MathTex(r"\Rightarrow \mathrm{reduce}", font_size=16, color=WHITE),
        ], buff=0.06)
        p2_ex_grp = VGroup(p2_ex_hdr, p2_ex_sh, p2_ex_rd).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        fit_w(p2_ex_grp, vis_w)
        p2_ex_grp.move_to(np.array([vis_cx, -1.90, 0]))

        self.play(
            Write(s17_group),
            Write(p2_ex_grp),
            run_time=1.1
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 18: Переход — "Рассмотрим, как по ситуации определять действие"
        # =====================================================================
        s18_line = Text(
            "Рассмотрим, как по ситуации определять, какое действие следует совершить.",
            font_size=15,
            color=WHITE
        )
        fit_w(s18_line, left_w)
        s18_line.next_to(s17_group, DOWN, buff=0.13, aligned_edge=LEFT)

        self.play(Write(s18_line), run_time=0.9)
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: Всё исчезает, кроме "ФЯиТ", "От интуиции к определениям"
        #           и двух определений; определение LR(k)-ситуации плывёт вверх
        #           к определению активного префикса
        # =====================================================================
        item_target_y = def_vp_group.get_bottom()[1] - 0.16
        item_shift_up = UP * (item_target_y - def_item_group.get_top()[1])
        mid_p2_grp = VGroup(s13_group, s14_group)

        self.play(
            FadeOut(mid_p2_grp, shift=item_shift_up),
            FadeOut(s16_line),
            FadeOut(s17_group),
            FadeOut(s18_line),
            FadeOut(p2_tree_grp),
            FadeOut(p2_fin_grp),
            FadeOut(p2_ex_grp),
            def_item_group.animate.shift(item_shift_up),
            run_time=1.0
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: "Как по ситуации определить действие:" + предпосылка о
        #           существовании вывода S =>*_r \alpha A w =>_r \alpha \beta w;
        #           справа — полупрозрачное дерево вывода и конфигурация <\alpha\beta, w, \pi>
        # =====================================================================
        s20_hdr = Text("Как по ситуации определить действие:", font_size=18, color=BLUE_C)
        s20_hdr.next_to(def_item_group, DOWN, buff=0.24, aligned_edge=LEFT)

        s20_l1 = align_inline_row([
            Text("Пусть", font_size=16, color=WHITE),
            MathTex(r"\alpha \beta", font_size=19, color=BLUE_C),
            Text("— активный префикс. Тогда по определению", font_size=16, color=WHITE),
        ], buff=0.07)
        s20_l2 = align_inline_row([
            Text("существует правый вывод", font_size=16, color=WHITE),
            MathTex(r"S \vdash_r^* \alpha A w \vdash_r \alpha \beta w .", font_size=19, color=BLUE_C),
        ], buff=0.07)
        s20_group = VGroup(s20_l1, s20_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s20_group, left_w)
        s20_group.next_to(s20_hdr, DOWN, buff=0.14, aligned_edge=LEFT)

        # Справа: дерево правого вывода (верх ещё не построен -> 35% яркости;
        # \alpha\beta уже собрано в стеке -> 100% яркости)
        ghost_op = 0.35
        y20_S = 2.55
        y20_M = 1.72
        y20_B = 0.84

        t20_S = MathTex("S", font_size=22, color=YELLOW).move_to(np.array([vis_cx, y20_S, 0])).set_opacity(ghost_op)
        t20_al_t = MathTex(r"\alpha", font_size=20, color=BLUE_C).move_to(np.array([vis_cx - 0.96, y20_M, 0])).set_opacity(ghost_op)
        t20_A = MathTex("A", font_size=21, color=WHITE).move_to(np.array([vis_cx, y20_M, 0])).set_opacity(ghost_op)
        t20_w_t = MathTex("w", font_size=20, color=BLUE_C).move_to(np.array([vis_cx + 1.00, y20_M, 0])).set_opacity(ghost_op)
        ref20_m = get_baseline_y(t20_A)
        t20_al_t.shift(UP * (ref20_m - get_baseline_y(t20_al_t)))
        t20_w_t.shift(UP * (ref20_m - get_baseline_y(t20_w_t)))

        t20_tri1, t20_lbl1 = build_labeled_triangle(
            vis_cx, y20_S - 0.13, y20_M + 0.14, vis_cx - 1.10, vis_cx + 1.14, label_str="r"
        )
        t20_tri1.set_stroke(opacity=ghost_op)
        t20_lbl1.set_opacity(ghost_op)

        t20_al_b = MathTex(r"\alpha", font_size=20, color=BLUE_C).move_to(np.array([vis_cx - 0.96, y20_B, 0]))
        t20_be_b = MathTex(r"\beta", font_size=20, color=BLUE_C).move_to(np.array([vis_cx - 0.12, y20_B, 0]))
        t20_w_b = MathTex("w", font_size=20, color=BLUE_C).move_to(np.array([vis_cx + 1.00, y20_B, 0])).set_opacity(0.65)
        ref20_b = get_baseline_y(t20_al_b)
        t20_be_b.shift(UP * (ref20_b - get_baseline_y(t20_be_b)))
        t20_w_b.shift(UP * (ref20_b - get_baseline_y(t20_w_b)))

        t20_tri2, t20_lbl2 = build_labeled_triangle(
            vis_cx, y20_M - 0.13, y20_B + 0.14,
            t20_be_b.get_left()[0] - 0.14, t20_be_b.get_right()[0] + 0.14, label_str="r"
        )
        t20_tri2.set_stroke(opacity=ghost_op)
        t20_lbl2.set_opacity(ghost_op)

        t20_links = VGroup(
            Line(np.array([vis_cx - 0.96, y20_M - 0.13, 0]), np.array([vis_cx - 0.96, y20_B + 0.14, 0]), color=WHITE, stroke_width=1.5, stroke_opacity=0.25),
            Line(np.array([vis_cx + 1.00, y20_M - 0.13, 0]), np.array([vis_cx + 1.00, y20_B + 0.14, 0]), color=WHITE, stroke_width=1.5, stroke_opacity=0.25),
        )

        t20_br_y = y20_B - 0.20
        t20_box_stk = build_half_box(
            t20_al_b.get_left()[0] - 0.06, t20_be_b.get_right()[0] + 0.06, t20_br_y, 0.11, BLUE_C
        )
        t20_lbl_stk = Text("в стеке", font_size=13, color=BLUE_C).next_to(t20_box_stk, DOWN, buff=0.06)

        # Конфигурация под деревом
        t20_cfg1 = MathTex(r"\langle ", r"\alpha ", r"\beta", r",\ ", r"w", r",\ \pi \rangle", font_size=20)
        t20_cfg1[0].set_color(WHITE)
        t20_cfg1[1].set_color(BLUE_C)
        t20_cfg1[2].set_color(BLUE_C)
        t20_cfg1[3].set_color(WHITE)
        t20_cfg1[4].set_color(BLUE_C)
        t20_cfg1[5].set_color(WHITE)
        t20_cfg1.move_to(np.array([vis_cx, -1.18, 0]))

        self.play(Write(s20_hdr), run_time=0.7)
        self.play(
            Write(s20_group),
            FadeIn(t20_S), FadeIn(t20_tri1), FadeIn(t20_lbl1),
            FadeIn(t20_al_t), FadeIn(t20_A), FadeIn(t20_w_t),
            FadeIn(t20_tri2), FadeIn(t20_lbl2), FadeIn(t20_links),
            Write(t20_al_b), Write(t20_be_b), FadeIn(t20_w_b),
            Create(t20_box_stk), Write(t20_lbl_stk),
            Write(t20_cfg1),
            run_time=1.3
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Условие допустимой ситуации [A -> \beta ·, u], где u \in FIRST_k(w);
        #           справа — проявляются точка после \beta, зелёный предпросмотр u и ситуация
        # =====================================================================
        s21_l1 = align_inline_row([
            Text("Пусть для", font_size=16, color=BLUE_C),
            MathTex(r"\alpha \beta", font_size=19, color=WHITE),
            Text("допустима ситуация", font_size=16, color=BLUE_C),
            make_lr_item("A", r"\beta", "", "u", font_size=19),
            Text(",", font_size=16, color=BLUE_C),
        ], buff=0.07)
        s21_l2 = align_inline_row([
            Text("такая что", font_size=16, color=BLUE_C),
            MathTex(r"u \in \mathrm{FIRST}_{", r"k", r"}(w).", font_size=19, color=GREEN),
        ], buff=0.07)
        s21_group = VGroup(s21_l1, s21_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s21_group, left_w)
        s21_group.next_to(s20_group, DOWN, buff=0.18, aligned_edge=LEFT)

        t21_dot = MathTex(r"\cdot", font_size=32, color=RED).move_to(
            np.array([t20_be_b.get_right()[0] + 0.14, y20_B - 0.02, 0])
        )
        t21_w_exp = MathTex(r"u", r"\,\dots", font_size=19)
        t21_w_exp[0].set_color(GREEN)
        t21_w_exp[1].set_color(BLUE_C).set_opacity(0.45)
        t21_w_exp.move_to(t20_w_b.get_center())
        t21_w_exp.shift(UP * (ref20_b - get_baseline_y(t21_w_exp[0])))

        t21_box_u = build_half_box(
            t21_w_exp[0].get_left()[0] - 0.05, t21_w_exp[0].get_right()[0] + 0.05, t20_br_y, 0.11, GREEN
        )
        t21_lbl_u = MathTex(r"u", font_size=16, color=GREEN).next_to(t21_box_u, DOWN, buff=0.06)

        t21_item_badge = make_lr_item("A", r"\beta", "", "u", font_size=21).move_to(
            np.array([vis_cx, -0.52, 0])
        )

        self.play(
            Write(s21_group),
            Write(t21_dot),
            ReplacementTransform(t20_w_b, t21_w_exp),
            Create(t21_box_u), Write(t21_lbl_u),
            Write(t21_item_badge),
            t20_cfg1[4].animate.set_color(GREEN),
            run_time=1.1
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 22: Вывод — можно выполнить свёртку A -> \beta;
        #           справа — анимация достраивания поддерева A -> \beta и перехода
        #           <\alpha\beta, w, \pi> |- <\alpha A, w, \pi r>
        # =====================================================================
        s22_l1 = Text(
            "Тогда основа уже полностью находится на вершине стека — следовательно,",
            font_size=16,
            color=WHITE
        )
        s22_l2 = align_inline_row([
            Text("можно совершить свёртку", font_size=16, color=WHITE),
            MathTex(r"\mathrm{reduce}(A \rightarrow \beta).", font_size=19, color=BLUE_C),
        ], buff=0.08)
        s22_group = VGroup(s22_l1, s22_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s22_group, left_w)
        s22_group.next_to(s21_group, DOWN, buff=0.18, aligned_edge=LEFT)

        t22_cfg2 = MathTex(r"\vdash \langle ", r"\alpha ", r"A", r",\ ", r"w", r",\ \pi r \rangle", font_size=20)
        t22_cfg2[0].set_color(WHITE)
        t22_cfg2[1].set_color(BLUE_C)
        t22_cfg2[2].set_color(RED)
        t22_cfg2[3].set_color(WHITE)
        t22_cfg2[4].set_color(GREEN)
        t22_cfg2[5].set_color(WHITE)
        t22_cfg2.next_to(t20_cfg1, DOWN, buff=0.18)

        t22_act_lbl = MathTex(r"\mathrm{reduce}(A \rightarrow \beta)", font_size=18, color=RED).next_to(
            t22_cfg2, DOWN, buff=0.16
        )

        self.play(
            Write(s22_group),
            t20_be_b.animate.set_color(RED),
            t20_tri2.animate.set_stroke(color=RED, opacity=1.0),
            t20_lbl2.animate.set_color(RED).set_opacity(1.0),
            t20_A.animate.set_color(RED).set_opacity(1.0),
            t20_cfg1[2].animate.set_color(RED),
            Write(t22_cfg2),
            Write(t22_act_lbl),
            run_time=1.1
        )
        self.wait(0.6)
        # Поддерево A -> \beta остаётся полностью видимым (построенным) в спокойных цветах
        self.play(
            t20_be_b.animate.set_color(BLUE_C),
            t20_tri2.animate.set_stroke(color=BLUE_C, opacity=1.0),
            t20_lbl2.animate.set_color(WHITE).set_opacity(1.0),
            t20_A.animate.set_color(WHITE).set_opacity(1.0),
            t20_cfg1[2].animate.set_color(BLUE_C),
            t22_cfg2[2].animate.set_color(WHITE),
            t22_act_lbl.animate.set_color(BLUE_C),
            run_time=0.55
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 23: Очистка блока reduce — под двумя закреплёнными определениями
        #           освобождается место для разбора критерия shift
        # =====================================================================
        reduce_part_grp = VGroup(
            s20_hdr, s20_group, s21_group, s22_group,
            t20_S, t20_tri1, t20_lbl1, t20_al_t, t20_A, t20_w_t,
            t20_tri2, t20_lbl2, t20_links, t20_al_b, t20_be_b,
            t21_dot, t21_w_exp, t20_box_stk, t20_lbl_stk,
            t21_box_u, t21_lbl_u, t21_item_badge,
            t20_cfg1, t22_cfg2, t22_act_lbl
        )
        self.play(FadeOut(reduce_part_grp), run_time=0.8)
        self.wait(0.4)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 24: Когда совершать shift? Наивное предложение через FIRST_k(\beta_2 v);
        #           справа — схематическое дерево и переход в конфигурациях
        # =====================================================================
        s24_hdr = align_inline_row([
            Text("Когда совершать", font_size=18, color=BLUE_C),
            MathTex(r"\mathrm{shift}", font_size=21, color=WHITE),
            Text("? Предложение:", font_size=18, color=BLUE_C),
        ], buff=0.07)
        s24_hdr.next_to(def_item_group, DOWN, buff=0.18, aligned_edge=LEFT)

        s24_first = MathTex(r"u", r" \in \mathrm{FIRST}_{", r"k", r"}(\beta_2 v)", font_size=18, color=WHITE)
        s24_first[0].set_color(GREEN)
        s24_first[2].set_color(GREEN)

        s24_l1 = align_inline_row([
            Text("Если для активного префикса", font_size=15, color=BLUE_C),
            MathTex(r"\alpha \beta_1", font_size=18, color=WHITE),
            Text("допустима ситуация", font_size=15, color=BLUE_C),
            make_lr_item("A", r"\beta_1", r"\beta_2", "v", font_size=18),
            Text(",", font_size=15, color=BLUE_C),
        ], buff=0.06)
        s24_l2 = align_inline_row([
            Text("где", font_size=15, color=BLUE_C),
            MathTex(r"\beta_2 \neq \varepsilon", font_size=18, color=WHITE),
            Text("и текущий предпросмотр", font_size=15, color=BLUE_C),
            s24_first,
            Text("— совершаем", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{shift}.", font_size=18, color=WHITE),
        ], buff=0.06)
        s24_group = VGroup(s24_l1, s24_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s24_group, left_w)
        s24_group.next_to(s24_hdr, DOWN, buff=0.10, aligned_edge=LEFT)

        # Справа: схематическое дерево для гипотезы shift
        y24_S = 2.60
        y24_M = 1.85
        y24_B = 1.05

        t24_S = MathTex("S", font_size=21, color=YELLOW).move_to(np.array([vis_cx, y24_S, 0])).set_opacity(ghost_op)
        t24_al_t = MathTex(r"\alpha", font_size=19, color=BLUE_C).move_to(
            np.array([vis_cx - 0.92, y24_M, 0])).set_opacity(ghost_op)
        t24_A = MathTex("A", font_size=20, color=WHITE).move_to(np.array([vis_cx, y24_M, 0])).set_opacity(ghost_op)
        t24_w_t = MathTex("w", font_size=19, color=BLUE_C).move_to(np.array([vis_cx + 0.96, y24_M, 0])).set_opacity(
            ghost_op)
        ref24_m = get_baseline_y(t24_A)
        t24_al_t.shift(UP * (ref24_m - get_baseline_y(t24_al_t)))
        t24_w_t.shift(UP * (ref24_m - get_baseline_y(t24_w_t)))

        t24_tri1, t24_lbl1 = build_labeled_triangle(
            vis_cx, y24_S - 0.12, y24_M + 0.13, vis_cx - 1.06, vis_cx + 1.08, label_str="r"
        )
        t24_tri1.set_stroke(opacity=ghost_op)
        t24_lbl1.set_opacity(ghost_op)

        t24_al_b = MathTex(r"\alpha", font_size=19, color=BLUE_C).move_to(np.array([vis_cx - 1.15, y24_B, 0]))
        t24_b1 = MathTex(r"\beta_1", font_size=19, color=BLUE_C).move_to(np.array([vis_cx - 0.44, y24_B, 0]))
        t24_dot = MathTex(r"\cdot", font_size=30, color=RED).move_to(np.array([vis_cx - 0.04, y24_B - 0.02, 0]))
        t24_b2 = MathTex(r"\beta_2", font_size=19, color=WHITE).move_to(np.array([vis_cx + 0.36, y24_B, 0]))
        t24_v = MathTex(r"v", r"\,\dots", font_size=18)
        t24_v[0].set_color(GREEN)
        t24_v[1].set_color(BLUE_C).set_opacity(0.45)
        t24_v.move_to(np.array([vis_cx + 1.18, y24_B, 0]))

        ref24_b = get_baseline_y(t24_al_b)
        for mb in (t24_b1, t24_b2):
            mb.shift(UP * (ref24_b - get_baseline_y(mb)))
        t24_v.shift(UP * (ref24_b - get_baseline_y(t24_v[0])))

        t24_tri2, t24_lbl2 = build_labeled_triangle(
            vis_cx, y24_M - 0.12, y24_B + 0.13,
                    t24_b1.get_left()[0] - 0.05, t24_b2.get_right()[0] + 0.05, label_str="r"
        )
        t24_tri2.set_stroke(opacity=ghost_op)
        t24_lbl2.set_opacity(ghost_op)
        t24_links = VGroup(
            Line(np.array([vis_cx - 0.92, y24_M - 0.12, 0]), np.array([vis_cx - 1.15, y24_B + 0.13, 0]), color=WHITE,
                 stroke_width=1.4, stroke_opacity=0.25),
            Line(np.array([vis_cx + 0.96, y24_M - 0.12, 0]), np.array([vis_cx + 1.18, y24_B + 0.13, 0]), color=WHITE,
                 stroke_width=1.4, stroke_opacity=0.25),
        )

        t24_br_y = y24_B - 0.20
        t24_box_u = build_half_box(
            t24_b2.get_left()[0] - 0.04, t24_v[0].get_right()[0] + 0.04, t24_br_y, 0.10, GREEN
        )
        t24_lbl_u = MathTex(r"u \in \mathrm{FIRST}_k(\beta_2 v)", font_size=14, color=GREEN).next_to(
            t24_box_u, DOWN, buff=0.05
        )

        t24_cfg1 = MathTex(r"\langle ", r"\alpha \beta_1", r",\ ", r"a", r"\omega',\ \pi \rangle", font_size=18)
        t24_cfg1[0].set_color(WHITE)
        t24_cfg1[1].set_color(BLUE_C)
        t24_cfg1[2].set_color(WHITE)
        t24_cfg1[3].set_color(GREEN)
        t24_cfg1[4].set_color(WHITE)
        t24_cfg1.move_to(np.array([vis_cx, -0.45, 0]))

        t24_cfg2 = MathTex(r"\vdash \langle ", r"\alpha \beta_1 ", r"a", r",\ \omega',\ \pi \rangle", font_size=18)
        t24_cfg2[0].set_color(WHITE)
        t24_cfg2[1].set_color(BLUE_C)
        t24_cfg2[2].set_color(GREEN)
        t24_cfg2[3].set_color(WHITE)
        t24_cfg2.next_to(t24_cfg1, DOWN, buff=0.14)

        t24_act = MathTex(r"\mathrm{shift}\ ?", font_size=18, color=BLUE_C).next_to(t24_cfg2, DOWN, buff=0.14)

        vis24_grp = VGroup(
            t24_S, t24_tri1, t24_lbl1, t24_al_t, t24_A, t24_w_t,
            t24_tri2, t24_lbl2, t24_links,
            t24_al_b, t24_b1, t24_dot, t24_b2, t24_v,
            t24_box_u, t24_lbl_u, t24_cfg1, t24_cfg2, t24_act
        )
        fit_w(vis24_grp, vis_w)

        self.play(
            Write(s24_hdr),
            Write(s24_group),
            FadeIn(vis24_grp),
            run_time=1.3
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 25: "Но нет — проблема снова с выводом \varepsilon. Пример:"
        #           Справа — дерево разбора слова \omega = b и конфигурация <\varepsilon, b, \varepsilon>
        # =====================================================================
        s25_l1 = align_inline_row([
            Text("Но нет — проблема снова с выводом", font_size=15, color=RED),
            MathTex(r"\varepsilon.", font_size=18, color=RED),
            Text("Пример:", font_size=15, color=WHITE),
            MathTex(r"(1)\ S \rightarrow Ab,\ (2)\ A \rightarrow a,\ (3)\ A \rightarrow \varepsilon", font_size=17,
                    color=BLUE_C),
        ], buff=0.07)
        s25_l2 = align_inline_row([
            MathTex(r"L(G) = \{ab,\ b\},", font_size=17, color=WHITE),
            MathTex(r"k = 1.", font_size=17, color=GREEN),
            Text("Пусть активный префикс", font_size=15, color=BLUE_C),
            MathTex(r"\gamma = \varepsilon", font_size=18, color=WHITE),
            Text("и на входе", font_size=15, color=BLUE_C),
            MathTex(r"\omega = b.", font_size=18, color=GREEN),
        ], buff=0.07)
        s25_group = VGroup(s25_l1, s25_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s25_group, left_w)
        s25_group.next_to(s24_group, DOWN, buff=0.14, aligned_edge=LEFT)

        # Справа: дерево для \omega = b в грамматике S -> Ab, A -> a | \varepsilon
        ex25_hdr = MathTex(r"\gamma = \varepsilon,\quad \omega = ", r"b", font_size=19)
        ex25_hdr[0].set_color(WHITE)
        ex25_hdr[1].set_color(GREEN)
        ex25_hdr.move_to(np.array([vis_cx, 2.70, 0]))

        y25_S = 2.15
        y25_AB = 1.32
        y25_eps = 0.56

        t25_S = MathTex("S", font_size=22, color=YELLOW).move_to(np.array([vis_cx, y25_S, 0])).set_opacity(ghost_op)
        t25_A = MathTex("A", font_size=21, color=WHITE).move_to(np.array([vis_cx - 0.52, y25_AB, 0])).set_opacity(
            ghost_op)
        t25_b = MathTex("b", font_size=21, color=GREEN).move_to(np.array([vis_cx + 0.52, y25_AB, 0]))
        t25_b.shift(UP * (get_baseline_y(t25_A) - get_baseline_y(t25_b)))

        t25_tri1, t25_lbl1 = build_labeled_triangle(
            vis_cx, y25_S - 0.13, y25_AB + 0.14, vis_cx - 0.68, vis_cx + 0.68, label_str="1"
        )
        t25_tri1.set_stroke(opacity=ghost_op)
        t25_lbl1.set_opacity(ghost_op)

        t25_eps = MathTex(r"\varepsilon", font_size=19, color=BLUE_C).move_to(
            np.array([vis_cx - 0.52, y25_eps, 0])
        ).set_opacity(ghost_op)
        t25_tri3, t25_lbl3 = build_labeled_triangle(
            vis_cx - 0.52, y25_AB - 0.13, y25_eps + 0.13, vis_cx - 0.72, vis_cx - 0.32, label_str="3"
        )
        t25_tri3.set_stroke(opacity=ghost_op)
        t25_lbl3.set_opacity(ghost_op)

        t25_cfg = MathTex(r"\langle \varepsilon,\ ", r"b", r",\ \varepsilon \rangle", font_size=19)
        t25_cfg[0].set_color(WHITE)
        t25_cfg[1].set_color(GREEN)
        t25_cfg[2].set_color(WHITE)
        t25_cfg.move_to(np.array([vis_cx, -0.02, 0]))

        ex25_tree_grp = VGroup(
            ex25_hdr, t25_S, t25_tri1, t25_lbl1, t25_A, t25_b,
            t25_tri3, t25_lbl3, t25_eps, t25_cfg
        )

        self.play(
            FadeOut(vis24_grp),
            Write(s25_group),
            FadeIn(ex25_tree_grp),
            run_time=1.2
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 26: 1-я допустимая ситуация для \gamma = \varepsilon:
        #           [A -> ·, b] требует reduce(A -> \varepsilon)
        # =====================================================================
        s26_line = align_inline_row([
            Text("1) Из вывода", font_size=15, color=WHITE),
            MathTex(r"S \vdash_r Ab \vdash_r \varepsilon b", font_size=18, color=BLUE_C),
            Text("допустима ситуация", font_size=15, color=BLUE_C),
            make_lr_item("A", "", "", "b", font_size=18),
            MathTex(r"\Rightarrow \mathrm{reduce}(A \rightarrow \varepsilon).", font_size=18, color=WHITE),
        ], buff=0.06)
        fit_w(s26_line, left_w)
        s26_line.next_to(s25_group, DOWN, buff=0.11, aligned_edge=LEFT)

        t26_dot = MathTex(r"\cdot", font_size=28, color=RED).move_to(
            np.array([vis_cx - 0.74, y25_eps - 0.02, 0])
        )
        t26_badge = align_inline_row([
            make_lr_item("A", "", "", "b", font_size=17),
            MathTex(r"\Rightarrow \mathrm{reduce}(3)", font_size=17, color=WHITE),
        ], buff=0.06).move_to(np.array([vis_cx, -0.58, 0]))
        fit_w(t26_badge, vis_w)

        self.play(
            Write(s26_line),
            Write(t26_dot),
            t25_A.animate.set_opacity(1.0),
            t25_tri3.animate.set_stroke(opacity=1.0),
            t25_lbl3.animate.set_opacity(1.0),
            t25_eps.animate.set_opacity(1.0),
            Write(t26_badge),
            run_time=1.0
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 27: 2-я допустимая ситуация [S -> · Ab, \varepsilon] и конфликт shift/reduce
        #           при использовании FIRST_1(Ab) = {a, b}
        # =====================================================================
        s27_l1 = align_inline_row([
            Text("2) Но также допустима", font_size=15, color=WHITE),
            make_lr_item("S", "", "Ab", r"\varepsilon", font_size=18),
            Text(", и", font_size=15, color=BLUE_C),
            MathTex(r"b \in \mathrm{FIRST}_1(Ab) = \{a,\ b\}", font_size=18, color=RED),
            MathTex(r"\Rightarrow \mathrm{shift}(b)!", font_size=18, color=RED),
        ], buff=0.06)
        s27_l2 = align_inline_row([
            Text("Возникает конфликт", font_size=15, color=RED),
            MathTex(r"\mathrm{shift}\ /\ \mathrm{reduce}:", font_size=18, color=RED),
            Text("при", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{shift}(b)", font_size=18, color=RED),
            Text("пропускается", font_size=15, color=BLUE_C),
            MathTex(r"\varepsilon", font_size=18, color=RED),
            Text("-поддерево", font_size=15, color=BLUE_C),
            MathTex(r"A \rightarrow \varepsilon", font_size=18, color=RED),
            Text("перед", font_size=15, color=BLUE_C),
            MathTex(r"b.", font_size=18, color=GREEN),
        ], buff=0.05)
        s27_group = VGroup(s27_l1, s27_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s27_group, left_w)
        s27_group.next_to(s26_line, DOWN, buff=0.11, aligned_edge=LEFT)

        t27_dot_top = MathTex(r"\cdot", font_size=28, color=RED).move_to(
            np.array([vis_cx - 0.80, y25_AB - 0.02, 0])
        )
        t27_badge = align_inline_row([
            make_lr_item("S", "", "Ab", r"\varepsilon", font_size=17),
            MathTex(r"\Rightarrow \mathrm{shift}(b)", font_size=17, color=RED),
        ], buff=0.06).move_to(np.array([vis_cx, -1.06, 0]))
        fit_w(t27_badge, vis_w)

        t27_conflict = align_inline_row([
            Text("Конфликт", font_size=15, color=RED),
            MathTex(r"\mathrm{shift}\ /\ \mathrm{reduce}!", font_size=17, color=RED),
        ], buff=0.06).move_to(np.array([vis_cx, -1.56, 0]))

        self.play(
            Write(s27_group),
            Write(t27_dot_top),
            t25_A.animate.set_color(RED),
            t25_tri3.animate.set_stroke(color=RED),
            t25_lbl3.animate.set_color(RED),
            t25_eps.animate.set_color(RED),
            Write(t27_badge),
            Write(t27_conflict),
            run_time=1.1
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 28: Как изолироваться от конфликта — запретить shift до построения
        #           левого \varepsilon-поддерева (введение множества EFF_k)
        # =====================================================================
        s28_l1 = align_inline_row([
            Text("Чтобы изолироваться от этой проблемы, запретим", font_size=15, color=WHITE),
            MathTex(r"\mathrm{shift},", font_size=18, color=WHITE),
            Text("если перед считываемым", font_size=15, color=WHITE),
        ], buff=0.06)
        s28_l2 = align_inline_row([
            Text("символом требуется свернуть левое", font_size=15, color=WHITE),
            MathTex(r"\varepsilon", font_size=18, color=BLUE_C),
            Text("-поддерево. Введём множество", font_size=15, color=WHITE),
            MathTex(r"\mathrm{EFF}_{", r"k", r"}.", font_size=18, color=BLUE_C),
        ], buff=0.06)
        s28_l2[3][1].set_color(GREEN)
        s28_group = VGroup(s28_l1, s28_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        fit_w(s28_group, left_w)
        s28_group.next_to(s27_group, DOWN, buff=0.12, aligned_edge=LEFT)

        t28_first_vs = MathTex(r"\mathrm{FIRST}_1(Ab) = \{a,\ ", r"b", r"\}", font_size=17)
        t28_first_vs[0].set_color(BLUE_C)
        t28_first_vs[1].set_color(RED)
        t28_first_vs[2].set_color(BLUE_C)
        t28_first_vs.move_to(np.array([vis_cx, -2.14, 0]))

        t28_eff_vs = MathTex(r"\mathrm{EFF}_1(Ab) = \{a\} \not\ni b", font_size=17, color=GREEN).move_to(
            np.array([vis_cx, -2.58, 0])
        )

        self.play(
            Write(s28_group),
            Write(t28_first_vs),
            Write(t28_eff_vs),
            run_time=1.1
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 29: Определение множества EFF_k(\alpha) (Ахо — Ульман) и
        #           разрешение примера; справа — визуализация запрещённого шага
        # =====================================================================
        shift_ex_fade = VGroup(
            s24_hdr, s24_group, s25_group, s26_line, s27_group, s28_group,
            ex25_tree_grp, t26_dot, t26_badge, t27_dot_top, t27_badge, t27_conflict,
            t28_first_vs, t28_eff_vs
        )

        eff_l1 = align_inline_row([
            Text("Определение.", font_size=16, color=YELLOW),
            Text("Для цепочки", font_size=16, color=WHITE),
            MathTex(r"\alpha \in (N \cup \Sigma)^*", font_size=19, color=BLUE_C),
            Text("и", font_size=16, color=WHITE),
            MathTex(r"k \geq 0", font_size=19, color=GREEN),
            Text("множество", font_size=16, color=WHITE),
            MathTex(r"\mathrm{EFF}_{", r"k", r"}(\alpha)", font_size=19, color=BLUE_C),
        ], buff=0.07)
        eff_l1[6][1].set_color(GREEN)

        eff_l2 = align_inline_row([
            Text("состоит из всех", font_size=16, color=WHITE),
            MathTex(r"w \in \Sigma^{\leq k},", font_size=19, color=GREEN),
            Text("для которых существует правый вывод", font_size=16, color=WHITE),
            MathTex(r"\alpha \vdash_r^* w x", font_size=19, color=BLUE_C),
        ], buff=0.07)

        eff_l3 = align_inline_row([
            Text("(", font_size=16, color=WHITE),
            MathTex(r"|w| = k", font_size=18, color=BLUE_C),
            Text("или", font_size=16, color=WHITE),
            MathTex(r"|w| < k,\ x = \varepsilon", font_size=18, color=BLUE_C),
            Text("), такой что если в выводе есть хотя бы один шаг,", font_size=16, color=WHITE),
        ], buff=0.06)

        eff_l4 = align_inline_row([
            Text("то последний шаг не имеет вида", font_size=16, color=WHITE),
            MathTex(r"A x' \vdash_r x'", font_size=19, color=RED),
            Text("(где", font_size=16, color=WHITE),
            MathTex(r"(A \rightarrow \varepsilon) \in P", font_size=19, color=BLUE_C),
            Text(").", font_size=16, color=WHITE),
        ], buff=0.07)

        def_eff_group = VGroup(eff_l1, eff_l2, eff_l3, eff_l4).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        fit_w(def_eff_group, left_w)
        def_eff_group.next_to(def_item_group, DOWN, buff=0.22, aligned_edge=LEFT)

        s29_note_l1 = align_inline_row([
            Text("Заменив", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{FIRST}_k(\beta_2 v)", font_size=18, color=WHITE),
            Text("на", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{EFF}_k(\beta_2 v),", font_size=18, color=GREEN),
            Text("мы гарантируем, что перед", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{shift}", font_size=18, color=WHITE),
        ], buff=0.07)
        s29_note_l2 = align_inline_row([
            Text("все нужные левые", font_size=15, color=BLUE_C),
            MathTex(r"\varepsilon", font_size=18, color=WHITE),
            Text("-поддеревья уже будут свёрнуты (в примере", font_size=15, color=BLUE_C),
            MathTex(r"\mathrm{EFF}_1(Ab)=\{a\}\not\ni b", font_size=18, color=GREEN),
            Text(").", font_size=15, color=BLUE_C),
        ], buff=0.06)
        s29_note = VGroup(s29_note_l1, s29_note_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        fit_w(s29_note, left_w)
        s29_note.next_to(def_eff_group, DOWN, buff=0.22, aligned_edge=LEFT)

        # Справа: схема запрещённого последнего шага в EFF_k
        e29_title = Text("Запрещённый шаг:", font_size=15, color=RED).move_to(
            np.array([vis_cx, 2.55, 0])
        )
        y29_al = 2.02
        y29_Ax = 1.24
        y29_x = 0.48

        e29_al = MathTex(r"\alpha", font_size=21, color=BLUE_C).move_to(np.array([vis_cx, y29_al, 0]))
        e29_A = MathTex("A", font_size=20, color=RED).move_to(np.array([vis_cx - 0.50, y29_Ax, 0]))
        e29_xp = MathTex("x'", font_size=20, color=WHITE).move_to(np.array([vis_cx + 0.45, y29_Ax, 0]))
        e29_xp.shift(UP * (get_baseline_y(e29_A) - get_baseline_y(e29_xp)))

        e29_tri1, e29_lbl1 = build_labeled_triangle(
            vis_cx, y29_al - 0.13, y29_Ax + 0.14, vis_cx - 0.66, vis_cx + 0.62, label_str="r"
        )
        e29_eps = MathTex(r"\varepsilon", font_size=19, color=RED).move_to(np.array([vis_cx - 0.50, y29_x, 0]))
        e29_tri2, e29_lbl2 = build_labeled_triangle(
            vis_cx - 0.50, y29_Ax - 0.13, y29_x + 0.13, vis_cx - 0.72, vis_cx - 0.28, label_str="r", color=RED
        )
        e29_lbl2.set_color(RED)
        e29_ln_x = Line(
            np.array([vis_cx + 0.45, y29_Ax - 0.13, 0]),
            np.array([vis_cx + 0.45, y29_x + 0.13, 0]),
            color=WHITE, stroke_width=1.5, stroke_opacity=0.45
        )
        e29_xp2 = MathTex("x'", font_size=20, color=WHITE).move_to(np.array([vis_cx + 0.45, y29_x, 0]))

        e29_forb = align_inline_row([
            MathTex(r"\times", font_size=20, color=RED),
            MathTex(r"A x' \vdash_r x'", font_size=18, color=RED),
        ], buff=0.07).move_to(np.array([vis_cx, -0.22, 0]))

        e29_ex_ok = VGroup(
            MathTex(r"\mathrm{EFF}_1(Ab) = \{a\} \not\ni b", font_size=17, color=GREEN),
            MathTex(r"\Rightarrow \mathrm{reduce}(A \rightarrow \varepsilon)", font_size=17, color=WHITE),
        ).arrange(DOWN, buff=0.08).move_to(np.array([vis_cx, -1.05, 0]))

        vis29_grp = VGroup(
            e29_title, e29_al, e29_tri1, e29_lbl1, e29_A, e29_xp,
            e29_tri2, e29_lbl2, e29_eps, e29_ln_x, e29_xp2,
            e29_forb, e29_ex_ok
        )
        fit_w(vis29_grp, vis_w)

        self.play(FadeOut(shift_ex_fade), run_time=0.7)
        self.play(
            Write(def_eff_group),
            FadeIn(vis29_grp),
            run_time=1.4
        )
        self.play(Write(s29_note), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 30: Всё, кроме "ФЯиТ", "От интуиции к определениям" и двух
        #           верхних определений, исчезает
        # =====================================================================
        self.play(
            FadeOut(def_eff_group),
            FadeOut(s29_note),
            FadeOut(vis29_grp),
            run_time=0.8
        )
        self.wait(0.4)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 31: "Резюмируем." — постановка для активного префикса \alpha\beta_1
        # =====================================================================
        s31_l1 = align_inline_row([
            Text("Резюмируем.", font_size=16, color=BLUE_C),
            Text("Пусть", font_size=15, color=WHITE),
            MathTex(r"\alpha \beta_1", font_size=18, color=BLUE_C),
            Text("— активный префикс, и существует правый вывод", font_size=15, color=WHITE),
        ], buff=0.06)
        s31_l2 = align_inline_row([
            MathTex(r"S \vdash_r^* \alpha A w \vdash_r \alpha \beta_1 \beta_2 w,", font_size=18, color=BLUE_C),
            Text("а", font_size=15, color=WHITE),
            MathTex(r"u = \mathrm{FIRST}_k(\omega)", font_size=18, color=GREEN),
            Text("— текущий предпросмотр входа. Тогда:", font_size=15, color=WHITE),
        ], buff=0.06)
        s31_group = VGroup(s31_l1, s31_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        fit_w(s31_group, left_w)
        s31_group.next_to(def_item_group, DOWN, buff=0.14, aligned_edge=LEFT)

        self.play(Write(s31_group), run_time=1.1)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 32: Пункт 1 резюме — условие reduce + верхняя картинка справа
        # =====================================================================
        s32_bullet = align_inline_row([
            Text("· Если допустима", font_size=14, color=BLUE_C),
            make_lr_item("A", r"\beta_1", "", "u", font_size=17),
            Text("(", font_size=14, color=BLUE_C),
            MathTex(r"\beta_2 = \varepsilon", font_size=17, color=WHITE),
            Text(") и", font_size=14, color=BLUE_C),
            MathTex(r"u = \mathrm{FIRST}_k(w)", font_size=17, color=GREEN),
            Text("— делаем", font_size=14, color=BLUE_C),
            MathTex(r"\mathrm{reduce}(A \rightarrow \beta_1);", font_size=17, color=WHITE),
        ], buff=0.05)
        s32_bullet.shift(RIGHT * 0.14)
        fit_w(s32_bullet, left_w - 0.14)
        s32_bullet.next_to(s31_group, DOWN, buff=0.10, aligned_edge=LEFT)
        s32_bullet.shift(RIGHT * 0.14)

        # Справа (верхняя карточка): мини-дерево и конфигурация для reduce
        rc_A = MathTex("A", font_size=20, color=WHITE).move_to(np.array([vis_cx - 0.45, 2.52, 0]))
        rc_b1 = MathTex(r"\beta_1", font_size=19, color=BLUE_C).move_to(np.array([vis_cx - 0.45, 1.82, 0]))
        rc_dot = MathTex(r"\cdot", font_size=28, color=RED).move_to(np.array([vis_cx - 0.12, 1.80, 0]))
        rc_u = MathTex("u", font_size=19, color=GREEN).move_to(np.array([vis_cx + 0.35, 1.82, 0]))
        rc_u.shift(UP * (get_baseline_y(rc_b1) - get_baseline_y(rc_u)))
        rc_tri, rc_lbl = build_labeled_triangle(
            vis_cx - 0.45, 2.40, 1.95, vis_cx - 0.78, vis_cx - 0.12, label_str="r", color=BLUE_C
        )
        rc_tag = MathTex(r"\mathrm{reduce}", font_size=16, color=WHITE).move_to(np.array([vis_cx + 1.05, 2.38, 0]))
        rc_cfg = MathTex(
            r"\langle \alpha \beta_1,\, w,\, \pi \rangle \vdash \langle \alpha A,\, w,\, \pi r \rangle",
            font_size=15, color=BLUE_C
        ).move_to(np.array([vis_cx, 1.26, 0]))
        rc_inner = VGroup(rc_A, rc_tri, rc_lbl, rc_b1, rc_dot, rc_u, rc_tag, rc_cfg)
        fit_w(rc_inner, vis_w - 0.24)
        rc_box = SurroundingRectangle(rc_inner, color=BLUE_C, buff=0.12, stroke_width=1.5, stroke_opacity=0.65)
        card_reduce = VGroup(rc_box, rc_inner)

        self.play(
            Write(s32_bullet),
            Create(rc_box),
            FadeIn(rc_inner),
            run_time=1.1
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 33: Пункт 2 резюме — условие shift + средняя картинка справа
        # =====================================================================
        s33_bullet = align_inline_row([
            Text("· Если допустима", font_size=14, color=BLUE_C),
            make_lr_item("A", r"\beta_1", r"\beta_2", "v", font_size=17),
            Text("(", font_size=14, color=BLUE_C),
            MathTex(r"\beta_2 \neq \varepsilon", font_size=17, color=WHITE),
            Text(") и", font_size=14, color=BLUE_C),
            MathTex(r"u \in \mathrm{EFF}_k(\beta_2 v)", font_size=17, color=GREEN),
            Text("— делаем", font_size=14, color=BLUE_C),
            MathTex(r"\mathrm{shift}.", font_size=17, color=WHITE),
        ], buff=0.05)
        fit_w(s33_bullet, left_w - 0.14)
        s33_bullet.next_to(s32_bullet, DOWN, buff=0.08, aligned_edge=LEFT)

        # Справа (средняя карточка): мини-дерево и конфигурация для shift
        sc_A = MathTex("A", font_size=20, color=WHITE).move_to(np.array([vis_cx - 0.45, 0.56, 0])).set_opacity(ghost_op)
        sc_b1 = MathTex(r"\beta_1", font_size=19, color=BLUE_C).move_to(np.array([vis_cx - 0.90, -0.14, 0]))
        sc_dot = MathTex(r"\cdot", font_size=28, color=RED).move_to(np.array([vis_cx - 0.54, -0.16, 0]))
        sc_b2 = MathTex(r"\beta_2", font_size=19, color=WHITE).move_to(np.array([vis_cx - 0.18, -0.14, 0]))
        sc_v = MathTex("v", font_size=19, color=GREEN).move_to(np.array([vis_cx + 0.34, -0.14, 0]))
        ref_sc = get_baseline_y(sc_b1)
        sc_b2.shift(UP * (ref_sc - get_baseline_y(sc_b2)))
        sc_v.shift(UP * (ref_sc - get_baseline_y(sc_v)))
        sc_tri, sc_lbl = build_labeled_triangle(
            vis_cx - 0.45, 0.44, -0.01, vis_cx - 1.04, vis_cx - 0.02, label_str="r", color=BLUE_C
        )
        sc_tri.set_stroke(opacity=ghost_op)
        sc_lbl.set_opacity(ghost_op)
        sc_tag = MathTex(r"\mathrm{shift}", font_size=16, color=WHITE).move_to(np.array([vis_cx + 1.05, 0.42, 0]))
        sc_eff = MathTex(r"u \in \mathrm{EFF}_k(\beta_2 v)", font_size=14, color=GREEN).move_to(
            np.array([vis_cx + 0.95, 0.08, 0])
        )
        sc_cfg = MathTex(
            r"\langle \alpha \beta_1,\, a\omega',\, \pi \rangle \vdash \langle \alpha \beta_1 a,\, \omega',\, \pi \rangle",
            font_size=15, color=BLUE_C
        ).move_to(np.array([vis_cx, -0.70, 0]))
        sc_inner = VGroup(sc_A, sc_tri, sc_lbl, sc_b1, sc_dot, sc_b2, sc_v, sc_tag, sc_eff, sc_cfg)
        fit_w(sc_inner, vis_w - 0.24)
        sc_box = SurroundingRectangle(sc_inner, color=BLUE_C, buff=0.12, stroke_width=1.5, stroke_opacity=0.65)
        card_shift = VGroup(sc_box, sc_inner)

        self.play(
            Write(s33_bullet),
            Create(sc_box),
            FadeIn(sc_inner),
            run_time=1.1
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 34: Однозначность действия в LR(k)-грамматике -> переход к теореме
        # =====================================================================
        s34_l1 = align_inline_row([
            Text("Утверждается, что если", font_size=14, color=WHITE),
            MathTex("G", font_size=17, color=BLUE_C),
            Text("—", font_size=14, color=WHITE),
            MathTex(r"LR(", r"k", r")", font_size=17, color=WHITE),
            Text("-грамматика, то для любого активного префикса", font_size=14, color=WHITE),
        ], buff=0.06)
        s34_l1[3][1].set_color(GREEN)

        s34_l2 = Text(
            "и предпросмотра допустимые ситуации однозначно определяют действие (конфликтов нет).",
            font_size=14,
            color=WHITE
        )
        s34_l3 = Text(
            "Представим это в виде теоремы:",
            font_size=14,
            color=BLUE_C
        )
        s34_group = VGroup(s34_l1, s34_l2, s34_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        fit_w(s34_group, left_w)
        s34_group.next_to(s33_bullet, DOWN, buff=0.14, aligned_edge=LEFT)
        s34_group.align_to(s31_group, LEFT)

        self.play(Write(s34_group), run_time=1.2)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 35: Теорема 5.9 (Ахо — Ульман) + расшифровка двух случаев справа
        # =====================================================================
        thm_l1 = align_inline_row([
            Text("Теорема 5.9 (Ахо — Ульман).", font_size=14, color=YELLOW),
            Text("Пополненная КС-грамматика", font_size=14, color=WHITE),
            MathTex(r"G = (N, \Sigma, P, S')", font_size=17, color=BLUE_C),
            Text("является", font_size=14, color=WHITE),
        ], buff=0.06)

        thm_l2 = align_inline_row([
            MathTex(r"LR(", r"k", r")", font_size=17, color=WHITE),
            Text("-грамматикой тогда и только тогда, когда для любого активного префикса", font_size=14, color=WHITE),
            MathTex(r"\gamma", font_size=17, color=BLUE_C),
        ], buff=0.06)
        thm_l2[0][1].set_color(GREEN)

        thm_l3 = align_inline_row([
            Text("и любых двух различных", font_size=14, color=WHITE),
            MathTex(r"LR(", r"k", r")", font_size=17, color=WHITE),
            Text("-ситуаций", font_size=14, color=WHITE),
            make_lr_item("A", r"\beta", "", "u", font_size=17),
            Text("и", font_size=14, color=WHITE),
            make_lr_item("B", r"\beta_1", r"\beta_2", "v", font_size=17),
            Text(", допустимых для", font_size=14, color=WHITE),
            MathTex(r"\gamma,", font_size=17, color=BLUE_C),
        ], buff=0.05)
        thm_l3[1][1].set_color(GREEN)

        thm_l4 = align_inline_row([
            Text("выполняется условие:", font_size=14, color=WHITE),
            MathTex(r"u \notin \mathrm{EFF}_{", r"k", r"}(\beta_2 v).", font_size=17, color=GREEN),
        ], buff=0.07)

        thm59_group = VGroup(thm_l1, thm_l2, thm_l3, thm_l4).arrange(
            DOWN, aligned_edge=LEFT, buff=0.05
        )
        fit_w(thm59_group, left_w)
        thm59_group.next_to(s34_group, DOWN, buff=0.12, aligned_edge=LEFT)

        # Справа (нижняя карточка): 2 смысла условия u \notin EFF_k(\beta_2 v)
        tc_hdr = MathTex(r"u \notin \mathrm{EFF}_k(\beta_2 v):", font_size=16, color=GREEN)
        tc_c1 = align_inline_row([
            MathTex(r"\beta_2 \neq \varepsilon:", font_size=15, color=WHITE),
            Text("нет", font_size=13, color=BLUE_C),
            MathTex(r"\mathrm{shift}/\mathrm{reduce}", font_size=15, color=RED),
        ], buff=0.06)
        tc_c2 = align_inline_row([
            MathTex(r"\beta_2 = \varepsilon:", font_size=15, color=WHITE),
            MathTex(r"u \neq v", font_size=15, color=GREEN),
            Text("(нет", font_size=13, color=BLUE_C),
            MathTex(r"\mathrm{reduce}/\mathrm{reduce}", font_size=14, color=RED),
            Text(")", font_size=13, color=BLUE_C),
        ], buff=0.05)
        tc_inner = VGroup(tc_hdr, tc_c1, tc_c2).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        fit_w(tc_inner, vis_w - 0.24)
        tc_inner.move_to(np.array([vis_cx, -1.96, 0]))
        tc_box = SurroundingRectangle(tc_inner, color=BLUE_C, buff=0.12, stroke_width=1.5, stroke_opacity=0.65)
        card_thm = VGroup(tc_box, tc_inner)

        self.play(
            Write(thm59_group),
            Create(tc_box),
            Write(tc_inner),
            run_time=1.4
        )
        self.wait(1.2)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 36: Итоговый переход к построению управляющей таблицы
        # =====================================================================
        s36_final = Text(
            "Этого достаточно для того, чтобы переходить к построению управляющей таблицы.",
            font_size=15,
            color=BLUE_C
        )
        fit_w(s36_final, left_w)
        s36_final.next_to(thm59_group, DOWN, buff=0.14, aligned_edge=LEFT)

        self.play(Write(s36_final), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37: Всё исчезает
        # =====================================================================
        self.play(
            FadeOut(top_header),
            FadeOut(def_vp_group),
            FadeOut(def_item_group),
            FadeOut(s31_group),
            FadeOut(s32_bullet),
            FadeOut(s33_bullet),
            FadeOut(s34_group),
            FadeOut(thm59_group),
            FadeOut(s36_final),
            FadeOut(card_reduce),
            FadeOut(card_shift),
            FadeOut(card_thm),
            FadeOut(short_title),
            run_time=0.9
        )
        self.wait(0.5)
        self.next_slide()

if __name__ == "__main__":
    scene = FormalLanguages_13_04b()
    scene.render()
