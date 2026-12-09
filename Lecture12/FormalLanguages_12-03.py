from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_12_03(Slide):
    def construct(self):
        # Вычисление точной базовой линии (baseline) для Text и MathTex
        def get_baseline_y(item):
            if isinstance(item, MathTex):
                tex_s = item.tex_string.lstrip()
                # Если формула начинается со скобки '{' или '(', берём символ на базовой линии
                if tex_s.startswith(r"\{") and len(item[0]) > 1:
                    return item[0][1].get_bottom()[1]
                if tex_s.startswith(r"(\beta") and len(item[0]) > 3:
                    return item[0][3].get_bottom()[1]  # символ 'i' в (\beta, i)
                if tex_s.startswith(r"\beta"):
                    return item[0][0].get_bottom()[1] + 0.06  # учёт нижнего выноса у \beta
                return item[0][0].get_bottom()[1]
            elif isinstance(item, Text):
                tall_glyphs = [
                    m for m in item.submobjects
                    if m.width > 1e-3 and m.height > 0.10
                ]
                if tall_glyphs:
                    return float(np.percentile([m.get_bottom()[1] for m in tall_glyphs], 80))
                return item.get_center()[1] - 0.07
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
                    and curr_item.text.lstrip().startswith(("-", ":", ",", ";", "."))
                ) else buff
                curr_item.next_to(prev_item, RIGHT, buff=curr_buff)
                dy = ref_y - get_baseline_y(curr_item)
                curr_item.shift(UP * dy)
            return group

        # =====================================================================
        # СЛАЙД 1: По центру появляется надпись "Глава 3." и под ней название
        # =====================================================================
        ch_line1 = Text(
            "Глава 3.",
            font_size=44,
            color=BLUE_C
        )
        ch_line2 = Text(
            "LL(k)-алгоритм разбора",
            font_size=40,
            color=BLUE_C
        )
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
        # СЛАЙД 4: Сверху "k-предсказывающий алгоритм разбора"
        # =====================================================================
        top_header = Text(
            "LL(k)-алгоритм разбора",
            font_size=28,
            color=BLUE_C
        )
        top_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)
        self.play(Write(top_header), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: Определение таблицы, управляющей LL(k)-разбором
        # =====================================================================
        s5_l1 = align_inline_row([
            Text("Определение.", font_size=21, color=YELLOW),
            Text("Таблица, управляющая", font_size=21, color=BLUE_C),
            MathTex(r"LL(", r"k", r")", font_size=25, color=WHITE),
            Text("-разбором — это таблица М,", font_size=21, color=BLUE_C),
        ], buff=0.10)
        s5_l1[2][1].set_color(GREEN)

        s5_l2 = align_inline_row([
            Text("задающая отображение из множества", font_size=21, color=BLUE_C),
            MathTex(r"\{\Gamma \cup \{\$\}\} \times \Sigma^{\leq", r"k", r"}", font_size=25, color=WHITE),
            Text("в множество действий:", font_size=21, color=BLUE_C),
        ], buff=0.12)
        s5_l2[1][1].set_color(GREEN)

        slide5_group = VGroup(s5_l1, s5_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.18
        )
        slide5_group.next_to(top_header, DOWN, buff=0.35, aligned_edge=LEFT)

        self.play(Write(slide5_group), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Действие (\beta, i)
        # =====================================================================
        slide6_item = align_inline_row([
            Text("·", font_size=21, color=WHITE),
            MathTex(r"(\beta, i)", font_size=25, color=WHITE),
            Text(", где", font_size=21, color=BLUE_C),
            MathTex(r"i", font_size=25, color=WHITE),
            Text("— номер правила, и", font_size=21, color=BLUE_C),
            MathTex(r"\beta", font_size=25, color=WHITE),
            Text("— правая часть", font_size=21, color=BLUE_C),
            MathTex(r"i", font_size=25, color=WHITE),
            Text("-го правила;", font_size=21, color=BLUE_C),
        ], buff=0.10)
        slide6_item.next_to(slide5_group, DOWN, buff=0.32, aligned_edge=LEFT)
        slide6_item.shift(RIGHT * 0.35)

        self.play(Write(slide6_item), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Действие pop (считывание)
        # =====================================================================
        slide7_item = align_inline_row([
            Text("·", font_size=21, color=WHITE),
            MathTex(r"\mathrm{pop}", font_size=25, color=WHITE),
            Text("(считывание);", font_size=21, color=BLUE_C),
        ], buff=0.12)
        slide7_item.next_to(slide6_item, DOWN, buff=0.24, aligned_edge=LEFT)

        self.play(Write(slide7_item), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: Действие accept (допуск)
        # =====================================================================
        slide8_item = align_inline_row([
            Text("·", font_size=21, color=WHITE),
            MathTex(r"\mathrm{accept}", font_size=25, color=WHITE),
            Text("(допуск);", font_size=21, color=BLUE_C),
        ], buff=0.12)
        slide8_item.next_to(slide7_item, DOWN, buff=0.24, aligned_edge=LEFT)

        self.play(Write(slide8_item), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: Действие error (ошибка)
        # =====================================================================
        slide9_item = align_inline_row([
            Text("·", font_size=21, color=WHITE),
            MathTex(r"\mathrm{error}", font_size=25, color=WHITE),
            Text("(ошибка).", font_size=21, color=BLUE_C),
        ], buff=0.12)
        slide9_item.next_to(slide8_item, DOWN, buff=0.24, aligned_edge=LEFT)

        self.play(Write(slide9_item), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Принцип взаимодействия с управляющей таблицей
        # =====================================================================
        s10_l1 = align_inline_row([
            MathTex(r"LL(k)", font_size=25, color=GREEN),
            Text("-алгоритм разбора, по сути, это принцип взаимодействия с", font_size=19, color=BLUE_C),
        ], buff=0.10)
        s10_l2 = Text(
            "управляющей таблицей. Осуществляет он это посредством работы с конфигурациями.",
            font_size=19,
            color=BLUE_C
        )
        slide10_group = VGroup(s10_l1, s10_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        slide10_group.next_to(slide9_item, DOWN, buff=0.38, aligned_edge=LEFT)
        slide10_group.align_to(slide5_group, LEFT)

        self.play(Write(slide10_group), run_time=1.1)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Всё кроме верхней надписи и "ФЯиТ" затухает
        # =====================================================================
        self.play(
            FadeOut(slide5_group),
            FadeOut(slide6_item),
            FadeOut(slide7_item),
            FadeOut(slide8_item),
            FadeOut(slide9_item),
            FadeOut(slide10_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: Визуализация k-предсказывающего алгоритма (2:1)
        # =====================================================================
        right_col_x = 2.25
        v_opacity = 0.45

        # 1. Входная лента \omega (голубой прямоугольник, увеличенные символы)
        tape_y = 1.60
        tape_h = 0.68
        tape_left_x = -6.45
        tape_right_x = 1.95
        div1_x = -3.60
        div2_x = -0.80

        omega_box = Rectangle(
            width=tape_right_x - tape_left_x,
            height=tape_h,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([(tape_left_x + tape_right_x) / 2.0, tape_y, 0]))

        tape_div1 = Line(
            np.array([div1_x, tape_y - tape_h / 2.0, 0]),
            np.array([div1_x, tape_y + tape_h / 2.0, 0]),
            color=BLUE_C,
            stroke_width=2.5
        )
        tape_div2 = Line(
            np.array([div2_x, tape_y - tape_h / 2.0, 0]),
            np.array([div2_x, tape_y + tape_h / 2.0, 0]),
            color=BLUE_C,
            stroke_width=2.5
        )

        tape_baseline_y = tape_y - 0.08

        def make_tape_tok(tex_str, x_pos, color=WHITE, opacity=1.0):
            mob = MathTex(tex_str, font_size=21, color=color)
            mob.move_to(np.array([x_pos, tape_y, 0]))
            dy = tape_baseline_y - mob[0][0].get_bottom()[1]
            mob.shift(UP * dy)
            mob.set_opacity(opacity)
            return mob

        # Координаты позиций символов во входной строке
        x_v1 = -6.18
        x_v2 = -5.78
        x_v_dots = -5.32
        x_v_out = -5.05
        x_v_prev = -4.60
        x_v_last = -3.95

        x_u1 = -3.32
        x_u2 = -2.86
        x_u3_spawn = -2.40
        x_u_dots = -2.32
        x_u_out = -2.08
        x_ukm1 = -1.62
        x_uk = -1.08

        x_x1 = -0.52
        x_x2 = -0.06
        x_x3_spawn = 0.40
        x_x_dots = 0.45
        x_x_prev = 1.05
        x_x_last = 1.65

        # Статичные элементы входной ленты (v — белые полупрозрачные, x — белые)
        tok_v1 = make_tape_tok(r"v_1", x_v1, color=WHITE, opacity=v_opacity)
        tok_v2 = make_tape_tok(r"v_2", x_v2, color=WHITE, opacity=v_opacity)
        tok_v_dots = make_tape_tok(r"\dots", x_v_dots, color=WHITE, opacity=v_opacity)
        tok_u_dots = make_tape_tok(r"\dots", x_u_dots, color=GREEN, opacity=1.0)
        tok_x_dots = make_tape_tok(r"\dots", x_x_dots, color=WHITE, opacity=1.0)
        tok_x_prev = make_tape_tok(r"x_{|x|-1}", x_x_prev, color=WHITE, opacity=1.0)
        tok_x_last = make_tape_tok(r"x_{|x|}", x_x_last, color=WHITE, opacity=1.0)

        # Динамические элементы входной ленты
        tok_v_prev = make_tape_tok(r"v_{|v|-1}", x_v_prev, color=WHITE, opacity=v_opacity)
        tok_v_last = make_tape_tok(r"v_{|v|}", x_v_last, color=WHITE, opacity=v_opacity)
        tok_u1 = make_tape_tok(r"u_1", x_u1, color=GREEN, opacity=1.0)
        tok_u2 = make_tape_tok(r"u_2", x_u2, color=GREEN, opacity=1.0)
        tok_ukm1 = make_tape_tok(r"u_{k-1}", x_ukm1, color=GREEN, opacity=1.0)
        tok_uk = make_tape_tok(r"u_k", x_uk, color=GREEN, opacity=1.0)
        tok_x1 = make_tape_tok(r"x_1", x_x1, color=WHITE, opacity=1.0)
        tok_x2 = make_tape_tok(r"x_2", x_x2, color=WHITE, opacity=1.0)

        # Надпись k-lookahead и две прямые линии от её центра к краям сегмента u
        u_center_x = (div1_x + div2_x) / 2.0
        lookahead_brace_lbl = align_inline_row([
            MathTex(r"k", font_size=24, color=GREEN),
            Text("-lookahead", font_size=20, color=WHITE),
        ], buff=0.04)
        lookahead_brace_lbl.move_to(np.array([u_center_x, tape_y + tape_h / 2.0 + 0.48, 0]))

        apex_pt = np.array([u_center_x, lookahead_brace_lbl.get_bottom()[1] - 0.05, 0])
        lookahead_line_left = Line(
            apex_pt,
            np.array([div1_x, tape_y + tape_h / 2.0, 0]),
            color=WHITE,
            stroke_width=2.0
        )
        lookahead_line_right = Line(
            apex_pt,
            np.array([div2_x, tape_y + tape_h / 2.0, 0]),
            color=WHITE,
            stroke_width=2.0
        )

        # 2. Прямоугольник стека (голубой прямоугольник)
        stack_x = -5.55
        stack_top_y = 0.45
        stack_bot_y = -2.55
        stack_w = 0.82
        stack_h = stack_top_y - stack_bot_y

        stack_box = Rectangle(
            width=stack_w,
            height=stack_h,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([stack_x, (stack_top_y + stack_bot_y) / 2.0, 0]))

        stack_div_y = -0.08
        stack_div = Line(
            np.array([stack_x - stack_w / 2.0, stack_div_y, 0]),
            np.array([stack_x + stack_w / 2.0, stack_div_y, 0]),
            color=BLUE_C,
            stroke_width=2.0
        )

        y_stk_top = 0.18
        y_stk_top_m1 = -0.38
        y_stk_top_m2 = -0.82

        # Верхний символ стека полностью видимый, остальные — полупрозрачные
        stk_top = MathTex(r"X_{\mathrm{top}}", font_size=19, color=WHITE).move_to(
            np.array([stack_x, y_stk_top, 0])
        )
        stk_top_m1 = MathTex(r"X_{\mathrm{top}-1}", font_size=17, color=WHITE).move_to(
            np.array([stack_x, y_stk_top_m1, 0])
        ).set_opacity(v_opacity)
        stk_dots = MathTex(r"\vdots", font_size=24, color=WHITE).move_to(
            np.array([stack_x, -0.78, 0])
        ).set_opacity(v_opacity)
        stk_x2 = MathTex(r"X_2", font_size=19, color=WHITE).move_to(
            np.array([stack_x, -1.25, 0])
        ).set_opacity(v_opacity)
        stk_x1 = MathTex(r"X_1", font_size=19, color=WHITE).move_to(
            np.array([stack_x, -1.78, 0])
        ).set_opacity(v_opacity)
        stk_dno = MathTex(r"\$", font_size=19, color=WHITE).move_to(
            np.array([stack_x, -2.25, 0])
        ).set_opacity(v_opacity)

        # 3. Управляющая таблица (по центру, голубой прямоугольник)
        table_x = -2.85
        table_y = -0.10
        table_w = 3.10
        table_h = 1.45

        table_box = Rectangle(
            width=table_w,
            height=table_h,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([table_x, table_y, 0]))

        table_lbl = VGroup(
            Text("Управляющая", font_size=22, color=WHITE),
            Text("таблица", font_size=22, color=WHITE)
        ).arrange(DOWN, buff=0.12).move_to(table_box.get_center())

        # 4. Выходная лента правил \pi (снизу, голубой прямоугольник)
        pi_x = -2.70
        pi_y = -1.95
        pi_w = 3.90
        pi_h = 0.58
        pi_left_x = pi_x - pi_w / 2.0
        pi_div_x = -2.55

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

        pi_baseline_y = pi_y - 0.06

        def make_pi_tok(tex_str, x_pos, color=WHITE, opacity=v_opacity):
            mob = MathTex(tex_str, font_size=21, color=color)
            mob.move_to(np.array([x_pos, pi_y, 0]))
            dy = pi_baseline_y - mob[0][0].get_bottom()[1]
            mob.shift(UP * dy)
            mob.set_opacity(opacity)
            return mob

        # Символы \pi_1 ... \pi_{last} распределены по всему отсеку от левого края до черты
        x_pi1 = pi_left_x + 0.35
        x_pi_dots = (pi_left_x + pi_div_x) / 2.0 - 0.08
        x_pi_out = x_pi_dots + 0.22
        x_pi_last = pi_div_x - 0.42
        x_pi_new = pi_div_x + 0.42

        tok_pi1 = make_pi_tok(r"\pi_1", x_pi1, color=WHITE, opacity=v_opacity)
        tok_pi_dots = make_pi_tok(r"\dots", x_pi_dots, color=WHITE, opacity=v_opacity)
        tok_pi_last = make_pi_tok(r"\pi_{\mathrm{last}}", x_pi_last, color=WHITE, opacity=v_opacity)

        # Стрелки между блоками (стрелка к \pi расположена строго над разделяющей чертой pi_div_x)
        arr_omega_to_table = Arrow(
            np.array([div1_x, tape_y - tape_h / 2.0, 0]),
            np.array([div1_x, table_y + table_h / 2.0, 0]),
            color=WHITE,
            stroke_width=2.2,
            tip_length=0.16,
            max_tip_length_to_length_ratio=10,
            buff=0.04
        )
        arr_stack_to_table = Arrow(
            np.array([stack_x + stack_w / 2.0, y_stk_top, 0]),
            np.array([table_x - table_w / 2.0, y_stk_top, 0]),
            color=WHITE,
            stroke_width=2.2,
            tip_length=0.16,
            max_tip_length_to_length_ratio=10,
            buff=0.04
        )
        arr_table_to_pi = Arrow(
            np.array([pi_div_x, table_y - table_h / 2.0, 0]),
            np.array([pi_div_x, pi_y + pi_h / 2.0, 0]),
            color=WHITE,
            stroke_width=2.2,
            tip_length=0.16,
            max_tip_length_to_length_ratio=10,
            buff=0.04
        )

        # Группы для постепенной отрисовки
        diagram_shapes = VGroup(
            omega_box, tape_div1, tape_div2,
            lookahead_line_left, lookahead_line_right,
            stack_box, stack_div,
            table_box,
            pi_box, pi_div,
            arr_omega_to_table, arr_stack_to_table, arr_table_to_pi
        )
        diagram_texts = VGroup(
            tok_v1, tok_v2, tok_v_dots, tok_v_prev, tok_v_last,
            tok_u1, tok_u2, tok_u_dots, tok_ukm1, tok_uk,
            tok_x1, tok_x2, tok_x_dots, tok_x_prev, tok_x_last,
            lookahead_brace_lbl,
            stk_top, stk_top_m1, stk_dots, stk_x2, stk_x1, stk_dno,
            table_lbl,
            tok_pi1, tok_pi_dots, tok_pi_last
        )

        # Текст в правой трети экрана
        s12_right_text = Text(
            "Алгоритм, получая данные\n"
            "из таблицы, принимает\n"
            "решение о том, что сейчас\n"
            "сделать:",
            font_size=20,
            color=BLUE_C,
            line_spacing=0.9
        )
        s12_right_text.move_to(np.array([right_col_x, 1.95, 0]), aligned_edge=UL)

        self.play(
            Create(diagram_shapes),
            Write(diagram_texts),
            Write(s12_right_text),
            run_time=1.5
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: Считывание символа входного слова (5-кратная анимация)
        # =====================================================================
        s13_b1_l1 = Text(
            "· считать символ входного",
            font_size=20,
            color=WHITE
        )
        s13_b1_l2 = align_inline_row([
            Text("  слова, если он равен", font_size=20, color=WHITE),
            MathTex(r"X_{\mathrm{top}}", font_size=23, color=WHITE),
        ], buff=0.10)
        s13_bullet1 = VGroup(s13_b1_l1, s13_b1_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.10
        )
        s13_bullet1.next_to(s12_right_text, DOWN, buff=0.35, aligned_edge=LEFT)

        self.play(Write(s13_bullet1), run_time=0.8)

        for _ in range(3):
            # 1. X_top превращается в u_1, подсвечивается красным (вместе с u_1 в строке),
            # после чего принимает свой цвет заново
            stk_u1 = MathTex(r"u_1", font_size=21, color=RED).move_to(
                np.array([stack_x, y_stk_top, 0])
            )
            self.play(
                ReplacementTransform(stk_top, stk_u1),
                tok_u1.animate.set_color(RED),
                run_time=0.35
            )
            self.play(
                stk_u1.animate.set_color(WHITE),
                run_time=0.20
            )

            # 2. Невидимые элементы, появляющиеся при сдвиге ленты и стека
            tok_u3 = make_tape_tok(r"u_3", x_u3_spawn, color=GREEN, opacity=0.0)
            tok_x3 = make_tape_tok(r"x_3", x_x3_spawn, color=WHITE, opacity=0.0)
            stk_top_m2 = MathTex(r"X_{\mathrm{top}-2}", font_size=17, color=WHITE).move_to(
                np.array([stack_x, y_stk_top_m2, 0])
            ).set_opacity(0.0)
            self.add(tok_u3, tok_x3, stk_top_m2)

            # Целевые состояния для входной ленты
            target_v_prev = make_tape_tok(r"v_{|v|-2}", x_v_out, color=WHITE, opacity=0.0)
            target_v_last = make_tape_tok(r"v_{|v|-1}", x_v_prev, color=WHITE, opacity=v_opacity)
            target_u1 = make_tape_tok(r"v_{|v|}", x_v_last, color=WHITE, opacity=v_opacity)
            target_u2 = make_tape_tok(r"u_1", x_u1, color=GREEN, opacity=1.0)
            target_u3 = make_tape_tok(r"u_2", x_u2, color=GREEN, opacity=1.0)

            target_ukm1 = make_tape_tok(r"u_{k-2}", x_u_out, color=GREEN, opacity=0.0)
            target_uk = make_tape_tok(r"u_{k-1}", x_ukm1, color=GREEN, opacity=1.0)
            target_x1 = make_tape_tok(r"u_k", x_uk, color=GREEN, opacity=1.0)
            target_x2 = make_tape_tok(r"x_1", x_x1, color=WHITE, opacity=1.0)
            target_x3 = make_tape_tok(r"x_2", x_x2, color=WHITE, opacity=1.0)

            # Целевые состояния для стека
            target_stk_top = MathTex(r"X_{\mathrm{top}}", font_size=19, color=WHITE).move_to(
                np.array([stack_x, y_stk_top, 0])
            ).set_opacity(1.0)
            target_stk_top_m1 = MathTex(r"X_{\mathrm{top}-1}", font_size=17, color=WHITE).move_to(
                np.array([stack_x, y_stk_top_m1, 0])
            ).set_opacity(v_opacity)

            self.play(
                ReplacementTransform(tok_v_prev, target_v_prev),
                ReplacementTransform(tok_v_last, target_v_last),
                ReplacementTransform(tok_u1, target_u1),
                ReplacementTransform(tok_u2, target_u2),
                ReplacementTransform(tok_u3, target_u3),
                ReplacementTransform(tok_ukm1, target_ukm1),
                ReplacementTransform(tok_uk, target_uk),
                ReplacementTransform(tok_x1, target_x1),
                ReplacementTransform(tok_x2, target_x2),
                ReplacementTransform(tok_x3, target_x3),
                stk_u1.animate.shift(RIGHT * 0.65).set_color(RED).set_opacity(0.0),
                ReplacementTransform(stk_top_m1, target_stk_top),
                ReplacementTransform(stk_top_m2, target_stk_top_m1),
                run_time=0.70
            )

            self.remove(target_v_prev, target_ukm1, stk_u1)
            tok_v_prev = target_v_last
            tok_v_last = target_u1
            tok_u1 = target_u2
            tok_u2 = target_u3
            tok_ukm1 = target_uk
            tok_uk = target_x1
            tok_x1 = target_x2
            tok_x2 = target_x3
            stk_top = target_stk_top
            stk_top_m1 = target_stk_top_m1

            self.wait(0.15)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 14: Раскрытие нетерминала X_top в стеке и запись правила в \pi
        # =====================================================================
        s14_b2_l1 = Text(
            "· применить правило",
            font_size=20,
            color=WHITE
        )
        s14_b2_l2 = MathTex(
            r"X_{\mathrm{top}} \rightarrow Y_1 \dots Y_{|P_i|} \left( \beta, i \right)",
            font_size=22,
            color=WHITE
        )
        s14_bullet2 = VGroup(s14_b2_l1, s14_b2_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        s14_b2_l2.shift(RIGHT * 0.22)
        s14_bullet2.next_to(s13_bullet1, DOWN, buff=0.35, aligned_edge=LEFT)

        # 1. Запись второго пункта справа, сжатие входной строки слева и вытягивание магазина вверх
        new_tape_left_x = x_v_prev - 0.28
        new_omega_box = Rectangle(
            width=tape_right_x - new_tape_left_x,
            height=tape_h,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([(new_tape_left_x + tape_right_x) / 2.0, tape_y, 0]))

        stack_ext_dy = 1.35
        new_stack_top_y = stack_top_y + stack_ext_dy
        new_stack_box = Rectangle(
            width=stack_w,
            height=new_stack_top_y - stack_bot_y,
            color=BLUE_C,
            stroke_width=2.5
        ).move_to(np.array([stack_x, (new_stack_top_y + stack_bot_y) / 2.0, 0]))

        self.play(
            Write(s14_bullet2),
            FadeOut(tok_v1),
            FadeOut(tok_v2),
            FadeOut(tok_v_prev),
            tok_v_dots.animate.move_to(tok_v_prev.get_center()),
            Transform(omega_box, new_omega_box),
            Transform(stack_box, new_stack_box),
            stk_top.animate.shift(UP * stack_ext_dy),
            stack_div.animate.shift(UP * stack_ext_dy),
            stk_top_m1.animate.shift(UP * stack_ext_dy),
            run_time=0.9
        )

        y_y1 = y_stk_top + stack_ext_dy
        y_y2 = y_stk_top_m1 + stack_ext_dy
        y_ydots = 0.52
        y_ylast = 0.08
        y_stk_top_m1_pushed = -0.38

        # 3-кратная прокрутка применения правила в магазине и выходной ленте
        for _ in range(3):
            # 2. X_top краснеет, над магазином (по центру его x-координаты и чуть выше) появляется правило
            rule_above_stack = MathTex(
                r"X_{\mathrm{top}} \rightarrow Y_1 Y_2 \dots Y_{|P_i|}",
                font_size=20,
                color=RED
            )
            rule_above_stack.next_to(new_stack_box, UP, buff=0.28)
            rule_above_stack.set_x(stack_x)

            self.play(
                stk_top.animate.set_color(RED),
                Write(rule_above_stack),
                run_time=0.7
            )

            # 3. Старый X_top-1 уезжает вниз и исчезает; X_top превращается в столбец красных Y;
            # параллельно старый \pi_{last} превращается в \pi_{last-1}, а новый красный \pi_{last} записывается
            stk_y1 = MathTex(r"Y_1", font_size=19, color=RED).move_to(np.array([stack_x, y_y1, 0]))
            stk_y2 = MathTex(r"Y_2", font_size=19, color=RED).move_to(np.array([stack_x, y_y2, 0]))
            stk_ydots = MathTex(r"\vdots", font_size=22, color=RED).move_to(np.array([stack_x, y_ydots, 0]))
            stk_ylast = MathTex(
                r"Y_{|P_i|}", font_size=16, color=RED
            ).move_to(np.array([stack_x, y_ylast, 0]))
            y_col_group = VGroup(stk_y1, stk_y2, stk_ydots, stk_ylast)

            target_pi_last_m1 = make_pi_tok(r"\pi_{\mathrm{last}-1}", x_pi_last, color=WHITE, opacity=v_opacity)
            tok_pi_new = make_pi_tok(r"\pi_{\mathrm{last}}", x_pi_new, color=RED, opacity=1.0)

            self.play(
                stk_top_m1.animate.move_to(np.array([stack_x, y_stk_top_m1_pushed, 0])).set_opacity(0.0),
                ReplacementTransform(stk_top, y_col_group),
                ReplacementTransform(tok_pi_last, target_pi_last_m1),
                Write(tok_pi_new),
                run_time=0.85
            )
            self.remove(stk_top_m1)
            tok_pi_last_m1 = target_pi_last_m1

            # 4. Y_1 становится белым, остальные Y под ним — белыми полупрозрачными;
            # параллельно \pi_{last-1} и новый \pi_{last} сдвигаются влево (новый становится белым полупрозрачным)
            target_pi_out = make_pi_tok(r"\pi_{\mathrm{last}-1}", x_pi_out, color=WHITE, opacity=0.0)
            target_pi_last_final = make_pi_tok(r"\pi_{\mathrm{last}}", x_pi_last, color=WHITE, opacity=v_opacity)

            self.play(
                stk_y1.animate.set_color(WHITE).set_opacity(1.0),
                stk_y2.animate.set_color(WHITE).set_opacity(v_opacity),
                stk_ydots.animate.set_color(WHITE).set_opacity(v_opacity),
                stk_ylast.animate.set_color(WHITE).set_opacity(v_opacity),
                ReplacementTransform(tok_pi_last_m1, target_pi_out),
                ReplacementTransform(tok_pi_new, target_pi_last_final),
                run_time=0.75
            )
            self.remove(target_pi_out)
            tok_pi_last = target_pi_last_final

            # 5. Y_1 превращается в X_top, Y_2 в X_top-1, а троеточие, Y_{|\pi_{last}|} и правило сверху исчезают
            new_stk_top = MathTex(r"X_{\mathrm{top}}", font_size=19, color=WHITE).move_to(
                np.array([stack_x, y_y1, 0])
            ).set_opacity(1.0)
            new_stk_top_m1 = MathTex(r"X_{\mathrm{top}-1}", font_size=17, color=WHITE).move_to(
                np.array([stack_x, y_y2, 0])
            ).set_opacity(v_opacity)

            self.play(
                ReplacementTransform(stk_y1, new_stk_top),
                ReplacementTransform(stk_y2, new_stk_top_m1),
                FadeOut(stk_ydots),
                FadeOut(stk_ylast),
                FadeOut(rule_above_stack),
                run_time=0.75
            )
            stk_top = new_stk_top
            stk_top_m1 = new_stk_top_m1
            self.wait(0.15)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: Действие accept (допустить слово \omega)
        # =====================================================================
        s15_bullet3 = align_inline_row([
            Text("· допустить слово", font_size=20, color=WHITE),
            MathTex(r"\omega\ (\mathrm{accept})", font_size=22, color=WHITE),
        ], buff=0.10)
        s15_bullet3.next_to(s14_bullet2, DOWN, buff=0.35, aligned_edge=LEFT)
        s15_bullet3.align_to(s14_bullet2, LEFT)

        self.play(Write(s15_bullet3), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: Действие error (сообщить об ошибке)
        # =====================================================================
        s16_bullet4 = align_inline_row([
            Text("· сообщить об ошибке", font_size=20, color=WHITE),
            MathTex(r"(\mathrm{error})", font_size=22, color=WHITE),
        ], buff=0.10)
        s16_bullet4.next_to(s15_bullet3, DOWN, buff=0.30, aligned_edge=LEFT)

        self.play(Write(s16_bullet4), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Весь текст справа исчезает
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
        # СЛАЙД 18: Определение конфигурации алгоритма (от красного креста)
        # =====================================================================
        cfg_col_x = -0.55
        cfg_top_y = 0.72

        s18_header = align_inline_row([
            Text("Опр.", font_size=16, color=YELLOW),
            Text("Конфигурация алгоритма — тройка", font_size=16, color=BLUE_C),
            MathTex(r"\langle x,\ X\alpha,\ \pi \rangle", font_size=19, color=WHITE),
            Text(", где:", font_size=16, color=BLUE_C),
        ], buff=0.10)
        s18_header.move_to(np.array([cfg_col_x, cfg_top_y, 0]), aligned_edge=UL)

        self.play(Write(s18_header), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: Пояснение для x
        # =====================================================================
        s19_item = align_inline_row([
            Text("·", font_size=20, color=WHITE),
            MathTex(r"x \in \Sigma^*", font_size=23, color=WHITE),
            Text("— несчитанная часть слова", font_size=20, color=WHITE),
        ], buff=0.10)
        s19_item.next_to(s18_header, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(s19_item), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: Пояснение для X\alpha
        # =====================================================================
        s20_item = align_inline_row([
            Text("·", font_size=20, color=WHITE),
            MathTex(r"X\alpha & \in \Gamma^* \$", font_size=23, color=WHITE),
            Text("— магазин (", font_size=20, color=WHITE),
            MathTex(r"X", font_size=23, color=WHITE),
            Text("— сверху)", font_size=20, color=WHITE),
        ], buff=0.08)
        s20_item.next_to(s19_item, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(s20_item), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Пояснение для \pi
        # =====================================================================
        s21_item = align_inline_row([
            Text("·", font_size=20, color=WHITE),
            MathTex(r"\pi \in P^*", font_size=23, color=WHITE),
            Text("— левый вывод", font_size=20, color=WHITE),
        ], buff=0.10)
        s21_item.next_to(s20_item, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(s21_item), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 22: Конфигурация, изображённая на рисунке
        # =====================================================================
        s22_l1 = Text(
            "На рисунке изображена конфигурация:",
            font_size=20,
            color=BLUE_C
        )
        s22_l2 = MathTex(
            r"\langle u_1 \dots u_k x_1 \dots x_{|x|},\ X_{\mathrm{top}} \dots X_1 \$,\ \pi_1 \dots \pi_{\mathrm{last}} \rangle",
            font_size=26,
            color=WHITE
        )
        slide22_group = VGroup(s22_l1, s22_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.18
        )
        slide22_group.next_to(s21_item, DOWN, buff=0.32, aligned_edge=LEFT)

        self.play(Write(slide22_group), run_time=1.1)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 23: Всё начиная с "Опр. Конфигурация ..." исчезает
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
        # СЛАЙД 24: Определение отношения перехода \vdash на конфигурациях
        # =====================================================================
        def get_s24_baseline_y(item):
            if isinstance(item, MathTex):
                tex_s = item.tex_string.lstrip()
                # Если формула начинается с '(' или '\langle', берём следующий символ на базовой линии
                if (tex_s.startswith("(") or tex_s.startswith(r"\langle")) and len(item[0]) > 1:
                    return item[0][1].get_bottom()[1]
                return get_baseline_y(item)
            return get_baseline_y(item)

        def align_s24_row(items, buff=0.10):
            group = VGroup(*items)
            ref_y = get_s24_baseline_y(items[0])
            for i in range(1, len(items)):
                prev_item = items[i - 1]
                curr_item = items[i]
                curr_buff = 0.04 if (
                        isinstance(curr_item, Text)
                        and curr_item.text.lstrip().startswith(("-", ":", ",", ";", "."))
                ) else buff
                curr_item.next_to(prev_item, RIGHT, buff=curr_buff)
                dy = ref_y - get_s24_baseline_y(curr_item)
                curr_item.shift(UP * dy)
            return group

        # Часть 1: Определение шага \vdash
        s24_h1 = align_s24_row([
            MathTex(r"\vdash", font_size=20, color=WHITE),
            Text("- наименьшее рефлексивное транзитивное", font_size=20, color=BLUE_C),
        ], buff=0.10)
        s24_h2 = Text(
            "отношение на множестве конфигураций:",
            font_size=16,
            color=BLUE_C
        )
        s24_header_group = VGroup(s24_h1, s24_h2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        s24_header_group.move_to(np.array([cfg_col_x, cfg_top_y + 0.12, 0]), aligned_edge=UL)

        s24_quant = MathTex(
            r"\forall \langle x,\ X\alpha,\ \pi \rangle \in \Sigma^* \times \Gamma^* \$ \times P^*,\ "
            r"u \in \mathrm{FIRST}_{", r"k", r"}(x) :",
            font_size=22,
            color=WHITE
        )
        s24_quant[1].set_color(GREEN)
        s24_quant.next_to(s24_header_group, DOWN, buff=0.16, aligned_edge=LEFT)

        s24_rule1 = align_s24_row([
            MathTex(
                r"(1)\ \langle x,\ X\alpha,\ \pi \rangle \vdash \langle x,\ \beta\alpha,\ \pi i \rangle,",
                font_size=22,
                color=WHITE
            ),
            Text("если", font_size=16, color=BLUE_C),
            MathTex(r"M(X, u) = (\beta, i)", font_size=18, color=WHITE),
        ], buff=0.10)
        s24_rule1.next_to(s24_quant, DOWN, buff=0.14, aligned_edge=LEFT)

        s24_rule2 = align_s24_row([
            MathTex(
                r"(2)\ \langle x,\ a\alpha,\ \pi \rangle \vdash \langle x',\ \alpha,\ \pi \rangle,",
                font_size=22,
                color=WHITE
            ),
            Text("если", font_size=16, color=BLUE_C),
            MathTex(r"M(a, u) = \mathrm{pop}", font_size=22, color=WHITE),
            Text("и", font_size=16, color=BLUE_C),
            MathTex(r"x = ax'", font_size=22, color=WHITE),
        ], buff=0.10)
        s24_rule2.next_to(s24_rule1, DOWN, buff=0.12, aligned_edge=LEFT)

        s24_part1 = VGroup(s24_header_group, s24_quant, s24_rule1, s24_rule2)

        self.play(Write(s24_part1), run_time=1.4)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 25: Стартовая и завершающая конфигурации
        # =====================================================================
        s24_b1 = align_s24_row([
            Text("Положим всегда", font_size=16, color=BLUE_C),
            MathTex(r"M(\$, \varepsilon) = \mathrm{accept}", font_size=22, color=WHITE),
            Text("- допуск слова.", font_size=16, color=BLUE_C),
        ], buff=0.10)
        s24_b1.next_to(s24_rule2, DOWN, buff=0.24, aligned_edge=LEFT)

        s24_b2 = align_s24_row([
            Text("·", font_size=16, color=WHITE),
            MathTex(r"\langle \omega,\ S\$,\ \varepsilon \rangle", font_size=22, color=WHITE),
            Text("— стартовая конфигурация;", font_size=16, color=BLUE_C),
        ], buff=0.10)
        s24_b2.next_to(s24_b1, DOWN, buff=0.12, aligned_edge=LEFT)

        s24_b3 = align_s24_row([
            Text("·", font_size=16, color=WHITE),
            MathTex(r"\langle \varepsilon,\ \$,\ \pi \rangle", font_size=22, color=WHITE),
            Text("— завершающая конфигурация;", font_size=16, color=BLUE_C),
        ], buff=0.10)
        s24_b3.next_to(s24_b2, DOWN, buff=0.12, aligned_edge=LEFT)

        s24_b4 = align_s24_row([
            Text("Для LL(k)-грамматик верно:", font_size=16, color=WHITE),
            MathTex(
                r"S \vdash_l^{\pi} \omega \iff \langle \omega,\ S\$,\ \varepsilon \rangle \vdash \langle \varepsilon,\ \$,\ \pi \rangle.",
                font_size=22,
                color=WHITE
            ),
        ], buff=0.10)
        s24_b4.next_to(s24_b3, DOWN, buff=0.12, aligned_edge=LEFT)

        s25_group = VGroup(s24_b1, s24_b2, s24_b3, s24_b4)

        self.play(Write(s25_group), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 26: Ошибочная конфигурация
        # =====================================================================
        s24_err_l1 = align_s24_row([
            Text("Если достигнута конфигурация", font_size=16, color=BLUE_C),
            MathTex(r"\langle x,\ X\alpha,\ \pi \rangle,", font_size=22, color=WHITE),
            Text("в которой", font_size=16, color=BLUE_C),
        ], buff=0.10)
        s24_err_l2 = align_s24_row([
            MathTex(r"M(X, u) = \mathrm{error}", font_size=22, color=WHITE),
            Text("— разбор прерывается с ошибкой.", font_size=16, color=BLUE_C),
        ], buff=0.10)
        s24_err_group = VGroup(s24_err_l1, s24_err_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        s24_err_group.next_to(s24_b4, DOWN, buff=0.14, aligned_edge=LEFT)

        self.play(Write(s24_err_group), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 27: Все строчки справа и верхний заголовок исчезают
        # =====================================================================
        self.play(
            FadeOut(s24_part1),
            FadeOut(s25_group),
            FadeOut(s24_err_group),
            FadeOut(top_header),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 28: Заголовок "Пример", таблица 4x5, грамматика, старт и корень дерева
        # =====================================================================
        ex_header = Text("Пример", font_size=28, color=BLUE_C)
        ex_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        # Параметры расширения управляющей таблицы (на dx влево/вправо и на dy вверх/вниз)
        dx_table = 0.55
        dy_table = 0.35
        ex_table_w = table_w + 2 * dx_table  # 4.20
        ex_table_h = table_h + 2 * dy_table  # 2.15

        ex_table_box = Rectangle(
            width=ex_table_w,
            height=ex_table_h,
            color=BLUE_C,
            stroke_width=2.5,
            z_index=2
        ).move_to(np.array([table_x, table_y, 0]))
        table_box.set_z_index(2)

        # Сетка 4x5 внутри управляющей таблицы, фоны ячеек и их содержимое
        col_widths = [1.20, 1.05, 0.95, 1.00]
        row_height = ex_table_h / 5.0
        tbl_left = table_x - ex_table_w / 2.0
        tbl_top = table_y + ex_table_h / 2.0

        table_grid_lines = VGroup()
        for r in range(1, 5):
            y_line = tbl_top - r * row_height
            table_grid_lines.add(Line(
                np.array([tbl_left, y_line, 0]),
                np.array([tbl_left + ex_table_w, y_line, 0]),
                color=BLUE_C,
                stroke_width=1.5,
                stroke_opacity=0.6,
                z_index=2
            ))

        curr_x = tbl_left
        col_centers_x = []
        for c_idx, cw in enumerate(col_widths):
            col_centers_x.append(curr_x + cw / 2.0)
            curr_x += cw
            if c_idx < 3:
                table_grid_lines.add(Line(
                    np.array([curr_x, tbl_top, 0]),
                    np.array([curr_x, tbl_top - ex_table_h, 0]),
                    color=BLUE_C,
                    stroke_width=1.5,
                    stroke_opacity=0.6,
                    z_index=2
                ))

        row_centers_y = [tbl_top - (r + 0.5) * row_height for r in range(5)]

        # Тёмная палитра для ячеек таблицы
        DARKEST_BLUE = "#051124"  # базовый очень тёмно-синий цвет заголовков
        LIGHT_HDR_BLUE = "#143A66"  # приглушённый сине-голубой при выделении заголовка
        DARK_CELL_GREY = "#161616"  # тёмно-серый для выделения строки/столбца и ячейки LL(1)
        INTER_CELL_GREY = "#2C2C2C"  # чуть более светлый тёмно-серый на пересечении
        ERROR_CELL_RED = "#7A1C1C"  # красный для выделения ячейки error при ошибке

        table_cell_bgs = []
        table_bgs_group = VGroup()
        for r in range(5):
            bg_row = []
            for c in range(4):
                bg_rect = Rectangle(
                    width=col_widths[c],
                    height=row_height,
                    stroke_width=0,
                    fill_color=BLACK,
                    fill_opacity=1.0,
                    z_index=1
                ).move_to(np.array([col_centers_x[c], row_centers_y[r], 0]))
                bg_row.append(bg_rect)
                table_bgs_group.add(bg_rect)
            table_cell_bgs.append(bg_row)
        self.add(table_bgs_group)

        table_cells_content = [
            [
                Text("LL(1)", font_size=14, color=WHITE),
                MathTex("a", font_size=20, color=WHITE),
                MathTex("b", font_size=20, color=WHITE),
                MathTex(r"\varepsilon", font_size=20, color=WHITE),
            ],
            [
                MathTex("S", font_size=20, color=WHITE),
                MathTex(r"aSbS,\ 1", font_size=18, color=WHITE),
                MathTex(r"\varepsilon,\ 2", font_size=18, color=WHITE),
                MathTex(r"\varepsilon,\ 2", font_size=18, color=WHITE),
            ],
            [
                MathTex("a", font_size=20, color=WHITE),
                MathTex(r"\mathrm{pop}", font_size=18, color=WHITE),
                MathTex(r"\mathrm{error}", font_size=18, color=GREY_C),
                MathTex(r"\mathrm{error}", font_size=18, color=GREY_C),
            ],
            [
                MathTex("b", font_size=20, color=WHITE),
                MathTex(r"\mathrm{error}", font_size=18, color=GREY_C),
                MathTex(r"\mathrm{pop}", font_size=18, color=WHITE),
                MathTex(r"\mathrm{error}", font_size=18, color=GREY_C),
            ],
            [
                MathTex(r"\$", font_size=20, color=WHITE),
                MathTex(r"\mathrm{error}", font_size=18, color=GREY_C),
                MathTex(r"\mathrm{error}", font_size=18, color=GREY_C),
                MathTex(r"\mathrm{accept}", font_size=18, color=WHITE),
            ],
        ]

        table_entries_group = VGroup()
        for r in range(5):
            for c in range(4):
                cell_mob = table_cells_content[r][c]
                cell_mob.set_z_index(3)
                cell_mob.move_to(np.array([col_centers_x[c], row_centers_y[r], 0]))
                table_entries_group.add(cell_mob)

        # 1. Входная лента (ширина одного окна предпросмотра строго равна шагу ex_char_dx)
        ex_tape_y = tape_y + dy_table
        ex_tape_baseline_y = tape_baseline_y + dy_table
        ex_char_dx = 0.44
        ex_tape_left_x = div1_x
        ex_div2_x = div1_x + ex_char_dx
        ex_u_center_x = div1_x + 0.5 * ex_char_dx

        def build_word_mobs(word_chars_list):
            grp = VGroup()
            for idx, ch in enumerate(word_chars_list):
                ch_x = ex_u_center_x + idx * ex_char_dx
                ch_color = GREEN if idx == 0 else WHITE
                ch_mob = MathTex(ch, font_size=22, color=ch_color)
                ch_mob.move_to(np.array([ch_x, ex_tape_y, 0]))
                ch_mob.shift(UP * (ex_tape_baseline_y - ch_mob[0][0].get_bottom()[1]))
                grp.add(ch_mob)
            return grp

        def make_tape_geometry(num_chars):
            right_x = div1_x + num_chars * ex_char_dx
            box = Rectangle(
                width=right_x - ex_tape_left_x,
                height=tape_h,
                color=BLUE_C,
                stroke_width=2.5
            ).move_to(np.array([(ex_tape_left_x + right_x) / 2.0, ex_tape_y, 0]))

            d2 = Line(
                np.array([ex_div2_x, ex_tape_y - tape_h / 2.0, 0]),
                np.array([ex_div2_x, ex_tape_y + tape_h / 2.0, 0]),
                color=BLUE_C,
                stroke_width=2.5
            )
            lbl_pos = np.array([
                ex_u_center_x,
                tape_y + tape_h / 2.0 + 0.48 + dy_table,
                0
            ])
            apex = np.array([
                ex_u_center_x,
                lbl_pos[1] - lookahead_brace_lbl.height / 2.0 - 0.05,
                0
            ])
            l_left = Line(
                apex,
                np.array([div1_x, ex_tape_y + tape_h / 2.0, 0]),
                color=WHITE,
                stroke_width=2.0
            )
            l_right = Line(
                apex,
                np.array([ex_div2_x, ex_tape_y + tape_h / 2.0, 0]),
                color=WHITE,
                stroke_width=2.0
            )
            return box, d2, lbl_pos, l_left, l_right

        ex_word_strs = ["a", "b", "a", "a", "b", "b"]
        ex_word_mobs = build_word_mobs(ex_word_strs)
        (
            ex_omega_box,
            ex_tape_div2,
            ex_lbl_target_pos,
            ex_lookahead_line_left,
            ex_lookahead_line_right
        ) = make_tape_geometry(len(ex_word_strs))

        ex_tape_div1 = Line(
            np.array([div1_x, ex_tape_y - tape_h / 2.0, 0]),
            np.array([div1_x, ex_tape_y + tape_h / 2.0, 0]),
            color=BLUE_C,
            stroke_width=2.5
        )

        # 2. Магазин (окошко с S по центру стрелки y_stk_top, под ним $)
        ex_stack_x = stack_x - dx_table
        ex_cell_h = 0.42
        ex_stack_top_y = y_stk_top + ex_cell_h / 2.0
        ex_stack_div_y = y_stk_top - ex_cell_h / 2.0
        ex_dno_y = ex_stack_div_y - ex_cell_h / 2.0

        def make_stack_rect(num_cells):
            bot_y = ex_stack_top_y - num_cells * ex_cell_h
            return Rectangle(
                width=stack_w,
                height=ex_stack_top_y - bot_y,
                color=BLUE_C,
                stroke_width=2.5
            ).move_to(np.array([ex_stack_x, (ex_stack_top_y + bot_y) / 2.0, 0]))

        ex_stack_box = make_stack_rect(2)

        ex_stack_div = Line(
            np.array([ex_stack_x - stack_w / 2.0, ex_stack_div_y, 0]),
            np.array([ex_stack_x + stack_w / 2.0, ex_stack_div_y, 0]),
            color=BLUE_C,
            stroke_width=2.0
        )

        ex_stk_S = MathTex("S", font_size=21, color=WHITE).move_to(
            np.array([ex_stack_x, y_stk_top, 0])
        )

        # 3. Выходная лента \pi (сдвигается вниз на dy_table, левый край съезжает к pi_div_x)
        ex_pi_y = pi_y - dy_table
        ex_pi_right_x = pi_x + pi_w / 2.0
        ex_pi_left_x = pi_div_x
        pi_step_dx = 0.34

        def make_pi_rect(left_edge_x):
            return Rectangle(
                width=ex_pi_right_x - left_edge_x,
                height=pi_h,
                color=BLUE_C,
                stroke_width=2.5
            ).move_to(np.array([(left_edge_x + ex_pi_right_x) / 2.0, ex_pi_y, 0]))

        ex_pi_box = make_pi_rect(ex_pi_left_x)

        ex_pi_div = Line(
            np.array([pi_div_x, ex_pi_y - pi_h / 2.0, 0]),
            np.array([pi_div_x, ex_pi_y + pi_h / 2.0, 0]),
            color=BLUE_C,
            stroke_width=2.5
        )

        # 4. Грамматика и входное слово + список конфигураций + дерево вывода справа от них
        ex_rule1_mob = MathTex(r"(1)\ S \rightarrow aSbS", font_size=24, color=BLUE_C)
        ex_rule2_mob = MathTex(r"(2)\ S \rightarrow \varepsilon", font_size=24, color=BLUE_C)
        ex_omega_mob = MathTex(r"\omega = abaabb", font_size=24, color=WHITE)
        ex_grammar_info = VGroup(ex_rule1_mob, ex_rule2_mob, ex_omega_mob).arrange(
            DOWN, aligned_edge=LEFT, buff=0.24
        )
        ex_grammar_info.move_to(np.array([-0.55, 2.20, 0]), aligned_edge=UL)

        cfg_vdash_x = 1.75
        cfg_top_list_y = 2.72
        cfg_row_dy = 0.36
        cfg_list_font_size = 17

        def make_trace_cfg_line(rem_w, stk_s, pi_s, step_idx):
            y_pos = cfg_top_list_y - step_idx * cfg_row_dy
            vdash_mob = MathTex(r"\vdash", font_size=cfg_list_font_size, color=WHITE).move_to(
                np.array([cfg_vdash_x, y_pos, 0])
            )
            tuple_mob = MathTex(
                rf"\langle {rem_w},\ {stk_s},\ {pi_s} \rangle",
                font_size=cfg_list_font_size,
                color=WHITE
            )
            tuple_mob.next_to(vdash_mob, RIGHT, buff=0.08)
            tuple_mob.shift(UP * (y_pos - tuple_mob.get_center()[1]))
            if step_idx == 0:
                start_lbl = Text("стартовая конфигурация", font_size=15, color=BLUE_C)
                start_lbl.next_to(tuple_mob, UP, buff=0.12)
                start_lbl.align_to(vdash_mob, LEFT)
                return VGroup(start_lbl, tuple_mob)
            return VGroup(vdash_mob, tuple_mob)

        # Функции построения дерева вывода (в стиле FormalLanguages_12_01) справа от конфигураций
        tree_x = 5.45
        tree_top_y = 2.50
        tree_level_dy = 0.48
        tree_char_dx = 0.31

        def build_tree_row(tokens, center_x, y):
            row_group = VGroup()
            n = len(tokens)
            base_y = y - 0.09
            for idx, tok in enumerate(tokens):
                x = center_x + (idx - (n - 1) / 2.0) * tree_char_dx
                c_col = WHITE if tok == "S" else BLUE_C
                mob = MathTex(tok, font_size=22, color=c_col)
                mob.move_to(np.array([x, y, 0]))
                mob.shift(UP * (base_y - mob.get_bottom()[1]))
                row_group.add(mob)
            return row_group

        def build_step_triangle(parent_mob, child_row, start_idx, rhs_len, rule_num, y_parent, y_child):
            top_pt = np.array([parent_mob.get_center()[0], y_parent - 0.10, 0])
            base_y = y_child + 0.11

            if rhs_len > 1:
                left_x = child_row[start_idx].get_center()[0] - 0.06
                right_x = child_row[start_idx + rhs_len - 1].get_center()[0] + 0.06
            else:
                cx = child_row[start_idx].get_center()[0]
                left_x = cx - 0.18
                right_x = cx + 0.18

            bl_pt = np.array([left_x, base_y, 0])
            br_pt = np.array([right_x, base_y, 0])

            tri = Polygon(top_pt, bl_pt, br_pt, color=BLUE_C, stroke_width=2)
            num_pos = np.array([
                (top_pt[0] + bl_pt[0] + br_pt[0]) / 3.0,
                base_y + 0.36 * (top_pt[1] - base_y),
                0
            ])
            num_txt = Text(str(rule_num), font_size=13, color=WHITE).move_to(num_pos)
            return tri, num_txt

        def build_gray_links(prev_row, curr_row, links, y_parent, y_child):
            lines = VGroup()
            for p_idx, c_idx in links:
                start_pt = np.array([prev_row[p_idx].get_center()[0], y_parent - 0.10, 0])
                end_pt = np.array([curr_row[c_idx].get_center()[0], y_child + 0.11, 0])
                line = Line(start_pt, end_pt, color=GRAY, stroke_width=2.0, stroke_opacity=0.5)
                lines.add(line)
            return lines

        start_cfg_mob = make_trace_cfg_line("abaabb", r"S\$", r"\varepsilon", step_idx=0)
        tree_root_row_29 = build_tree_row(["S"], tree_x, tree_top_y)

        old_tape_symbols = VGroup(
            tok_v_dots, tok_v_last,
            tok_u1, tok_u2, tok_u_dots, tok_ukm1, tok_uk,
            tok_x1, tok_x2, tok_x_dots, tok_x_prev, tok_x_last
        )
        old_stack_symbols = VGroup(stk_top_m1, stk_dots, stk_x2, stk_x1)
        old_pi_symbols = VGroup(tok_pi1, tok_pi_dots, tok_pi_last)

        self.play(
            Write(ex_header),
            # Входная лента и верхняя стрелка
            FadeOut(old_tape_symbols),
            Transform(omega_box, ex_omega_box),
            Transform(tape_div1, ex_tape_div1),
            Transform(tape_div2, ex_tape_div2),
            Transform(lookahead_line_left, ex_lookahead_line_left),
            Transform(lookahead_line_right, ex_lookahead_line_right),
            lookahead_brace_lbl.animate.move_to(ex_lbl_target_pos),
            arr_omega_to_table.animate.shift(UP * dy_table),
            Write(ex_word_mobs),
            # Магазин и боковая стрелка
            FadeOut(old_stack_symbols),
            ReplacementTransform(stk_top, ex_stk_S),
            stk_dno.animate.move_to(np.array([ex_stack_x, ex_dno_y, 0])),
            Transform(stack_box, ex_stack_box),
            Transform(stack_div, ex_stack_div),
            arr_stack_to_table.animate.shift(LEFT * dx_table),
            # Выходная лента и нижняя стрелка
            FadeOut(old_pi_symbols),
            Transform(pi_box, ex_pi_box),
            Transform(pi_div, ex_pi_div),
            arr_table_to_pi.animate.shift(DOWN * dy_table),
            # Расширение управляющей таблицы и появление ячеек 4x5
            FadeOut(table_lbl),
            Transform(table_box, ex_table_box),
            Create(table_grid_lines),
            Write(table_entries_group),
            # Грамматика, стартовая конфигурация и корень дерева вывода справа
            Write(ex_grammar_info),
            Write(start_cfg_mob),
            Write(tree_root_row_29),
            run_time=1.5
        )

        # Сразу после появления таблицы подкрашиваем 1-ю строку и 1-й столбец самым тёмно-синим,
        # а ячейку LL(1) — тёмно-серым
        header_color_anims = [
            table_cell_bgs[0][0].animate.set_fill(DARK_CELL_GREY, opacity=1.0)
        ]
        for c in range(1, 4):
            header_color_anims.append(
                table_cell_bgs[0][c].animate.set_fill(DARKEST_BLUE, opacity=1.0)
            )
        for r in range(1, 5):
            header_color_anims.append(
                table_cell_bgs[r][0].animate.set_fill(DARKEST_BLUE, opacity=1.0)
            )

        self.play(*header_color_anims, run_time=0.8)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # Вспомогательные функции для трассировки слова и построения дерева
        # =====================================================================
        row_map = {"S": 1, "a": 2, "b": 3, "$": 4}
        col_map = {"a": 1, "b": 2, "eps": 3}

        def animate_table_lookup(top_sym, la_sym, is_error=False):
            r_idx = row_map[top_sym]
            c_idx = col_map[la_sym]

            hdr_bgs = [table_cell_bgs[r_idx][0], table_cell_bgs[0][c_idx]]
            rc_bgs = (
                    [table_cell_bgs[r_idx][c] for c in range(1, 4) if c != c_idx]
                    + [table_cell_bgs[r][c_idx] for r in range(1, 5) if r != r_idx]
            )
            inter_bg = table_cell_bgs[r_idx][c_idx]
            inter_color = ERROR_CELL_RED if is_error else INTER_CELL_GREY

            self.play(
                *[bg.animate.set_fill(LIGHT_HDR_BLUE, opacity=1.0) for bg in hdr_bgs],
                *[bg.animate.set_fill(DARK_CELL_GREY, opacity=1.0) for bg in rc_bgs],
                inter_bg.animate.set_fill(inter_color, opacity=1.0),
                run_time=0.60
            )
            self.wait(0.30)
            self.play(
                *[bg.animate.set_fill(DARKEST_BLUE, opacity=1.0) for bg in hdr_bgs],
                *[bg.animate.set_fill(BLACK, opacity=1.0) for bg in rc_bgs],
                inter_bg.animate.set_fill(BLACK, opacity=1.0),
                run_time=0.45
            )

        def run_word_trace(
                word_chars_list,
                word_mobs,
                init_stk_S,
                start_cfg,
                init_tree_row,
                trace_steps,
                end_status="accept"
        ):
            stack_mobs = [init_stk_S, stk_dno]
            stack_syms = ["S", "$"]
            pi_mobs = []
            cfg_lines = VGroup(start_cfg)
            tree_rows = [init_tree_row]
            tree_all_mobs = VGroup(init_tree_row)
            curr_pi_left_x = ex_pi_left_x
            read_idx = 0

            for step_i, step_data in enumerate(trace_steps, start=1):
                curr_top_sym = stack_syms[0]
                curr_la_sym = word_chars_list[read_idx] if read_idx < len(word_chars_list) else "eps"
                animate_table_lookup(curr_top_sym, curr_la_sym, is_error=False)

                action_type = step_data[0]

                if action_type == "rule":
                    _, r_num, rhs_tokens, r_tex, rem_w, stk_s, pi_s, tree_info = step_data
                    t_tokens, exp_idx, child_start, rhs_len, gray_links, next_term_coord = tree_info

                    cfg_line_mob = make_trace_cfg_line(rem_w, stk_s, pi_s, step_idx=step_i)
                    cfg_lines.add(cfg_line_mob)

                    top_mob = stack_mobs[0]
                    parent_tree_mob = tree_rows[-1][exp_idx]

                    rule_above = MathTex(r_tex, font_size=20, color=RED)
                    rule_above.next_to(stack_box, UP, buff=0.22)
                    rule_above.set_x(ex_stack_x)

                    # 1. Верхний нетерминал в магазине и соответствующий S в дереве краснеют
                    self.play(
                        top_mob.animate.set_color(RED),
                        parent_tree_mob.animate.set_color(RED),
                        Write(rule_above),
                        run_time=0.55
                    )

                    # Подготовка нового уровня дерева вывода
                    lvl_idx = len(tree_rows)
                    y_prev = tree_top_y - (lvl_idx - 1) * tree_level_dy
                    y_curr = tree_top_y - lvl_idx * tree_level_dy

                    new_tree_row = build_tree_row(t_tokens, tree_x, y_curr)
                    for c_i in range(child_start, child_start + rhs_len):
                        new_tree_row[c_i].set_color(RED)

                    tri, num_txt = build_step_triangle(
                        parent_tree_mob, new_tree_row, child_start, rhs_len, int(r_num), y_prev, y_curr
                    )
                    g_lines = build_gray_links(tree_rows[-1], new_tree_row, gray_links, y_prev, y_curr)

                    tree_rows.append(new_tree_row)
                    tree_all_mobs.add(tri, num_txt, new_tree_row)
                    tree_create_anims = [Create(tri), Write(num_txt), Write(new_tree_row)]
                    if len(g_lines) > 0:
                        tree_all_mobs.add(g_lines)
                        tree_create_anims.append(Create(g_lines))

                    new_pi_mob = MathTex(r_num, font_size=21, color=RED).move_to(
                        np.array([pi_div_x + 0.55 * pi_step_dx, ex_pi_y, 0])
                    )

                    if len(rhs_tokens) > 0:
                        rhs_group = VGroup()
                        for j, tok_str in enumerate(rhs_tokens):
                            m = MathTex(tok_str, font_size=21, color=RED).move_to(
                                np.array([ex_stack_x, y_stk_top - j * ex_cell_h, 0])
                            )
                            rhs_group.add(m)

                        delta_cells = len(rhs_tokens) - 1
                        new_total_cells = len(stack_mobs) + delta_cells
                        target_stk_box = make_stack_rect(new_total_cells)

                        shift_down_anims = [
                            m.animate.shift(DOWN * (delta_cells * ex_cell_h))
                            for m in stack_mobs[1:]
                        ]

                        self.play(
                            ReplacementTransform(top_mob, rhs_group),
                            *shift_down_anims,
                            Transform(stack_box, target_stk_box),
                            Write(new_pi_mob),
                            Write(cfg_line_mob),
                            *tree_create_anims,
                            run_time=0.80
                        )

                        curr_pi_left_x -= pi_step_dx
                        target_pi_box = make_pi_rect(curr_pi_left_x)
                        pi_shift_anims = [m.animate.shift(LEFT * pi_step_dx) for m in pi_mobs]

                        # В дереве: раскрытый S возвращается в белый цвет, первый терминал 'a'
                        # становится GREEN (он теперь на вершине магазина и равен lookahead),
                        # остальные узлы правила принимают свои базовые цвета
                        tree_settle_anims = [
                            parent_tree_mob.animate.set_color(WHITE),
                            new_tree_row[0].animate.set_color(GREEN),
                            new_tree_row[1].animate.set_color(WHITE),
                            new_tree_row[2].animate.set_color(BLUE_C),
                            new_tree_row[3].animate.set_color(WHITE),
                        ]

                        self.play(
                            rhs_group[0].animate.set_color(WHITE).set_opacity(1.0),
                            *[m.animate.set_color(WHITE).set_opacity(v_opacity) for m in rhs_group[1:]],
                            FadeOut(rule_above),
                            *pi_shift_anims,
                            new_pi_mob.animate.shift(LEFT * pi_step_dx).set_color(WHITE).set_opacity(v_opacity),
                            Transform(pi_box, target_pi_box),
                            *tree_settle_anims,
                            run_time=0.75
                        )

                        stack_mobs = list(rhs_group) + stack_mobs[1:]
                        stack_syms = list(rhs_tokens) + stack_syms[1:]
                        pi_mobs.append(new_pi_mob)

                    else:
                        eps_mob = MathTex(r"\varepsilon", font_size=21, color=RED).move_to(
                            np.array([ex_stack_x, y_stk_top, 0])
                        )

                        self.play(
                            ReplacementTransform(top_mob, eps_mob),
                            Write(new_pi_mob),
                            Write(cfg_line_mob),
                            *tree_create_anims,
                            run_time=0.70
                        )

                        new_total_cells = len(stack_mobs) - 1
                        target_stk_box = make_stack_rect(new_total_cells)

                        shift_up_anims = [
                                             stack_mobs[1].animate.shift(UP * ex_cell_h).set_opacity(1.0)
                                         ] + [
                                             m.animate.shift(UP * ex_cell_h)
                                             for m in stack_mobs[2:]
                                         ]

                        curr_pi_left_x -= pi_step_dx
                        target_pi_box = make_pi_rect(curr_pi_left_x)
                        pi_shift_anims = [m.animate.shift(LEFT * pi_step_dx) for m in pi_mobs]

                        # В дереве: \varepsilon становится полупрозрачным, а следующий терминал 'b'
                        # (если он вышел на вершину магазина и совпадает с lookahead) становится GREEN
                        tree_settle_anims = [
                            parent_tree_mob.animate.set_color(WHITE),
                            new_tree_row[0].animate.set_color(BLUE_C).set_opacity(v_opacity),
                        ]
                        if next_term_coord is not None:
                            tr_r, tr_c = next_term_coord
                            tree_settle_anims.append(tree_rows[tr_r][tr_c].animate.set_color(GREEN))

                        self.play(
                            eps_mob.animate.shift(RIGHT * 0.55).set_opacity(0.0),
                            FadeOut(rule_above),
                            *shift_up_anims,
                            Transform(stack_box, target_stk_box),
                            *pi_shift_anims,
                            new_pi_mob.animate.shift(LEFT * pi_step_dx).set_color(WHITE).set_opacity(v_opacity),
                            Transform(pi_box, target_pi_box),
                            *tree_settle_anims,
                            run_time=0.80
                        )
                        self.remove(eps_mob)

                        stack_mobs = stack_mobs[1:]
                        stack_syms = stack_syms[1:]
                        pi_mobs.append(new_pi_mob)

                elif action_type == "pop":
                    _, rem_w, stk_s, pi_s, pop_tree_coord, next_term_coord = step_data
                    cfg_line_mob = make_trace_cfg_line(rem_w, stk_s, pi_s, step_idx=step_i)
                    cfg_lines.add(cfg_line_mob)

                    top_mob = stack_mobs[0]
                    curr_word_mob = word_mobs[read_idx]
                    pop_r, pop_c = pop_tree_coord
                    pop_tree_mob = tree_rows[pop_r][pop_c]

                    # 1. Терминал в магазине, во входном слове и в дереве подсвечивается красным
                    self.play(
                        top_mob.animate.set_color(RED),
                        curr_word_mob.animate.set_color(RED),
                        pop_tree_mob.animate.set_color(RED),
                        run_time=0.50
                    )
                    self.play(
                        top_mob.animate.set_color(WHITE),
                        run_time=0.25
                    )

                    new_total_cells = len(stack_mobs) - 1
                    target_stk_box = make_stack_rect(new_total_cells)

                    shift_up_anims = [
                                         stack_mobs[1].animate.shift(UP * ex_cell_h).set_opacity(1.0)
                                     ] + [
                                         m.animate.shift(UP * ex_cell_h)
                                         for m in stack_mobs[2:]
                                     ]

                    word_anims = []
                    for idx, w_mob in enumerate(word_mobs):
                        if idx < read_idx:
                            word_anims.append(w_mob.animate.shift(LEFT * ex_char_dx))
                        elif idx == read_idx:
                            word_anims.append(
                                w_mob.animate.shift(LEFT * ex_char_dx).set_color(WHITE).set_opacity(v_opacity)
                            )
                        elif idx == read_idx + 1:
                            word_anims.append(
                                w_mob.animate.shift(LEFT * ex_char_dx).set_color(GREEN)
                            )
                        else:
                            word_anims.append(w_mob.animate.shift(LEFT * ex_char_dx))

                    if read_idx == len(word_chars_list) - 1:
                        eps_div2_x = div1_x + 0.16
                        eps_tape_left_x = div1_x - len(word_chars_list) * ex_char_dx
                        eps_omega_box = Rectangle(
                            width=eps_div2_x - eps_tape_left_x,
                            height=tape_h,
                            color=BLUE_C,
                            stroke_width=2.5
                        ).move_to(np.array([(eps_tape_left_x + eps_div2_x) / 2.0, ex_tape_y, 0]))

                        eps_tape_div2 = Line(
                            np.array([eps_div2_x, ex_tape_y - tape_h / 2.0, 0]),
                            np.array([eps_div2_x, ex_tape_y + tape_h / 2.0, 0]),
                            color=BLUE_C,
                            stroke_width=2.5
                        )
                        eps_u_center_x = (div1_x + eps_div2_x) / 2.0
                        eps_lbl_pos = np.array([
                            eps_u_center_x,
                            lookahead_brace_lbl.get_center()[1],
                            0
                        ])
                        eps_apex_pt = np.array([
                            eps_u_center_x,
                            lookahead_brace_lbl.get_bottom()[1] - 0.05,
                            0
                        ])
                        eps_line_left = Line(
                            eps_apex_pt,
                            np.array([div1_x, ex_tape_y + tape_h / 2.0, 0]),
                            color=WHITE,
                            stroke_width=2.0
                        )
                        eps_line_right = Line(
                            eps_apex_pt,
                            np.array([eps_div2_x, ex_tape_y + tape_h / 2.0, 0]),
                            color=WHITE,
                            stroke_width=2.0
                        )
                        tape_box_anims = [
                            Transform(omega_box, eps_omega_box),
                            Transform(tape_div2, eps_tape_div2),
                            Transform(lookahead_line_left, eps_line_left),
                            Transform(lookahead_line_right, eps_line_right),
                            lookahead_brace_lbl.animate.move_to(eps_lbl_pos),
                        ]
                    else:
                        tape_box_anims = [omega_box.animate.shift(LEFT * ex_char_dx)]

                    tree_pop_anims = [
                        pop_tree_mob.animate.set_color(BLUE_C).set_opacity(v_opacity)
                    ]
                    if next_term_coord is not None:
                        nt_r, nt_c = next_term_coord
                        tree_pop_anims.append(tree_rows[nt_r][nt_c].animate.set_color(GREEN))

                    self.play(
                        *word_anims,
                        *tape_box_anims,
                        top_mob.animate.shift(RIGHT * 0.55).set_color(RED).set_opacity(0.0),
                        *shift_up_anims,
                        Transform(stack_box, target_stk_box),
                        Write(cfg_line_mob),
                        *tree_pop_anims,
                        run_time=0.85
                    )
                    self.remove(top_mob)

                    stack_mobs = stack_mobs[1:]
                    stack_syms = stack_syms[1:]
                    read_idx += 1

                self.wait(0.25)

            # Финальное обращение к таблице и подпись ПОД последней конфигурацией (без "-")
            last_cfg_mob = cfg_lines[-1]
            if end_status == "accept":
                animate_table_lookup("$", "eps", is_error=False)
                end_lbl = Text("завершающая конфигурация", font_size=15, color=BLUE_C)
                end_lbl.next_to(last_cfg_mob, DOWN, buff=0.14)
                end_lbl.align_to(last_cfg_mob[0], LEFT)
                self.play(Write(end_lbl), run_time=0.6)
                cfg_lines.add(end_lbl)
            else:
                curr_top_sym = stack_syms[0]
                curr_la_sym = word_chars_list[read_idx] if read_idx < len(word_chars_list) else "eps"
                animate_table_lookup(curr_top_sym, curr_la_sym, is_error=True)
                err_lbl = Text("ошибка", font_size=15, color=RED)
                err_lbl.next_to(last_cfg_mob, DOWN, buff=0.14)
                err_lbl.align_to(last_cfg_mob[0], LEFT)
                self.play(Write(err_lbl), run_time=0.6)
                cfg_lines.add(err_lbl)

            return cfg_lines, VGroup(*pi_mobs), stack_mobs, tree_all_mobs

        # =====================================================================
        # СЛАЙД 29: Пошаговая трассировка разбора слова \omega = abaabb и дерева вывода
        # =====================================================================
        trace_steps_abaabb = [
            (
                "rule", "1", ["a", "S", "b", "S"], r"S \rightarrow aSbS",
                "abaabb", r"aSbS\$", "1",
                (["a", "S", "b", "S"], 0, 0, 4, [], (1, 0))
            ),
            ("pop", "baabb", r"SbS\$", "1", (1, 0), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "baabb", r"bS\$", "12",
                ([r"\varepsilon", "S"], 1, 0, 1, [(3, 1)], (1, 2))
            ),
            ("pop", "aabb", r"S\$", "12", (1, 2), None),
            (
                "rule", "1", ["a", "S", "b", "S"], r"S \rightarrow aSbS",
                "aabb", r"aSbS\$", "121",
                (["a", "S", "b", "S"], 1, 0, 4, [], (3, 0))
            ),
            ("pop", "abb", r"SbS\$", "121", (3, 0), None),
            (
                "rule", "1", ["a", "S", "b", "S"], r"S \rightarrow aSbS",
                "abb", r"aSbSbS\$", "1211",
                (["a", "S", "b", "S", "S"], 1, 0, 4, [(3, 4)], (4, 0))
            ),
            ("pop", "bb", r"SbSbS\$", "1211", (4, 0), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "bb", r"bSbS\$", "12112",
                ([r"\varepsilon", "S", "S"], 1, 0, 1, [(3, 1), (4, 2)], (4, 2))
            ),
            ("pop", "b", r"SbS\$", "12112", (4, 2), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "b", r"bS\$", "121122",
                ([r"\varepsilon", "S"], 1, 0, 1, [(2, 1)], (3, 2))
            ),
            ("pop", r"\varepsilon", r"S\$", "121122", (3, 2), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                r"\varepsilon", r"\$", "1211222",
                ([r"\varepsilon"], 1, 0, 1, [], None)
            ),
        ]

        cfg_lines_29, pi_group_29, rem_stack_29, tree_group_29 = run_word_trace(
            ex_word_strs,
            ex_word_mobs,
            ex_stk_S,
            start_cfg_mob,
            tree_root_row_29,
            trace_steps_abaabb,
            end_status="accept"
        )

        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 30: Исчезновение списка конфигураций и дерева первого разбора,
        #           подготовка стартовой конфигурации для слова \omega = ababab
        # =====================================================================
        word_strs_30 = ["a", "b", "a", "b", "a", "b"]
        word_mobs_30 = build_word_mobs(word_strs_30)
        (
            box_30,
            div2_30,
            lbl_pos_30,
            l_left_30,
            l_right_30
        ) = make_tape_geometry(len(word_strs_30))

        stk_S_30 = MathTex("S", font_size=21, color=WHITE).move_to(
            np.array([ex_stack_x, y_stk_top, 0])
        )
        new_omega_mob_30 = MathTex(r"\omega = ababab", font_size=24, color=WHITE)
        new_omega_mob_30.move_to(ex_omega_mob, aligned_edge=LEFT)
        start_cfg_30 = make_trace_cfg_line("ababab", r"S\$", r"\varepsilon", step_idx=0)
        tree_root_row_30 = build_tree_row(["S"], tree_x, tree_top_y)

        self.play(
            FadeOut(cfg_lines_29),
            FadeOut(tree_group_29),
            FadeOut(ex_word_mobs),
            FadeOut(pi_group_29),
            ReplacementTransform(ex_omega_mob, new_omega_mob_30),
            Transform(omega_box, box_30),
            Transform(tape_div2, div2_30),
            Transform(lookahead_line_left, l_left_30),
            Transform(lookahead_line_right, l_right_30),
            lookahead_brace_lbl.animate.move_to(lbl_pos_30),
            Write(word_mobs_30),
            Write(stk_S_30),
            stk_dno.animate.move_to(np.array([ex_stack_x, ex_dno_y, 0])).set_opacity(v_opacity),
            Transform(stack_box, make_stack_rect(2)),
            Transform(pi_box, make_pi_rect(ex_pi_left_x)),
            Write(start_cfg_30),
            Write(tree_root_row_30),
            run_time=1.2
        )
        ex_omega_mob = new_omega_mob_30
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 31: Трассировка разбора слова \omega = ababab и дерева вывода
        # =====================================================================
        trace_steps_ababab = [
            (
                "rule", "1", ["a", "S", "b", "S"], r"S \rightarrow aSbS",
                "ababab", r"aSbS\$", "1",
                (["a", "S", "b", "S"], 0, 0, 4, [], (1, 0))
            ),
            ("pop", "babab", r"SbS\$", "1", (1, 0), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "babab", r"bS\$", "12",
                ([r"\varepsilon", "S"], 1, 0, 1, [(3, 1)], (1, 2))
            ),
            ("pop", "abab", r"S\$", "12", (1, 2), None),
            (
                "rule", "1", ["a", "S", "b", "S"], r"S \rightarrow aSbS",
                "abab", r"aSbS\$", "121",
                (["a", "S", "b", "S"], 1, 0, 4, [], (3, 0))
            ),
            ("pop", "bab", r"SbS\$", "121", (3, 0), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "bab", r"bS\$", "1212",
                ([r"\varepsilon", "S"], 1, 0, 1, [(3, 1)], (3, 2))
            ),
            ("pop", "ab", r"S\$", "1212", (3, 2), None),
            (
                "rule", "1", ["a", "S", "b", "S"], r"S \rightarrow aSbS",
                "ab", r"aSbS\$", "12121",
                (["a", "S", "b", "S"], 1, 0, 4, [], (5, 0))
            ),
            ("pop", "b", r"SbS\$", "12121", (5, 0), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "b", r"bS\$", "121212",
                ([r"\varepsilon", "S"], 1, 0, 1, [(3, 1)], (5, 2))
            ),
            ("pop", r"\varepsilon", r"S\$", "121212", (5, 2), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                r"\varepsilon", r"\$", "1212122",
                ([r"\varepsilon"], 1, 0, 1, [], None)
            ),
        ]

        cfg_lines_31, pi_group_31, rem_stack_31, tree_group_31 = run_word_trace(
            word_strs_30,
            word_mobs_30,
            stk_S_30,
            start_cfg_30,
            tree_root_row_30,
            trace_steps_ababab,
            end_status="accept"
        )

        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 32: Исчезновение списка конфигураций и дерева второго разбора,
        #           подготовка стартовой конфигурации для слова \omega = ababb
        # =====================================================================
        word_strs_32 = ["a", "b", "a", "b", "b"]
        word_mobs_32 = build_word_mobs(word_strs_32)
        (
            box_32,
            div2_32,
            lbl_pos_32,
            l_left_32,
            l_right_32
        ) = make_tape_geometry(len(word_strs_32))

        stk_S_32 = MathTex("S", font_size=21, color=WHITE).move_to(
            np.array([ex_stack_x, y_stk_top, 0])
        )
        new_omega_mob_32 = MathTex(r"\omega = ababb", font_size=24, color=WHITE)
        new_omega_mob_32.move_to(ex_omega_mob, aligned_edge=LEFT)
        start_cfg_32 = make_trace_cfg_line("ababb", r"S\$", r"\varepsilon", step_idx=0)
        tree_root_row_32 = build_tree_row(["S"], tree_x, tree_top_y)

        self.play(
            FadeOut(cfg_lines_31),
            FadeOut(tree_group_31),
            FadeOut(word_mobs_30),
            FadeOut(pi_group_31),
            ReplacementTransform(ex_omega_mob, new_omega_mob_32),
            Transform(omega_box, box_32),
            Transform(tape_div2, div2_32),
            Transform(lookahead_line_left, l_left_32),
            Transform(lookahead_line_right, l_right_32),
            lookahead_brace_lbl.animate.move_to(lbl_pos_32),
            Write(word_mobs_32),
            Write(stk_S_32),
            stk_dno.animate.move_to(np.array([ex_stack_x, ex_dno_y, 0])).set_opacity(v_opacity),
            Transform(stack_box, make_stack_rect(2)),
            Transform(pi_box, make_pi_rect(ex_pi_left_x)),
            Write(start_cfg_32),
            Write(tree_root_row_32),
            run_time=1.2
        )
        ex_omega_mob = new_omega_mob_32
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 33: Трассировка разбора слова \omega = ababb (выход с ошибкой)
        # =====================================================================
        trace_steps_ababb = [
            (
                "rule", "1", ["a", "S", "b", "S"], r"S \rightarrow aSbS",
                "ababb", r"aSbS\$", "1",
                (["a", "S", "b", "S"], 0, 0, 4, [], (1, 0))
            ),
            ("pop", "babb", r"SbS\$", "1", (1, 0), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "babb", r"bS\$", "12",
                ([r"\varepsilon", "S"], 1, 0, 1, [(3, 1)], (1, 2))
            ),
            ("pop", "abb", r"S\$", "12", (1, 2), None),
            (
                "rule", "1", ["a", "S", "b", "S"], r"S \rightarrow aSbS",
                "abb", r"aSbS\$", "121",
                (["a", "S", "b", "S"], 1, 0, 4, [], (3, 0))
            ),
            ("pop", "bb", r"SbS\$", "121", (3, 0), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "bb", r"bS\$", "1212",
                ([r"\varepsilon", "S"], 1, 0, 1, [(3, 1)], (3, 2))
            ),
            ("pop", "b", r"S\$", "1212", (3, 2), None),
            (
                "rule", "2", [], r"S \rightarrow \varepsilon",
                "b", r"\$", "12122",
                ([r"\varepsilon"], 1, 0, 1, [], None)
            ),
        ]

        cfg_lines_33, pi_group_33, rem_stack_33, tree_group_33 = run_word_trace(
            word_strs_32,
            word_mobs_32,
            stk_S_32,
            start_cfg_32,
            tree_root_row_32,
            trace_steps_ababb,
            end_status="error"
        )

        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 34: Надпись в правой нижней четверти
        # =====================================================================
        s34_text = Text(
            "При готовой таблице работа алгоритма понятна.",
            font_size=18,
            color=BLUE_C
        )
        s34_text.move_to(np.array([0.15, -1.85, 0]), aligned_edge=UL)

        self.play(Write(s34_text), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 35: Под ней "Научимся строить таблицу по грамматике."
        # =====================================================================
        s35_text = Text(
            "Научимся строить саму таблицу по грамматике.",
            font_size=18,
            color=BLUE_C
        )
        s35_text.next_to(s34_text, DOWN, buff=0.24, aligned_edge=LEFT)

        self.play(Write(s35_text), run_time=0.9)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 36: Всё исчезает
        # =====================================================================
        self.play(
            FadeOut(ex_header),
            FadeOut(short_title),
            FadeOut(omega_box),
            FadeOut(tape_div1),
            FadeOut(tape_div2),
            FadeOut(word_mobs_32),
            FadeOut(lookahead_line_left),
            FadeOut(lookahead_line_right),
            FadeOut(lookahead_brace_lbl),
            FadeOut(arr_omega_to_table),
            FadeOut(arr_stack_to_table),
            FadeOut(arr_table_to_pi),
            FadeOut(stack_box),
            FadeOut(stack_div),
            FadeOut(stk_dno),
            FadeOut(table_box),
            FadeOut(table_bgs_group),
            FadeOut(table_grid_lines),
            FadeOut(table_entries_group),
            FadeOut(pi_box),
            FadeOut(pi_div),
            FadeOut(pi_group_33),
            FadeOut(ex_grammar_info),
            FadeOut(cfg_lines_33),
            FadeOut(tree_group_33),
            FadeOut(s34_text),
            FadeOut(s35_text),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

if __name__ == "__main__":
    scene = FormalLanguages_12_03()
    scene.render()
