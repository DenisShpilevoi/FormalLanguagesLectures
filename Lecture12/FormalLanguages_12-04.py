from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_12_04(Slide):
    def construct(self):
        # Вычисление точной базовой линии (baseline) для Text и MathTex
        def get_baseline_y(item):
            if isinstance(item, MathTex):
                tex_s = item.tex_string.lstrip()
                # Если формула начинается со скобки '{' или '(', берём следующий символ на базовой линии
                if (tex_s.startswith(r"\{") or tex_s.startswith("(")) and len(item[0]) > 1:
                    return item[0][1].get_bottom()[1]
                if tex_s.startswith(r"\beta") or tex_s.startswith(r"\gamma"):
                    return item[0][0].get_bottom()[1] + 0.06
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
        # СЛАЙД 1: По центру появляется "Глава 4. Управляющая таблица LL(1)-разбора"
        # =====================================================================
        ch_line1 = Text(
            "Глава 4.",
            font_size=44,
            color=BLUE_C
        )
        ch_line2 = Text(
            "Управляющая таблица LL(1)-разбора",
            font_size=40,
            color=BLUE_C
        )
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
        # СЛАЙД 3: Появляется "ФЯиТ"
        # =====================================================================
        short_title = Text("ФЯиТ", font_size=20, color=BLUE)
        short_title.move_to(np.array([-6, -3, 0]))
        self.play(Write(short_title), run_time=0.8)
        self.wait(0.5)
        self.next_slide()

        # Вспомогательная функция для построения треугольника вывода с меткой "l"
        def build_labeled_triangle(top_x, top_y, base_y, half_width, label_str="l"):
            top_pt = np.array([top_x, top_y, 0])
            bl_pt = np.array([top_x - half_width, base_y, 0])
            br_pt = np.array([top_x + half_width, base_y, 0])
            tri = Polygon(top_pt, bl_pt, br_pt, color=BLUE_C, stroke_width=2)
            lbl_pos = np.array([
                top_x,
                base_y + 0.38 * (top_y - base_y),
                0
            ])
            lbl = MathTex(label_str, font_size=17, color=WHITE).move_to(lbl_pos)
            return tri, lbl

        # =====================================================================
        # СЛАЙД 3.1: Сверху "Таблица разбора для LL(1)-грамматик"
        # =====================================================================
        ll1_intro_header = align_inline_row([
            Text("Таблица разбора для", font_size=28, color=BLUE_C),
            MathTex(r"LL(1)", font_size=31, color=WHITE),
            Text("-грамматик", font_size=28, color=BLUE_C),
        ], buff=0.10)
        ll1_intro_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(ll1_intro_header), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.2: "Зафиксируем k = 1, и рассмотрим алгоритм построения..."
        # =====================================================================
        s3_2_line = align_inline_row([
            Text("Зафиксируем", font_size=19, color=BLUE_C),
            MathTex(r"k = 1,", font_size=22, color=GREEN),
            Text("и рассмотрим алгоритм построения таблицы для", font_size=19, color=BLUE_C),
            MathTex(r"LL(1)", font_size=22, color=WHITE),
            Text("-грамматик.", font_size=19, color=BLUE_C),
        ], buff=0.10)
        s3_2_line.next_to(ll1_intro_header, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(s3_2_line), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.3: "Для начала приведём интуицию:"
        # =====================================================================
        s3_3_line = Text(
            "Для начала приведём интуицию:",
            font_size=19,
            color=WHITE
        )
        s3_3_line.next_to(s3_2_line, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(Write(s3_3_line), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.4: "Предложение: Грамматика является LL(1)-грамматикой..."
        # =====================================================================
        s3_4_l1 = align_inline_row([
            Text("Предложение:", font_size=19, color=YELLOW),
            Text("Грамматика является", font_size=19, color=BLUE_C),
            MathTex(r"LL(1)", font_size=22, color=WHITE),
            Text("-грамматикой, если для любого", font_size=19, color=BLUE_C),
        ], buff=0.10)

        s3_4_l2 = align_inline_row([
            Text("нетерминала", font_size=19, color=BLUE_C),
            MathTex(r"A", font_size=22, color=WHITE),
            Text("и всех его правил", font_size=19, color=BLUE_C),
            MathTex(r"A \rightarrow \alpha_1 \mid \alpha_2 \mid \dots \mid \alpha_n", font_size=22, color=WHITE),
            Text("верно, что:", font_size=19, color=BLUE_C),
        ], buff=0.10)

        s3_4_formula = MathTex(
            r"\forall i \neq j \in \{1, \dots, n\} : \quad "
            r"\mathrm{FIRST}_1(\alpha_i) \cap \mathrm{FIRST}_1(\alpha_j) = \varnothing.",
            font_size=22,
            color=WHITE
        )

        s3_4_group = VGroup(s3_4_l1, s3_4_l2, s3_4_formula).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        s3_4_group.next_to(s3_3_line, DOWN, buff=0.18, aligned_edge=LEFT)
        s3_4_formula.shift(RIGHT * 0.35)

        self.play(Write(s3_4_l1), Write(s3_4_l2), run_time=1.1)
        self.play(Write(s3_4_formula), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.5: "Если есть \varepsilon-правило A -> \alpha_i (\alpha_i = \varepsilon)..."
        # =====================================================================
        s3_5_line = align_inline_row([
            Text("Если есть такое правило", font_size=19, color=BLUE_C),
            MathTex(r"A \rightarrow \alpha_i", font_size=22, color=WHITE),
            Text(", что", font_size=19, color=BLUE_C),
            MathTex(r"\alpha_i \vdash^* \varepsilon", font_size=22, color=WHITE),
            Text(", то этого может не хватать. Например:", font_size=19, color=BLUE_C),
        ], buff=0.08)
        s3_5_line.next_to(s3_4_group, DOWN, buff=0.20, aligned_edge=LEFT)

        self.play(Write(s3_5_line), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.6: Два дерева вывода в первой и второй третях экрана
        # =====================================================================
        tree1_x = -4.60
        tree2_x = -1.45
        col3_x = 0.55

        y_lvl0 = -0.22
        y_lvl1 = -0.92
        y_lvl2 = -1.62
        y_lvl3 = -2.32

        # --- Первая треть экрана: Дерево 1 ---
        t1_S = MathTex("S", font_size=23, color=YELLOW).move_to(np.array([tree1_x, y_lvl0, 0]))
        t1_tri1, t1_lbl1 = build_labeled_triangle(
            tree1_x, y_lvl0 - 0.14, y_lvl1 + 0.16, half_width=0.58, label_str="l"
        )

        t1_u = MathTex("u", font_size=23, color=BLUE_C).move_to(np.array([tree1_x - 0.55, y_lvl1, 0]))
        t1_A = MathTex("A", font_size=23, color=WHITE).move_to(np.array([tree1_x, y_lvl1, 0]))
        t1_beta = MathTex(r"\beta", font_size=23, color=BLUE_C).move_to(np.array([tree1_x + 0.55, y_lvl1, 0]))

        t1_tri2, t1_lbl2 = build_labeled_triangle(
            tree1_x, y_lvl1 - 0.14, y_lvl2 + 0.16, half_width=0.30, label_str="l"
        )
        t1_alpha = MathTex(r"\alpha_j", font_size=23, color=WHITE).move_to(np.array([tree1_x, y_lvl2, 0]))

        t1_tri3, t1_lbl3 = build_labeled_triangle(
            tree1_x, y_lvl2 - 0.14, y_lvl3 + 0.16, half_width=0.36, label_str="l"
        )
        t1_agamma = MathTex(r"a", r"\gamma", font_size=23).move_to(np.array([tree1_x, y_lvl3, 0]))
        t1_agamma[0].set_color(GREEN)
        t1_agamma[1].set_color(BLUE_C)

        tree1_group = VGroup(
            t1_S, t1_tri1, t1_lbl1,
            t1_u, t1_A, t1_beta,
            t1_tri2, t1_lbl2, t1_alpha,
            t1_tri3, t1_lbl3, t1_agamma
        )

        # --- Вторая треть экрана: Дерево 2 ---
        t2_S = MathTex("S", font_size=23, color=YELLOW).move_to(np.array([tree2_x, y_lvl0, 0]))
        t2_tri1, t2_lbl1 = build_labeled_triangle(
            tree2_x, y_lvl0 - 0.14, y_lvl1 + 0.16, half_width=0.68, label_str="l"
        )

        t2_u = MathTex("u", font_size=23, color=BLUE_C).move_to(np.array([tree2_x - 0.65, y_lvl1, 0]))
        t2_A = MathTex("A", font_size=23, color=WHITE).move_to(np.array([tree2_x, y_lvl1, 0]))
        t2_beta_x = tree2_x + 0.72
        t2_beta = MathTex(r"\beta", font_size=23, color=BLUE_C).move_to(np.array([t2_beta_x, y_lvl1, 0]))

        # Из A треугольник с "l" к \alpha_i, и на том же уровне из \beta треугольник с "l" к a\delta
        t2_tri2_A, t2_lbl2_A = build_labeled_triangle(
            tree2_x, y_lvl1 - 0.14, y_lvl2 + 0.16, half_width=0.28, label_str="l"
        )
        t2_alpha = MathTex(r"\alpha_i", font_size=23, color=WHITE).move_to(np.array([tree2_x, y_lvl2, 0]))

        t2_tri2_beta, t2_lbl2_beta = build_labeled_triangle(
            t2_beta_x, y_lvl1 - 0.14, y_lvl2 + 0.16, half_width=0.34, label_str="l"
        )
        t2_adelta = MathTex(r"a", r"\delta", font_size=23).move_to(np.array([t2_beta_x, y_lvl2, 0]))
        t2_adelta[0].set_color(GREEN)
        t2_adelta[1].set_color(BLUE_C)

        # Из \alpha_i треугольник с "l" к \varepsilon
        t2_tri3, t2_lbl3 = build_labeled_triangle(
            tree2_x, y_lvl2 - 0.14, y_lvl3 + 0.16, half_width=0.26, label_str="l"
        )
        t2_eps = MathTex(r"\varepsilon", font_size=23, color=BLUE_C).move_to(np.array([tree2_x, y_lvl3, 0]))

        tree2_group = VGroup(
            t2_S, t2_tri1, t2_lbl1,
            t2_u, t2_A, t2_beta,
            t2_tri2_A, t2_lbl2_A, t2_alpha,
            t2_tri2_beta, t2_lbl2_beta, t2_adelta,
            t2_tri3, t2_lbl3, t2_eps
        )

        self.play(
            Write(t1_S), Write(t2_S),
            Create(t1_tri1), Write(t1_lbl1),
            Create(t2_tri1), Write(t2_lbl1),
            Write(t1_u), Write(t1_A), Write(t1_beta),
            Write(t2_u), Write(t2_A), Write(t2_beta),
            run_time=0.9
        )
        self.play(
            Create(t1_tri2), Write(t1_lbl2), Write(t1_alpha),
            Create(t2_tri2_A), Write(t2_lbl2_A), Write(t2_alpha),
            Create(t2_tri2_beta), Write(t2_lbl2_beta), Write(t2_adelta),
            run_time=0.9
        )
        self.play(
            Create(t1_tri3), Write(t1_lbl3), Write(t1_agamma),
            Create(t2_tri3), Write(t2_lbl3), Write(t2_eps),
            run_time=0.8
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.7: Третья треть экрана — неоднозначность выбора по 1-lookahead = "a"
        # =====================================================================
        s3_7_l1 = align_inline_row([
            Text("По", font_size=18, color=BLUE_C),
            MathTex(r"1", font_size=21, color=GREEN),
            Text("-lookahead =", font_size=18, color=BLUE_C),
            MathTex(r"a", font_size=22, color=GREEN),
            Text("не ясно,", font_size=18, color=BLUE_C),
        ], buff=0.08)

        s3_7_l2 = Text(
            "какое правило применить:",
            font_size=18,
            color=BLUE_C
        )

        s3_7_l3 = align_inline_row([
            MathTex(r"A \rightarrow \alpha_i", font_size=21, color=WHITE),
            Text("или", font_size=18, color=BLUE_C),
            MathTex(r"A \rightarrow \alpha_j.", font_size=21, color=WHITE),
        ], buff=0.10)

        s3_7_group = VGroup(s3_7_l1, s3_7_l2, s3_7_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        s3_7_group.move_to(np.array([col3_x, -0.35, 0]), aligned_edge=UL)

        self.play(Write(s3_7_group), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.8: Под ним "На этот случай будем вычислять, что в слове выводится после A."
        # =====================================================================
        s3_8_l1 = Text(
            "На этот случай будем вычислять,",
            font_size=18,
            color=WHITE
        )
        s3_8_l2 = align_inline_row([
            Text("что в слове выводится после", font_size=18, color=WHITE),
            MathTex(r"A.", font_size=21, color=BLUE_C),
        ], buff=0.10)

        s3_8_group = VGroup(s3_8_l1, s3_8_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        s3_8_group.next_to(s3_7_group, DOWN, buff=0.32, aligned_edge=LEFT)

        self.play(Write(s3_8_group), run_time=0.9)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.9: Всё кроме "ФЯиТ" пропадает
        # =====================================================================
        self.play(
            FadeOut(ll1_intro_header),
            FadeOut(s3_2_line),
            FadeOut(s3_3_line),
            FadeOut(s3_4_group),
            FadeOut(s3_5_line),
            FadeOut(tree1_group),
            FadeOut(tree2_group),
            FadeOut(s3_7_group),
            FadeOut(s3_8_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 4: Сверху "Определение FOLLOW_k(\alpha)"
        # =====================================================================
        top_header = align_inline_row([
            Text("Определение", font_size=28, color=BLUE_C),
            MathTex(r"\mathrm{FOLLOW}_{", r"k", r"}(\alpha)", font_size=32, color=BLUE_C),
        ], buff=0.14)
        top_header[1][1].set_color(GREEN)
        top_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(top_header), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: Определение FOLLOW_k(\alpha)
        # =====================================================================
        def_l1 = align_inline_row([
            Text("Определение.", font_size=20, color=YELLOW),
            Text("Пусть", font_size=20, color=WHITE),
            MathTex(r"G = (N, \Sigma, P, S)", font_size=23, color=BLUE_C),
            Text("— КС-грамматика. Определим", font_size=20, color=WHITE),
            MathTex(r"\mathrm{FOLLOW}_{", r"k", r"}^G(\alpha),", font_size=23, color=BLUE_C),
        ], buff=0.10)
        def_l1[4][1].set_color(GREEN)

        def_l2 = align_inline_row([
            Text("где", font_size=20, color=WHITE),
            MathTex(r"k \in \mathbb{N}", font_size=23, color=GREEN),
            Text("и", font_size=20, color=WHITE),
            MathTex(r"\alpha \in (N \cup \Sigma)^*,", font_size=23, color=BLUE_C),
            Text("как множество:", font_size=20, color=WHITE),
        ], buff=0.10)

        def_formula = MathTex(
            r"\mathrm{FOLLOW}_k(\alpha) = \left\{\, \omega \in \Sigma^* \;\middle|\; "
            r"\exists \beta \in (N \cup \Sigma)^* : S \vdash^* \beta \alpha \gamma \;\land\; \omega \in \mathrm{FIRST}_k(\gamma) \,\right\}",
            font_size=23,
            color=BLUE_C
        )

        def_follow_group = VGroup(def_l1, def_l2, def_formula).arrange(
            DOWN, aligned_edge=LEFT, buff=0.16
        )
        def_follow_group.next_to(top_header, DOWN, buff=0.28, aligned_edge=LEFT)
        def_formula.shift(RIGHT * 0.35)

        self.play(Write(def_l1), Write(def_l2), run_time=1.0)
        self.play(Write(def_formula), run_time=1.1)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Пример вычисления FOLLOW для грамматики и строки
        # =====================================================================
        ex_title_row = align_inline_row([
            Text("Пример.", font_size=20, color=YELLOW),
            Text("Рассмотрим грамматику", font_size=20, color=WHITE),
            MathTex(
                r"G:\ S \rightarrow aABb,\quad A \rightarrow c \mid \varepsilon,\quad B \rightarrow d \mid \varepsilon.",
                font_size=22,
                color=BLUE_C
            ),
        ], buff=0.12)

        ex_step1 = align_inline_row([
            Text("· Все сентенциальные формы с подстрокой", font_size=19, color=BLUE_C),
            MathTex(r"\alpha = aA", font_size=22, color=WHITE),
            Text("имеют вид:", font_size=19, color=BLUE_C),
            MathTex(r"S \vdash aABb \vdash aAb.", font_size=22, color=WHITE),
        ], buff=0.10)

        ex_step2 = align_inline_row([
            Text("· Следовательно, справа от", font_size=19, color=BLUE_C),
            MathTex(r"\alpha = aA", font_size=22, color=WHITE),
            Text("может стоять", font_size=19, color=BLUE_C),
            MathTex(r"\gamma = Bb", font_size=22, color=WHITE),
            Text("(где", font_size=19, color=BLUE_C),
            MathTex(r"\mathrm{FIRST}_1(Bb) = \{d, b\}", font_size=22, color=WHITE),
            Text(").", font_size=19, color=BLUE_C),
        ], buff=0.10)

        ex_step3 = align_inline_row([
            Text("· Отсюда:", font_size=19, color=BLUE_C),
            MathTex(
                r"\mathrm{FOLLOW}_1(aA) = \{d, b\},\quad "
                r"\mathrm{FOLLOW}_2(aA) = \{db, b\},\quad "
                r"\mathrm{FOLLOW}_1(S) = \{\varepsilon\}.",
                font_size=22,
                color=WHITE
            ),
        ], buff=0.12)

        example_group = VGroup(ex_title_row, ex_step1, ex_step2, ex_step3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.20
        )
        example_group.next_to(def_follow_group, DOWN, buff=0.38, aligned_edge=LEFT)

        self.play(Write(example_group), run_time=1.4)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Пример исчезает и параллельно съезжает вверх
        # =====================================================================
        self.play(
            FadeOut(example_group, shift=UP * 0.65),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: Теорема 5.3 под определением
        # =====================================================================
        thm_l1 = align_inline_row([
            Text("Теорема 5.3.", font_size=20, color=YELLOW),
            Text("КС-грамматика", font_size=20, color=WHITE),
            MathTex(r"G = (N, \Sigma, P, S)", font_size=23, color=BLUE_C),
            Text("является", font_size=20, color=WHITE),
            MathTex(r"LL(1)", font_size=23, color=WHITE),
            Text("-грамматикой тогда и только", font_size=20, color=WHITE),
        ], buff=0.10)

        thm_l2 = align_inline_row([
            Text("тогда, когда для любых двух различных правил", font_size=20, color=WHITE),
            MathTex(r"A \rightarrow \beta", font_size=23, color=BLUE_C),
            Text("и", font_size=20, color=WHITE),
            MathTex(r"A \rightarrow \gamma", font_size=23, color=BLUE_C),
            Text("при всех", font_size=20, color=WHITE),
            MathTex(r"A \in N:", font_size=23, color=BLUE_C),
        ], buff=0.10)

        thm_formula = MathTex(
            r"\mathrm{FIRST}_1\!\left(\beta\,\mathrm{FOLLOW}_1(A)\right) \;\cap\; "
            r"\mathrm{FIRST}_1\!\left(\gamma\,\mathrm{FOLLOW}_1(A)\right) = \varnothing.",
            font_size=23,
            color=BLUE_C
        )

        theorem_group = VGroup(thm_l1, thm_l2, thm_formula).arrange(
            DOWN, aligned_edge=LEFT, buff=0.15
        )
        theorem_group.next_to(def_follow_group, DOWN, buff=0.32, aligned_edge=LEFT)
        thm_formula.shift(RIGHT * 0.35)

        self.play(Write(thm_l1), Write(thm_l2), run_time=1.1)
        self.play(Write(thm_formula), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: "Переформулируем:" и эквивалентные условия (1) и (2)
        # =====================================================================
        ref_header = align_inline_row([
            Text("Переформулируем:", font_size=20, color=YELLOW),
            MathTex(r"G", font_size=23, color=BLUE_C),
            Text("является", font_size=19, color=WHITE),
            MathTex(r"LL(1)", font_size=22, color=WHITE),
            Text("-грамматикой тогда и только тогда, когда", font_size=19, color=WHITE),
        ], buff=0.10)

        ref_sub = align_inline_row([
            Text("для каждого множества", font_size=19, color=WHITE),
            MathTex(r"A", font_size=22, color=BLUE_C),
            Text("-правил", font_size=19, color=WHITE),
            MathTex(r"A \rightarrow \alpha_1 \mid \alpha_2 \mid \dots \mid \alpha_n :", font_size=22, color=BLUE_C),
        ], buff=0.10)

        ref_cond1 = align_inline_row([
            MathTex(r"(1)", font_size=21, color=WHITE),
            Text("множества", font_size=19, color=BLUE_C),
            MathTex(
                r"\mathrm{FIRST}_1(\alpha_1),\ \mathrm{FIRST}_1(\alpha_2),\ \dots,\ \mathrm{FIRST}_1(\alpha_n)",
                font_size=21,
                color=WHITE
            ),
            Text("попарно не пересекаются;", font_size=19, color=BLUE_C),
        ], buff=0.10)

        ref_cond2 = align_inline_row([
            MathTex(r"(2)", font_size=21, color=WHITE),
            Text("если", font_size=19, color=BLUE_C),
            MathTex(r"\alpha_i \vdash^* \varepsilon,", font_size=21, color=WHITE),
            Text("то", font_size=19, color=BLUE_C),
            MathTex(r"\mathrm{FIRST}_1(\alpha_j) \cap \mathrm{FOLLOW}_1(A) = \varnothing", font_size=21, color=WHITE),
            Text("для", font_size=19, color=BLUE_C),
            MathTex(r"1 \leq j \leq n,\ i \neq j.", font_size=21, color=WHITE),
        ], buff=0.10)

        reform_group = VGroup(ref_header, ref_sub, ref_cond1, ref_cond2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        reform_group.next_to(theorem_group, DOWN, buff=0.28, aligned_edge=LEFT)
        ref_cond1.shift(RIGHT * 0.25)
        ref_cond2.shift(RIGHT * 0.25)

        self.play(Write(ref_header), Write(ref_sub), run_time=1.0)
        self.play(Write(ref_cond1), Write(ref_cond2), run_time=1.2)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Всё исчезает кроме "ФЯиТ"
        # =====================================================================
        self.play(
            FadeOut(top_header),
            FadeOut(def_follow_group),
            FadeOut(theorem_group),
            FadeOut(reform_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Сверху "Алгоритм построения управляющей таблицы LL(1)-разбора"
        # =====================================================================
        alg_header = align_inline_row([
            Text("Алгоритм построения управляющей таблицы", font_size=26, color=BLUE_C),
            MathTex(r"LL(1)", font_size=29, color=WHITE),
            Text("-разбора", font_size=26, color=BLUE_C),
        ], buff=0.10)
        alg_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(alg_header), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: "Вход. LL(1)-грамматика G = (N, \Sigma, P, S)."
        # =====================================================================
        s12_input = align_inline_row([
            Text("Вход.", font_size=19, color=YELLOW),
            MathTex(r"LL(1)", font_size=22, color=WHITE),
            Text("-грамматика", font_size=19, color=BLUE_C),
            MathTex(r"G = (N, \Sigma, P, S).", font_size=22, color=WHITE),
        ], buff=0.10)
        s12_input.next_to(alg_header, DOWN, buff=0.26, aligned_edge=LEFT)

        self.play(Write(s12_input), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: "Выход. Корректная управляющая таблица M для грамматики G."
        # =====================================================================
        s13_output = align_inline_row([
            Text("Выход.", font_size=19, color=YELLOW),
            Text("Корректная управляющая таблица", font_size=19, color=BLUE_C),
            MathTex(r"M", font_size=22, color=WHITE),
            Text("для грамматики", font_size=19, color=BLUE_C),
            MathTex(r"G.", font_size=22, color=WHITE),
        ], buff=0.10)
        s13_output.next_to(s12_input, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(Write(s13_output), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 14: "Метод. Будем считать, что $ — маркер дна магазина..."
        # =====================================================================
        s14_m1 = align_inline_row([
            Text("Идея.", font_size=19, color=YELLOW),
            Text("Будем считать, что", font_size=19, color=BLUE_C),
            MathTex(r"\$", font_size=22, color=WHITE),
            Text("— маркер дна магазина. Таблица", font_size=19, color=BLUE_C),
            MathTex(r"M", font_size=22, color=WHITE),
        ], buff=0.10)

        s14_m2 = align_inline_row([
            Text("определяется на множестве", font_size=19, color=BLUE_C),
            MathTex(
                r"(N \cup \Sigma \cup \{\$\}) \times (\Sigma \cup \{\varepsilon\})",
                font_size=22,
                color=WHITE
            ),
            Text("следующим образом:", font_size=19, color=BLUE_C),
        ], buff=0.10)

        s14_method_group = VGroup(s14_m1, s14_m2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        s14_method_group.next_to(s13_output, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(s14_method_group), run_time=1.1)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: Шаг (1)
        # =====================================================================
        s15_l1 = align_inline_row([
            MathTex(r"(1)", font_size=21, color=WHITE),
            Text("Если", font_size=19, color=BLUE_C),
            MathTex(r"A \rightarrow \alpha", font_size=22, color=WHITE),
            Text("— правило из", font_size=19, color=BLUE_C),
            MathTex(r"P", font_size=22, color=WHITE),
            Text("с номером", font_size=19, color=BLUE_C),
            MathTex(r"i,", font_size=22, color=WHITE),
            Text("то", font_size=19, color=BLUE_C),
            MathTex(r"M(A, a) = (\alpha, i)", font_size=22, color=WHITE),
        ], buff=0.10)

        s15_l2 = align_inline_row([
            Text("для всех", font_size=19, color=BLUE_C),
            MathTex(r"a \neq \varepsilon,", font_size=22, color=WHITE),
            Text("принадлежащих", font_size=19, color=BLUE_C),
            MathTex(r"\mathrm{FIRST}_1(\alpha).", font_size=22, color=WHITE),
            Text("Если", font_size=19, color=BLUE_C),
            MathTex(r"\varepsilon \in \mathrm{FIRST}_1(\alpha),", font_size=22, color=WHITE),
        ], buff=0.10)

        s15_l3 = align_inline_row([
            Text("то", font_size=19, color=BLUE_C),
            MathTex(r"M(A, b) = (\alpha, i)", font_size=22, color=WHITE),
            Text("для всех", font_size=19, color=BLUE_C),
            MathTex(r"b \in \mathrm{FOLLOW}_1(A).", font_size=22, color=WHITE),
        ], buff=0.10)

        s15_step1 = VGroup(s15_l1, s15_l2, s15_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        s15_step1.next_to(s14_method_group, DOWN, buff=0.20, aligned_edge=LEFT)
        s15_step1.shift(RIGHT * 0.25)

        self.play(Write(s15_step1), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: Шаг (2)
        # =====================================================================
        s16_step2 = align_inline_row([
            MathTex(r"(2)", font_size=21, color=WHITE),
            MathTex(r"M(a, a) = \mathrm{pop}", font_size=22, color=WHITE),
            Text("для всех", font_size=19, color=BLUE_C),
            MathTex(r"a \in \Sigma.", font_size=22, color=WHITE),
        ], buff=0.10)
        s16_step2.next_to(s15_step1, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(s16_step2), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Шаг (3)
        # =====================================================================
        s17_step3 = align_inline_row([
            MathTex(r"(3)", font_size=21, color=WHITE),
            MathTex(r"M(\$, \varepsilon) = \mathrm{accept}.", font_size=22, color=WHITE),
        ], buff=0.10)
        s17_step3.next_to(s16_step2, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(s17_step3), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 18: Шаг (4)
        # =====================================================================
        s18_step4 = align_inline_row([
            MathTex(r"(4)", font_size=21, color=WHITE),
            Text("В остальных случаях", font_size=19, color=BLUE_C),
            MathTex(r"M(X, a) = \mathrm{error}", font_size=22, color=WHITE),
            Text("для", font_size=19, color=BLUE_C),
            MathTex(
                r"X \in N \cup \Sigma \cup \{\$\},\ a \in \Sigma \cup \{\varepsilon\}.",
                font_size=22,
                color=WHITE
            ),
        ], buff=0.10)
        s18_step4.next_to(s17_step3, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(s18_step4), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: "Применим алгоритм для грамматики G_1."
        # =====================================================================
        s19_apply = align_inline_row([
            Text("Применим алгоритм для грамматики", font_size=20, color=WHITE),
            MathTex(r"G_1.", font_size=24, color=BLUE_C),
        ], buff=0.10)
        s19_apply.next_to(s18_step4, DOWN, buff=0.28, aligned_edge=LEFT)
        s19_apply.align_to(s12_input, LEFT)

        self.play(Write(s19_apply), run_time=0.9)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: Всё кроме "ФЯиТ" исчезает
        # =====================================================================
        self.play(
            FadeOut(alg_header),
            FadeOut(s12_input),
            FadeOut(s13_output),
            FadeOut(s14_method_group),
            FadeOut(s15_step1),
            FadeOut(s16_step2),
            FadeOut(s17_step3),
            FadeOut(s18_step4),
            FadeOut(s19_apply),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Сверху надпись "Пример."
        # =====================================================================
        ex_header = Text("Пример.", font_size=28, color=BLUE_C)
        ex_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(ex_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 22: Выписываются правила грамматики G (в 2 столбца)
        # =====================================================================
        g_col1 = VGroup(
            MathTex(r"(1)\ E \rightarrow TE'", font_size=22, color=BLUE_C),
            MathTex(r"(3)\ E' \rightarrow \varepsilon", font_size=22, color=BLUE_C),
            MathTex(r"(5)\ T' \rightarrow *FT'", font_size=22, color=BLUE_C),
            MathTex(r"(7)\ F \rightarrow (E)", font_size=22, color=BLUE_C),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)

        g_col2 = VGroup(
            MathTex(r"(2)\ E' \rightarrow +TE'", font_size=22, color=BLUE_C),
            MathTex(r"(4)\ T \rightarrow FT'", font_size=22, color=BLUE_C),
            MathTex(r"(6)\ T' \rightarrow \varepsilon", font_size=22, color=BLUE_C),
            MathTex(r"(8)\ F \rightarrow a", font_size=22, color=BLUE_C),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)

        grammar_rules_group = VGroup(g_col1, g_col2).arrange(
            RIGHT, aligned_edge=UP, buff=0.55
        )
        grammar_rules_group.next_to(ex_header, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(grammar_rules_group), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 23: Создаётся таблица 12x7 с заполненными и раскрашенными осями
        # =====================================================================
        DARKEST_BLUE = "#051124"  # базовый очень тёмно-синий цвет заголовков
        LIGHT_HDR_BLUE = "#143A66"  # сине-голубой при выделении заголовка
        DARK_CELL_GREY = "#161616"  # тёмно-серый для выделения строки/столбца и ячейки LL(1)
        INTER_CELL_GREY = "#2C2C2C"  # более светлый тёмно-серый на пересечении

        num_rows = 12
        num_cols = 7
        col_widths = [0.64, 0.88, 0.88, 0.88, 0.88, 0.88, 0.88]
        row_height = 0.44
        total_w = sum(col_widths)
        total_h = num_rows * row_height

        tbl_left = 0.45
        tbl_top = 2.85
        tbl_center_x = tbl_left + total_w / 2.0
        tbl_center_y = tbl_top - total_h / 2.0

        col_centers_x = []
        curr_x = tbl_left
        for cw in col_widths:
            col_centers_x.append(curr_x + cw / 2.0)
            curr_x += cw

        row_centers_y = [tbl_top - (r + 0.5) * row_height for r in range(num_rows)]

        # Фоновые прямоугольники ячеек (z_index=0)
        table_cell_bgs = []
        table_bgs_group = VGroup()
        for r in range(num_rows):
            bg_row = []
            for c in range(num_cols):
                if r == 0 and c == 0:
                    init_fill = DARK_CELL_GREY
                elif r == 0 or c == 0:
                    init_fill = DARKEST_BLUE
                else:
                    init_fill = BLACK

                bg_rect = Rectangle(
                    width=col_widths[c],
                    height=row_height,
                    stroke_width=0,
                    fill_color=init_fill,
                    fill_opacity=1.0,
                    z_index=0
                ).move_to(np.array([col_centers_x[c], row_centers_y[r], 0]))
                bg_row.append(bg_rect)
                table_bgs_group.add(bg_rect)
            table_cell_bgs.append(bg_row)

        # Внешняя рамка и линии сетки 12x7 (z_index=1)
        outer_table_box = Rectangle(
            width=total_w,
            height=total_h,
            color=BLUE_C,
            stroke_width=2.5,
            z_index=1
        ).move_to(np.array([tbl_center_x, tbl_center_y, 0]))

        table_grid_lines = VGroup()
        for r in range(1, num_rows):
            y_line = tbl_top - r * row_height
            table_grid_lines.add(Line(
                np.array([tbl_left, y_line, 0]),
                np.array([tbl_left + total_w, y_line, 0]),
                color=BLUE_C,
                stroke_width=1.4,
                stroke_opacity=0.6,
                z_index=1
            ))

        curr_x = tbl_left
        for c_idx in range(num_cols - 1):
            curr_x += col_widths[c_idx]
            table_grid_lines.add(Line(
                np.array([curr_x, tbl_top, 0]),
                np.array([curr_x, tbl_top - total_h, 0]),
                color=BLUE_C,
                stroke_width=1.4,
                stroke_opacity=0.6,
                z_index=1
            ))

        # Заголовки столбцов и строк (z_index=3)
        col_hdr_texs = ["a", "(", ")", "+", "*", r"\varepsilon"]
        row_hdr_texs = ["E", "E'", "T", "T'", "F", "a", "(", ")", "+", "*", r"\$"]

        headers_group = VGroup()
        corner_lbl = Text("LL(1)", font_size=12, color=WHITE, z_index=3).move_to(
            np.array([col_centers_x[0], row_centers_y[0], 0])
        )
        headers_group.add(corner_lbl)

        for c_idx, tex_s in enumerate(col_hdr_texs, start=1):
            m = MathTex(tex_s, font_size=19, color=WHITE, z_index=3).move_to(
                np.array([col_centers_x[c_idx], row_centers_y[0], 0])
            )
            headers_group.add(m)

        for r_idx, tex_s in enumerate(row_hdr_texs, start=1):
            m = MathTex(tex_s, font_size=19, color=WHITE, z_index=3).move_to(
                np.array([col_centers_x[0], row_centers_y[r_idx], 0])
            )
            headers_group.add(m)

        self.play(
            FadeIn(table_bgs_group),
            Create(outer_table_box),
            Create(table_grid_lines),
            Write(headers_group),
            run_time=1.3
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 24: Надпись "1) заполним нижнюю часть pop, error и accept"
        # =====================================================================
        max_left_col_w = (tbl_left - 0.25) - (-6.0)  # 6.20 — строго не заходит на таблицу

        def fit_left_block(mob):
            if mob.width > max_left_col_w:
                mob.scale_to_fit_width(max_left_col_w)
            return mob

        step1_title_l1 = Text(
            "1) Заполним нижнюю часть таблицы действиями",
            font_size=17,
            color=YELLOW
        )
        step1_title_l2 = align_inline_row([
            MathTex(r"\mathrm{pop},", font_size=20, color=WHITE),
            MathTex(r"\mathrm{error}", font_size=20, color=WHITE),
            Text("и", font_size=17, color=YELLOW),
            MathTex(r"\mathrm{accept}:", font_size=20, color=WHITE),
        ], buff=0.10)
        step1_title_group = VGroup(step1_title_l1, step1_title_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.10
        )
        fit_left_block(step1_title_group)
        step1_title_group.next_to(grammar_rules_group, DOWN, buff=0.35, aligned_edge=LEFT)

        self.play(Write(step1_title_group), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 25: Последовательное заполнение с 7-й строки (r = 6..11)
        # =====================================================================
        filled_cells_group = VGroup()

        def make_cell_entry(r, c, tex_s, is_err=False):
            col = GREY_C if is_err else WHITE
            f_size = 15 if is_err else 17
            mob = MathTex(tex_s, font_size=f_size, color=col, z_index=5)
            mob.move_to(np.array([col_centers_x[c], row_centers_y[r], 0]))
            return mob

        for r in range(6, 12):
            diag_col = r - 5
            action_tex = r"\mathrm{accept}" if r == 11 else r"\mathrm{pop}"

            row_entries = VGroup()
            for c in range(1, num_cols):
                if c == diag_col:
                    row_entries.add(make_cell_entry(r, c, action_tex, is_err=False))
                else:
                    row_entries.add(make_cell_entry(r, c, r"\mathrm{error}", is_err=True))

            filled_cells_group.add(row_entries)

            self.play(
                table_cell_bgs[r][0].animate.set_fill(LIGHT_HDR_BLUE, opacity=1.0),
                table_cell_bgs[0][diag_col].animate.set_fill(LIGHT_HDR_BLUE, opacity=1.0),
                *[
                    table_cell_bgs[r][c].animate.set_fill(
                        INTER_CELL_GREY if c == diag_col else DARK_CELL_GREY,
                        opacity=1.0
                    )
                    for c in range(1, num_cols)
                ],
                FadeIn(row_entries),
                run_time=0.55
            )
            self.play(
                table_cell_bgs[r][0].animate.set_fill(DARKEST_BLUE, opacity=1.0),
                table_cell_bgs[0][diag_col].animate.set_fill(DARKEST_BLUE, opacity=1.0),
                *[
                    table_cell_bgs[r][c].animate.set_fill(BLACK, opacity=1.0)
                    for c in range(1, num_cols)
                ],
                run_time=0.30
            )

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # Вспомогательные функции для заполнения строк нетерминалов
        # =====================================================================
        def highlight_and_write_cells(r, target_cols, cell_mobs):
            other_cols = [c for c in range(1, num_cols) if c not in target_cols]
            self.play(
                table_cell_bgs[r][0].animate.set_fill(LIGHT_HDR_BLUE, opacity=1.0),
                *[table_cell_bgs[0][c].animate.set_fill(LIGHT_HDR_BLUE, opacity=1.0) for c in target_cols],
                *[table_cell_bgs[r][c].animate.set_fill(INTER_CELL_GREY, opacity=1.0) for c in target_cols],
                *[table_cell_bgs[r][c].animate.set_fill(DARK_CELL_GREY, opacity=1.0) for c in other_cols],
                run_time=0.55
            )
            self.play(
                *[FadeIn(m) for m in cell_mobs],
                run_time=0.55
            )
            self.wait(0.25)
            self.play(
                table_cell_bgs[r][0].animate.set_fill(DARKEST_BLUE, opacity=1.0),
                *[table_cell_bgs[0][c].animate.set_fill(DARKEST_BLUE, opacity=1.0) for c in target_cols],
                *[table_cell_bgs[r][c].animate.set_fill(BLACK, opacity=1.0) for c in range(1, num_cols)],
                run_time=0.40
            )

        def fill_remaining_errors(r, empty_cols):
            err_mobs = VGroup(*[
                make_cell_entry(r, c, r"\mathrm{error}", is_err=True)
                for c in empty_cols
            ])
            filled_cells_group.add(err_mobs)
            self.play(FadeIn(err_mobs), run_time=0.50)

        # =====================================================================
        # СЛАЙД 26: Переход к заполнению нетерминалов + строка E (правило 1)
        # =====================================================================
        step2_title = align_inline_row([
            Text("2) Заполним строки нетерминалов", font_size=17, color=YELLOW),
            MathTex(r"E,\ E',\ T,\ T',\ F:", font_size=19, color=WHITE),
        ], buff=0.10)
        fit_left_block(step2_title)
        step2_title.move_to(step1_title_group, aligned_edge=UL)

        exp_E_l1 = align_inline_row([
            Text("· Строка", font_size=17, color=BLUE_C),
            MathTex(r"E:", font_size=20, color=WHITE),
            Text("правило", font_size=17, color=BLUE_C),
            MathTex(r"(1)\ E \rightarrow TE'", font_size=20, color=WHITE),
        ], buff=0.08)
        exp_E_l2 = MathTex(
            r"\mathrm{FIRST}_1(TE') = \mathrm{FIRST}_1(T) = \mathrm{FIRST}_1(F) = \{a,\ (\}",
            font_size=18,
            color=WHITE
        )
        exp_E_l3 = MathTex(
            r"\Longrightarrow\ M(E, a) = (TE', 1),\quad M(E, () = (TE', 1)",
            font_size=18,
            color=BLUE_C
        )
        exp_E_top = VGroup(exp_E_l1, exp_E_l2, exp_E_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_left_block(exp_E_top)
        exp_E_top.next_to(step2_title, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(
            FadeOut(step1_title_group),
            Write(step2_title),
            Write(exp_E_top),
            run_time=1.1
        )
        e_cell_a = make_cell_entry(1, 1, r"TE', 1")
        e_cell_lp = make_cell_entry(1, 2, r"TE', 1")
        filled_cells_group.add(e_cell_a, e_cell_lp)
        highlight_and_write_cells(1, [1, 2], [e_cell_a, e_cell_lp])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 27: Заполнение оставшихся ячеек строки E значением error
        # =====================================================================
        exp_E_l4 = Text("Остальные ячейки строки E — error.", font_size=16, color=GREY_B)
        exp_E_l4.next_to(exp_E_top, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(Write(exp_E_l4), run_time=0.6)
        fill_remaining_errors(1, [3, 4, 5, 6])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 28: Строка E' — правило (2) E' -> +TE'
        # =====================================================================
        exp_Ep_l1 = align_inline_row([
            Text("· Строка", font_size=17, color=BLUE_C),
            MathTex(r"E':", font_size=20, color=WHITE),
            Text("правило", font_size=17, color=BLUE_C),
            MathTex(r"(2)\ E' \rightarrow +TE'", font_size=20, color=WHITE),
        ], buff=0.08)
        exp_Ep_l2 = MathTex(
            r"\mathrm{FIRST}_1(+TE') = \{+\} \;\Longrightarrow\; M(E', +) = (+TE', 2)",
            font_size=18,
            color=WHITE
        )
        exp_Ep_part1 = VGroup(exp_Ep_l1, exp_Ep_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_left_block(exp_Ep_part1)
        exp_Ep_part1.next_to(step2_title, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(
            FadeOut(exp_E_top),
            FadeOut(exp_E_l4),
            Write(exp_Ep_part1),
            run_time=0.9
        )
        ep_cell_plus = make_cell_entry(2, 4, r"+TE', 2")
        filled_cells_group.add(ep_cell_plus)
        highlight_and_write_cells(2, [4], [ep_cell_plus])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 29: Строка E' — правило (3) E' -> \varepsilon и error
        # =====================================================================
        exp_Ep_l3 = align_inline_row([
            Text("· Правило", font_size=17, color=BLUE_C),
            MathTex(r"(3)\ E' \rightarrow \varepsilon:", font_size=20, color=WHITE),
            MathTex(r"\varepsilon \in \mathrm{FIRST}_1(\varepsilon)", font_size=18, color=WHITE),
        ], buff=0.08)
        exp_Ep_l4 = MathTex(
            r"\mathrm{FOLLOW}_1(E') = \{),\ \varepsilon\} \;\Longrightarrow\; "
            r"M(E', )) = M(E', \varepsilon) = (\varepsilon, 3)",
            font_size=17,
            color=BLUE_C
        )
        exp_Ep_l5 = Text("Остальные ячейки строки E' — error.", font_size=16, color=GREY_B)

        exp_Ep_part2 = VGroup(exp_Ep_l3, exp_Ep_l4, exp_Ep_l5).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_left_block(exp_Ep_part2)
        exp_Ep_part2.next_to(exp_Ep_part1, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(exp_Ep_l3), Write(exp_Ep_l4), run_time=1.0)
        ep_cell_rp = make_cell_entry(2, 3, r"\varepsilon, 3")
        ep_cell_eps = make_cell_entry(2, 6, r"\varepsilon, 3")
        filled_cells_group.add(ep_cell_rp, ep_cell_eps)
        highlight_and_write_cells(2, [3, 6], [ep_cell_rp, ep_cell_eps])

        self.play(Write(exp_Ep_l5), run_time=0.6)
        fill_remaining_errors(2, [1, 2, 5])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 30: Строка T — правило (4) T -> FT'
        # =====================================================================
        exp_T_l1 = align_inline_row([
            Text("· Строка", font_size=17, color=BLUE_C),
            MathTex(r"T:", font_size=20, color=WHITE),
            Text("правило", font_size=17, color=BLUE_C),
            MathTex(r"(4)\ T \rightarrow FT'", font_size=20, color=WHITE),
        ], buff=0.08)
        exp_T_l2 = MathTex(
            r"\mathrm{FIRST}_1(FT') = \mathrm{FIRST}_1(F) = \{a,\ (\}",
            font_size=18,
            color=WHITE
        )
        exp_T_l3 = MathTex(
            r"\Longrightarrow\ M(T, a) = (FT', 4),\quad M(T, () = (FT', 4)",
            font_size=18,
            color=BLUE_C
        )
        exp_T_top = VGroup(exp_T_l1, exp_T_l2, exp_T_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_left_block(exp_T_top)
        exp_T_top.next_to(step2_title, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(
            FadeOut(exp_Ep_part1),
            FadeOut(exp_Ep_part2),
            Write(exp_T_top),
            run_time=1.0
        )
        t_cell_a = make_cell_entry(3, 1, r"FT', 4")
        t_cell_lp = make_cell_entry(3, 2, r"FT', 4")
        filled_cells_group.add(t_cell_a, t_cell_lp)
        highlight_and_write_cells(3, [1, 2], [t_cell_a, t_cell_lp])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 31: Заполнение оставшихся ячеек строки T значением error
        # =====================================================================
        exp_T_l4 = Text("Остальные ячейки строки T — error.", font_size=16, color=GREY_B)
        exp_T_l4.next_to(exp_T_top, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(Write(exp_T_l4), run_time=0.6)
        fill_remaining_errors(3, [3, 4, 5, 6])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 32: Строка T' — правило (5) T' -> *FT'
        # =====================================================================
        exp_Tp_l1 = align_inline_row([
            Text("· Строка", font_size=17, color=BLUE_C),
            MathTex(r"T':", font_size=20, color=WHITE),
            Text("правило", font_size=17, color=BLUE_C),
            MathTex(r"(5)\ T' \rightarrow *FT'", font_size=20, color=WHITE),
        ], buff=0.08)
        exp_Tp_l2 = MathTex(
            r"\mathrm{FIRST}_1(*FT') = \{*\} \;\Longrightarrow\; M(T', *) = (*FT', 5)",
            font_size=18,
            color=WHITE
        )
        exp_Tp_part1 = VGroup(exp_Tp_l1, exp_Tp_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_left_block(exp_Tp_part1)
        exp_Tp_part1.next_to(step2_title, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(
            FadeOut(exp_T_top),
            FadeOut(exp_T_l4),
            Write(exp_Tp_part1),
            run_time=0.9
        )
        tp_cell_mul = make_cell_entry(4, 5, r"*FT', 5")
        filled_cells_group.add(tp_cell_mul)
        highlight_and_write_cells(4, [5], [tp_cell_mul])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 33: Строка T' — правило (6) T' -> \varepsilon и error
        # =====================================================================
        exp_Tp_l3 = align_inline_row([
            Text("· Правило", font_size=17, color=BLUE_C),
            MathTex(r"(6)\ T' \rightarrow \varepsilon:", font_size=20, color=WHITE),
            MathTex(r"\mathrm{FOLLOW}_1(T') = \{+,\ ),\ \varepsilon\}", font_size=18, color=WHITE),
        ], buff=0.08)
        exp_Tp_l4 = MathTex(
            r"\Longrightarrow\ M(T', )) = M(T', +) = M(T', \varepsilon) = (\varepsilon, 6)",
            font_size=17,
            color=BLUE_C
        )
        exp_Tp_l5 = Text("Остальные ячейки строки T' — error.", font_size=16, color=GREY_B)

        exp_Tp_part2 = VGroup(exp_Tp_l3, exp_Tp_l4, exp_Tp_l5).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_left_block(exp_Tp_part2)
        exp_Tp_part2.next_to(exp_Tp_part1, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(exp_Tp_l3), Write(exp_Tp_l4), run_time=1.0)
        tp_cell_rp = make_cell_entry(4, 3, r"\varepsilon, 6")
        tp_cell_plus = make_cell_entry(4, 4, r"\varepsilon, 6")
        tp_cell_eps = make_cell_entry(4, 6, r"\varepsilon, 6")
        filled_cells_group.add(tp_cell_rp, tp_cell_plus, tp_cell_eps)
        highlight_and_write_cells(4, [3, 4, 6], [tp_cell_rp, tp_cell_plus, tp_cell_eps])

        self.play(Write(exp_Tp_l5), run_time=0.6)
        fill_remaining_errors(4, [1, 2])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 34: Строка F — правило (7) F -> (E)
        # =====================================================================
        exp_F_l1 = align_inline_row([
            Text("· Строка", font_size=17, color=BLUE_C),
            MathTex(r"F:", font_size=20, color=WHITE),
            Text("правило", font_size=17, color=BLUE_C),
            MathTex(r"(7)\ F \rightarrow (E)", font_size=20, color=WHITE),
        ], buff=0.08)
        exp_F_l2 = MathTex(
            r"\mathrm{FIRST}_1((E)) = \{(\} \;\Longrightarrow\; M(F, () = ((E), 7)",
            font_size=18,
            color=WHITE
        )
        exp_F_part1 = VGroup(exp_F_l1, exp_F_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_left_block(exp_F_part1)
        exp_F_part1.next_to(step2_title, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(
            FadeOut(exp_Tp_part1),
            FadeOut(exp_Tp_part2),
            Write(exp_F_part1),
            run_time=0.9
        )
        f_cell_lp = make_cell_entry(5, 2, r"(E), 7")
        filled_cells_group.add(f_cell_lp)
        highlight_and_write_cells(5, [2], [f_cell_lp])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 35: Строка F — правило (8) F -> a и error
        # =====================================================================
        exp_F_l3 = align_inline_row([
            Text("· Правило", font_size=17, color=BLUE_C),
            MathTex(r"(8)\ F \rightarrow a:", font_size=20, color=WHITE),
            MathTex(r"\mathrm{FIRST}_1(a) = \{a\} \;\Longrightarrow\; M(F, a) = (a, 8)",
                    font_size=18,
                    color=WHITE
                    )], buff=0.08)
        exp_F_l4 = Text("Остальные ячейки строки F — error.", font_size=16, color=GREY_B)

        exp_F_part2 = VGroup(exp_F_l3, exp_F_l4).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        fit_left_block(exp_F_part2)
        exp_F_part2.next_to(exp_F_part1, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(exp_F_l3), run_time=0.9)
        f_cell_a = make_cell_entry(5, 1, r"a, 8")
        filled_cells_group.add(f_cell_a)
        highlight_and_write_cells(5, [1], [f_cell_a])

        self.play(Write(exp_F_l4), run_time=0.6)
        fill_remaining_errors(5, [3, 4, 5, 6])
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 36: Очистка пояснений, появление входного слова \omega = (a*a)
        #           и стартовой конфигурации в 2 столбца слева + корень дерева справа
        # =====================================================================
        self.play(
            FadeOut(step2_title),
            FadeOut(exp_F_part1),
            FadeOut(exp_F_part2),
            run_time=0.8
        )

        # Входное слово \omega = (a*a)
        ex_omega_lbl = MathTex(r"\omega = (a*a)", font_size=24, color=WHITE)
        ex_omega_lbl.move_to(np.array([-1.5, 2.85, 0]), aligned_edge=LEFT)

        # Координаты для двух столбцов конфигураций слева и дерева вывода справа
        col1_vdash_x = -6.35
        col2_vdash_x = -4.25
        cfg_start_y = 0.55
        cfg_step_dy = 0.35
        cfg_font_sz = 13

        def build_trace_cfg_37(rem_w, stk_s, pi_s, step_idx):
            if step_idx == 0:
                y_pos = cfg_start_y + 0.36
                start_tag = Text("Старт:", font_size=13, color=YELLOW).move_to(
                    np.array([col1_vdash_x - 0.05, y_pos, 0]), aligned_edge=LEFT
                )
                tup = MathTex(
                    rf"\langle {rem_w},\ {stk_s},\ {pi_s} \rangle",
                    font_size=cfg_font_sz,
                    color=WHITE
                )
                tup.next_to(start_tag, RIGHT, buff=0.08)
                tup.shift(UP * (y_pos - tup.get_center()[1]))
                return VGroup(start_tag, tup)

            if step_idx <= 9:
                vx = col1_vdash_x
                row_i = step_idx - 1
            else:
                vx = col2_vdash_x
                row_i = step_idx - 10

            y_pos = cfg_start_y - row_i * cfg_step_dy
            vd = MathTex(r"\vdash", font_size=cfg_font_sz, color=WHITE).move_to(
                np.array([vx, y_pos, 0])
            )
            tup = MathTex(
                rf"\langle {rem_w},\ {stk_s},\ {pi_s} \rangle",
                font_size=cfg_font_sz,
                color=WHITE
            )
            tup.next_to(vd, RIGHT, buff=0.05)
            tup.shift(UP * (y_pos - tup.get_center()[1]))
            return VGroup(vd, tup)

        # Координаты и функции построения дерева вывода справа от конфигураций
        tree_center_x = -0.78
        tree_top_y = 2.65
        tree_level_dy = 0.44
        tree_char_dx = 0.23

        def build_deriv_row_37(tokens, y):
            row_grp = VGroup()
            n = len(tokens)
            base_y = y - 0.08
            for idx, tok in enumerate(tokens):
                x = tree_center_x + (idx - (n - 1) / 2.0) * tree_char_dx
                c_col = WHITE if tok in ("E", "E'", "T", "T'", "F") else BLUE_C
                m = MathTex(tok, font_size=17, color=c_col)
                m.move_to(np.array([x, y, 0]))
                m.shift(UP * (base_y - m.get_bottom()[1]))
                row_grp.add(m)
            return row_grp

        def build_deriv_tri_37(parent_mob, child_row, start_idx, rhs_len, rule_num, y_parent, y_child):
            top_pt = np.array([parent_mob.get_center()[0], y_parent - 0.09, 0])
            base_y = y_child + 0.10
            if rhs_len > 1:
                lx = child_row[start_idx].get_center()[0] - 0.05
                rx = child_row[start_idx + rhs_len - 1].get_center()[0] + 0.05
            else:
                cx = child_row[start_idx].get_center()[0]
                lx = cx - 0.14
                rx = cx + 0.14

            bl_pt = np.array([lx, base_y, 0])
            br_pt = np.array([rx, base_y, 0])
            tri = Polygon(top_pt, bl_pt, br_pt, color=BLUE_C, stroke_width=1.6)
            num_pos = np.array([
                (top_pt[0] + bl_pt[0] + br_pt[0]) / 3.0,
                base_y + 0.36 * (top_pt[1] - base_y),
                0
            ])
            num_txt = Text(str(rule_num), font_size=10, color=WHITE).move_to(num_pos)
            return tri, num_txt

        def build_deriv_links_37(prev_row, curr_row, links, y_parent, y_child):
            lines = VGroup()
            for p_idx, c_idx in links:
                s_pt = np.array([prev_row[p_idx].get_center()[0], y_parent - 0.09, 0])
                e_pt = np.array([curr_row[c_idx].get_center()[0], y_child + 0.10, 0])
                lines.add(Line(s_pt, e_pt, color=GRAY, stroke_width=1.5, stroke_opacity=0.5))
            return lines

        start_cfg_37 = build_trace_cfg_37("(a*a)", r"E\$", r"\varepsilon", step_idx=0)
        tree_root_37 = build_deriv_row_37(["E"], tree_top_y)

        self.play(
            Write(ex_omega_lbl),
            Write(start_cfg_37),
            Write(tree_root_37),
            run_time=1.0
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37: Пошаговая трассировка разбора слова \omega = (a*a)
        #           (терминал ')' остаётся на своём уровне 3 и не дублируется вниз)
        # =====================================================================
        row_map_37 = {
            "E": 1, "E'": 2, "T": 3, "T'": 4, "F": 5,
            "a": 6, "(": 7, ")": 8, "+": 9, "*": 10, "$": 11
        }
        col_map_37 = {"a": 1, "(": 2, ")": 3, "+": 4, "*": 5, "eps": 6}

        def flash_table_cell_37(r_sym, c_sym):
            r_idx = row_map_37[r_sym]
            c_idx = col_map_37[c_sym]
            hdr_bgs = [table_cell_bgs[r_idx][0], table_cell_bgs[0][c_idx]]
            rc_bgs = (
                    [table_cell_bgs[r_idx][c] for c in range(1, num_cols) if c != c_idx]
                    + [table_cell_bgs[r][c_idx] for r in range(1, num_rows) if r != r_idx]
            )
            inter_bg = table_cell_bgs[r_idx][c_idx]

            self.play(
                *[bg.animate.set_fill(LIGHT_HDR_BLUE, opacity=1.0) for bg in hdr_bgs],
                *[bg.animate.set_fill(DARK_CELL_GREY, opacity=1.0) for bg in rc_bgs],
                inter_bg.animate.set_fill(INTER_CELL_GREY, opacity=1.0),
                run_time=0.28
            )
            self.play(
                *[bg.animate.set_fill(DARKEST_BLUE, opacity=1.0) for bg in hdr_bgs],
                *[bg.animate.set_fill(BLACK, opacity=1.0) for bg in rc_bgs],
                inter_bg.animate.set_fill(BLACK, opacity=1.0),
                run_time=0.22
            )

        trace_steps_37 = [
            ("rule", "E", "(", 1, "(a*a)", r"TE'\$", "1",
             (["T", "E'"], 0, 0, 2, [])),
            ("rule", "T", "(", 4, "(a*a)", r"FT'E'\$", "14",
             (["F", "T'", "E'"], 0, 0, 2, [(1, 2)])),
            ("rule", "F", "(", 7, "(a*a)", r"(E)T'E'\$", "147",
             (["(", "E", ")", "T'", "E'"], 0, 0, 3, [(1, 3), (2, 4)])),
            ("pop", "(", "(", "a*a)", r"E)T'E'\$", "147", (3, 0)),
            ("rule", "E", "a", 1, "a*a)", r"TE')T'E'\$", "1471",
             (["T", "E'", "T'", "E'"], 1, 0, 2, [(3, 2), (4, 3)])),
            ("rule", "T", "a", 4, "a*a)", r"FT'E')T'E'\$", "14714",
             (["F", "T'", "E'", "T'", "E'"], 0, 0, 2, [(1, 2), (2, 3), (3, 4)])),
            ("rule", "F", "a", 8, "a*a)", r"aT'E')T'E'\$", "147148",
             (["a", "T'", "E'", "T'", "E'"], 0, 0, 1, [(1, 1), (2, 2), (3, 3), (4, 4)])),
            ("pop", "a", "a", "*a)", r"T'E')T'E'\$", "147148", (6, 0)),
            ("rule", "T'", "*", 5, "*a)", r"*FT'E')T'E'\$", "1471485",
             (["*", "F", "T'", "E'", "T'", "E'"], 1, 0, 3, [(2, 3), (3, 4), (4, 5)])),
            ("pop", "*", "*", "a)", r"FT'E')T'E'\$", "1471485", (7, 0)),
            ("rule", "F", "a", 8, "a)", r"aT'E')T'E'\$", "14714858",
             (["a", "T'", "E'", "T'", "E'"], 1, 0, 1, [(2, 1), (3, 2), (4, 3), (5, 4)])),
            ("pop", "a", "a", ")", r"T'E')T'E'\$", "14714858", (8, 0)),
            ("rule", "T'", ")", 6, ")", r"E')T'E'\$", "147148586",
             ([r"\varepsilon", "E'", "T'", "E'"], 1, 0, 1, [(2, 1), (3, 2), (4, 3)])),
            ("rule", "E'", ")", 3, ")", r")T'E'\$", "1471485863",
             ([r"\varepsilon", "T'", "E'"], 1, 0, 1, [(2, 1), (3, 2)])),
            ("pop", ")", ")", r"\varepsilon", r"T'E'\$", "1471485863", (3, 2)),
            ("rule", "T'", "eps", 6, r"\varepsilon", r"E'\$", "14714858636",
             ([r"\varepsilon", "E'"], 1, 0, 1, [(2, 1)])),
            ("rule", "E'", "eps", 3, r"\varepsilon", r"\$", "147148586363",
             ([r"\varepsilon"], 1, 0, 1, [])),
        ]

        cfg_list_37 = VGroup(start_cfg_37)
        tree_rows_37 = [tree_root_37]
        tree_all_37 = VGroup(tree_root_37)

        v_opacity = 0.45

        for step_i, step_data in enumerate(trace_steps_37, start=1):
            kind = step_data[0]
            if kind == "rule":
                _, top_s, la_s, r_num, rem_w, stk_s, pi_s, t_info = step_data
                t_tokens, exp_idx, c_start, rhs_len, g_links = t_info

                flash_table_cell_37(top_s, la_s)

                cfg_mob = build_trace_cfg_37(rem_w, stk_s, pi_s, step_idx=step_i)
                cfg_list_37.add(cfg_mob)

                lvl_idx = len(tree_rows_37)
                y_prev = tree_top_y - (lvl_idx - 1) * tree_level_dy
                y_curr = tree_top_y - lvl_idx * tree_level_dy
                parent_mob = tree_rows_37[-1][exp_idx]

                new_row = build_deriv_row_37(t_tokens, y_curr)
                for ci in range(c_start, c_start + rhs_len):
                    new_row[ci].set_color(RED)

                tri, num_txt = build_deriv_tri_37(
                    parent_mob, new_row, c_start, rhs_len, r_num, y_prev, y_curr
                )
                links_mob = build_deriv_links_37(tree_rows_37[-1], new_row, g_links, y_prev, y_curr)

                tree_rows_37.append(new_row)
                tree_all_37.add(tri, num_txt, new_row, links_mob)

                anims = [
                    parent_mob.animate.set_color(RED),
                    Create(tri),
                    Write(num_txt),
                    Write(new_row),
                    Write(cfg_mob),
                ]
                if len(links_mob) > 0:
                    anims.append(Create(links_mob))

                self.play(*anims, run_time=0.45)

                settle_anims = [parent_mob.animate.set_color(WHITE)]
                for ci in range(c_start, c_start + rhs_len):
                    tok_str = t_tokens[ci]
                    if tok_str == r"\varepsilon":
                        settle_anims.append(new_row[ci].animate.set_color(BLUE_C).set_opacity(v_opacity))
                    elif tok_str in ("E", "E'", "T", "T'", "F"):
                        settle_anims.append(new_row[ci].animate.set_color(WHITE))
                    else:
                        settle_anims.append(new_row[ci].animate.set_color(BLUE_C))
                self.play(*settle_anims, run_time=0.22)

            else:
                _, top_s, la_s, rem_w, stk_s, pi_s, (tr_r, tr_c) = step_data
                flash_table_cell_37(top_s, la_s)

                cfg_mob = build_trace_cfg_37(rem_w, stk_s, pi_s, step_idx=step_i)
                cfg_list_37.add(cfg_mob)
                pop_node = tree_rows_37[tr_r][tr_c]

                self.play(
                    pop_node.animate.set_color(RED),
                    Write(cfg_mob),
                    run_time=0.38
                )
                self.play(
                    pop_node.animate.set_color(BLUE_C).set_opacity(v_opacity),
                    run_time=0.22
                )

        flash_table_cell_37("$", "eps")
        accept_tag = Text("завершающая конфигурация", font_size=13, color=BLUE_C)
        accept_tag.next_to(cfg_list_37[-1], DOWN, buff=0.10)
        accept_tag.align_to(cfg_list_37[-1][0], LEFT)
        cfg_list_37.add(accept_tag)

        self.play(Write(accept_tag), run_time=0.6)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37.1: Очистка примера перед теоремами (остаётся "ФЯиТ")
        # =====================================================================
        self.play(
            FadeOut(ex_header),
            FadeOut(grammar_rules_group),
            FadeOut(ex_omega_lbl),
            FadeOut(cfg_list_37),
            FadeOut(tree_all_37),
            FadeOut(table_bgs_group),
            FadeOut(outer_table_box),
            FadeOut(table_grid_lines),
            FadeOut(headers_group),
            FadeOut(filled_cells_group),
            run_time=0.8
        )
        self.wait(0.4)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37.2: Сверху "Теоремы"
        # =====================================================================
        thms_header = Text("Теоремы", font_size=30, color=BLUE_C)
        thms_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(thms_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37.3: Теорема 5.4
        # =====================================================================
        t54_l1 = align_inline_row([
            Text("Теорема 5.4.", font_size=20, color=YELLOW),
            Text("Алгоритм построения таблицы строит корректную управляющую", font_size=19, color=WHITE),
        ], buff=0.10)
        t54_l2 = align_inline_row([
            Text("таблицу разбора для", font_size=19, color=WHITE),
            MathTex(r"LL(1)", font_size=22, color=WHITE),
            Text("-грамматик.", font_size=19, color=WHITE),
        ], buff=0.08)

        t54_group = VGroup(t54_l1, t54_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        t54_group.next_to(thms_header, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(t54_group), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37.4: Доказательство теоремы 5.4
        # =====================================================================
        p54_hdr = Text("Доказательство:", font_size=18, color=BLUE_C)
        p54_pt1 = Text(
            "1. Из теоремы 5.3: в каждой клетке таблицы будет находиться не более одного действия.",
            font_size=17,
            color=WHITE
        )
        p54_pt2 = align_inline_row([
            Text("2. Далее — индукция в две стороны:", font_size=17, color=WHITE),
            MathTex(r"S \vdash_l^{\pi} \omega \iff \langle \omega,\ S\$,\ \varepsilon \rangle \vdash \langle \varepsilon,\ \$,\ \pi \rangle.", font_size=20, color=BLUE_C),
        ], buff=0.10)
        p54_imp1 = align_inline_row([
            MathTex(r"\Rightarrow", font_size=20, color=BLUE_C),
            Text("— по количеству шагов алгоритма;", font_size=17, color=WHITE),
        ], buff=0.10)
        p54_imp2 = align_inline_row([
            MathTex(r"\Leftarrow", font_size=20, color=BLUE_C),
            Text("— по длине входного слова.", font_size=17, color=WHITE),
        ], buff=0.10)

        p54_group = VGroup(p54_hdr, p54_pt1, p54_pt2, p54_imp1, p54_imp2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.10
        )
        p54_group.next_to(t54_group, DOWN, buff=0.16, aligned_edge=LEFT)
        p54_imp1.shift(RIGHT * 0.35)
        p54_imp2.shift(RIGHT * 0.35)

        self.play(Write(p54_hdr), Write(p54_pt1), run_time=1.0)
        self.play(Write(p54_pt2), Write(p54_imp1), Write(p54_imp2), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37.5: Теорема 5.6 (о линейной временной сложности разбора)
        # =====================================================================
        t56_l1 = align_inline_row([
            Text("Теорема 5.6.", font_size=20, color=YELLOW),
            Text("Алгоритм LL(k)-разбора по построенной управляющей таблице для", font_size=19, color=WHITE),
        ], buff=0.08)
        t56_l2 = align_inline_row([
            MathTex(r"LL(", r"k", r")", font_size=22, color=WHITE),
            Text("-грамматики", font_size=19, color=WHITE),
            MathTex(r"G", font_size=22, color=BLUE_C),
            Text("анализирует входное слово", font_size=19, color=WHITE),
            MathTex(r"\omega", font_size=22, color=BLUE_C),
            Text("за линейное время и память", font_size=19, color=WHITE),
            MathTex(r"O(|\omega|).", font_size=22, color=BLUE_C),
        ], buff=0.08)
        t56_l2[0][1].set_color(GREEN)

        t56_group = VGroup(t56_l1, t56_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12
        )
        t56_group.next_to(p54_group, DOWN, buff=0.26, aligned_edge=LEFT)
        t56_group.align_to(t54_group, LEFT)

        self.play(Write(t56_group), run_time=1.1)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37.6: Краткое доказательство линейности (Теорема 5.6)
        # =====================================================================
        p56_hdr = Text("Доказательство:", font_size=18, color=BLUE_C)

        p56_pt1 = align_inline_row([
            Text("1. Каждый шаг", font_size=17, color=WHITE),
            MathTex(r"\mathrm{pop}", font_size=19, color=BLUE_C),
            Text("считывает один терминал из", font_size=17, color=WHITE),
            MathTex(r"\omega,", font_size=19, color=BLUE_C),
            Text("поэтому всего шагов", font_size=17, color=WHITE),
            MathTex(r"\mathrm{pop}", font_size=19, color=BLUE_C),
            Text("не более", font_size=17, color=WHITE),
            MathTex(r"|\omega|.", font_size=19, color=BLUE_C),
        ], buff=0.08)

        p56_pt2 = align_inline_row([
            Text("2. Так как", font_size=17, color=WHITE),
            MathTex(r"LL(", r"k", r")", font_size=19, color=WHITE),
            Text("-грамматика не содержит левой рекурсии, число применений правил", font_size=17, color=WHITE),
        ], buff=0.08)
        p56_pt2[1][1].set_color(GREEN)

        p56_pt3 = align_inline_row([
            Text("   подряд между двумя шагами", font_size=17, color=WHITE),
            MathTex(r"\mathrm{pop}", font_size=19, color=BLUE_C),
            Text("ограничено константой, зависящей только от", font_size=17, color=WHITE),
            MathTex(r"|G|.", font_size=19, color=BLUE_C),
        ], buff=0.08)

        p56_pt4 = align_inline_row([
            Text("3. Поскольку каждый шаг выполняется за", font_size=17, color=WHITE),
            MathTex(r"O(1),", font_size=19, color=BLUE_C),
            Text("общее время разбора составляет", font_size=17, color=WHITE),
            MathTex(r"O(|\omega|).", font_size=19, color=BLUE_C),
        ], buff=0.08)

        p56_group = VGroup(p56_hdr, p56_pt1, p56_pt2, p56_pt3, p56_pt4).arrange(
            DOWN, aligned_edge=LEFT, buff=0.10
        )
        p56_group.next_to(t56_group, DOWN, buff=0.16, aligned_edge=LEFT)

        self.play(Write(p56_hdr), Write(p56_pt1), run_time=1.0)
        self.play(Write(p56_pt2), Write(p56_pt3), run_time=1.0)
        self.play(Write(p56_pt4), run_time=0.9)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 38: Затухание всех элементов (включая "ФЯиТ")
        # =====================================================================
        self.play(
            FadeOut(thms_header),
            FadeOut(t54_group),
            FadeOut(p54_group),
            FadeOut(t56_group),
            FadeOut(p56_group),
            FadeOut(short_title),
            run_time=0.9
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 39: "Спасибо за внимание!"
        # =====================================================================
        thanks_title = Text(
            "Спасибо за внимание!",
            font_size=44,
            color=BLUE_C
        )
        thanks_title.move_to(UP * 0.45)

        self.play(Write(thanks_title), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 40: Анонс следующих лекций (детерминизация восходящего разбора — LR)
        # =====================================================================
        next_lec_l1 = Text(
            "На следующих лекциях поговорим о детерминизации",
            font_size=24,
            color=WHITE
        )
        next_lec_l2 = align_inline_row([
            Text("восходящего разбора —", font_size=24, color=WHITE),
            MathTex(r"LR.", font_size=28, color=BLUE_C),
        ], buff=0.12)

        next_lec_group = VGroup(next_lec_l1, next_lec_l2).arrange(
            DOWN, buff=0.18
        )
        next_lec_group.next_to(thanks_title, DOWN, buff=0.55)
        next_lec_group.set_x(0)

        self.play(Write(next_lec_group), run_time=1.2)
        self.wait(2.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 41: Финальное затухание
        # =====================================================================
        self.play(
            FadeOut(thanks_title),
            FadeOut(next_lec_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()



if __name__ == "__main__":
    scene = FormalLanguages_12_04()
    scene.render()
