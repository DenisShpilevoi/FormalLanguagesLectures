from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_13_03(Slide):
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

        def align_inline_row(items, buff=0.12):
            group = VGroup(*items)
            ref_y = get_baseline_y(items[0])
            for i in range(1, len(items)):
                prev_item = items[i - 1]
                curr_item = items[i]
                curr_buff = 0.04 if (
                    isinstance(curr_item, Text)
                    and curr_item.text.lstrip().startswith(("-", ":", ",", ";", ".", ")"))
                ) else buff
                curr_item.next_to(prev_item, RIGHT, buff=curr_buff)
                dy = ref_y - get_baseline_y(curr_item)
                curr_item.shift(UP * dy)
            return group

        def fit_w(mob, max_w):
            if mob.width > max_w:
                mob.scale_to_fit_width(max_w)
            return mob

        # =====================================================================
        # СЛАЙД 1: По центру появляется "Глава 7." / "Алгоритм LR(k)-разбора"
        # =====================================================================
        ch_line1 = Text("Глава 7.", font_size=44, color=BLUE_C)
        ch_line2 = align_inline_row([
            Text("Алгоритм", font_size=40, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=46, color=BLUE_C),
            Text("-разбора", font_size=40, color=BLUE_C),
        ], buff=0.14)
        ch_line2[1][1].set_color(GREEN)

        chapter_title = VGroup(ch_line1, ch_line2).arrange(DOWN, buff=0.25)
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
        # СЛАЙД 4: Сверху "Алгоритм LR(k)-разбора"
        # =====================================================================
        top_header = align_inline_row([
            Text("Алгоритм", font_size=28, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=32, color=WHITE),
            Text("-разбора", font_size=28, color=BLUE_C),
        ], buff=0.10)
        top_header[1][1].set_color(GREEN)
        top_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(top_header), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: Определение таблицы, управляющей LR(k)-разбором (Ахо — Ульман)
        # =====================================================================
        s5_l1 = align_inline_row([
            Text("Определение.", font_size=20, color=YELLOW),
            Text("Управляющая таблица", font_size=20, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=24, color=WHITE),
            Text("-разбора для пополненной", font_size=20, color=BLUE_C),
        ], buff=0.09)
        s5_l1[2][1].set_color(GREEN)

        s5_l2 = align_inline_row([
            Text("грамматики", font_size=20, color=BLUE_C),
            MathTex(r"G = (N, \Sigma, P, S')", font_size=23, color=WHITE),
            Text("задаётся множеством состояний", font_size=20, color=BLUE_C),
            MathTex(r"\mathcal{T} = \{T_0, \dots, T_m\}", font_size=23, color=YELLOW),
        ], buff=0.10)

        s5_l3 = align_inline_row([
            Text("(где", font_size=20, color=BLUE_C),
            MathTex(r"T_0", font_size=23, color=YELLOW),
            Text("— начальное состояние) и парой функций", font_size=20, color=BLUE_C),
            MathTex(r"(f,\ g):", font_size=23, color=WHITE),
        ], buff=0.10)

        slide5_group = VGroup(s5_l1, s5_l2, s5_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_w(slide5_group, 12.2)
        slide5_group.next_to(top_header, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(slide5_group), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Функция действия f и действие shift (перенос)
        # =====================================================================
        s6_hdr = align_inline_row([
            Text("1) Функция действия", font_size=20, color=YELLOW),
            MathTex(
                r"f : \mathcal{T} \times \Sigma^{\leq", r"k", r"} \longrightarrow "
                r"\{\mathrm{shift},\ \mathrm{reduce}\ i,\ \mathrm{accept},\ \mathrm{error}\}:",
                font_size=22,
                color=WHITE
            ),
        ], buff=0.10)
        s6_hdr[1][1].set_color(GREEN)
        fit_w(s6_hdr, 12.1)
        s6_hdr.next_to(slide5_group, DOWN, buff=0.26, aligned_edge=LEFT)

        s6_shift = align_inline_row([
            Text("·", font_size=20, color=WHITE),
            MathTex(r"\mathrm{shift}", font_size=23, color=WHITE),
            Text("(перенос очередного входного символа в стек);", font_size=19, color=BLUE_C),
        ], buff=0.10)
        s6_shift.next_to(s6_hdr, DOWN, buff=0.16, aligned_edge=LEFT)
        s6_shift.shift(RIGHT * 0.35)

        self.play(Write(s6_hdr), run_time=1.0)
        self.play(Write(s6_shift), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Действие reduce i (свёртка)
        # =====================================================================
        s7_reduce = align_inline_row([
            Text("·", font_size=20, color=WHITE),
            MathTex(r"\mathrm{reduce}\ i", font_size=23, color=WHITE),
            Text("(свёртка по", font_size=19, color=BLUE_C),
            MathTex(r"i", font_size=22, color=WHITE),
            Text("-му правилу", font_size=19, color=BLUE_C),
            MathTex(r"A \rightarrow \beta \in P", font_size=22, color=WHITE),
            Text(");", font_size=19, color=BLUE_C),
        ], buff=0.09)
        s7_reduce.next_to(s6_shift, DOWN, buff=0.14, aligned_edge=LEFT)

        self.play(Write(s7_reduce), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: Действия accept (допуск) и error (ошибка)
        # =====================================================================
        s8_accept = align_inline_row([
            Text("·", font_size=20, color=WHITE),
            MathTex(r"\mathrm{accept}", font_size=23, color=WHITE),
            Text("(допуск входного слова);", font_size=19, color=BLUE_C),
        ], buff=0.10)
        s8_accept.next_to(s7_reduce, DOWN, buff=0.14, aligned_edge=LEFT)

        s8_error = align_inline_row([
            Text("·", font_size=20, color=WHITE),
            MathTex(r"\mathrm{error}", font_size=23, color=WHITE),
            Text("(сообщение о синтаксической ошибке).", font_size=19, color=BLUE_C),
        ], buff=0.10)
        s8_error.next_to(s8_accept, DOWN, buff=0.14, aligned_edge=LEFT)

        self.play(Write(s8_accept), run_time=0.8)
        self.play(Write(s8_error), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: Функция перехода g
        # =====================================================================
        s9_l1 = align_inline_row([
            Text("2) Функция перехода", font_size=20, color=YELLOW),
            MathTex(r"g : \mathcal{T} \times \Gamma \longrightarrow \mathcal{T} \cup \{\mathrm{error}\},", font_size=22, color=WHITE),
            Text("где", font_size=19, color=BLUE_C),
            MathTex(r"\Gamma = N \cup \Sigma,", font_size=22, color=WHITE),
        ], buff=0.10)
        s9_l2 = Text(
            "определяет следующее состояние стека после переноса терминала или свёртки к нетерминалу.",
            font_size=18,
            color=BLUE_C
        )
        slide9_group = VGroup(s9_l1, s9_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.10)
        fit_w(slide9_group, 12.1)
        slide9_group.next_to(s8_error, DOWN, buff=0.22, aligned_edge=LEFT)
        slide9_group.align_to(slide5_group, LEFT)

        self.play(Write(slide9_group), run_time=1.1)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Порядок взаимодействия с функциями f и g
        # =====================================================================
        s10_l1 = align_inline_row([
            MathTex(r"LR(", r"k", r")", font_size=23, color=WHITE),
            Text("-алгоритм на каждом шаге сначала вычисляет действие по", font_size=18, color=WHITE),
            MathTex(r"f,", font_size=22, color=YELLOW),
            Text("а затем (при", font_size=18, color=WHITE),
            MathTex(r"\mathrm{shift}", font_size=21, color=BLUE_C),
        ], buff=0.09)
        s10_l1[0][1].set_color(GREEN)

        s10_l2 = align_inline_row([
            Text("или", font_size=18, color=WHITE),
            MathTex(r"\mathrm{reduce}", font_size=21, color=BLUE_C),
            Text(") обновляет состояние стека по", font_size=18, color=WHITE),
            MathTex(r"g.", font_size=22, color=YELLOW),
            Text("Осуществляется это работой с конфигурациями.", font_size=18, color=WHITE),
        ], buff=0.09)

        slide10_group = VGroup(s10_l1, s10_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.10)
        fit_w(slide10_group, 12.2)
        slide10_group.next_to(slide9_group, DOWN, buff=0.24, aligned_edge=LEFT)
        slide10_group.align_to(slide5_group, LEFT)

        self.play(Write(slide10_group), run_time=1.2)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Всё кроме верхнего заголовка и "ФЯиТ" затухает
        # =====================================================================
        self.play(
            FadeOut(slide5_group),
            FadeOut(s6_hdr),
            FadeOut(s6_shift),
            FadeOut(s7_reduce),
            FadeOut(s8_accept),
            FadeOut(s8_error),
            FadeOut(slide9_group),
            FadeOut(slide10_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: Схема работы LR(k)-алгоритма (по эскизу и в стиле 12-03)
        # =====================================================================
        right_col_x = 0.78
        max_right_w = 5.95
        v_opacity = 0.45

        def fit_right(mob):
            return fit_w(mob, max_right_w)

        # Общий размер: ширина блока входной строки == высота блока магазина
        stk_h = 0.58
        tape_w = stk_h
        stk_y = -0.58
        stk_baseline_y = stk_y - 0.09

        # --- 1. Управляющая таблица (ниже) с окном стека в верхней части ---
        tbl_left_x = -3.05
        tbl_right_x = 0.35
        tbl_x = (tbl_left_x + tbl_right_x) / 2.0  # -1.35
        tbl_top_y = -0.16
        tbl_bot_y = -1.82
        tbl_w = tbl_right_x - tbl_left_x  # 3.40
        tbl_h = tbl_top_y - tbl_bot_y  # 1.66
        tbl_y = (tbl_top_y + tbl_bot_y) / 2.0  # -0.99

        table_box = Rectangle(
            width=tbl_w,
            height=tbl_h,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([tbl_x, tbl_y, 0]))

        win_pad_x = 0.14
        win_left_x = tbl_left_x + win_pad_x  # -2.91
        win_right_x = tbl_right_x - win_pad_x  # 0.21
        stk_win_box = Rectangle(
            width=win_right_x - win_left_x,
            height=stk_h,
            color=BLUE_C,
            stroke_width=2.0
        ).move_to(np.array([tbl_x, stk_y, 0]))

        table_lbl = VGroup(
            Text("Управляющая", font_size=19, color=WHITE),
            Text("таблица", font_size=19, color=WHITE),
        ).arrange(DOWN, buff=0.07).move_to(
            np.array([tbl_x, (stk_y - stk_h / 2.0 + tbl_bot_y) / 2.0, 0])
        )

        # Слоты внутри окна стека (сгруппированы у правого края)
        x_s0 = -0.10  # правый край: T_top / T_new / опустившийся u_1 -> X_top
        x_s1 = -0.68  # X_top / T_{top-1}
        x_s2 = -1.30  # \dots / X_{top-1} / T_{top-1}
        x_s3 = -1.96  # \dots / X_{top-1}
        x_s4 = -2.56  # \dots при двойном сдвиге влево

        stk_tok_cache = {}

        def make_stk_tok(tex_str, x_pos, color=WHITE, font_size=17, opacity=1.0):
            key = (tex_str, font_size)
            if key not in stk_tok_cache:
                tpl = MathTex(tex_str, font_size=font_size)
                target_y = stk_baseline_y - get_baseline_y(tpl)
                stk_tok_cache[key] = (tpl, target_y)
            tpl, target_y = stk_tok_cache[key]
            mob = tpl.copy()
            mob.set_color(color).set_opacity(opacity)
            mob.move_to(np.array([x_pos, target_y, 0]))
            return mob

        stk_win_dots = make_stk_tok(r"\dots", x_s2, color=WHITE, font_size=17, opacity=v_opacity)
        stk_x_top = make_stk_tok(r"X_{\mathrm{top}}", x_s1, color=WHITE, font_size=17, opacity=1.0)
        stk_t_top = make_stk_tok(r"T_{\mathrm{top}}", x_s0, color=YELLOW, font_size=17, opacity=1.0)

        # --- 2. Горизонтальный стек (слева, на одном уровне с окном стека) ---
        stk_left_x = -6.55
        stk_right_x = -3.20

        stack_box = Rectangle(
            width=stk_right_x - stk_left_x,
            height=stk_h,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([(stk_left_x + stk_right_x) / 2.0, stk_y, 0]))

        stk_dno = make_stk_tok(r"\$", -6.28, color=WHITE, font_size=17, opacity=v_opacity)
        stk_ti1 = make_stk_tok(r"T_{i_1}", -5.78, color=YELLOW, font_size=17, opacity=v_opacity)
        stk_x1 = make_stk_tok(r"X_1", -5.20, color=WHITE, font_size=17, opacity=v_opacity)
        stk_ti2 = make_stk_tok(r"T_{i_2}", -4.62, color=YELLOW, font_size=17, opacity=v_opacity)
        stk_x2 = make_stk_tok(r"X_2", -4.04, color=WHITE, font_size=17, opacity=v_opacity)
        stk_dots_left = make_stk_tok(r"\dots", -3.52, color=WHITE, font_size=17, opacity=v_opacity)

        # --- 3. Вертикальная входная лента (ширина == stk_h, строго над правым краем стека) ---
        tape_x = x_s0  # -0.10
        tape_bot_y = 0.02
        tape_mid_y = 1.24
        tape_top_y = 2.66
        tape_h = tape_top_y - tape_bot_y

        tape_box = Rectangle(
            width=tape_w,
            height=tape_h,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([tape_x, (tape_bot_y + tape_top_y) / 2.0, 0]))

        tape_div = Line(
            np.array([tape_x - tape_w / 2.0, tape_mid_y, 0]),
            np.array([tape_x + tape_w / 2.0, tape_mid_y, 0]),
            color=BLUE_C,
            stroke_width=2.5
        )

        y_u1 = 0.24
        y_u_dots = 0.63
        y_uk = 1.02
        y_ukp1 = 1.46
        y_u_dots_top = 1.80
        y_um1 = 2.13
        y_ulast = 2.45

        v_tok_cache = {}

        def make_v_tok(tex_str, y_pos, color=WHITE, font_size=17, opacity=1.0):
            key = (tex_str, font_size)
            if key not in v_tok_cache:
                tpl = MathTex(tex_str, font_size=font_size)
                if tpl.width > tape_w - 0.08:
                    tpl.scale_to_fit_width(tape_w - 0.08)
                v_tok_cache[key] = tpl
            mob = v_tok_cache[key].copy()
            mob.set_color(color).set_opacity(opacity)
            mob.move_to(np.array([tape_x, y_pos, 0]))
            return mob

        tok_u1 = make_v_tok(r"u_1", y_u1, color=GREEN, font_size=18)
        tok_u_dots = make_v_tok(r"\vdots", y_u_dots, color=GREEN, font_size=18)
        tok_uk = make_v_tok(r"u_k", y_uk, color=GREEN, font_size=18)

        tok_ukp1 = make_v_tok(r"u_{k+1}", y_ukp1, color=WHITE, font_size=14)
        tok_u_dots_top = make_v_tok(r"\vdots", y_u_dots_top, color=WHITE, font_size=15)
        tok_um1 = make_v_tok(r"u_{|u|-1}", y_um1, color=WHITE, font_size=14)
        tok_ulast = make_v_tok(r"u_{|u|}", y_ulast, color=WHITE, font_size=14)

        # Подпись k-lookahead и две прямые линии к границам сегмента [u_1 .. u_k]
        la_lbl = align_inline_row([
            MathTex(r"k", font_size=22, color=GREEN),
            Text("-lookahead", font_size=18, color=WHITE),
        ], buff=0.03)
        la_lbl.move_to(np.array([-1.98, y_u_dots, 0]))

        la_apex = np.array([la_lbl.get_right()[0] + 0.10, y_u_dots, 0])
        la_line_top = Line(
            la_apex,
            np.array([tape_x - tape_w / 2.0, tape_mid_y, 0]),
            color=WHITE,
            stroke_width=2.0
        )
        la_line_bot = Line(
            la_apex,
            np.array([tape_x - tape_w / 2.0, tape_bot_y, 0]),
            color=WHITE,
            stroke_width=2.0
        )

        # --- 4. Выходная лента \pi (снизу) и стрелка от таблицы ---
        pi_left_x = -3.35
        pi_right_x = 0.35
        pi_x = (pi_left_x + pi_right_x) / 2.0
        pi_y = -2.64
        pi_w = pi_right_x - pi_left_x
        pi_h = 0.56
        pi_div_x = tbl_x  # -1.35 — строго под центром таблицы
        pi_baseline_y = pi_y - 0.09

        pi_box = Rectangle(
            width=pi_w,
            height=pi_h,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([pi_x, pi_y, 0]))

        pi_div = Line(
            np.array([pi_div_x, pi_y - pi_h / 2.0, 0]),
            np.array([pi_div_x, pi_y + pi_h / 2.0, 0]),
            color=BLUE_C,
            stroke_width=2.5
        )

        arr_table_to_pi = Arrow(
            np.array([pi_div_x, tbl_bot_y, 0]),
            np.array([pi_div_x, pi_y + pi_h / 2.0, 0]),
            color=WHITE,
            stroke_width=2.2,
            tip_length=0.16,
            max_tip_length_to_length_ratio=10,
            buff=0.04
        )

        pi_tok_cache = {}

        def make_pi_tok(tex_str, x_pos, color=WHITE, opacity=v_opacity):
            if tex_str not in pi_tok_cache:
                tpl = MathTex(tex_str, font_size=19)
                target_y = pi_baseline_y - get_baseline_y(tpl)
                pi_tok_cache[tex_str] = (tpl, target_y)
            tpl, target_y = pi_tok_cache[tex_str]
            mob = tpl.copy()
            mob.set_color(color).set_opacity(opacity)
            mob.move_to(np.array([x_pos, target_y, 0]))
            return mob

        x_pi1 = -2.98
        x_pi_dots = -2.42
        x_pi_out = -2.18
        x_pi_last = -1.78
        x_pi_new = -0.88

        tok_pi1 = make_pi_tok(r"\pi_1", x_pi1, color=WHITE, opacity=v_opacity)
        tok_pi_dots = make_pi_tok(r"\dots", x_pi_dots, color=WHITE, opacity=v_opacity)
        tok_pi_last = make_pi_tok(r"\pi_{\mathrm{last}}", x_pi_last, color=WHITE, opacity=v_opacity)

        diagram_shapes = VGroup(
            tape_box, tape_div,
            la_line_top, la_line_bot,
            stack_box,
            table_box, stk_win_box,
            pi_box, pi_div,
            arr_table_to_pi
        )
        diagram_static_texts = VGroup(
            tok_u_dots, tok_u_dots_top, tok_um1, tok_ulast,
            la_lbl,
            stk_dno, stk_ti1, stk_x1, stk_ti2, stk_x2, stk_dots_left,
            table_lbl,
            tok_pi1, tok_pi_dots
        )

        # Текст в правой части экрана
        s12_right_text = Text(
            "Алгоритм, обращаясь к функциям f и g\n"
            "управляющей таблицы, принимает решение\n"
            "о том, что сейчас сделать:",
            font_size=18,
            color=BLUE_C,
            line_spacing=0.9
        )
        fit_right(s12_right_text)
        s12_right_text.move_to(np.array([right_col_x, 2.25, 0]), aligned_edge=UL)

        self.play(
            Create(diagram_shapes),
            Write(diagram_static_texts),
            Write(tok_u1),
            Write(tok_uk),
            Write(tok_ukp1),
            Write(stk_win_dots),
            Write(stk_x_top),
            Write(stk_t_top),
            Write(tok_pi_last),
            Write(s12_right_text),
            run_time=1.5
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: Действие shift (перенос) — 3 цикла с последовательным
        #           спуском u_1 -> X_top и последующим добавлением T_new -> T_top
        # =====================================================================
        s13_b1_l1 = align_inline_row([
            Text("· выполнить перенос", font_size=18, color=WHITE),
            MathTex(r"(\mathrm{shift}):", font_size=21, color=WHITE),
        ], buff=0.08)
        s13_b1_l2 = align_inline_row([
            Text("  считать", font_size=17, color=BLUE_C),
            MathTex(r"u_1", font_size=20, color=GREEN),
            Text("в стек и положить", font_size=17, color=BLUE_C),
            MathTex(r"T_{\mathrm{new}} = g(T_{\mathrm{top}}, u_1)", font_size=20, color=YELLOW),
        ], buff=0.08)

        s13_bullet1 = VGroup(s13_b1_l1, s13_b1_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.10
        )
        fit_right(s13_bullet1)
        s13_bullet1.next_to(s12_right_text, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(s13_bullet1), run_time=0.9)

        hint_x = -4.90
        hint_y = 0.85

        shift_f_tpl = MathTex(
            r"f(T_{\mathrm{top}},\, u_1 \dots u_k) = \mathrm{shift}",
            font_size=17,
            color=RED
        ).move_to(np.array([hint_x, hint_y, 0]))
        shift_g_tpl = MathTex(
            r"T_{\mathrm{new}} = g(T_{\mathrm{top}-1},\, X_{\mathrm{top}})",
            font_size=17,
            color=RED
        ).next_to(shift_f_tpl, DOWN, buff=0.14)

        for _ in range(3):
            # 1. Вызов функции действия f(T_top, u_1 ... u_k) = shift
            shift_f_lbl = shift_f_tpl.copy()

            self.play(
                tok_u1.animate.set_color(RED),
                stk_t_top.animate.set_color(RED),
                Write(shift_f_lbl),
                run_time=0.50
            )
            self.wait(0.25)

            # 2. Спуск u_1 в стек (с превращением в X_top) + съезд содержимого на 1 влево
            #    (X_top -> X_{top-1}, T_top -> T_{top-1}) + сдвиг входной ленты вниз
            tok_u1_in = make_v_tok(r"u_1", y_u1 + 0.28, color=GREEN, font_size=18, opacity=0.0)
            tok_ukp1_in = make_v_tok(r"u_{k+1}", y_ukp1 + 0.24, color=WHITE, font_size=14, opacity=0.0)
            self.add(tok_u1_in, tok_ukp1_in)

            target_u1 = make_v_tok(r"u_1", y_u1, color=GREEN, font_size=18, opacity=1.0)
            target_uk_out = make_v_tok(r"u_k", y_uk - 0.28, color=GREEN, font_size=18, opacity=0.0)
            target_uk = make_v_tok(r"u_k", y_uk, color=GREEN, font_size=18, opacity=1.0)
            target_ukp1 = make_v_tok(r"u_{k+1}", y_ukp1, color=WHITE, font_size=14, opacity=1.0)

            stk_x_dropped = make_stk_tok(r"X_{\mathrm{top}}", x_s0, color=RED, font_size=17, opacity=1.0)
            stk_tm1 = make_stk_tok(r"T_{\mathrm{top}-1}", x_s1, color=YELLOW, font_size=14, opacity=v_opacity)
            stk_xm1 = make_stk_tok(r"X_{\mathrm{top}-1}", x_s2, color=WHITE, font_size=14, opacity=v_opacity)
            stk_dots_s3 = make_stk_tok(r"\dots", x_s3, color=WHITE, font_size=17, opacity=v_opacity)

            self.play(
                ReplacementTransform(tok_u1, stk_x_dropped),
                ReplacementTransform(tok_u1_in, target_u1),
                ReplacementTransform(tok_uk, target_uk_out),
                ReplacementTransform(tok_ukp1, target_uk),
                ReplacementTransform(tok_ukp1_in, target_ukp1),
                ReplacementTransform(stk_t_top, stk_tm1),
                ReplacementTransform(stk_x_top, stk_xm1),
                ReplacementTransform(stk_win_dots, stk_dots_s3),
                run_time=0.80
            )
            self.remove(target_uk_out)
            self.wait(0.30)

            # 3. Повторный съезд всего на 1 позицию влево и появление T_new = g(T_{top-1}, X_top)
            shift_g_lbl = shift_g_tpl.copy()

            stk_x_at_s1 = make_stk_tok(r"X_{\mathrm{top}}", x_s1, color=WHITE, font_size=17, opacity=1.0)
            stk_tm1_at_s2 = make_stk_tok(r"T_{\mathrm{top}-1}", x_s2, color=YELLOW, font_size=14, opacity=v_opacity)
            stk_xm1_at_s3 = make_stk_tok(r"X_{\mathrm{top}-1}", x_s3, color=WHITE, font_size=14, opacity=v_opacity)
            stk_dots_at_s4 = make_stk_tok(r"\dots", x_s4, color=WHITE, font_size=17, opacity=v_opacity)
            stk_t_new = make_stk_tok(r"T_{\mathrm{new}}", x_s0, color=RED, font_size=17, opacity=1.0)

            self.play(
                Write(shift_g_lbl),
                ReplacementTransform(stk_x_dropped, stk_x_at_s1),
                ReplacementTransform(stk_tm1, stk_tm1_at_s2),
                ReplacementTransform(stk_xm1, stk_xm1_at_s3),
                ReplacementTransform(stk_dots_s3, stk_dots_at_s4),
                Write(stk_t_new),
                run_time=0.75
            )
            self.wait(0.30)

            # 4. Превращение T_new -> T_top и возврат левой части окна к \dots
            restored_t_top = make_stk_tok(r"T_{\mathrm{top}}", x_s0, color=YELLOW, font_size=17, opacity=1.0)
            restored_dots = make_stk_tok(r"\dots", x_s2, color=WHITE, font_size=17, opacity=v_opacity)

            self.play(
                ReplacementTransform(stk_t_new, restored_t_top),
                FadeOut(stk_xm1_at_s3, shift=LEFT * 0.18),
                FadeOut(stk_tm1_at_s2, shift=LEFT * 0.18),
                ReplacementTransform(stk_dots_at_s4, restored_dots),
                FadeOut(shift_f_lbl),
                FadeOut(shift_g_lbl),
                run_time=0.65
            )

            tok_u1 = target_u1
            tok_uk = target_uk
            tok_ukp1 = target_ukp1
            stk_win_dots = restored_dots
            stk_x_top = stk_x_at_s1
            stk_t_top = restored_t_top
            self.wait(0.20)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 14: Действие reduce i (свёртка) — 3 цикла:
        #           X_top -> Y_m и появление T_{top-m} Y_1 -> подсветка основы ->
        #           схлопывание в A на месте Y_1 -> T_new и запись i -> \pi_last
        # =====================================================================
        s14_b2_l1 = align_inline_row([
            Text("· выполнить свёртку", font_size=18, color=WHITE),
            MathTex(r"(\mathrm{reduce}\ i)", font_size=21, color=WHITE),
            Text("по правилу", font_size=18, color=WHITE),
        ], buff=0.08)
        s14_b2_l2 = align_inline_row([
            MathTex(r"A \rightarrow Y_1 \dots Y_m:", font_size=20, color=WHITE),
            Text("снять", font_size=17, color=BLUE_C),
            MathTex(r"2m", font_size=20, color=WHITE),
            Text("символов со стека,", font_size=17, color=BLUE_C),
        ], buff=0.08)
        s14_b2_l3 = align_inline_row([
            Text("  положить", font_size=17, color=BLUE_C),
            MathTex(r"A", font_size=20, color=WHITE),
            Text("и", font_size=17, color=BLUE_C),
            MathTex(r"T_{\mathrm{new}} = g(T_{\mathrm{top}-m}, A),", font_size=19, color=YELLOW),
            Text("записать", font_size=17, color=BLUE_C),
            MathTex(r"i", font_size=20, color=WHITE),
            Text("в", font_size=17, color=BLUE_C),
            MathTex(r"\pi", font_size=20, color=WHITE),
        ], buff=0.07)
        s14_b2_l2.shift(RIGHT * 0.18)

        s14_bullet2 = VGroup(s14_b2_l1, s14_b2_l2, s14_b2_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.09
        )
        fit_right(s14_bullet2)
        s14_bullet2.next_to(s13_bullet1, DOWN, buff=0.26, aligned_edge=LEFT)

        self.play(Write(s14_bullet2), run_time=1.0)

        x_tbase = -2.48
        x_y1 = -1.86
        x_tnew_tmp = -1.26

        red_f_tpl = MathTex(
            r"f(T_{\mathrm{top}},\, u_1 \dots u_k) = \mathrm{reduce}\ i",
            font_size=17,
            color=RED
        ).move_to(np.array([hint_x, hint_y + 0.22, 0]))
        red_rule_tpl = MathTex(
            r"(i)\ A \rightarrow Y_1 \dots Y_m",
            font_size=17,
            color=RED
        ).next_to(red_f_tpl, DOWN, buff=0.12)
        red_g_tpl = MathTex(
            r"T_{\mathrm{new}} = g(T_{\mathrm{top}-m},\, A)",
            font_size=17,
            color=RED
        ).next_to(red_rule_tpl, DOWN, buff=0.12)

        for _ in range(3):
            # 1. X_top -> Y_m, а слева от "\dots" в обычных цветах появляются T_{top-m} и Y_1
            exp_t_base = make_stk_tok(r"T_{\mathrm{top}-m}", x_tbase, color=YELLOW, font_size=15, opacity=1.0)
            exp_y1 = make_stk_tok(r"Y_1", x_y1, color=WHITE, font_size=17, opacity=1.0)
            exp_ym = make_stk_tok(r"Y_m", x_s1, color=WHITE, font_size=17, opacity=1.0)

            self.play(
                ReplacementTransform(stk_x_top, exp_ym),
                FadeIn(exp_t_base, shift=RIGHT * 0.12),
                FadeIn(exp_y1, shift=RIGHT * 0.12),
                run_time=0.70
            )
            self.wait(0.30)

            # 2. Появляется сообщение о свёртке, параллельно "Y_1 ... Y_m T_top" краснеют
            red_f_lbl = red_f_tpl.copy()
            red_rule_lbl = red_rule_tpl.copy()

            self.play(
                Write(red_f_lbl),
                Write(red_rule_lbl),
                exp_y1.animate.set_color(RED),
                stk_win_dots.animate.set_color(RED).set_opacity(1.0),
                exp_ym.animate.set_color(RED),
                stk_t_top.animate.set_color(RED),
                run_time=0.75
            )
            self.wait(0.35)

            # 3. "Y_1 ... Y_m T_top" схлопываются в "A" на месте Y_1
            new_A_mob = make_stk_tok(r"A", x_y1, color=RED, font_size=17, opacity=1.0)

            self.remove(exp_y1, stk_win_dots, exp_ym, stk_t_top)
            handle_group = VGroup(exp_y1, stk_win_dots, exp_ym, stk_t_top)
            self.add(handle_group)

            self.play(
                ReplacementTransform(handle_group, new_A_mob),
                run_time=0.80
            )
            self.wait(0.30)

            # 4. После A появляется T_new = g(T_{top-m}, A), а в выходной строке появляется "i"
            red_g_lbl = red_g_tpl.copy()
            new_T_mob = make_stk_tok(r"T_{\mathrm{new}}", x_tnew_tmp, color=RED, font_size=17, opacity=1.0)

            target_pi_last_m1 = make_pi_tok(r"\pi_{\mathrm{last}-1}", x_pi_last, color=WHITE, opacity=v_opacity)
            tok_pi_i = make_pi_tok(r"i", x_pi_new, color=RED, opacity=1.0)

            self.play(
                Write(red_g_lbl),
                exp_t_base.animate.set_color(RED),
                Write(new_T_mob),
                ReplacementTransform(tok_pi_last, target_pi_last_m1),
                Write(tok_pi_i),
                run_time=0.80
            )
            self.wait(0.35)

            # 5. "i" сдвигается влево и превращается в \pi_last;
            #    (T_{top-m}, A, T_new) съезжают к правому краю как (\dots, X_top, T_top)
            target_pi_out = make_pi_tok(r"\pi_{\mathrm{last}-1}", x_pi_out, color=WHITE, opacity=0.0)
            target_pi_final = make_pi_tok(r"\pi_{\mathrm{last}}", x_pi_last, color=WHITE, opacity=v_opacity)

            restored_dots = make_stk_tok(r"\dots", x_s2, color=WHITE, font_size=17, opacity=v_opacity)
            restored_x_top = make_stk_tok(r"X_{\mathrm{top}}", x_s1, color=WHITE, font_size=17, opacity=1.0)
            restored_t_top = make_stk_tok(r"T_{\mathrm{top}}", x_s0, color=YELLOW, font_size=17, opacity=1.0)

            self.play(
                ReplacementTransform(target_pi_last_m1, target_pi_out),
                ReplacementTransform(tok_pi_i, target_pi_final),
                ReplacementTransform(exp_t_base, restored_dots),
                ReplacementTransform(new_A_mob, restored_x_top),
                ReplacementTransform(new_T_mob, restored_t_top),
                FadeOut(red_f_lbl),
                FadeOut(red_rule_lbl),
                FadeOut(red_g_lbl),
                run_time=0.75
            )
            self.remove(target_pi_out)

            stk_win_dots = restored_dots
            stk_x_top = restored_x_top
            stk_t_top = restored_t_top
            tok_pi_last = target_pi_final
            self.wait(0.20)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: Действие accept (допустить слово \omega)
        # =====================================================================
        s15_bullet3 = align_inline_row([
            Text("· допустить слово", font_size=18, color=WHITE),
            MathTex(r"\omega\ (\mathrm{accept})", font_size=21, color=WHITE),
        ], buff=0.09)
        s15_bullet3.next_to(s14_bullet2, DOWN, buff=0.26, aligned_edge=LEFT)

        self.play(Write(s15_bullet3), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: Действие error (сообщить об ошибке)
        # =====================================================================
        s16_bullet4 = align_inline_row([
            Text("· сообщить об ошибке", font_size=18, color=WHITE),
            MathTex(r"(\mathrm{error})", font_size=21, color=WHITE),
        ], buff=0.09)
        s16_bullet4.next_to(s15_bullet3, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(s16_bullet4), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Весь текст справа исчезает (схема остаётся)
        # =====================================================================
        self.play(
            FadeOut(s12_right_text),
            FadeOut(s13_bullet1),
            FadeOut(s14_bullet2),
            FadeOut(s15_bullet3),
            FadeOut(s16_bullet4),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 18: Определение конфигурации LR(k)-алгоритма
        # =====================================================================
        cfg_top_y = 2.15

        s18_l1 = align_inline_row([
            Text("Опр.", font_size=18, color=YELLOW),
            Text("Конфигурация", font_size=18, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=21, color=WHITE),
            Text("-алгоритма — тройка", font_size=18, color=BLUE_C),
        ], buff=0.08)
        s18_l1[2][1].set_color(GREEN)

        s18_l2 = align_inline_row([
            MathTex(r"\langle \$ T_0 X_1 T_{i_1} \dots X_m T_{i_m},\ x,\ \pi \rangle,", font_size=21, color=WHITE),
            Text("где:", font_size=18, color=BLUE_C),
        ], buff=0.08)

        s18_header = VGroup(s18_l1, s18_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        fit_right(s18_header)
        s18_header.move_to(np.array([right_col_x, cfg_top_y, 0]), aligned_edge=UL)

        self.play(Write(s18_header), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: Пояснение для стека
        # =====================================================================
        s19_l1 = align_inline_row([
            Text("·", font_size=18, color=WHITE),
            MathTex(r"\$ T_0 X_1 T_{i_1} \dots X_m T_{i_m} \in \$ \mathcal{T} (\Gamma \mathcal{T})^*", font_size=20, color=WHITE),
        ], buff=0.08)
        s19_l2 = align_inline_row([
            Text("  — магазин (справа на вершине —", font_size=17, color=BLUE_C),
            MathTex(r"T_{i_m}", font_size=20, color=YELLOW),
            Text(");", font_size=17, color=BLUE_C),
        ], buff=0.08)
        s19_item = VGroup(s19_l1, s19_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        fit_right(s19_item)
        s19_item.next_to(s18_header, DOWN, buff=0.24, aligned_edge=LEFT)

        self.play(Write(s19_item), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: Пояснение для x
        # =====================================================================
        s20_item = align_inline_row([
            Text("·", font_size=18, color=WHITE),
            MathTex(r"x \in \Sigma^*", font_size=21, color=WHITE),
            Text("— несчитанная часть входного слова;", font_size=17, color=BLUE_C),
        ], buff=0.08)
        fit_right(s20_item)
        s20_item.next_to(s19_item, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(s20_item), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Пояснение для \pi
        # =====================================================================
        s21_item = align_inline_row([
            Text("·", font_size=18, color=WHITE),
            MathTex(r"\pi \in P^*", font_size=21, color=WHITE),
            Text("— обращённый правый вывод.", font_size=17, color=BLUE_C),
        ], buff=0.08)
        fit_right(s21_item)
        s21_item.next_to(s20_item, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(s21_item), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 22: Конфигурация, изображённая на рисунке
        # =====================================================================
        s22_l1 = Text(
            "На рисунке изображена конфигурация:",
            font_size=18,
            color=BLUE_C
        )
        s22_l2 = MathTex(
            r"\langle \$ T_{i_1} X_1 \dots X_{\mathrm{top}} T_{\mathrm{top}},\ "
            r"u_1 \dots u_k \dots u_{|u|},\ \pi_1 \dots \pi_{\mathrm{last}} \rangle",
            font_size=20,
            color=WHITE
        )
        slide22_group = VGroup(s22_l1, s22_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_right(slide22_group)
        slide22_group.next_to(s21_item, DOWN, buff=0.30, aligned_edge=LEFT)

        self.play(Write(slide22_group), run_time=1.1)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 23: Всё начиная с "Опр. Конфигурация..." исчезает
        # =====================================================================
        self.play(
            FadeOut(s18_header),
            FadeOut(s19_item),
            FadeOut(s20_item),
            FadeOut(s21_item),
            FadeOut(slide22_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 24: Отношение перехода \vdash на конфигурациях — шаг (1) shift
        # =====================================================================
        s24_h1 = align_inline_row([
            MathTex(r"\vdash", font_size=21, color=WHITE),
            Text("— отношение перехода на конфигурациях:", font_size=17, color=BLUE_C),
        ], buff=0.08)
        s24_quant = MathTex(
            r"\forall \langle \gamma T,\ x,\ \pi \rangle,\quad u = \mathrm{FIRST}_{", r"k", r"}(x) :",
            font_size=20,
            color=WHITE
        )
        s24_quant[1].set_color(GREEN)

        s24_r1_l1 = align_inline_row([
            MathTex(r"(1)\ \langle \gamma T,\ a x',\ \pi \rangle \vdash \langle \gamma T a T',\ x',\ \pi \rangle,", font_size=19, color=WHITE),
        ], buff=0.08)
        s24_r1_l2 = align_inline_row([
            Text("если", font_size=16, color=BLUE_C),
            MathTex(r"f(T, u) = \mathrm{shift}", font_size=19, color=WHITE),
            Text("и", font_size=16, color=BLUE_C),
            MathTex(r"g(T, a) = T'", font_size=19, color=YELLOW),
            Text("(", font_size=16, color=BLUE_C),
            MathTex(r"a \in \Sigma", font_size=19, color=WHITE),
            Text(");", font_size=16, color=BLUE_C),
        ], buff=0.08)
        s24_r1_l2.shift(RIGHT * 0.25)

        s24_part1 = VGroup(s24_h1, s24_quant, s24_r1_l1, s24_r1_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        fit_right(s24_part1)
        s24_part1.move_to(np.array([right_col_x, 2.35, 0]), aligned_edge=UL)

        self.play(Write(s24_part1), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 25: Шаг (2) reduce i
        # =====================================================================
        s25_r2_l1 = MathTex(
            r"(2)\ \langle \gamma' T' Y_1 T_{j_1} \dots Y_r T_{j_r},\ x,\ \pi \rangle \vdash "
            r"\langle \gamma' T' A T'',\ x,\ \pi i \rangle,",
            font_size=19,
            color=WHITE
        )
        s25_r2_l2 = align_inline_row([
            Text("если", font_size=16, color=BLUE_C),
            MathTex(r"f(T_{j_r}, u) = \mathrm{reduce}\ i,", font_size=19, color=WHITE),
            Text("правило", font_size=16, color=BLUE_C),
            MathTex(r"(i)\ A \rightarrow Y_1 \dots Y_r", font_size=19, color=WHITE),
        ], buff=0.08)
        s25_r2_l3 = align_inline_row([
            Text("и", font_size=16, color=BLUE_C),
            MathTex(r"g(T', A) = T''", font_size=19, color=YELLOW),
            Text("(при", font_size=16, color=BLUE_C),
            MathTex(r"r = 0:\ T' = T", font_size=19, color=WHITE),
            Text(").", font_size=16, color=BLUE_C),
        ], buff=0.08)
        s25_r2_l2.shift(RIGHT * 0.25)
        s25_r2_l3.shift(RIGHT * 0.25)

        s25_group = VGroup(s25_r2_l1, s25_r2_l2, s25_r2_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.10
        )
        fit_right(s25_group)
        s25_group.next_to(s24_part1, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(s25_group), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 26: Стартовая, допускающая и ошибочная конфигурации
        # =====================================================================
        s26_b1 = align_inline_row([
            Text("·", font_size=16, color=WHITE),
            MathTex(r"\langle \$ T_0,\ \omega,\ \varepsilon \rangle", font_size=19, color=WHITE),
            Text("— стартовая конфигурация;", font_size=16, color=BLUE_C),
        ], buff=0.08)

        s26_b2 = align_inline_row([
            Text("·", font_size=16, color=WHITE),
            MathTex(r"\langle \$ T_0 S T_f,\ \varepsilon,\ \pi \rangle", font_size=19, color=WHITE),
            Text("с", font_size=16, color=BLUE_C),
            MathTex(r"f(T_f, \varepsilon) = \mathrm{accept}", font_size=19, color=WHITE),
            Text("— допуск;", font_size=16, color=BLUE_C),
        ], buff=0.08)

        s26_b3 = align_inline_row([
            Text("· если", font_size=16, color=BLUE_C),
            MathTex(r"f(T, u) = \mathrm{error}", font_size=19, color=WHITE),
            Text("или", font_size=16, color=BLUE_C),
            MathTex(r"g = \mathrm{error}", font_size=19, color=WHITE),
            Text("— ошибка разбора.", font_size=16, color=RED),
        ], buff=0.08)

        s26_crit_l1 = align_inline_row([
            Text("Для", font_size=16, color=WHITE),
            MathTex(r"LR(", r"k", r")", font_size=19, color=WHITE),
            Text("-грамматик:", font_size=16, color=WHITE),
        ], buff=0.08)
        s26_crit_l1[1][1].set_color(GREEN)

        s26_crit_l2 = align_inline_row([
            MathTex(
                r"S \vdash_r^{\pi^R} \omega \iff \langle \$ T_0,\ \omega,\ \varepsilon \rangle \vdash^* "
                r"\langle \$ T_0 S T_f,\ \varepsilon,\ \pi \rangle,",
                font_size=19,
                color=WHITE
            ),
            MathTex(r"f(T_f, \varepsilon) = \mathrm{accept}.", font_size=19, color=GREEN),
        ], buff=0.10)

        s26_group = VGroup(s26_b1, s26_b2, s26_b3, s26_crit_l1, s26_crit_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.11
        )
        fit_right(s26_group)
        s26_group.next_to(s25_group, DOWN, buff=0.24, aligned_edge=LEFT)

        self.play(Write(s26_b1), Write(s26_b2), Write(s26_b3), run_time=1.2)
        self.play(Write(s26_crit_l1), Write(s26_crit_l2), run_time=1.1)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 27: Все строчки справа и верхний заголовок исчезают
        # =====================================================================
        self.play(
            FadeOut(s24_part1),
            FadeOut(s25_group),
            FadeOut(s26_group),
            FadeOut(top_header),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 28: Заголовок, грамматика G, слово \omega = abaabb,
        #           разворачивание LR(1)-таблицы (Ахо — Ульман) и старт разбора
        # =====================================================================
        ex_header = align_inline_row([
            Text("Пример работы", font_size=22, color=BLUE_C),
            MathTex(r"LR(1)", font_size=25, color=WHITE),
            Text("-парсера на грамматике", font_size=22, color=BLUE_C),
            MathTex(r"G", font_size=25, color=WHITE),
        ], buff=0.09)
        ex_header.move_to(np.array([-6.55, 3.50, 0]), aligned_edge=LEFT)

        # Правила грамматики и текущее слово (слева сверху под заголовком)
        ex_rule0_mob = MathTex(r"(0)\ S' \rightarrow S", font_size=31, color=BLUE_C)
        ex_rule1_mob = MathTex(r"(1)\ S \rightarrow SaSb", font_size=31, color=BLUE_C)
        ex_rule2_mob = MathTex(r"(2)\ S \rightarrow \varepsilon", font_size=31, color=BLUE_C)
        ex_omega_mob = MathTex(r"\omega = abaabb", font_size=31, color=WHITE)
        ex_grammar_info = VGroup(
            ex_rule0_mob, ex_rule1_mob, ex_rule2_mob, ex_omega_mob
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.26)
        ex_grammar_info.move_to(np.array([-6.55, 3.06, 0]), aligned_edge=UL)

        # --- Геометрия обновлённой схемы LR(1)-парсера ---
        ex_stk_h = 0.44
        ex_stk_y = 0.48
        ex_stk_baseline_y = ex_stk_y - 0.06
        ex_stk_right_x = -3.45
        stk_step_dx = 0.235
        stk_pad_x = 0.14

        ex_tbl_left = -3.35
        ex_tbl_right = 0.55
        ex_tbl_x = (ex_tbl_left + ex_tbl_right) / 2.0  # -1.40
        ex_tbl_top = 0.78
        ex_tbl_bot = -2.26
        ex_tbl_w = ex_tbl_right - ex_tbl_left  # 3.90
        ex_tbl_h = ex_tbl_top - ex_tbl_bot  # 3.04
        ex_tbl_y = (ex_tbl_top + ex_tbl_bot) / 2.0  # -0.74

        ex_win_left = -3.23
        ex_win_right = 0.43
        ex_win_w = ex_win_right - ex_win_left  # 3.66
        ex_win_x = (ex_win_left + ex_win_right) / 2.0  # -1.40

        ex_table_box = Rectangle(
            width=ex_tbl_w,
            height=ex_tbl_h,
            color=BLUE_C,
            stroke_width=2.5,
            z_index=2
        ).move_to(np.array([ex_tbl_x, ex_tbl_y, 0]))
        table_box.set_z_index(2)

        ex_stk_win_box = Rectangle(
            width=ex_win_w,
            height=ex_stk_h,
            color=BLUE_C,
            stroke_width=2.0,
            z_index=3
        ).move_to(np.array([ex_win_x, ex_stk_y, 0]))
        stk_win_box.set_z_index(3)

        # --- Сетка управляющей LR(1)-таблицы (10 строк x 7 столбцов) внутри table_box ---
        lr_grid_left = ex_win_left
        lr_grid_right = ex_win_right
        lr_grid_top = 0.16
        lr_grid_bot = -2.18
        lr_grid_w = lr_grid_right - lr_grid_left  # 3.66
        lr_grid_h = lr_grid_top - lr_grid_bot  # 2.34

        lr_num_rows = 10  # 0: f/g, 1: a,b,eps|a,b,S, 2..9: T_0..T_7
        lr_num_cols = 7  # 0: состояние, 1..3: f(a,b,eps), 4..6: g(a,b,S)
        lr_col_widths = [0.48, 0.53, 0.53, 0.53, 0.53, 0.53, 0.53]
        lr_row_h = lr_grid_h / lr_num_rows  # 0.234

        lr_col_edges_x = [lr_grid_left]
        for cw in lr_col_widths:
            lr_col_edges_x.append(lr_col_edges_x[-1] + cw)
        lr_col_centers_x = [
            0.5 * (lr_col_edges_x[c] + lr_col_edges_x[c + 1])
            for c in range(lr_num_cols)
        ]
        lr_row_centers_y = [
            lr_grid_top - (r + 0.5) * lr_row_h
            for r in range(lr_num_rows)
        ]

        # Палитра таблицы (как в 12-03 / 12-04)
        DARKEST_BLUE = "#051124"
        LIGHT_HDR_BLUE = "#143A66"
        DARK_CELL_GREY = "#161616"
        INTER_CELL_GREY = "#2C2C2C"
        ERROR_CELL_RED = "#7A1C1C"

        # 3 статичных прямоугольника фонов заголовков вместо 70 отдельных ячеек
        lr_data_w = lr_col_edges_x[7] - lr_col_edges_x[1]
        lr_data_cx = 0.5 * (lr_col_edges_x[1] + lr_col_edges_x[7])

        lr_bgs_group = VGroup(
            Rectangle(
                width=lr_col_widths[0], height=lr_row_h,
                stroke_width=0, fill_color=DARK_CELL_GREY, fill_opacity=1.0, z_index=0
            ).move_to(np.array([lr_col_centers_x[0], lr_row_centers_y[0], 0])),
            Rectangle(
                width=lr_data_w, height=2 * lr_row_h,
                stroke_width=0, fill_color=DARKEST_BLUE, fill_opacity=1.0, z_index=0
            ).move_to(np.array([lr_data_cx, lr_grid_top - lr_row_h, 0])),
            Rectangle(
                width=lr_col_widths[0], height=9 * lr_row_h,
                stroke_width=0, fill_color=DARKEST_BLUE, fill_opacity=1.0, z_index=0
            ).move_to(np.array([lr_col_centers_x[0], lr_grid_top - 5.5 * lr_row_h, 0])),
        )

        # 5 переиспользуемых прямоугольников подсветки (добавляются только на время lookup)
        hl_row_bar = Rectangle(
            width=lr_data_w, height=lr_row_h,
            stroke_width=0, fill_color=BLACK, fill_opacity=1.0, z_index=0.5
        )
        hl_col_bar = Rectangle(
            width=lr_col_widths[1], height=8 * lr_row_h,
            stroke_width=0, fill_color=BLACK, fill_opacity=1.0, z_index=0.5
        )
        hl_inter = Rectangle(
            width=lr_col_widths[1], height=lr_row_h,
            stroke_width=0, fill_color=BLACK, fill_opacity=1.0, z_index=1.0
        )
        hl_row_hdr = Rectangle(
            width=lr_col_widths[0], height=lr_row_h,
            stroke_width=0, fill_color=DARKEST_BLUE, fill_opacity=1.0, z_index=1.0
        )
        hl_col_hdr = Rectangle(
            width=lr_col_widths[1], height=lr_row_h,
            stroke_width=0, fill_color=DARKEST_BLUE, fill_opacity=1.0, z_index=1.0
        )
        err_badge_tpl = MathTex(r"\mathrm{err}", font_size=12, color=WHITE).set_z_index(6)

        lr_grid_lines = VGroup()
        lr_grid_lines.add(Rectangle(
            width=lr_grid_w,
            height=lr_grid_h,
            color=BLUE_C,
            stroke_width=1.6,
            z_index=2
        ).move_to(np.array([ex_win_x, 0.5 * (lr_grid_top + lr_grid_bot), 0])))

        for r in range(1, lr_num_rows):
            y_ln = lr_grid_top - r * lr_row_h
            sw = 1.6 if r == 2 else 1.0
            lr_grid_lines.add(Line(
                np.array([lr_grid_left, y_ln, 0]),
                np.array([lr_grid_right, y_ln, 0]),
                color=BLUE_C,
                stroke_width=sw,
                stroke_opacity=0.75 if r == 2 else 0.55,
                z_index=2
            ))

        for c in range(1, lr_num_cols):
            x_ln = lr_col_edges_x[c]
            y_start = lr_grid_top if c in (1, 4) else (lr_grid_top - lr_row_h)
            sw = 1.8 if c == 4 else 1.0
            lr_grid_lines.add(Line(
                np.array([x_ln, y_start, 0]),
                np.array([x_ln, lr_grid_bot, 0]),
                color=BLUE_C,
                stroke_width=sw,
                stroke_opacity=0.85 if c == 4 else 0.55,
                z_index=2
            ))

        # Содержимое канонической LR(1)-таблицы для G: S'->S, (1) S->SaSb, (2) S->\varepsilon
        lr_table_rows_data = [
            ("T_0", "r2", "", "r2", "", "", "T_1"),
            ("T_1", "s", "", r"\mathrm{acc}", "T_2", "", ""),
            ("T_2", "r2", "r2", "", "", "", "T_3"),
            ("T_3", "s", "s", "", "T_4", "T_5", ""),
            ("T_4", "r2", "r2", "", "", "", "T_6"),
            ("T_5", "r1", "", "r1", "", "", ""),
            ("T_6", "s", "s", "", "T_4", "T_7", ""),
            ("T_7", "r1", "r1", "", "", "", ""),
        ]

        lr_entry_cache = {}

        def make_lr_entry(tex_s, fs, col, pos):
            key = (tex_s, fs)
            if key not in lr_entry_cache:
                lr_entry_cache[key] = MathTex(tex_s, font_size=fs).set_z_index(5)
            return lr_entry_cache[key].copy().set_color(col).move_to(pos).set_z_index(5)

        lr_entries_group = VGroup(
            Text("LR(1)", font_size=10, color=WHITE).move_to(
                np.array([lr_col_centers_x[0], lr_row_centers_y[0], 0])
            ).set_z_index(5),
            make_lr_entry(
                "f", 16, YELLOW,
                np.array([0.5 * (lr_col_edges_x[1] + lr_col_edges_x[4]), lr_row_centers_y[0], 0])
            ),
            make_lr_entry(
                "g", 16, YELLOW,
                np.array([0.5 * (lr_col_edges_x[4] + lr_col_edges_x[7]), lr_row_centers_y[0], 0])
            ),
        )

        sub_hdr_texs = ["a", "b", r"\varepsilon", "a", "b", "S"]
        for c_i, tex_s in enumerate(sub_hdr_texs, start=1):
            lr_entries_group.add(
                make_lr_entry(tex_s, 14, WHITE, np.array([lr_col_centers_x[c_i], lr_row_centers_y[1], 0]))
            )

        for idx_s, row_vals in enumerate(lr_table_rows_data):
            r = 2 + idx_s
            for c, val in enumerate(row_vals):
                if not val:
                    continue
                if c == 0:
                    col, fs = YELLOW, 14
                elif c >= 4:
                    col, fs = YELLOW, 13
                elif "acc" in val:
                    col, fs = GREEN, 12
                else:
                    col, fs = WHITE, 13
                lr_entries_group.add(
                    make_lr_entry(val, fs, col, np.array([lr_col_centers_x[c], lr_row_centers_y[r], 0]))
                )

        lr_entries_group.set_z_index(5)

        # --- Вертикальная входная лента (ширина == ex_stk_h) ---
        ex_tape_w = ex_stk_h
        ex_tape_x = 0.08
        ex_tape_bot_y = 0.90
        ex_char_dy = 0.34
        ex_tape_div_y = ex_tape_bot_y + ex_char_dy

        tape_char_cache = {}

        def make_tape_char(ch, y_pos, color):
            if ch not in tape_char_cache:
                tape_char_cache[ch] = MathTex(ch, font_size=18).set_z_index(6)
            return tape_char_cache[ch].copy().set_color(color).move_to(np.array([ex_tape_x, y_pos, 0]))

        def make_ex_tape_rect(num_rem):
            h = max(1, num_rem) * ex_char_dy
            return Rectangle(
                width=ex_tape_w,
                height=h,
                color=BLUE_C,
                stroke_width=2.5
            ).move_to(np.array([ex_tape_x, ex_tape_bot_y + h / 2.0, 0]))

        def build_ex_word_mobs(chars_list):
            return VGroup(*[
                make_tape_char(ch, ex_tape_bot_y + (idx + 0.5) * ex_char_dy, GREEN if idx == 0 else WHITE)
                for idx, ch in enumerate(chars_list)
            ])

        ex_tape_div = Line(
            np.array([ex_tape_x - ex_tape_w / 2.0, ex_tape_div_y, 0]),
            np.array([ex_tape_x + ex_tape_w / 2.0, ex_tape_div_y, 0]),
            color=BLUE_C,
            stroke_width=2.2
        )

        ex_la_y = ex_tape_bot_y + 0.5 * ex_char_dy
        ex_la_lbl = align_inline_row([
            MathTex("1", font_size=19, color=GREEN),
            Text("-lookahead", font_size=15, color=WHITE),
        ], buff=0.03)
        ex_la_lbl.move_to(np.array([-1.58, ex_la_y, 0]))

        ex_la_apex = np.array([ex_la_lbl.get_right()[0] + 0.08, ex_la_y, 0])
        ex_la_line_top = Line(
            ex_la_apex,
            np.array([ex_tape_x - ex_tape_w / 2.0, ex_tape_div_y, 0]),
            color=WHITE,
            stroke_width=1.8
        )
        ex_la_line_bot = Line(
            ex_la_apex,
            np.array([ex_tape_x - ex_tape_w / 2.0, ex_tape_bot_y, 0]),
            color=WHITE,
            stroke_width=1.8
        )

        # --- Внешний стек (левая граница двигается вместе с дном '$') ---
        def calc_ext_stack_w(num_items):
            return max(2, num_items) * stk_step_dx + 2 * stk_pad_x

        def make_ext_stack_rect(num_items):
            w = calc_ext_stack_w(num_items)
            left_x = ex_stk_right_x - w
            return Rectangle(
                width=w,
                height=ex_stk_h,
                color=BLUE_C,
                stroke_width=2.5,
                z_index=3
            ).move_to(np.array([0.5 * (left_x + ex_stk_right_x), ex_stk_y, 0]))

        def get_ext_slot_x(idx_from_right):
            return ex_stk_right_x - stk_pad_x - (idx_from_right + 0.5) * stk_step_dx

        ex_stk_tok_cache = {}

        def make_ex_stk_tok(tex_str, x_pos, color=None, font_size=14):
            if color is None:
                if tex_str.startswith("T_"):
                    color = YELLOW
                elif tex_str in ("S", r"\$"):
                    color = WHITE
                else:
                    color = BLUE_C
            key = (tex_str, font_size)
            if key not in ex_stk_tok_cache:
                tpl = MathTex(tex_str, font_size=font_size).set_z_index(6)
                target_y = tpl.get_center()[1] + (ex_stk_baseline_y - get_baseline_y(tpl))
                ex_stk_tok_cache[key] = (tpl, target_y)
            tpl, target_y = ex_stk_tok_cache[key]
            return tpl.copy().set_color(color).move_to(np.array([x_pos, target_y, 0]))

        def build_init_ext_stack():
            return VGroup(
                make_ex_stk_tok(r"\$", get_ext_slot_x(1), color=WHITE),
                make_ex_stk_tok("T_0", get_ext_slot_x(0), color=YELLOW),
            )

        stack_box.set_z_index(3)

        # --- Выходная лента \pi (снизу под таблицей, расширяется влево) ---
        ex_pi_y = -2.96
        ex_pi_h = 0.46
        ex_pi_baseline_y = ex_pi_y - 0.06
        ex_pi_div_x = ex_tbl_x  # -1.40
        ex_pi_right_x = ex_tbl_right  # 0.55
        ex_pi_step_dx = 0.28

        def make_ex_pi_rect(left_edge_x):
            return Rectangle(
                width=ex_pi_right_x - left_edge_x,
                height=ex_pi_h,
                color=BLUE_C,
                stroke_width=2.5
            ).move_to(np.array([0.5 * (left_edge_x + ex_pi_right_x), ex_pi_y, 0]))

        ex_pi_box = make_ex_pi_rect(ex_pi_div_x)
        ex_pi_div = Line(
            np.array([ex_pi_div_x, ex_pi_y - ex_pi_h / 2.0, 0]),
            np.array([ex_pi_div_x, ex_pi_y + ex_pi_h / 2.0, 0]),
            color=BLUE_C,
            stroke_width=2.5
        )
        ex_arr_table_to_pi = Arrow(
            np.array([ex_pi_div_x, ex_tbl_bot, 0]),
            np.array([ex_pi_div_x, ex_pi_y + ex_pi_h / 2.0, 0]),
            color=WHITE,
            stroke_width=2.2,
            tip_length=0.14,
            max_tip_length_to_length_ratio=10,
            buff=0.04
        )

        # --- Конфигурации и дерево правого вывода справа (с кешированием шаблонов) ---
        cfg_vdash_x = 0.78
        cfg_top_list_y = 2.70
        cfg_row_dy = 0.43
        cfg_list_font_size = 22
        max_cfg_line_w = 4.00

        vdash_tpl = MathTex(r"\vdash", font_size=cfg_list_font_size, color=WHITE)
        start_lbl_tpl = fit_w(Text("стартовая конфигурация", font_size=18, color=BLUE_C), max_cfg_line_w)
        end_lbl_tpl = fit_w(Text("завершающая конфигурация", font_size=18, color=BLUE_C), max_cfg_line_w)
        err_lbl_tpl = fit_w(Text("ошибка", font_size=18, color=RED), max_cfg_line_w)

        def make_lr_cfg_line(stk_s, rem_w, pi_s, step_idx):
            y_pos = cfg_top_list_y - step_idx * cfg_row_dy
            vdash_mob = vdash_tpl.copy().move_to(np.array([cfg_vdash_x, y_pos, 0]))

            stk_tokens = stk_s.split() if isinstance(stk_s, str) else list(stk_s)
            parts = [r"\langle"]
            colors = [WHITE]

            for tok in stk_tokens:
                parts.append(tok)
                if tok.startswith("T_"):
                    colors.append(YELLOW)
                elif tok in ("S", "S'", r"\$"):
                    colors.append(WHITE)
                else:
                    colors.append(BLUE_C)

            parts.append(r",\ ")
            colors.append(WHITE)

            parts.append(rem_w)
            colors.append(WHITE if rem_w == r"\varepsilon" else BLUE_C)

            parts.append(r",\ ")
            colors.append(WHITE)

            parts.append(pi_s)
            colors.append(WHITE)

            parts.append(r"\rangle")
            colors.append(WHITE)

            tuple_mob = MathTex(*parts, font_size=cfg_list_font_size)
            for sub, col in zip(tuple_mob, colors):
                sub.set_color(col)

            tuple_mob.next_to(vdash_mob, RIGHT, buff=0.09)
            tuple_mob.shift(UP * (y_pos - tuple_mob.get_center()[1]))

            if step_idx == 0:
                if tuple_mob.width > max_cfg_line_w:
                    tuple_mob.scale_to_fit_width(max_cfg_line_w, about_point=tuple_mob.get_left())
                start_lbl = start_lbl_tpl.copy()
                start_lbl.next_to(tuple_mob, UP, buff=0.14)
                start_lbl.align_to(vdash_mob, LEFT)
                return VGroup(start_lbl, tuple_mob)
            line_grp = VGroup(vdash_mob, tuple_mob)
            if line_grp.width > max_cfg_line_w:
                line_grp.scale_to_fit_width(max_cfg_line_w, about_point=line_grp.get_left())
            return line_grp

        tree_x = 5.90
        tree_top_y = 2.72
        tree_level_dy = 0.76
        tree_char_dx = 0.40

        tree_tok_cache = {}
        tree_num_cache = {}

        def make_tree_tok(tok, x, base_y):
            if tok not in tree_tok_cache:
                tpl = MathTex(tok, font_size=28)
                offset_y = tpl.get_center()[1] - tpl.get_bottom()[1]
                tree_tok_cache[tok] = (tpl, offset_y)
            tpl, offset_y = tree_tok_cache[tok]
            c_col = WHITE if tok == "S" else BLUE_C
            return tpl.copy().set_color(c_col).move_to(np.array([x, base_y + offset_y, 0])).set_opacity(0.0)

        def make_tree_num(rule_num, pos):
            s_num = str(rule_num)
            if s_num not in tree_num_cache:
                tree_num_cache[s_num] = Text(s_num, font_size=17, color=WHITE)
            return tree_num_cache[s_num].copy().move_to(pos).set_opacity(0.0)

        def build_lr_tree_structure(deriv_data):
            rows = []
            tris = {}
            g_links = {}
            for lvl_idx, (tokens, exp_idx, child_start, rhs_len, rule_num, links) in enumerate(deriv_data):
                y_curr = tree_top_y - lvl_idx * tree_level_dy
                n = len(tokens)
                base_y = y_curr - 0.11
                row_grp = VGroup(*[
                    make_tree_tok(tok, tree_x + (idx - (n - 1) / 2.0) * tree_char_dx, base_y)
                    for idx, tok in enumerate(tokens)
                ])
                rows.append(row_grp)

                if lvl_idx > 0:
                    y_prev = tree_top_y - (lvl_idx - 1) * tree_level_dy
                    parent_mob = rows[lvl_idx - 1][exp_idx]
                    top_pt = np.array([parent_mob.get_center()[0], y_prev - 0.14, 0])
                    tri_base_y = y_curr + 0.16
                    if rhs_len > 1:
                        lx = row_grp[child_start].get_center()[0] - 0.09
                        rx = row_grp[child_start + rhs_len - 1].get_center()[0] + 0.09
                    else:
                        cx = row_grp[child_start].get_center()[0]
                        lx = cx - 0.22
                        rx = cx + 0.22
                    bl_pt = np.array([lx, tri_base_y, 0])
                    br_pt = np.array([rx, tri_base_y, 0])
                    tri = Polygon(top_pt, bl_pt, br_pt, color=BLUE_C, stroke_width=2.2, stroke_opacity=0.0)
                    num_pos = np.array([
                        (top_pt[0] + bl_pt[0] + br_pt[0]) / 3.0,
                        tri_base_y + 0.36 * (top_pt[1] - tri_base_y),
                        0
                    ])
                    tris[lvl_idx] = (tri, make_tree_num(rule_num, num_pos))

                    g_links[lvl_idx] = VGroup(*[
                        Line(
                            np.array([rows[lvl_idx - 1][p_idx].get_center()[0], y_prev - 0.14, 0]),
                            np.array([row_grp[c_idx].get_center()[0], y_curr + 0.16, 0]),
                            color=GRAY, stroke_width=2.2, stroke_opacity=0.0
                        )
                        for p_idx, c_idx in links
                    ])
            return rows, tris, g_links

        # Подготовка стартового состояния для слова 1: \omega = abaabb
        ex_word_strs_29 = ["a", "b", "a", "a", "b", "b"]
        ex_word_mobs_29 = build_ex_word_mobs(ex_word_strs_29)
        init_ext_stack_29 = build_init_ext_stack()
        start_cfg_29 = make_lr_cfg_line(r"\$ T_0", "abaabb", r"\varepsilon", step_idx=0)

        old_schema_texts = VGroup(
            diagram_static_texts,
            tok_u1, tok_uk, tok_ukp1,
            stk_win_dots, stk_x_top, stk_t_top,
            tok_pi_last
        )

        self.play(
            Write(ex_header),
            Write(ex_grammar_info),
            FadeOut(old_schema_texts),
            # Вертикальная лента и 1-lookahead
            Transform(tape_box, make_ex_tape_rect(len(ex_word_strs_29))),
            Transform(tape_div, ex_tape_div),
            Transform(la_line_top, ex_la_line_top),
            Transform(la_line_bot, ex_la_line_bot),
            Write(ex_la_lbl),
            Write(ex_word_mobs_29),
            # Внешний стек и окно стека
            Transform(stack_box, make_ext_stack_rect(2)),
            Transform(stk_win_box, ex_stk_win_box),
            Write(init_ext_stack_29),
            # Управляющая LR(1)-таблица
            Transform(table_box, ex_table_box),
            FadeIn(lr_bgs_group),
            Create(lr_grid_lines),
            Write(lr_entries_group),
            # Выходная лента \pi и стартовая конфигурация
            Transform(pi_box, ex_pi_box),
            Transform(pi_div, ex_pi_div),
            Transform(arr_table_to_pi, ex_arr_table_to_pi),
            Write(start_cfg_29),
            run_time=1.5
        )
        self.remove(
            diagram_static_texts, tok_u1, tok_uk, tok_ukp1,
            stk_win_dots, stk_x_top, stk_t_top, tok_pi_last
        )
        self.wait(1.2)
        self.next_slide()

        # =====================================================================
        # Таблицы LR(1)-парсера и пошаговая трассировка (1 действие = 1 слайд)
        # =====================================================================
        f_col_map = {"a": 1, "b": 2, "eps": 3}
        g_col_map = {"a": 4, "b": 5, "S": 6}

        lr_action_tbl = {
            0: {"a": ("reduce", 2), "eps": ("reduce", 2)},
            1: {"a": ("shift",), "eps": ("accept",)},
            2: {"a": ("reduce", 2), "b": ("reduce", 2)},
            3: {"a": ("shift",), "b": ("shift",)},
            4: {"a": ("reduce", 2), "b": ("reduce", 2)},
            5: {"a": ("reduce", 1), "eps": ("reduce", 1)},
            6: {"a": ("shift",), "b": ("shift",)},
            7: {"a": ("reduce", 1), "b": ("reduce", 1)},
        }
        lr_goto_tbl = {
            0: {"S": 1},
            1: {"a": 2},
            2: {"S": 3},
            3: {"a": 4, "b": 5},
            4: {"S": 6},
            6: {"a": 4, "b": 7},
        }
        lr_rules_tbl = {
            1: ("S", 8, r"(1)\ S \rightarrow SaSb"),
            2: ("S", 0, r"(2)\ S \rightarrow \varepsilon"),
        }

        pi_num_cache = {}

        def make_pi_digit(r_num):
            s_num = str(r_num)
            if s_num not in pi_num_cache:
                tpl = MathTex(s_num, font_size=17)
                target_y = tpl.get_center()[1] + (ex_pi_baseline_y - get_baseline_y(tpl))
                pi_num_cache[s_num] = (tpl, target_y)
            tpl, target_y = pi_num_cache[s_num]
            return tpl.copy().set_color(RED).move_to(
                np.array([ex_pi_div_x + 0.55 * ex_pi_step_dx, target_y, 0])
            )

        rule_hint_cache = {
            r_num: MathTex(r_tex, font_size=19, color=RED).move_to(np.array([-5.10, -0.05, 0]))
            for r_num, (_, _, r_tex) in lr_rules_tbl.items()
        }

        def animate_lr_lookup(state_idx, col_idx, is_error=False):
            r = 2 + state_idx
            hl_row_bar.move_to(np.array([lr_data_cx, lr_row_centers_y[r], 0])).set_fill(BLACK, opacity=1.0)
            hl_col_bar.move_to(np.array([lr_col_centers_x[col_idx], lr_grid_top - 6.0 * lr_row_h, 0])).set_fill(BLACK,
                                                                                                                opacity=1.0)
            hl_inter.move_to(np.array([lr_col_centers_x[col_idx], lr_row_centers_y[r], 0])).set_fill(BLACK, opacity=1.0)
            hl_row_hdr.move_to(np.array([lr_col_centers_x[0], lr_row_centers_y[r], 0])).set_fill(DARKEST_BLUE,
                                                                                                 opacity=1.0)
            hl_col_hdr.move_to(np.array([lr_col_centers_x[col_idx], lr_row_centers_y[1], 0])).set_fill(DARKEST_BLUE,
                                                                                                       opacity=1.0)

            self.add(hl_row_bar, hl_col_bar, hl_inter, hl_row_hdr, hl_col_hdr)

            inter_col = ERROR_CELL_RED if is_error else INTER_CELL_GREY
            on_anims = [
                hl_row_hdr.animate.set_fill(LIGHT_HDR_BLUE, opacity=1.0),
                hl_col_hdr.animate.set_fill(LIGHT_HDR_BLUE, opacity=1.0),
                hl_row_bar.animate.set_fill(DARK_CELL_GREY, opacity=1.0),
                hl_col_bar.animate.set_fill(DARK_CELL_GREY, opacity=1.0),
                hl_inter.animate.set_fill(inter_col, opacity=1.0),
            ]
            err_badge = None
            if is_error:
                err_badge = err_badge_tpl.copy().move_to(hl_inter.get_center())
                on_anims.append(FadeIn(err_badge))

            self.play(*on_anims, run_time=0.65 if is_error else 0.55)
            self.wait(0.45 if is_error else 0.30)

            off_anims = [
                hl_row_hdr.animate.set_fill(DARKEST_BLUE, opacity=1.0),
                hl_col_hdr.animate.set_fill(DARKEST_BLUE, opacity=1.0),
                hl_row_bar.animate.set_fill(BLACK, opacity=1.0),
                hl_col_bar.animate.set_fill(BLACK, opacity=1.0),
                hl_inter.animate.set_fill(BLACK, opacity=1.0),
            ]
            if err_badge is not None:
                off_anims.append(FadeOut(err_badge))
            self.play(*off_anims, run_time=0.45)
            self.remove(hl_row_bar, hl_col_bar, hl_inter, hl_row_hdr, hl_col_hdr)

        def make_tree_on_anims(tree_rows, tree_tris, tree_g_links, spec_list, revealed_set, revealed_grp):
            anims = []
            for spec in spec_list:
                kind = spec[0]
                if kind == "node":
                    mob = tree_rows[spec[1]][spec[2]]
                    if id(mob) not in revealed_set:
                        revealed_set.add(id(mob))
                        revealed_grp.add(mob)
                    anims.append(mob.animate.set_color(RED).set_opacity(1.0))
                elif kind == "tri":
                    tri_m, num_m = tree_tris[spec[1]]
                    if id(tri_m) not in revealed_set:
                        revealed_set.add(id(tri_m))
                        revealed_grp.add(tri_m, num_m)
                    anims.append(tri_m.animate.set_stroke(color=RED, opacity=1.0))
                    anims.append(num_m.animate.set_color(RED).set_opacity(1.0))
                elif kind == "glink":
                    ln = tree_g_links[spec[1]][spec[2]]
                    if id(ln) not in revealed_set:
                        revealed_set.add(id(ln))
                        revealed_grp.add(ln)
                    anims.append(ln.animate.set_stroke(color=RED, opacity=0.9))
            return anims

        def make_tree_off_anims(tree_rows, tree_tris, tree_g_links, spec_list):
            anims = []
            for spec in spec_list:
                kind = spec[0]
                if kind == "node":
                    mob = tree_rows[spec[1]][spec[2]]
                    anims.append(mob.animate.set_color(spec[3]).set_opacity(1.0))
                elif kind == "tri":
                    tri_m, num_m = tree_tris[spec[1]]
                    anims.append(tri_m.animate.set_stroke(color=BLUE_C, opacity=1.0))
                    anims.append(num_m.animate.set_color(WHITE).set_opacity(1.0))
                elif kind == "glink":
                    ln = tree_g_links[spec[1]][spec[2]]
                    anims.append(ln.animate.set_stroke(color=GRAY, opacity=0.55))
            return anims

        def run_lr_word_trace(
                word_chars_list,
                word_mobs,
                init_ext_stack,
                start_cfg,
                tree_deriv_data,
                tree_step_specs,
                pause_per_step=True
        ):
            ext_stack_group = init_ext_stack
            ext_stack_syms = [r"\$", "T_0"]
            state_stack = [0]
            pi_group = VGroup()
            pi_digits = []
            curr_pi_left_x = ex_pi_div_x
            read_idx = 0
            eps_tape_mob = None

            cfg_lines = VGroup(start_cfg)
            tree_rows, tree_tris, tree_g_links = build_lr_tree_structure(tree_deriv_data)
            revealed_tree_mobs = VGroup()
            revealed_set = set()
            self.add(revealed_tree_mobs)

            step_i = 0
            while True:
                curr_state_idx = state_stack[-1]
                curr_la_sym = word_chars_list[read_idx] if read_idx < len(word_chars_list) else "eps"
                act_entry = lr_action_tbl.get(curr_state_idx, {}).get(curr_la_sym)

                # Финальный слайд разбора: ошибка или допуск
                if act_entry is None:
                    animate_lr_lookup(curr_state_idx, f_col_map[curr_la_sym], is_error=True)
                    err_lbl = err_lbl_tpl.copy()
                    err_lbl.next_to(cfg_lines[-1], DOWN, buff=0.14)
                    err_lbl.align_to(cfg_lines[-1][0], LEFT)
                    cfg_lines.add(err_lbl)
                    self.play(Write(err_lbl), run_time=0.65)
                    break

                if act_entry[0] == "accept":
                    animate_lr_lookup(curr_state_idx, f_col_map[curr_la_sym], is_error=False)
                    end_lbl = end_lbl_tpl.copy()
                    end_lbl.next_to(cfg_lines[-1], DOWN, buff=0.14)
                    end_lbl.align_to(cfg_lines[-1][0], LEFT)
                    cfg_lines.add(end_lbl)
                    self.play(
                        tree_rows[0][0].animate.set_color(GREEN),
                        Write(end_lbl),
                        run_time=0.65
                    )
                    self.play(tree_rows[0][0].animate.set_color(WHITE), run_time=0.35)
                    break

                # 1. Обращение к функции действия f(T_top, la)
                animate_lr_lookup(curr_state_idx, f_col_map[curr_la_sym], is_error=False)
                tree_specs = tree_step_specs[step_i]
                step_i += 1

                if act_entry[0] == "shift":
                    shifted_ch = word_chars_list[read_idx]
                    next_state_idx = lr_goto_tbl[curr_state_idx][shifted_ch]
                    next_state_str = f"T_{next_state_idx}"

                    ch_mob = word_mobs[0]
                    word_mobs.remove(ch_mob)
                    self.add(ch_mob)

                    # 2. Снос символа u_1 с входной ленты вниз во внутренний прямоугольник
                    dropped_ch_mob = make_ex_stk_tok(shifted_ch, ex_tape_x, color=RED)
                    rem_after = len(word_mobs)
                    tape_anims = [
                        tape_box.animate.stretch_to_fit_height(max(1, rem_after) * ex_char_dy, about_edge=DOWN)
                    ]
                    if rem_after > 0:
                        target_word = word_mobs.copy().shift(DOWN * ex_char_dy)
                        target_word[0].set_color(GREEN)
                        tape_anims.append(Transform(word_mobs, target_word))
                    else:
                        self.remove(word_mobs)
                        eps_tape_mob = make_tape_char(
                            r"\varepsilon", ex_tape_bot_y + 0.5 * ex_char_dy, GREEN
                        )
                        tape_anims.append(FadeIn(eps_tape_mob))

                    t_on = make_tree_on_anims(
                        tree_rows, tree_tris, tree_g_links, tree_specs, revealed_set, revealed_tree_mobs
                    )
                    self.play(
                        ReplacementTransform(ch_mob, dropped_ch_mob),
                        *tape_anims,
                        *t_on,
                        run_time=0.75
                    )

                    # 3. Обращение к функции перехода g(T_top, shifted_ch) = next_state
                    animate_lr_lookup(curr_state_idx, g_col_map[shifted_ch], is_error=False)

                    new_t_mob = make_ex_stk_tok(next_state_str, ex_tape_x + 0.24, color=RED)
                    self.play(
                        dropped_ch_mob.animate.set_x(ex_tape_x - 0.14),
                        Write(new_t_mob),
                        run_time=0.50
                    )

                    # 4. Смещение (u_1, T_new) во внешний стек
                    read_idx += 1
                    ext_stack_syms.extend([shifted_ch, next_state_str])
                    state_stack.append(next_state_idx)

                    cfg_rem_s = "".join(word_chars_list[read_idx:]) or r"\varepsilon"
                    cfg_pi_s = "".join(pi_digits) or r"\varepsilon"
                    cfg_line = make_lr_cfg_line(" ".join(ext_stack_syms), cfg_rem_s, cfg_pi_s, step_idx=step_i)
                    cfg_lines.add(cfg_line)

                    new_stk_w = calc_ext_stack_w(len(ext_stack_group) + 2)
                    t_off = make_tree_off_anims(tree_rows, tree_tris, tree_g_links, tree_specs)

                    self.play(
                        ext_stack_group.animate.shift(LEFT * (2 * stk_step_dx)),
                        dropped_ch_mob.animate.set_x(get_ext_slot_x(1)).set_color(BLUE_C),
                        new_t_mob.animate.set_x(get_ext_slot_x(0)).set_color(YELLOW),
                        stack_box.animate.stretch_to_fit_width(new_stk_w, about_edge=RIGHT),
                        Write(cfg_line),
                        *t_off,
                        run_time=0.80
                    )
                    self.remove(dropped_ch_mob, new_t_mob)
                    ext_stack_group.add(dropped_ch_mob, new_t_mob)

                elif act_entry[0] == "reduce":
                    r_num = act_entry[1]
                    lhs_sym, pop_count, _ = lr_rules_tbl[r_num]
                    rule_hint = rule_hint_cache[r_num].copy()
                    new_pi_mob = make_pi_digit(r_num)

                    if pop_count > 0:
                        handle_mobs = list(ext_stack_group[-pop_count:])
                        ext_stack_group.remove(*handle_mobs)
                        handle_grp = VGroup(*handle_mobs)
                        self.add(handle_grp)

                        del ext_stack_syms[-pop_count:]
                        del state_stack[-(pop_count // 2):]

                        h_dx = 0.34
                        h_start_x = ex_win_x - 0.5 * (pop_count - 1) * h_dx
                        target_handle = handle_grp.copy()
                        for j, tm in enumerate(target_handle):
                            tm.set_x(h_start_x + j * h_dx).set_color(RED)

                        shrunk_w = calc_ext_stack_w(len(ext_stack_group))
                        self.play(
                            Write(rule_hint),
                            Transform(handle_grp, target_handle),
                            ext_stack_group.animate.shift(RIGHT * (pop_count * stk_step_dx)),
                            stack_box.animate.stretch_to_fit_width(shrunk_w, about_edge=RIGHT),
                            run_time=0.80
                        )

                        new_S_mob = make_ex_stk_tok(lhs_sym, ex_win_x - 0.14, color=RED)
                        t_on = make_tree_on_anims(
                            tree_rows, tree_tris, tree_g_links, tree_specs, revealed_set, revealed_tree_mobs
                        )
                        self.play(
                            ReplacementTransform(handle_grp, new_S_mob),
                            Write(new_pi_mob),
                            *t_on,
                            run_time=0.80
                        )
                    else:
                        eps_win_mob = make_ex_stk_tok(r"\varepsilon", ex_win_x - 0.14, color=RED)
                        new_S_mob = make_ex_stk_tok(lhs_sym, ex_win_x - 0.14, color=RED)
                        t_on = make_tree_on_anims(
                            tree_rows, tree_tris, tree_g_links, tree_specs, revealed_set, revealed_tree_mobs
                        )
                        self.play(
                            Write(rule_hint),
                            FadeIn(eps_win_mob),
                            Write(new_pi_mob),
                            *t_on,
                            run_time=0.65
                        )
                        self.play(
                            ReplacementTransform(eps_win_mob, new_S_mob),
                            run_time=0.60
                        )

                    # Обращение к функции перехода g(T_base, S) = next_state
                    base_state_idx = state_stack[-1]
                    next_state_idx = lr_goto_tbl[base_state_idx][lhs_sym]
                    next_state_str = f"T_{next_state_idx}"
                    animate_lr_lookup(base_state_idx, g_col_map[lhs_sym], is_error=False)

                    new_t_mob = make_ex_stk_tok(next_state_str, ex_win_x + 0.24, color=RED)
                    self.play(Write(new_t_mob), run_time=0.50)

                    # Перенос (S, T_new) во внешний стек + сдвиг \pi + запись конфигурации
                    ext_stack_syms.extend([lhs_sym, next_state_str])
                    state_stack.append(next_state_idx)
                    pi_digits.append(str(r_num))

                    new_stk_w = calc_ext_stack_w(len(ext_stack_group) + 2)
                    curr_pi_left_x -= ex_pi_step_dx

                    cfg_rem_s = "".join(word_chars_list[read_idx:]) or r"\varepsilon"
                    cfg_line = make_lr_cfg_line(" ".join(ext_stack_syms), cfg_rem_s, "".join(pi_digits),
                                                step_idx=step_i)
                    cfg_lines.add(cfg_line)

                    pi_shift_anims = [pi_group.animate.shift(LEFT * ex_pi_step_dx)] if len(pi_group) > 0 else []
                    t_off = make_tree_off_anims(tree_rows, tree_tris, tree_g_links, tree_specs)

                    self.play(
                        ext_stack_group.animate.shift(LEFT * (2 * stk_step_dx)),
                        new_S_mob.animate.set_x(get_ext_slot_x(1)).set_color(WHITE),
                        new_t_mob.animate.set_x(get_ext_slot_x(0)).set_color(YELLOW),
                        stack_box.animate.stretch_to_fit_width(new_stk_w, about_edge=RIGHT),
                        *pi_shift_anims,
                        new_pi_mob.animate.shift(LEFT * ex_pi_step_dx).set_color(WHITE).set_opacity(v_opacity),
                        pi_box.animate.stretch_to_fit_width(ex_pi_right_x - curr_pi_left_x, about_edge=RIGHT),
                        FadeOut(rule_hint),
                        Write(cfg_line),
                        *t_off,
                        run_time=0.80
                    )
                    self.remove(new_S_mob, new_t_mob, new_pi_mob)
                    ext_stack_group.add(new_S_mob, new_t_mob)
                    pi_group.add(new_pi_mob)
                    if pi_group not in self.mobjects:
                        self.add(pi_group)

                self.wait(0.25)
                if pause_per_step:
                    self.next_slide()

            rem_word_mob = eps_tape_mob if eps_tape_mob is not None else word_mobs
            return cfg_lines, pi_group, ext_stack_group, rem_word_mob, revealed_tree_mobs

        # =====================================================================
        # СЛАЙДЫ 29.1 – 29.14: Пошаговая трассировка слова \omega = abaabb
        #                      (13 слайдов на действия shift/reduce + 1 слайд на accept)
        # =====================================================================
        tree_data_abaabb = [
            (["S"], None, None, None, None, []),
            (["S", "a", "S", "b"], 0, 0, 4, 1, []),
            (["S", "S", "a", "S", "b"], 2, 1, 4, 1, [(0, 0)]),
            (["S", "S", r"\varepsilon"], 3, 2, 1, 2, [(0, 0), (1, 1)]),
            (["S", r"\varepsilon"], 1, 1, 1, 2, [(0, 0)]),
            (["S", "a", "S", "b"], 0, 0, 4, 1, []),
            (["S", r"\varepsilon"], 2, 1, 1, 2, [(0, 0)]),
            ([r"\varepsilon"], 0, 0, 1, 2, []),
        ]

        tree_specs_abaabb = [
            [("node", 7, 0, BLUE_C), ("tri", 7), ("node", 6, 0, WHITE), ("glink", 6, 0), ("node", 5, 0, WHITE)],
            [("node", 5, 1, BLUE_C)],
            [("node", 6, 1, BLUE_C), ("tri", 6), ("node", 5, 2, WHITE)],
            [("node", 5, 3, BLUE_C)],
            [
                ("node", 5, 0, WHITE), ("node", 5, 1, BLUE_C), ("node", 5, 2, WHITE), ("node", 5, 3, BLUE_C),
                ("tri", 5), ("node", 4, 0, WHITE), ("glink", 4, 0),
                ("node", 3, 0, WHITE), ("glink", 3, 0),
                ("node", 2, 0, WHITE), ("glink", 2, 0), ("node", 1, 0, WHITE)
            ],
            [("node", 1, 1, BLUE_C)],
            [("node", 4, 1, BLUE_C), ("tri", 4), ("node", 3, 1, WHITE), ("glink", 3, 1), ("node", 2, 1, WHITE)],
            [("node", 2, 2, BLUE_C)],
            [("node", 3, 2, BLUE_C), ("tri", 3), ("node", 2, 3, WHITE)],
            [("node", 2, 4, BLUE_C)],
            [
                ("node", 2, 1, WHITE), ("node", 2, 2, BLUE_C), ("node", 2, 3, WHITE), ("node", 2, 4, BLUE_C),
                ("tri", 2), ("node", 1, 2, WHITE)
            ],
            [("node", 1, 3, BLUE_C)],
            [
                ("node", 1, 0, WHITE), ("node", 1, 1, BLUE_C), ("node", 1, 2, WHITE), ("node", 1, 3, BLUE_C),
                ("tri", 1), ("node", 0, 0, WHITE)
            ],
        ]

        cfg_lines_29, pi_group_29, stack_grp_29, rem_word_29, tree_grp_29 = run_lr_word_trace(
            ex_word_strs_29,
            ex_word_mobs_29,
            init_ext_stack_29,
            start_cfg_29,
            tree_data_abaabb,
            tree_specs_abaabb,
            pause_per_step=True
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 30: Очистка первого разбора, подготовка слова \omega = ababb
        # =====================================================================
        ex_word_strs_30 = ["a", "b", "a", "b", "b"]
        ex_word_mobs_30 = build_ex_word_mobs(ex_word_strs_30)
        init_ext_stack_30 = build_init_ext_stack()
        new_omega_mob_30 = MathTex(r"\omega = ababb", font_size=31, color=WHITE)
        new_omega_mob_30.move_to(ex_omega_mob, aligned_edge=LEFT)
        start_cfg_30 = make_lr_cfg_line(r"\$ T_0", "ababb", r"\varepsilon", step_idx=0)

        self.play(
            FadeOut(cfg_lines_29),
            FadeOut(tree_grp_29),
            FadeOut(pi_group_29),
            FadeOut(stack_grp_29),
            FadeOut(rem_word_29),
            ReplacementTransform(ex_omega_mob, new_omega_mob_30),
            tape_box.animate.stretch_to_fit_height(len(ex_word_strs_30) * ex_char_dy, about_edge=DOWN),
            stack_box.animate.stretch_to_fit_width(calc_ext_stack_w(2), about_edge=RIGHT),
            pi_box.animate.stretch_to_fit_width(ex_pi_right_x - ex_pi_div_x, about_edge=RIGHT),
            Write(ex_word_mobs_30),
            Write(init_ext_stack_30),
            Write(start_cfg_30),
            run_time=1.2
        )
        self.remove(*cfg_lines_29, cfg_lines_29, tree_grp_29, new_omega_mob_30)
        ex_grammar_info.remove(ex_omega_mob)
        ex_grammar_info.add(new_omega_mob_30)
        ex_omega_mob = new_omega_mob_30
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙДЫ 31.1 – 31.9: Пошаговая трассировка слова \omega = ababb
        #                     (8 слайдов на действия shift/reduce + 1 слайд на error)
        # =====================================================================
        tree_data_ababb = [
            (["S"], None, None, None, None, []),
            (["S", "a", "S", "b"], 0, 0, 4, 1, []),
            (["S", r"\varepsilon"], 2, 1, 1, 2, [(0, 0)]),
            (["S", "a", "S", "b"], 0, 0, 4, 1, []),
            (["S", r"\varepsilon"], 2, 1, 1, 2, [(0, 0)]),
            ([r"\varepsilon"], 0, 0, 1, 2, []),
        ]

        tree_specs_ababb = [
            [("node", 5, 0, BLUE_C), ("tri", 5), ("node", 4, 0, WHITE), ("glink", 4, 0), ("node", 3, 0, WHITE)],
            [("node", 3, 1, BLUE_C)],
            [("node", 4, 1, BLUE_C), ("tri", 4), ("node", 3, 2, WHITE)],
            [("node", 3, 3, BLUE_C)],
            [
                ("node", 3, 0, WHITE), ("node", 3, 1, BLUE_C), ("node", 3, 2, WHITE), ("node", 3, 3, BLUE_C),
                ("tri", 3), ("node", 2, 0, WHITE), ("glink", 2, 0), ("node", 1, 0, WHITE)
            ],
            [("node", 1, 1, BLUE_C)],
            [("node", 2, 1, BLUE_C), ("tri", 2), ("node", 1, 2, WHITE)],
            [("node", 1, 3, BLUE_C)],
        ]

        cfg_lines_31, pi_group_31, stack_grp_31, rem_word_31, tree_grp_31 = run_lr_word_trace(
            ex_word_strs_30,
            ex_word_mobs_30,
            init_ext_stack_30,
            start_cfg_30,
            tree_data_ababb,
            tree_specs_ababb,
            pause_per_step=True
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 32: Надпись в правой нижней четверти (как в 12-03)
        # =====================================================================
        s32_text = Text(
            "При готовой таблице работа алгоритма понятна.",
            font_size=16,
            color=BLUE_C
        )
        s32_text.move_to(np.array([0.85, -2.18, 0]), aligned_edge=UL)

        self.play(Write(s32_text), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 33: Под ней "Научимся строить саму таблицу по грамматике."
        # =====================================================================
        s33_text = Text(
            "Научимся строить саму таблицу по грамматике.",
            font_size=16,
            color=BLUE_C
        )
        s33_text.next_to(s32_text, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(s33_text), run_time=0.9)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 34: Всё исчезает
        # =====================================================================
        self.play(
            FadeOut(ex_header),
            FadeOut(ex_grammar_info),
            FadeOut(short_title),
            FadeOut(tape_box),
            FadeOut(tape_div),
            FadeOut(la_line_top),
            FadeOut(la_line_bot),
            FadeOut(ex_la_lbl),
            FadeOut(rem_word_31),
            FadeOut(stack_box),
            FadeOut(stack_grp_31),
            FadeOut(stk_win_box),
            FadeOut(table_box),
            FadeOut(lr_bgs_group),
            FadeOut(lr_grid_lines),
            FadeOut(lr_entries_group),
            FadeOut(pi_box),
            FadeOut(pi_div),
            FadeOut(arr_table_to_pi),
            FadeOut(pi_group_31),
            FadeOut(cfg_lines_31),
            FadeOut(tree_grp_31),
            FadeOut(s32_text),
            FadeOut(s33_text),
            run_time=0.8
        )
        self.remove(*cfg_lines_31, cfg_lines_31, tree_grp_31)
        self.wait(0.5)
        self.next_slide()


if __name__ == "__main__":
    scene = FormalLanguages_13_03()
    scene.render()
