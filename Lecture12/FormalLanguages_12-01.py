from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_12_01(Slide):
    def construct(self):
        # Палитра в стиле курса
        arrow_color = DARK_BLUE
        letter_color = BLUE_C
        main_color = BLUE
        text_color = WHITE
        peach_color = "#FFDAB9"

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
                    letter_spacing=0.0,  # доп. трекинг (например, 0.015 при желании раздвинуть буквы)
                    oversample=4,
                    **kwargs
            ):
                # Убираем случайные двойные пробелы внутри строк, сохраняя отступы в начале строки
                cleaned_lines = []
                for line in str(text).split("\n"):
                    leading = len(line) - len(line.lstrip(" "))
                    body = re.sub(r" {2,}", " ", line[leading:])
                    cleaned_lines.append(" " * leading + body)
                cleaned_text = "\n".join(cleaned_lines)

                # Рендерим в повышенном разрешении, чтобы убрать ступенчатый хинтинг Pango
                super().__init__(
                    cleaned_text,
                    font_size=font_size * oversample,
                    **kwargs
                )
                self.scale(1.0 / oversample)

                # Опциональная равномерная коррекция межбуквенных расстояний по строкам
                if abs(letter_spacing) > 1e-6 and len(self.submobjects) > 1:
                    glyphs = [m for m in self.submobjects if m.width > 1e-4 or m.height > 1e-4]
                    if len(glyphs) > 1:
                        lines = [[glyphs[0]]]
                        for g in glyphs[1:]:
                            # Если следующий символ левее предыдущего — началась новая строка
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

        # Вычисление точной базовой линии (baseline) для Text и MathTex
        def get_baseline_y(item):
            if isinstance(item, MathTex):
                if item.tex_string.lstrip().startswith(r"\{") and len(item[0]) > 1:
                    return item[0][1].get_bottom()[1]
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
                    and curr_item.text.lstrip().startswith(("-", ":"))
                ) else buff
                curr_item.next_to(prev_item, RIGHT, buff=curr_buff)
                dy = ref_y - get_baseline_y(curr_item)
                curr_item.shift(UP * dy)
            return group

        # =====================================================================
        # СЛАЙД 1: Заголовок (выше на 1/3 экрана)
        # =====================================================================
        title = Text(
            "Формальные языки и трансляции",
            font_size=48,
            color=BLUE
        )
        title.shift(UP * 1.5)
        self.play(Write(title))
        self.wait(2)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 2: Лектор и тема (выше на 1/3 экрана)
        # =====================================================================
        lecturer = Text(
            "Шпилевой Денис Дмитриевич",
            font_size=32,
            color=WHITE
        )
        lecturer.next_to(title, DOWN, buff=0.8)

        institute = Text(
            "МФТИ ФПМИ",
            font_size=28,
            color=WHITE
        )
        institute.next_to(lecturer, DOWN, buff=0.4)

        subtopic = Text(
            "Лекция 12. Синтаксический анализ",  # исправлена латинская 'C' на кириллическую 'С'
            font_size=36,
            color=BLUE_C
        )
        subtopic.next_to(institute, DOWN, buff=0.8)

        self.play(Write(lecturer), Write(institute), Write(subtopic), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3: Всё исчезает
        # =====================================================================
        self.play(
            FadeOut(title, shift=DOWN),
            FadeOut(lecturer, shift=DOWN),
            FadeOut(institute, shift=DOWN),
            FadeOut(subtopic, shift=DOWN),
            run_time=1.0
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.1: По центру появляется надпись "Глава 1: Введение"
        # =====================================================================
        chapter_title = Text(
            "Глава 1: Введение",
            font_size=48,
            color=BLUE_C
        )
        chapter_title.move_to(ORIGIN)
        self.play(Write(chapter_title), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.2: Надпись исчезает
        # =====================================================================
        self.play(FadeOut(chapter_title), run_time=0.8)
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 4: Появление "ФЯиТ" снизу и "Вспомним обходы деревьев:" сверху
        # =====================================================================
        short_title = Text("ФЯиТ", font_size=20, color=BLUE)
        short_title.move_to(np.array([-6, -3, 0]))
        self.play(Write(short_title), run_time=0.8)

        header_trees = Text("Вспомним обходы деревьев:", font_size=32, color=BLUE_C)
        header_trees.move_to(np.array([-6, 3, 0]), aligned_edge=LEFT)
        self.play(Write(header_trees), run_time=0.8)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: Надписи "pre-order" (слева) и "post-order" (справа)
        # =====================================================================
        left_center_x = -3.4
        right_center_x = 3.4

        pre_label = Text("pre-order", font_size=28, color=BLUE_C)
        pre_label.move_to(np.array([left_center_x, 2.2, 0]))

        post_label = Text("post-order", font_size=28, color=BLUE_C)
        post_label.move_to(np.array([right_center_x, 2.2, 0]))

        self.play(Write(pre_label), Write(post_label), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Появление одного и того же дерева (на 10% меньше)
        # =====================================================================
        tree_scale = 0.9
        tree_vertices_idx = [1, 2, 3, 4, 5, 6, 7, 8, 9]
        tree_edges_list = [
            (1, 2), (1, 3),
            (2, 4), (2, 5),
            (5, 8), (5, 9),
            (3, 6), (3, 7)
        ]
        rel_tree_pos = {
            1: np.array([0.0, 1.35, 0]) * tree_scale,
            2: np.array([-1.4, 0.4, 0]) * tree_scale,
            3: np.array([1.4, 0.4, 0]) * tree_scale,
            4: np.array([-2.15, -0.6, 0]) * tree_scale,
            5: np.array([-0.65, -0.6, 0]) * tree_scale,
            6: np.array([0.65, -0.6, 0]) * tree_scale,
            7: np.array([2.15, -0.6, 0]) * tree_scale,
            8: np.array([-1.2, -1.6, 0]) * tree_scale,
            9: np.array([-0.1, -1.6, 0]) * tree_scale,
        }
        node_radius = 0.28 * tree_scale

        def build_tree(center_shift):
            verts = {}
            labels = {}
            edges = {}
            v_group = VGroup()
            e_group = VGroup()

            for v in tree_vertices_idx:
                pos = center_shift + rel_tree_pos[v]
                c = Circle(
                    radius=node_radius,
                    color=main_color,
                    stroke_width=3,
                    fill_opacity=0
                ).move_to(pos)
                lbl = Text(str(v), font_size=20, color=text_color, weight=BOLD).move_to(pos)
                verts[v] = c
                labels[v] = lbl
                v_group.add(VGroup(c, lbl))

            for u, v in tree_edges_list:
                start = center_shift + rel_tree_pos[u]
                end = center_shift + rel_tree_pos[v]
                direction = (end - start) / np.linalg.norm(end - start)
                s_pt = start + direction * node_radius
                e_pt = end - direction * node_radius
                arr = Arrow(
                    s_pt, e_pt,
                    color=arrow_color,
                    stroke_width=3,
                    tip_length=0.16 * tree_scale,
                    max_tip_length_to_length_ratio=10,
                    buff=0
                )
                edges[(u, v)] = arr
                e_group.add(arr)

            return verts, labels, edges, v_group, e_group

        left_shift = np.array([left_center_x, 0.15, 0])
        right_shift = np.array([right_center_x, 0.15, 0])

        l_verts, l_labels, l_edges, l_vgroup, l_egroup = build_tree(left_shift)
        r_verts, r_labels, r_edges, r_vgroup, r_egroup = build_tree(right_shift)

        self.play(
            Create(l_vgroup),
            Create(r_vgroup),
            run_time=2.0
        )
        self.play(
            Create(l_egroup),
            Create(r_egroup),
            run_time=2.0
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Анимация обхода pre-order (дописывание вершин по одной)
        # =====================================================================
        preorder_steps = [
            (None, 1),
            ((1, 2), 2),
            ((2, 4), 4),
            ((2, 5), 5),
            ((5, 8), 8),
            ((5, 9), 9),
            ((1, 3), 3),
            ((3, 6), 6),
            ((3, 7), 7),
        ]

        pre_seq_pos = np.array([left_center_x - 1.95, -1.9, 0])
        pre_seq_group = VGroup()
        pre_digit_bottom_y = None

        for i, (in_edge, v) in enumerate(preorder_steps):
            if i == 0:
                piece = Text(f"{{{v},", font_size=24, color=YELLOW)
                piece.move_to(pre_seq_pos, aligned_edge=LEFT)
                pre_digit_bottom_y = piece[1].get_bottom()[1]
            elif i < len(preorder_steps) - 1:
                piece = Text(f"{v},", font_size=24, color=YELLOW)
                piece.next_to(pre_seq_group[-1], RIGHT, buff=0.14)
                dy = pre_digit_bottom_y - piece[0].get_bottom()[1]
                piece.shift(UP * dy)
            else:
                piece = Text(f"{v}}}", font_size=24, color=YELLOW)
                piece.next_to(pre_seq_group[-1], RIGHT, buff=0.14)
                dy = pre_digit_bottom_y - piece[0].get_bottom()[1]
                piece.shift(UP * dy)

            pre_seq_group.add(piece)

            anims = [l_verts[v].animate.set_color(RED), Write(piece)]
            if in_edge is not None:
                anims.append(l_edges[in_edge].animate.set_color(RED))

            self.play(*anims, run_time=0.4)
            self.wait(0.2)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: Анимация обхода post-order (рёбра от корня, вершины постордер)
        # =====================================================================
        postorder_events = [
            ("edge", (1, 2)),
            ("edge", (2, 4)),
            ("vertex", 4),
            ("edge", (2, 5)),
            ("edge", (5, 8)),
            ("vertex", 8),
            ("edge", (5, 9)),
            ("vertex", 9),
            ("vertex", 5),
            ("vertex", 2),
            ("edge", (1, 3)),
            ("edge", (3, 6)),
            ("vertex", 6),
            ("edge", (3, 7)),
            ("vertex", 7),
            ("vertex", 3),
            ("vertex", 1),
        ]

        post_seq_pos = np.array([right_center_x - 1.95, -1.9, 0])
        post_seq_group = VGroup()
        post_digit_bottom_y = None
        total_post_vertices = sum(1 for kind, _ in postorder_events if kind == "vertex")
        vertex_seq_idx = 0

        for kind, item in postorder_events:
            if kind == "edge":
                self.play(r_edges[item].animate.set_color(RED), run_time=0.35)
                self.wait(0.15)
            else:
                v = item
                if vertex_seq_idx == 0:
                    piece = Text(f"{{{v},", font_size=24, color=YELLOW)
                    piece.move_to(post_seq_pos, aligned_edge=LEFT)
                    post_digit_bottom_y = piece[1].get_bottom()[1]
                elif vertex_seq_idx < total_post_vertices - 1:
                    piece = Text(f"{v},", font_size=24, color=YELLOW)
                    piece.next_to(post_seq_group[-1], RIGHT, buff=0.14)
                    dy = post_digit_bottom_y - piece[0].get_bottom()[1]
                    piece.shift(UP * dy)
                else:
                    piece = Text(f"{v}}}", font_size=24, color=YELLOW)
                    piece.next_to(post_seq_group[-1], RIGHT, buff=0.14)
                    dy = post_digit_bottom_y - piece[0].get_bottom()[1]
                    piece.shift(UP * dy)

                post_seq_group.add(piece)
                vertex_seq_idx += 1

                self.play(
                    r_verts[v].animate.set_color(RED),
                    Write(piece),
                    run_time=0.4
                )
                self.wait(0.2)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: Двухстрочная надпись под последовательностями вершин
        # =====================================================================
        summary_line1 = Text(
            "Используем рассмотренные концепции обхода",
            font_size=24,
            color=WHITE
        )
        summary_line2 = Text(
            "дерева для моделирования вывода в грамматике.",
            font_size=24,
            color=WHITE
        )
        summary_group = VGroup(summary_line1, summary_line2).arrange(DOWN, buff=0.15)
        summary_group.move_to(np.array([0.0, -2.75, 0]))

        self.play(Write(summary_group), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Всё затухает, кроме "ФЯиТ"
        # =====================================================================
        self.play(
            FadeOut(header_trees),
            FadeOut(pre_label),
            FadeOut(post_label),
            FadeOut(l_vgroup),
            FadeOut(l_egroup),
            FadeOut(r_vgroup),
            FadeOut(r_egroup),
            FadeOut(pre_seq_group),
            FadeOut(post_seq_group),
            FadeOut(summary_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Надпись сверху "Левый и правый выводы в грамматике"
        # =====================================================================
        tree1_x = -5.55
        vdash1_x = -3.45
        middle_x = 0.0
        tree2_x = 2.75
        vdash2_x = 4.85

        left_block_center_x = -4.2
        right_block_center_x = 4.2

        header_deriv = Text(
            "Левый и правый выводы в грамматике",
            font_size=32,
            color=BLUE_C
        )
        header_deriv.move_to(np.array([-6, 3, 0]), aligned_edge=LEFT)
        self.play(Write(header_deriv), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: Подписи полос, грамматика и входное слово
        # =====================================================================
        left_deriv_title = Text("Левый вывод", font_size=28, color=BLUE_C)
        left_deriv_title.move_to(np.array([left_block_center_x, 2.3, 0]))

        right_deriv_title = Text("Правый вывод", font_size=28, color=BLUE_C)
        right_deriv_title.move_to(np.array([right_block_center_x, 2.3, 0]))

        grammar_heading = Text("Грамматика:", font_size=20, color=WHITE)
        rule0 = MathTex(r"(0)\ S' \rightarrow S", font_size=25, color=BLUE_C)
        rule1 = MathTex(r"(1)\ S \rightarrow aSbS", font_size=25, color=BLUE_C)
        rule2 = MathTex(r"(2)\ S \rightarrow \varepsilon", font_size=25, color=BLUE_C)
        rules_group = VGroup(rule0, rule1, rule2).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        grammar_block = VGroup(grammar_heading, rules_group).arrange(DOWN, aligned_edge=LEFT, buff=0.22)

        word_heading = Text("Входное слово:", font_size=20, color=WHITE)
        word_label = MathTex(r"\omega = abaabb", font_size=25, color=BLUE_C)
        word_block = VGroup(word_heading, word_label).arrange(DOWN, aligned_edge=LEFT, buff=0.2)

        middle_column_group = VGroup(grammar_block, word_block).arrange(
            DOWN, aligned_edge=LEFT, buff=0.45
        )
        middle_column_group.move_to(np.array([middle_x, 0.35, 0]))

        self.play(
            Write(left_deriv_title),
            Write(right_deriv_title),
            run_time=0.8
        )
        self.play(Write(grammar_heading), run_time=0.5)
        self.play(Write(rules_group), run_time=0.8)
        self.play(Write(word_heading), run_time=0.5)
        self.play(Write(word_label), run_time=0.6)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: Пошаговая визуализация левого вывода, цепочек вывода и правил
        # =====================================================================
        top_row_y = 1.75
        level_dy = 0.42
        char_dx = 0.33
        step_dy = 0.45

        seq_rules_y = -2.05
        left_seq_start_x = -5.65
        right_seq_start_x = 2.65

        def build_sentential_row(tokens, center_x, y):
            row_group = VGroup()
            n = len(tokens)
            base_y = y - 0.10
            for idx, tok in enumerate(tokens):
                x = center_x + (idx - (n - 1) / 2.0) * char_dx
                if tok == "S'":
                    mob = MathTex("S'", font_size=24, color=YELLOW)
                elif tok == "S":
                    mob = MathTex("S", font_size=24, color=WHITE)
                else:
                    mob = MathTex(tok, font_size=24, color=BLUE_C)
                mob.move_to(np.array([x, y, 0]))
                mob.shift(UP * (base_y - mob.get_bottom()[1]))
                row_group.add(mob)
            return row_group

        def build_step_triangle(parent_mob, child_row, start_idx, rhs_len, rule_num, y_parent, y_child):
            top_pt = np.array([parent_mob.get_center()[0], y_parent - 0.11, 0])
            base_y = y_child + 0.12

            if rhs_len > 1:
                left_x = child_row[start_idx].get_center()[0] - 0.07
                right_x = child_row[start_idx + rhs_len - 1].get_center()[0] + 0.07
            else:
                cx = child_row[start_idx].get_center()[0]
                left_x = cx - 0.19
                right_x = cx + 0.19

            bl_pt = np.array([left_x, base_y, 0])
            br_pt = np.array([right_x, base_y, 0])

            tri = Polygon(top_pt, bl_pt, br_pt, color=BLUE_C, stroke_width=2)
            num_pos = np.array([
                (top_pt[0] + bl_pt[0] + br_pt[0]) / 3.0,
                base_y + 0.36 * (top_pt[1] - base_y),
                0
            ])
            num_txt = Text(str(rule_num), font_size=14, color=WHITE).move_to(num_pos)
            return tri, num_txt

        def build_gray_links(prev_row, curr_row, links, y_parent, y_child):
            lines = VGroup()
            for p_idx, c_idx in links:
                start_pt = np.array([prev_row[p_idx].get_center()[0], y_parent - 0.11, 0])
                end_pt = np.array([curr_row[c_idx].get_center()[0], y_child + 0.12, 0])
                line = Line(start_pt, end_pt, color=GRAY, stroke_width=2.0, stroke_opacity=0.5)
                lines.add(line)
            return lines

        def build_vdash_step(sentential_str, vdash_x, y):
            vdash_mob = MathTex(r"\vdash", font_size=23, color=WHITE)
            vdash_mob.move_to(np.array([vdash_x, y, 0]))
            base_y = vdash_mob.get_bottom()[1]

            chars_group = VGroup()
            for ch in sentential_str:
                c_color = WHITE if ch == "S" else BLUE_C
                ch_mob = MathTex(ch, font_size=23, color=c_color)
                chars_group.add(ch_mob)
            chars_group.arrange(RIGHT, buff=0.04, aligned_edge=DOWN)
            chars_group.next_to(vdash_mob, RIGHT, buff=0.14)
            chars_group.shift(UP * (base_y - chars_group.get_bottom()[1]))

            return VGroup(vdash_mob, chars_group)

        def build_s_prime_prefix(vdash_x, y):
            dummy_vdash = MathTex(r"\vdash", font_size=23).move_to(np.array([vdash_x, y, 0]))
            s_prime = MathTex("S'", font_size=23, color=YELLOW)
            s_prime.next_to(dummy_vdash, LEFT, buff=0.14)
            s_prime.shift(UP * (dummy_vdash.get_bottom()[1] - s_prime.get_bottom()[1]))
            return s_prime

        def build_rule_seq_piece(rule_num, step_idx, prev_group, start_x, y, ref_bottom):
            piece = Text(str(rule_num), font_size=24, color=YELLOW)
            if step_idx == 1:
                piece.move_to(np.array([start_x, y, 0]), aligned_edge=LEFT)
                ref_bottom = piece.get_bottom()[1]
            else:
                piece.next_to(prev_group[-1], RIGHT, buff=0.22)
                dy = ref_bottom - piece.get_bottom()[1]
                piece.shift(UP * dy)
            return piece, ref_bottom

        # Слово \omega = abaabb:
        # Левый вывод: 0 1 2 1 1 2 2 2
        left_derivation_data = [
            (["S'"], None, None, None, None, [], None),
            (["S"], 0, 0, 1, 0, [], "S"),
            (["a", "S", "b", "S"], 0, 0, 4, 1, [], "aSbS"),
            ([r"\varepsilon", "S"], 1, 0, 1, 2, [(3, 1)], "abS"),
            (["a", "S", "b", "S"], 1, 0, 4, 1, [], "abaSbS"),
            (["a", "S", "b", "S", "S"], 1, 0, 4, 1, [(3, 4)], "abaaSbSbS"),
            ([r"\varepsilon", "S", "S"], 1, 0, 1, 2, [(3, 1), (4, 2)], "abaabSbS"),
            ([r"\varepsilon", "S"], 1, 0, 1, 2, [(2, 1)], "abaabbS"),
            ([r"\varepsilon"], 1, 0, 1, 2, [], "abaabb"),
        ]

        # Правый вывод: 0 1 1 2 1 2 2 2
        right_derivation_data = [
            (["S'"], None, None, None, None, [], None),
            (["S"], 0, 0, 1, 0, [], "S"),
            (["a", "S", "b", "S"], 0, 0, 4, 1, [], "aSbS"),
            (["S", "a", "S", "b", "S"], 3, 1, 4, 1, [(1, 0)], "aSbaSbS"),
            (["S", "S", r"\varepsilon"], 4, 2, 1, 2, [(0, 0), (2, 1)], "aSbaSb"),
            (["S", "a", "S", "b", "S"], 1, 1, 4, 1, [(0, 0)], "aSbaaSbSb"),
            (["S", "S", r"\varepsilon"], 4, 2, 1, 2, [(0, 0), (2, 1)], "aSbaaSbb"),
            (["S", r"\varepsilon"], 1, 1, 1, 2, [(0, 0)], "aSbaabb"),
            ([r"\varepsilon"], 0, 0, 1, 2, [], "abaabb"),
        ]

        derivation_visuals = VGroup()

        left_rows = []
        left_rules_seq = VGroup()
        left_digit_bottom = None

        for level_idx, (tokens, exp_idx, child_start, rhs_len, rule_num, gray_links, sent_str) in enumerate(left_derivation_data):
            y_curr = top_row_y - level_idx * level_dy
            row_mob = build_sentential_row(tokens, tree1_x, y_curr)
            left_rows.append(row_mob)
            derivation_visuals.add(row_mob)

            if level_idx == 0:
                s_prime_step = build_s_prime_prefix(vdash1_x, top_row_y)
                derivation_visuals.add(s_prime_step)
                self.play(Write(row_mob), Write(s_prime_step), run_time=0.35)
            else:
                y_prev = top_row_y - (level_idx - 1) * level_dy
                parent_char = left_rows[level_idx - 1][exp_idx]
                tri, num_txt = build_step_triangle(
                    parent_char, row_mob, child_start, rhs_len, rule_num, y_prev, y_curr
                )
                g_lines = build_gray_links(left_rows[level_idx - 1], row_mob, gray_links, y_prev, y_curr)

                step_y = top_row_y - (level_idx - 1) * step_dy
                vdash_step_mob = build_vdash_step(sent_str, vdash1_x, step_y)

                rule_piece, left_digit_bottom = build_rule_seq_piece(
                    rule_num, level_idx, left_rules_seq,
                    left_seq_start_x, seq_rules_y, left_digit_bottom
                )
                left_rules_seq.add(rule_piece)
                derivation_visuals.add(tri, num_txt, vdash_step_mob, rule_piece)

                anims = [
                    Create(tri),
                    Write(num_txt),
                    Write(row_mob),
                    Write(vdash_step_mob),
                    Write(rule_piece)
                ]
                if len(g_lines) > 0:
                    derivation_visuals.add(g_lines)
                    anims.append(Create(g_lines))
                self.play(*anims, run_time=0.45)
            self.wait(0.1)

        self.wait(0.6)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 14: Пошаговая визуализация правого вывода, цепочек вывода и правил
        # =====================================================================
        right_rows = []
        right_rules_seq = VGroup()
        right_digit_bottom = None

        for level_idx, (tokens, exp_idx, child_start, rhs_len, rule_num, gray_links, sent_str) in enumerate(right_derivation_data):
            y_curr = top_row_y - level_idx * level_dy
            row_mob = build_sentential_row(tokens, tree2_x, y_curr)
            right_rows.append(row_mob)
            derivation_visuals.add(row_mob)

            if level_idx == 0:
                s_prime_step_r = build_s_prime_prefix(vdash2_x, top_row_y)
                derivation_visuals.add(s_prime_step_r)
                self.play(Write(row_mob), Write(s_prime_step_r), run_time=0.35)
            else:
                y_prev = top_row_y - (level_idx - 1) * level_dy
                parent_char = right_rows[level_idx - 1][exp_idx]
                tri, num_txt = build_step_triangle(
                    parent_char, row_mob, child_start, rhs_len, rule_num, y_prev, y_curr
                )
                g_lines = build_gray_links(right_rows[level_idx - 1], row_mob, gray_links, y_prev, y_curr)

                step_y = top_row_y - (level_idx - 1) * step_dy
                vdash_step_mob = build_vdash_step(sent_str, vdash2_x, step_y)

                rule_piece, right_digit_bottom = build_rule_seq_piece(
                    rule_num, level_idx, right_rules_seq,
                    right_seq_start_x, seq_rules_y, right_digit_bottom
                )
                right_rules_seq.add(rule_piece)
                derivation_visuals.add(tri, num_txt, vdash_step_mob, rule_piece)

                anims = [
                    Create(tri),
                    Write(num_txt),
                    Write(row_mob),
                    Write(vdash_step_mob),
                    Write(rule_piece)
                ]
                if len(g_lines) > 0:
                    derivation_visuals.add(g_lines)
                    anims.append(Create(g_lines))
                self.play(*anims, run_time=0.45)
            self.wait(0.1)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: Надпись под последовательностями номеров правил
        # =====================================================================
        concl_line1 = Text(
            "Левому выводу соответствует  pre-order  обход дерева вывода, а правому - Reversed(post-order)",
            font_size=16,
            color=WHITE
        )
        concl_line2 = Text(
            "обход дерева вывода. Введём  специальные МП-автоматы, которые это промоделируют.",
            font_size=16,
            color=WHITE
        )

        concl_group = VGroup(concl_line1, concl_line2).arrange(DOWN, buff=0.15)
        concl_group.move_to(np.array([0.35, -2.95, 0]))

        self.play(Write(concl_group), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: Всё затухает, кроме "ФЯиТ"
        # =====================================================================
        self.play(
            FadeOut(header_deriv),
            FadeOut(left_deriv_title),
            FadeOut(right_deriv_title),
            FadeOut(middle_column_group),
            FadeOut(derivation_visuals),
            FadeOut(concl_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Заголовок "Нисходящий и Восходящий распознаватели"
        # =====================================================================
        header_rec = Text(
            "Нисходящий и восходящий распознаватели",
            font_size=32,
            color=BLUE_C
        )
        header_rec.move_to(np.array([-6, 3, 0]), aligned_edge=LEFT)
        self.play(Write(header_rec), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 18: Заголовок в левой половине
        # "Автомат нисходящего разбора" / "Рекурсивный спуск"
        # =====================================================================
        td_title_line1 = Text("Автомат нисходящего разбора", font_size=24, color=BLUE_C)
        td_title_line2 = Text("Рекурсивный спуск", font_size=24, color=BLUE_C)
        td_title = VGroup(td_title_line1, td_title_line2).arrange(DOWN, buff=0.08)
        td_title.move_to(np.array([-3.4, 2.40, 0]))

        self.play(Write(td_title), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: Появление автомата нисходящего разбора (в 1-й половине левой части)
        # =====================================================================
        q0_pos = np.array([-5.85, 0.45, 0])
        qf_pos = np.array([-4.05, 0.45, 0])
        r_inner = 0.30
        r_outer = 0.36

        td_q0_circle = Circle(radius=r_inner, color=BLUE_C, stroke_width=3).move_to(q0_pos)
        td_q0_label = MathTex("q_0", font_size=24, color=BLUE_C).move_to(q0_pos)

        td_qf_inner = Circle(radius=r_inner, color=BLUE_C, stroke_width=3).move_to(qf_pos)
        td_qf_outer = Circle(radius=r_outer, color=BLUE_C, stroke_width=3).move_to(qf_pos)
        td_qf_label = MathTex("q_f", font_size=24, color=BLUE_C).move_to(qf_pos)

        start_dir = np.array([1.0, -0.35, 0.0])
        start_dir = start_dir / np.linalg.norm(start_dir)
        td_start_arrow = Arrow(
            q0_pos - start_dir * 0.95,
            q0_pos - start_dir * r_inner,
            color=BLUE_C,
            stroke_width=3,
            tip_length=0.15,
            max_tip_length_to_length_ratio=10,
            buff=0
        )

        td_mid_arrow = Arrow(
            q0_pos + RIGHT * r_inner,
            qf_pos + LEFT * r_outer,
            color=BLUE_C,
            stroke_width=3,
            tip_length=0.15,
            max_tip_length_to_length_ratio=10,
            buff=0
        )
        td_mid_label = MathTex(r"\varepsilon : \varepsilon : S", font_size=20, color=BLUE_C)
        td_mid_label.next_to(td_mid_arrow, UP, buff=0.08)

        td_top_loop = Arrow(
            qf_pos + np.array([-0.16, r_outer - 0.03, 0]),
            qf_pos + np.array([0.16, r_outer - 0.03, 0]),
            path_arc=-4.3,
            color=BLUE_C,
            stroke_width=3,
            tip_length=0.15,
            max_tip_length_to_length_ratio=10,
            buff=0
        )
        td_top_generic = VGroup(
            MathTex(r"\forall (A \to \alpha) \in P", font_size=19, color=BLUE_C),
            MathTex(r"\varepsilon : A : \alpha^R", font_size=19, color=BLUE_C)
        ).arrange(DOWN, buff=0.08).next_to(td_top_loop, UP, buff=0.1)

        td_bot_loop = Arrow(
            qf_pos + np.array([-0.16, -r_outer + 0.03, 0]),
            qf_pos + np.array([0.16, -r_outer + 0.03, 0]),
            path_arc=4.3,
            color=BLUE_C,
            stroke_width=3,
            tip_length=0.15,
            max_tip_length_to_length_ratio=10,
            buff=0
        )
        td_bot_generic = VGroup(
            MathTex(r"\forall a \in \Sigma", font_size=19, color=BLUE_C),
            MathTex(r"a : a : \varepsilon", font_size=19, color=BLUE_C)
        ).arrange(DOWN, buff=0.08).next_to(td_bot_loop, DOWN, buff=0.1)

        td_states_group = VGroup(
            td_q0_circle, td_q0_label,
            td_qf_inner, td_qf_outer, td_qf_label
        )
        td_edges_group = VGroup(
            td_start_arrow, td_mid_arrow, td_top_loop, td_bot_loop
        )
        td_labels_group = VGroup(
            td_mid_label, td_top_generic, td_bot_generic
        )

        self.play(
            Create(td_states_group),
            Create(td_edges_group),
            Write(td_labels_group),
            run_time=1.5
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: Восстановление дерева левого вывода (30% яркости) и правил
        # =====================================================================
        def set_tree_initial_opacity(rows_list, tris_dict, g_links_dict, alpha=0.3):
            for r_mob in rows_list:
                r_mob.set_opacity(alpha)
            for tri_mob, num_mob in tris_dict.values():
                tri_mob.set_stroke(opacity=alpha)
                num_mob.set_opacity(alpha)
            for lines_grp in g_links_dict.values():
                for ln in lines_grp:
                    ln.set_stroke(opacity=alpha * 0.7)

        td_tree_x = -1.55
        td_rows = []
        td_tris = {}
        td_g_links = {}
        td_tree_all = VGroup()

        for level_idx, (tokens, exp_idx, child_start, rhs_len, rule_num, gray_links, _) in enumerate(left_derivation_data):
            y_curr = top_row_y - level_idx * level_dy
            row_mob = build_sentential_row(tokens, td_tree_x, y_curr)
            td_rows.append(row_mob)
            td_tree_all.add(row_mob)

            if level_idx > 0:
                y_prev = top_row_y - (level_idx - 1) * level_dy
                parent_char = td_rows[level_idx - 1][exp_idx]
                tri, num_txt = build_step_triangle(
                    parent_char, row_mob, child_start, rhs_len, rule_num, y_prev, y_curr
                )
                td_tris[level_idx] = (tri, num_txt)
                td_tree_all.add(tri, num_txt)

                g_lines = build_gray_links(td_rows[level_idx - 1], row_mob, gray_links, y_prev, y_curr)
                td_g_links[level_idx] = g_lines
                if len(g_lines) > 0:
                    td_tree_all.add(g_lines)

        set_tree_initial_opacity(td_rows, td_tris, td_g_links, alpha=0.3)

        td_mid_specific = MathTex(r"\varepsilon : \varepsilon : S'", font_size=20, color=BLUE_C)
        td_mid_specific.move_to(td_mid_label.get_center())

        td_rule0_lbl = MathTex(r"(0)\ \varepsilon : S' : S", font_size=19, color=BLUE_C)
        td_rule1_lbl = MathTex(r"(1)\ \varepsilon : S : SbSa", font_size=19, color=BLUE_C)
        td_rule2_lbl = MathTex(r"(2)\ \varepsilon : S : \varepsilon", font_size=19, color=BLUE_C)
        td_top_specific = VGroup(
            td_rule0_lbl, td_rule1_lbl, td_rule2_lbl
        ).arrange(DOWN, buff=0.06).next_to(td_top_loop, UP, buff=0.08)

        td_pop_a_lbl = MathTex(r"a : a : \varepsilon", font_size=19, color=BLUE_C)
        td_pop_b_lbl = MathTex(r"b : b : \varepsilon", font_size=19, color=BLUE_C)
        td_bot_specific = VGroup(
            td_pop_a_lbl, td_pop_b_lbl
        ).arrange(DOWN, buff=0.06).next_to(td_bot_loop, DOWN, buff=0.08)

        self.play(
            FadeIn(td_tree_all),
            FadeOut(td_mid_label),
            FadeIn(td_mid_specific),
            FadeOut(td_top_generic),
            FadeIn(td_top_specific),
            FadeOut(td_bot_generic),
            FadeIn(td_bot_specific),
            run_time=1.2
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Буфер конфигураций нисходящего автомата и подсветка (0.5 сек)
        # =====================================================================
        slot_y = [-1.15, -1.58, -2.01]
        row_dy = 0.43
        td_cfg_vdash_x = -5.55
        cfg_font_size = 22

        def build_config_line(rem_input, stack_str, rules_str, vdash_x, has_vdash=True, y=0.0):
            vdash_mob = MathTex(r"\vdash", font_size=cfg_font_size, color=WHITE)
            vdash_mob.move_to(np.array([vdash_x, y, 0]))
            if not has_vdash:
                vdash_mob.set_opacity(0.0)

            tuple_tex = rf"\langle {rem_input},\ {stack_str},\ {rules_str} \rangle"
            tuple_mob = MathTex(tuple_tex, font_size=cfg_font_size, color=BLUE_C)
            tuple_mob.next_to(vdash_mob, RIGHT, buff=0.12)
            tuple_mob.shift(UP * (y - tuple_mob.get_center()[1]))

            if has_vdash:
                return VGroup(vdash_mob, tuple_mob)
            return VGroup(tuple_mob)

        def make_hl_on(hl_list):
            anims = []
            for mob, _ in hl_list:
                if isinstance(mob, (Polygon, Line, Circle)):
                    anims.append(mob.animate.set_stroke(color=RED, opacity=1.0))
                elif isinstance(mob, Arrow):
                    anims.append(mob.animate.set_color(RED))
                else:
                    anims.append(mob.animate.set_color(RED).set_opacity(1.0))
            return anims

        def make_hl_off(hl_list):
            anims = []
            for mob, orig_c in hl_list:
                if orig_c == GRAY:
                    anims.append(mob.animate.set_stroke(color=GRAY, opacity=0.6))
                elif isinstance(mob, (Polygon, Line, Circle)):
                    anims.append(mob.animate.set_stroke(color=orig_c, opacity=1.0))
                elif isinstance(mob, Arrow):
                    anims.append(mob.animate.set_color(orig_c))
                else:
                    anims.append(mob.animate.set_color(orig_c).set_opacity(1.0))
            return anims

        td_trace_steps = [
            (
                False, r"abaabb\$", r"\varepsilon", r"\varepsilon",
                [(td_start_arrow, BLUE_C), (td_q0_circle, BLUE_C), (td_q0_label, BLUE_C)]
            ),
            (
                True, r"abaabb\$", r"S'", r"\varepsilon",
                [
                    (td_mid_arrow, BLUE_C), (td_mid_specific, BLUE_C),
                    (td_qf_inner, BLUE_C), (td_qf_outer, BLUE_C), (td_qf_label, BLUE_C),
                    (td_rows[0][0], RED)
                ]
            ),
            (
                True, r"abaabb\$", r"S", r"0",
                [
                    (td_top_loop, BLUE_C), (td_rule0_lbl, BLUE_C),
                    (td_rows[0][0], RED), (td_tris[1][0], BLUE_C), (td_tris[1][1], WHITE),
                    (td_rows[1][0], WHITE)
                ]
            ),
            (
                True, r"abaabb\$", r"SbSa", r"01",
                [
                    (td_top_loop, BLUE_C), (td_rule1_lbl, BLUE_C),
                    (td_rows[1][0], WHITE), (td_tris[2][0], BLUE_C), (td_tris[2][1], WHITE),
                    (td_rows[2][0], BLUE_C), (td_rows[2][1], WHITE),
                    (td_rows[2][2], BLUE_C), (td_rows[2][3], WHITE)
                ]
            ),
            (
                True, r"baabb\$", r"SbS", r"01",
                [(td_bot_loop, BLUE_C), (td_pop_a_lbl, BLUE_C), (td_rows[2][0], BLUE_C)]
            ),
            (
                True, r"baabb\$", r"Sb", r"012",
                [
                    (td_top_loop, BLUE_C), (td_rule2_lbl, BLUE_C),
                    (td_rows[2][1], WHITE), (td_tris[3][0], BLUE_C), (td_tris[3][1], WHITE),
                    (td_rows[3][0], BLUE_C)
                ]
            ),
            (
                True, r"aabb\$", r"S", r"012",
                [(td_bot_loop, BLUE_C), (td_pop_b_lbl, BLUE_C), (td_rows[2][2], BLUE_C)]
            ),
            (
                True, r"aabb\$", r"SbSa", r"0121",
                [
                    (td_top_loop, BLUE_C), (td_rule1_lbl, BLUE_C),
                    (td_rows[2][3], WHITE), (td_g_links[3][0], GRAY), (td_rows[3][1], WHITE),
                    (td_tris[4][0], BLUE_C), (td_tris[4][1], WHITE),
                    (td_rows[4][0], BLUE_C), (td_rows[4][1], WHITE),
                    (td_rows[4][2], BLUE_C), (td_rows[4][3], WHITE)
                ]
            ),
            (
                True, r"abb\$", r"SbS", r"0121",
                [(td_bot_loop, BLUE_C), (td_pop_a_lbl, BLUE_C), (td_rows[4][0], BLUE_C)]
            ),
            (
                True, r"abb\$", r"SbSbSa", r"01211",
                [
                    (td_top_loop, BLUE_C), (td_rule1_lbl, BLUE_C),
                    (td_rows[4][1], WHITE), (td_tris[5][0], BLUE_C), (td_tris[5][1], WHITE),
                    (td_rows[5][0], BLUE_C), (td_rows[5][1], WHITE),
                    (td_rows[5][2], BLUE_C), (td_rows[5][3], WHITE)
                ]
            ),
            (
                True, r"bb\$", r"SbSbS", r"01211",
                [(td_bot_loop, BLUE_C), (td_pop_a_lbl, BLUE_C), (td_rows[5][0], BLUE_C)]
            ),
            (
                True, r"bb\$", r"SbSb", r"012112",
                [
                    (td_top_loop, BLUE_C), (td_rule2_lbl, BLUE_C),
                    (td_rows[5][1], WHITE), (td_tris[6][0], BLUE_C), (td_tris[6][1], WHITE),
                    (td_rows[6][0], BLUE_C)
                ]
            ),
            (
                True, r"b\$", r"SbS", r"012112",
                [(td_bot_loop, BLUE_C), (td_pop_b_lbl, BLUE_C), (td_rows[5][2], BLUE_C)]
            ),
            (
                True, r"b\$", r"Sb", r"0121122",
                [
                    (td_top_loop, BLUE_C), (td_rule2_lbl, BLUE_C),
                    (td_rows[5][3], WHITE), (td_g_links[6][0], GRAY), (td_rows[6][1], WHITE),
                    (td_tris[7][0], BLUE_C), (td_tris[7][1], WHITE),
                    (td_rows[7][0], BLUE_C)
                ]
            ),
            (
                True, r"\$", r"S", r"0121122",
                [(td_bot_loop, BLUE_C), (td_pop_b_lbl, BLUE_C), (td_rows[4][2], BLUE_C)]
            ),
            (
                True, r"\$", r"\varepsilon", r"01211222",
                [
                    (td_top_loop, BLUE_C), (td_rule2_lbl, BLUE_C),
                    (td_rows[4][3], WHITE), (td_g_links[5][0], GRAY), (td_rows[5][4], WHITE),
                    (td_g_links[6][1], GRAY), (td_rows[6][2], WHITE),
                    (td_g_links[7][0], GRAY), (td_rows[7][1], WHITE),
                    (td_tris[8][0], BLUE_C), (td_tris[8][1], WHITE),
                    (td_rows[8][0], BLUE_C)
                ]
            ),
        ]

        td_buffer_mobs = []

        for step_i, (has_vd, rem_in, stk_s, r_s, hl_list) in enumerate(td_trace_steps):
            if step_i < 3:
                cfg_mob = build_config_line(
                    rem_in, stk_s, r_s, td_cfg_vdash_x, has_vdash=has_vd, y=slot_y[step_i]
                )
                td_buffer_mobs.append(cfg_mob)
                hl_anims_on = make_hl_on(hl_list)
                self.play(
                    Write(cfg_mob),
                    *hl_anims_on,
                    run_time=0.4
                )
            else:
                cfg_mob = build_config_line(
                    rem_in, stk_s, r_s, td_cfg_vdash_x, has_vdash=has_vd, y=slot_y[2]
                )
                oldest = td_buffer_mobs.pop(0)
                self.play(
                    FadeOut(oldest, shift=UP * row_dy),
                    td_buffer_mobs[0].animate.shift(UP * row_dy),
                    td_buffer_mobs[1].animate.shift(UP * row_dy),
                    run_time=0.35
                )
                hl_anims_on = make_hl_on(hl_list)
                self.play(
                    Write(cfg_mob),
                    *hl_anims_on,
                    run_time=0.4
                )
                td_buffer_mobs.append(cfg_mob)

            self.wait(0.5)
            hl_anims_off = make_hl_off(hl_list)
            self.play(*hl_anims_off, run_time=0.25)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 22: Заголовок в правой половине
        # "Автомат восходящего разбора" / "Перенос-свёртка"
        # =====================================================================
        sr_title_line1 = Text("Автомат восходящего разбора", font_size=24, color=BLUE_C)
        sr_title_line2 = Text("Перенос-свёртка", font_size=24, color=BLUE_C)
        sr_title = VGroup(sr_title_line1, sr_title_line2).arrange(DOWN, buff=0.08)
        sr_title.move_to(np.array([3.4, 2.40, 0]))

        self.play(Write(sr_title), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 23: Появление автомата перенос-свёртка (в 1-й половине правой части)
        # =====================================================================
        sr_q0_pos = np.array([1.35, 0.45, 0])
        sr_qf_pos = np.array([3.15, 0.45, 0])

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

        self.play(
            Create(sr_states_group),
            Create(sr_edges_group),
            Write(sr_labels_group),
            run_time=1.5
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 24: Восстановление дерева правого вывода (30% яркости) и правил
        # =====================================================================
        sr_tree_x = 5.25
        sr_rows = []
        sr_tris = {}
        sr_g_links = {}
        sr_tree_all = VGroup()

        for level_idx, (tokens, exp_idx, child_start, rhs_len, rule_num, gray_links, _) in enumerate(
                right_derivation_data):
            y_curr = top_row_y - level_idx * level_dy
            row_mob = build_sentential_row(tokens, sr_tree_x, y_curr)
            sr_rows.append(row_mob)
            sr_tree_all.add(row_mob)

            if level_idx > 0:
                y_prev = top_row_y - (level_idx - 1) * level_dy
                parent_char = sr_rows[level_idx - 1][exp_idx]
                tri, num_txt = build_step_triangle(
                    parent_char, row_mob, child_start, rhs_len, rule_num, y_prev, y_curr
                )
                sr_tris[level_idx] = (tri, num_txt)
                sr_tree_all.add(tri, num_txt)

                g_lines = build_gray_links(sr_rows[level_idx - 1], row_mob, gray_links, y_prev, y_curr)
                sr_g_links[level_idx] = g_lines
                if len(g_lines) > 0:
                    sr_tree_all.add(g_lines)

        set_tree_initial_opacity(sr_rows, sr_tris, sr_g_links, alpha=0.3)

        sr_mid_specific = MathTex(r"\varepsilon : S' : \varepsilon", font_size=20, color=BLUE_C)
        sr_mid_specific.move_to(sr_mid_label.get_center())

        sr_rule0_lbl = MathTex(r"(0)\ \varepsilon : S : S'", font_size=19, color=BLUE_C)
        sr_rule1_lbl = MathTex(r"(1)\ \varepsilon : aSbS : S", font_size=19, color=BLUE_C)
        sr_rule2_lbl = MathTex(r"(2)\ \varepsilon : \varepsilon : S", font_size=19, color=BLUE_C)
        sr_top_specific = VGroup(
            sr_rule0_lbl, sr_rule1_lbl, sr_rule2_lbl
        ).arrange(DOWN, buff=0.06).next_to(sr_top_loop, UP, buff=0.08)

        sr_shift_a_lbl = MathTex(r"a : \varepsilon : a", font_size=19, color=BLUE_C)
        sr_shift_b_lbl = MathTex(r"b : \varepsilon : b", font_size=19, color=BLUE_C)
        sr_bot_specific = VGroup(
            sr_shift_a_lbl, sr_shift_b_lbl
        ).arrange(DOWN, buff=0.06).next_to(sr_bot_loop, DOWN, buff=0.08)

        self.play(
            FadeIn(sr_tree_all),
            FadeOut(sr_mid_label),
            FadeIn(sr_mid_specific),
            FadeOut(sr_top_generic),
            FadeIn(sr_top_specific),
            FadeOut(sr_bot_generic),
            FadeIn(sr_bot_specific),
            run_time=1.2
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 25: Буфер конфигураций автомата перенос-свёртка и подсветка (0.5 сек)
        # =====================================================================
        sr_cfg_vdash_x = 1.15

        sr_trace_steps = [
            (
                False, r"abaabb\$", r"\varepsilon", r"\varepsilon",
                [(sr_start_arrow, BLUE_C), (sr_q0_circle, BLUE_C), (sr_q0_label, BLUE_C)]
            ),
            (
                True, r"baabb\$", r"a", r"\varepsilon",
                [(sr_bot_loop, BLUE_C), (sr_shift_a_lbl, BLUE_C), (sr_rows[2][0], BLUE_C)]
            ),
            (
                True, r"baabb\$", r"aS", r"2",
                [
                    (sr_top_loop, BLUE_C), (sr_rule2_lbl, BLUE_C),
                    (sr_rows[8][0], BLUE_C), (sr_tris[8][0], BLUE_C), (sr_tris[8][1], WHITE),
                    (sr_rows[7][0], WHITE), (sr_g_links[7][0], GRAY),
                    (sr_rows[6][0], WHITE), (sr_g_links[6][0], GRAY),
                    (sr_rows[5][0], WHITE), (sr_g_links[5][0], GRAY),
                    (sr_rows[4][0], WHITE), (sr_g_links[4][0], GRAY),
                    (sr_rows[3][0], WHITE), (sr_g_links[3][0], GRAY),
                    (sr_rows[2][1], WHITE)
                ]
            ),
            (
                True, r"aabb\$", r"aSb", r"2",
                [(sr_bot_loop, BLUE_C), (sr_shift_b_lbl, BLUE_C), (sr_rows[2][2], BLUE_C)]
            ),
            (
                True, r"abb\$", r"aSba", r"2",
                [(sr_bot_loop, BLUE_C), (sr_shift_a_lbl, BLUE_C), (sr_rows[3][1], BLUE_C)]
            ),
            (
                True, r"bb\$", r"aSbaa", r"2",
                [(sr_bot_loop, BLUE_C), (sr_shift_a_lbl, BLUE_C), (sr_rows[5][1], BLUE_C)]
            ),
            (
                True, r"bb\$", r"aSbaaS", r"22",
                [
                    (sr_top_loop, BLUE_C), (sr_rule2_lbl, BLUE_C),
                    (sr_rows[7][1], BLUE_C), (sr_tris[7][0], BLUE_C), (sr_tris[7][1], WHITE),
                    (sr_rows[6][1], WHITE), (sr_g_links[6][1], GRAY),
                    (sr_rows[5][2], WHITE)
                ]
            ),
            (
                True, r"b\$", r"aSbaaSb", r"22",
                [(sr_bot_loop, BLUE_C), (sr_shift_b_lbl, BLUE_C), (sr_rows[5][3], BLUE_C)]
            ),
            (
                True, r"b\$", r"aSbaaSbS", r"222",
                [
                    (sr_top_loop, BLUE_C), (sr_rule2_lbl, BLUE_C),
                    (sr_rows[6][2], BLUE_C), (sr_tris[6][0], BLUE_C), (sr_tris[6][1], WHITE),
                    (sr_rows[5][4], WHITE)
                ]
            ),
            (
                True, r"b\$", r"aSbaS", r"2221",
                [
                    (sr_top_loop, BLUE_C), (sr_rule1_lbl, BLUE_C),
                    (sr_rows[5][1], BLUE_C), (sr_rows[5][2], WHITE),
                    (sr_rows[5][3], BLUE_C), (sr_rows[5][4], WHITE),
                    (sr_tris[5][0], BLUE_C), (sr_tris[5][1], WHITE),
                    (sr_rows[4][1], WHITE), (sr_g_links[4][1], GRAY),
                    (sr_rows[3][2], WHITE)
                ]
            ),
            (
                True, r"\$", r"aSbaSb", r"2221",
                [(sr_bot_loop, BLUE_C), (sr_shift_b_lbl, BLUE_C), (sr_rows[3][3], BLUE_C)]
            ),
            (
                True, r"\$", r"aSbaSbS", r"22212",
                [
                    (sr_top_loop, BLUE_C), (sr_rule2_lbl, BLUE_C),
                    (sr_rows[4][2], BLUE_C), (sr_tris[4][0], BLUE_C), (sr_tris[4][1], WHITE),
                    (sr_rows[3][4], WHITE)
                ]
            ),
            (
                True, r"\$", r"aSbS", r"222121",
                [
                    (sr_top_loop, BLUE_C), (sr_rule1_lbl, BLUE_C),
                    (sr_rows[3][1], BLUE_C), (sr_rows[3][2], WHITE),
                    (sr_rows[3][3], BLUE_C), (sr_rows[3][4], WHITE),
                    (sr_tris[3][0], BLUE_C), (sr_tris[3][1], WHITE),
                    (sr_rows[2][3], WHITE)
                ]
            ),
            (
                True, r"\$", r"S", r"2221211",
                [
                    (sr_top_loop, BLUE_C), (sr_rule1_lbl, BLUE_C),
                    (sr_rows[2][0], BLUE_C), (sr_rows[2][1], WHITE),
                    (sr_rows[2][2], BLUE_C), (sr_rows[2][3], WHITE),
                    (sr_tris[2][0], BLUE_C), (sr_tris[2][1], WHITE),
                    (sr_rows[1][0], WHITE)
                ]
            ),
            (
                True, r"\$", r"S'", r"22212110",
                [
                    (sr_top_loop, BLUE_C), (sr_rule0_lbl, BLUE_C),
                    (sr_rows[1][0], WHITE), (sr_tris[1][0], BLUE_C), (sr_tris[1][1], WHITE),
                    (sr_rows[0][0], RED)
                ]
            ),
            (
                True, r"\$", r"\varepsilon", r"22212110",
                [
                    (sr_mid_arrow, BLUE_C), (sr_mid_specific, BLUE_C),
                    (sr_qf_inner, BLUE_C), (sr_qf_outer, BLUE_C), (sr_qf_label, BLUE_C),
                    (sr_rows[0][0], RED)
                ]
            ),
        ]

        sr_buffer_mobs = []

        for step_i, (has_vd, rem_in, stk_s, r_s, hl_list) in enumerate(sr_trace_steps):
            if step_i < 3:
                cfg_mob = build_config_line(
                    rem_in, stk_s, r_s, sr_cfg_vdash_x, has_vdash=has_vd, y=slot_y[step_i]
                )
                sr_buffer_mobs.append(cfg_mob)
                hl_anims_on = make_hl_on(hl_list)
                self.play(
                    Write(cfg_mob),
                    *hl_anims_on,
                    run_time=0.4
                )
            else:
                cfg_mob = build_config_line(
                    rem_in, stk_s, r_s, sr_cfg_vdash_x, has_vdash=has_vd, y=slot_y[2]
                )
                oldest = sr_buffer_mobs.pop(0)
                self.play(
                    FadeOut(oldest, shift=UP * row_dy),
                    sr_buffer_mobs[0].animate.shift(UP * row_dy),
                    sr_buffer_mobs[1].animate.shift(UP * row_dy),
                    run_time=0.35
                )
                hl_anims_on = make_hl_on(hl_list)
                self.play(
                    Write(cfg_mob),
                    *hl_anims_on,
                    run_time=0.4
                )
                sr_buffer_mobs.append(cfg_mob)

            self.wait(0.5)
            hl_anims_off = make_hl_off(hl_list)
            self.play(*hl_anims_off, run_time=0.25)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 26: Надпись "Интуиция: ..." под конфигурациями
        # =====================================================================
        intuition_line1 = Text(
            "Интуиция: pre-order = нисходящий разбор = левый вывод",
            font_size=19,
            color=WHITE
        )
        intuition_line2 = Text(
            "post-order = восходящий разбор = reversed правый вывод",
            font_size=19,
            color=WHITE
        )
        intuition_group = VGroup(intuition_line1, intuition_line2).arrange(DOWN, buff=0.12)
        intuition_group.move_to(np.array([0.35, -2.85, 0]))

        self.play(Write(intuition_group), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 27: Всё кроме "ФЯиТ" пропадает
        # =====================================================================
        self.play(
            FadeOut(header_rec),
            FadeOut(td_title),
            FadeOut(sr_title),
            FadeOut(td_states_group),
            FadeOut(td_edges_group),
            FadeOut(td_mid_specific),
            FadeOut(td_top_specific),
            FadeOut(td_bot_specific),
            FadeOut(td_tree_all),
            FadeOut(VGroup(*td_buffer_mobs)),
            FadeOut(sr_states_group),
            FadeOut(sr_edges_group),
            FadeOut(sr_mid_specific),
            FadeOut(sr_top_specific),
            FadeOut(sr_bot_specific),
            FadeOut(sr_tree_all),
            FadeOut(VGroup(*sr_buffer_mobs)),
            FadeOut(intuition_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 28: Сверху надпись "В чём проблема?"
        # =====================================================================
        problem_header = Text(
            "В чём проблема?",
            font_size=32,
            color=BLUE_C
        )
        problem_header.move_to(np.array([-6, 3, 0]), aligned_edge=LEFT)
        self.play(Write(problem_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 29: Под ней "Недетерминированность разбора."
        # =====================================================================
        nondet_subheader = Text(
            "Недетерминированность разбора.",
            font_size=28,
            color=WHITE
        )
        nondet_subheader.next_to(problem_header, DOWN, buff=0.35, aligned_edge=LEFT)
        self.play(Write(nondet_subheader), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 30: Оба автомата слева (вверх/вниз) и конфигурации справа от них
        # =====================================================================
        td_auto_problem_group = VGroup(
            td_states_group,
            td_edges_group,
            td_mid_specific,
            td_top_specific,
            td_bot_specific
        )
        td_auto_problem_group.scale(0.75).move_to(np.array([-4.2, 0.55, 0]))

        sr_auto_problem_group = VGroup(
            sr_states_group,
            sr_edges_group,
            sr_mid_specific,
            sr_top_specific,
            sr_bot_specific
        )
        sr_auto_problem_group.scale(0.75).move_to(np.array([-4.2, -1.6, 0]))

        nd_td_cfg = MathTex(
            r"\langle abaabb\$,\ S,\ 0 \rangle",
            font_size=22,
            color=BLUE_C
        )
        nd_td_cfg.next_to(td_auto_problem_group, RIGHT, buff=0.35)
        nd_td_cfg.shift(UP * (td_qf_inner.get_center()[1] - nd_td_cfg.get_center()[1]))

        nd_sr_cfg = MathTex(
            r"\langle aabb\$,\ aSbS,\ 2 \rangle",
            font_size=22,
            color=BLUE_C
        )
        nd_sr_cfg.next_to(sr_auto_problem_group, RIGHT, buff=0.35)
        nd_sr_cfg.shift(UP * (sr_q0_circle.get_center()[1] - nd_sr_cfg.get_center()[1]))

        self.play(
            FadeIn(td_auto_problem_group),
            FadeIn(sr_auto_problem_group),
            Write(nd_td_cfg),
            Write(nd_sr_cfg),
            run_time=1.2
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 31: Подсветка красным конфликтующих переходов в обоих автоматах
        # =====================================================================
        self.play(
            td_rule1_lbl.animate.set_color(RED),
            td_rule2_lbl.animate.set_color(RED),
            sr_rule1_lbl.animate.set_color(RED),
            sr_rule2_lbl.animate.set_color(RED),
            sr_shift_a_lbl.animate.set_color(RED),
            run_time=0.8
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 32: Первое сообщение в правой половине экрана
        # =====================================================================
        right_col_x = -0.55
        td_bullet1 = Text(
            "· На каждом шаге вывода в автомате\n"
            "  нет понимания, какое именно правило\n"
            "  необходимо раскрыть (свернуть).",
            font_size=22,
            color=BLUE_C,
            line_spacing=0.9
        )
        td_bullet1.move_to(np.array([right_col_x, 1.15, 0]), aligned_edge=UL)

        self.play(Write(td_bullet1), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 33: Второе сообщение в правой половине экрана
        # =====================================================================
        td_bullet2 = Text(
            "· Следовательно, автомат перебирает\n"
            "  все возможные ветви вывода в грамматике.",
            font_size=22,
            color=BLUE_C,
            line_spacing=0.9
        )
        td_bullet2.next_to(td_bullet1, DOWN, buff=0.4, aligned_edge=LEFT)

        self.play(Write(td_bullet2), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 34: Третье сообщение — временная сложность O(|G|^{|\omega|})
        # =====================================================================
        td_b3_line1 = Text(
            "· Отсюда временная сложность разбора",
            font_size=22,
            color=BLUE_C
        )
        td_b3_line2 = align_inline_row([
            Text("  составляет", font_size=22, color=BLUE_C),
            MathTex(r"O(|G|^{|\omega|})", font_size=28, color=BLUE_C),
        ], buff=0.12)

        td_bullet3 = VGroup(td_b3_line1, td_b3_line2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        td_bullet3.next_to(td_bullet2, DOWN, buff=0.4, aligned_edge=LEFT)

        self.play(Write(td_bullet3), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 35: Пропадает всё кроме "ФЯиТ" и двух верхних надписей
        # =====================================================================
        self.play(
            FadeOut(td_auto_problem_group),
            FadeOut(sr_auto_problem_group),
            FadeOut(nd_td_cfg),
            FadeOut(nd_sr_cfg),
            FadeOut(td_bullet1),
            FadeOut(td_bullet2),
            FadeOut(td_bullet3),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 36: "Решение:" и описание детерминизации через сужение класса КС-грамматик
        # =====================================================================
        solution_title = Text("Решение:", font_size=26, color=BLUE_C)
        solution_title.next_to(nondet_subheader, DOWN, buff=0.45, aligned_edge=LEFT)

        solution_text = Text(
            "· Детерминируем подходы нисходящего и восходящего разборов,\n"
            "  за счёт сужения класса КС-грамматик, на которых полученные\n"
            "  детерминированные алгоритмы будут корректно работать.",
            font_size=22,
            color=WHITE,
            line_spacing=0.9
        )
        solution_text.next_to(solution_title, DOWN, buff=0.25, aligned_edge=LEFT)

        self.play(Write(solution_title), run_time=0.6)
        self.play(Write(solution_text), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37: Названия алгоритмов LL-разбора и LR-разбора
        # =====================================================================
        ll_lr_naming = Text(
            "· Полученные алгоритмы будут разбирать слово за линейное\n"
            "  время, и будут наназываться алгоритмами LL-разбора и LR-разбора:",
            font_size=22,
            color=WHITE,
            line_spacing=0.9
        )
        ll_lr_naming.next_to(solution_text, DOWN, buff=0.35, aligned_edge=LEFT)

        self.play(Write(ll_lr_naming), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 38: Расшифровка LL и LR
        # =====================================================================
        ll_desc = Text(
            "LL = L (чтение слова Left-to-right) + L (раскрытие Left-most нетерминала)",
            font_size=21,
            color=BLUE_C
        )
        ll_desc.next_to(ll_lr_naming, DOWN, buff=0.35, aligned_edge=LEFT)

        lr_desc = Text(
            "LR = L (чтение слова Left-to-right) + R (раскрытие Right-most нетерминала)",
            font_size=21,
            color=BLUE_C
        )
        lr_desc.next_to(ll_desc, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(ll_desc), run_time=1.0)
        self.play(Write(lr_desc), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 39: Всё исчезает
        # =====================================================================

        self.play(
            FadeOut(problem_header),
            FadeOut(nondet_subheader),
            FadeOut(solution_title),
            FadeOut(solution_text),
            FadeOut(ll_lr_naming),
            FadeOut(ll_desc),
            FadeOut(lr_desc),
            FadeOut(short_title),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()


if __name__ == "__main__":
    scene = FormalLanguages_12_01()
    scene.render()
