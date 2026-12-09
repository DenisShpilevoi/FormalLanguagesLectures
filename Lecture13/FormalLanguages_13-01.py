from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_13_01(Slide):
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

        # =====================================================================
        # СЛАЙД 1: Заголовок ("Формальные языки и трансляции")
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
        # СЛАЙД 2: Лектор, институт и тема лекции
        # =====================================================================
        lecturer = Text(
            "Шпилевой Денис Дмитриевич",
            font_size=32,
            color=WHITE
        )
        lecturer.next_to(title, DOWN, buff=0.8)

        institute = Text(
            "ФПМИ МФТИ",
            font_size=28,
            color=WHITE
        )
        institute.next_to(lecturer, DOWN, buff=0.4)

        subtopic = Text(
            "Лекция 13. Синтаксический анализ",
            font_size=36,
            color=BLUE_C
        )
        subtopic.next_to(institute, DOWN, buff=0.8)

        self.play(Write(lecturer), Write(institute), Write(subtopic), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3: Всё пропадает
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
        # СЛАЙД 3.1: Заголовок "В прошлой лекции:"
        # =====================================================================
        recap_header = Text(
            "В прошлой лекции:",
            font_size=32,
            color=BLUE_C
        )
        recap_header.move_to(np.array([-6, 3, 0]), aligned_edge=LEFT)

        self.play(Write(recap_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.2: Пункт 1
        # =====================================================================
        recap_b1 = Text(
            "· Провели аналогию между обходами деревьев, построением выводов\n"
            "  в грамматике и проведением разборов в МП-автоматах.",
            font_size=21,
            color=WHITE,
            line_spacing=0.9
        )
        recap_b1.next_to(recap_header, DOWN, buff=0.38, aligned_edge=LEFT)

        self.play(Write(recap_b1), run_time=1.1)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.3: Пункт 2
        # =====================================================================
        recap_b2 = Text(
            "· Показали, что есть подкласс КС-грамматик, для которых можно\n"
            "  за линию строить левый вывод - LL(k)-грамматики.",
            font_size=21,
            color=WHITE,
            line_spacing=0.9
        )
        recap_b2.next_to(recap_b1, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(recap_b2), run_time=1.1)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.4: Пункт 3
        # =====================================================================
        recap_b3 = Text(
            "· Рассмотрели алгоритм LL(k)-разбора.",
            font_size=21,
            color=WHITE
        )
        recap_b3.next_to(recap_b2, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(recap_b3), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.5: Пункт 4
        # =====================================================================
        recap_b4 = Text(
            "· Рассмотрели алгоритм построения управляющей таблицы\n"
            "  для LL(1)-грамматик.",
            font_size=21,
            color=WHITE,
            line_spacing=0.9
        )
        recap_b4.next_to(recap_b3, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(recap_b4), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.6: План на ближайшие две недели
        # =====================================================================
        recap_plan1 = Text(
            "За ближайшие две недели сделаем всё то же самое для правого вывода\n"
            "(и, соответственно, восходящего разбора).",
            font_size=22,
            color=BLUE_C,
            line_spacing=0.9
        )
        recap_plan1.next_to(recap_b4, DOWN, buff=0.58, aligned_edge=LEFT)

        self.play(Write(recap_plan1), run_time=1.1)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.7: Подход LR
        # =====================================================================
        recap_plan2 = Text(
            "Получим зеркальный к LL подход детерминированного разбора - LR.",
            font_size=22,
            color=BLUE_C
        )
        recap_plan2.next_to(recap_plan1, DOWN, buff=0.32, aligned_edge=LEFT)

        self.play(Write(recap_plan2), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 3.8: Всё исчезает (переход к Главе 5)
        # =====================================================================
        self.play(
            FadeOut(recap_header),
            FadeOut(recap_b1),
            FadeOut(recap_b2),
            FadeOut(recap_b3),
            FadeOut(recap_b4),
            FadeOut(recap_plan1),
            FadeOut(recap_plan2),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 4: "Глава 5." / "Восходящий синтаксический анализ"
        # =====================================================================
        chapter_num = Text(
            "Глава 5.",
            font_size=48,
            color=BLUE_C
        )
        chapter_name = Text(
            "Восходящий синтаксический анализ",
            font_size=44,
            color=BLUE_C
        )
        chapter_group = VGroup(chapter_num, chapter_name).arrange(DOWN, buff=0.35)
        chapter_group.move_to(ORIGIN)

        self.play(Write(chapter_group), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: Всё пропадает
        # =====================================================================
        self.play(FadeOut(chapter_group), run_time=0.8)
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Появляется "ФЯиТ"
        # =====================================================================
        short_title = Text("ФЯиТ", font_size=20, color=BLUE)
        short_title.move_to(np.array([-6, -3, 0]))
        self.play(Write(short_title), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Заголовок про интуицию post-order
        # =====================================================================
        header_intuition = Text(
            "Вспомним интуицию: post-order = восходящий разбор = reversed правый вывод",
            font_size=24,
            color=BLUE_C
        )
        if header_intuition.width > 12.2:
            header_intuition.scale_to_fit_width(12.2)
        header_intuition.move_to(np.array([-6, 3, 0]), aligned_edge=LEFT)

        self.play(Write(header_intuition), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: Первая половина экрана — надпись "post-order" и дерево (как в 12-01)
        # =====================================================================
        left_center_x = -3.8

        post_label = Text("post-order", font_size=28, color=BLUE_C)
        post_label.move_to(np.array([left_center_x, 2.25, 0]))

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

        left_shift = np.array([left_center_x, 0.2, 0])
        p_verts, p_labels, p_edges, p_vgroup, p_egroup = build_tree(left_shift)

        self.play(Write(post_label), run_time=0.8)
        self.play(Create(p_vgroup), run_time=1.5)
        self.play(Create(p_egroup), run_time=1.5)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: Обход post-order и запись вершин снизу (1в1 как в 12-01)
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

        post_seq_pos = np.array([left_center_x - 1.95, -1.9, 0])
        post_seq_group = VGroup()
        post_digit_bottom_y = None
        total_post_vertices = sum(1 for kind, _ in postorder_events if kind == "vertex")
        vertex_seq_idx = 0

        for kind, item in postorder_events:
            if kind == "edge":
                self.play(p_edges[item].animate.set_color(RED), run_time=0.35)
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
                    p_verts[v].animate.set_color(RED),
                    Write(piece),
                    run_time=0.4
                )
                self.wait(0.2)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Первая половина второй половины — грамматика и слово
        #           (чуть ниже и компактнее, выровнено по верхнему краю с деревом)
        # =====================================================================
        mid_right_x = 1.15
        sr_auto_x = 0.88
        sr_tree_x = 5.05
        col_top_y = 1.98

        rule0 = MathTex(r"(0)\ S' \rightarrow S", font_size=19, color=BLUE_C)
        rule1 = MathTex(r"(1)\ S \rightarrow SaSb", font_size=19, color=BLUE_C)
        rule2 = MathTex(r"(2)\ S \rightarrow \varepsilon", font_size=19, color=BLUE_C)
        rules_group = VGroup(rule0, rule1, rule2).arrange(DOWN, aligned_edge=LEFT, buff=0.09)

        word_label = MathTex(r"\omega = abaabb", font_size=19, color=BLUE_C)

        grammar_word_group = VGroup(rules_group, word_label).arrange(RIGHT, buff=0.32)
        grammar_word_group.move_to(np.array([mid_right_x, col_top_y, 0]), aligned_edge=UP)

        self.play(Write(rules_group), run_time=0.8)
        self.play(Write(word_label), run_time=0.6)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Автомат перенос-свёртка (чуть компактнее, левее и ниже)
        # =====================================================================
        r_inner = 0.30
        r_outer = 0.36
        start_dir = np.array([1.0, -0.35, 0.0])
        start_dir = start_dir / np.linalg.norm(start_dir)

        sr_q0_pos = np.array([0.0, 0.0, 0.0])
        sr_qf_pos = np.array([1.80, 0.0, 0.0])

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
        sr_mid_specific = MathTex(r"\varepsilon : S' : \varepsilon", font_size=20, color=BLUE_C)
        sr_mid_specific.next_to(sr_mid_arrow, UP, buff=0.08)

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
        sr_rule0_lbl = MathTex(r"(0)\ \varepsilon : S : S'", font_size=19, color=BLUE_C)
        sr_rule1_lbl = MathTex(r"(1)\ \varepsilon : SaSb : S", font_size=19, color=BLUE_C)
        sr_rule2_lbl = MathTex(r"(2)\ \varepsilon : \varepsilon : S", font_size=19, color=BLUE_C)
        sr_top_specific = VGroup(
            sr_rule0_lbl, sr_rule1_lbl, sr_rule2_lbl
        ).arrange(DOWN, buff=0.06).next_to(sr_top_loop, UP, buff=0.08)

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
        sr_shift_a_lbl = MathTex(r"a : \varepsilon : a", font_size=19, color=BLUE_C)
        sr_shift_b_lbl = MathTex(r"b : \varepsilon : b", font_size=19, color=BLUE_C)
        sr_bot_specific = VGroup(
            sr_shift_a_lbl, sr_shift_b_lbl
        ).arrange(DOWN, buff=0.06).next_to(sr_bot_loop, DOWN, buff=0.08)

        sr_states_group = VGroup(
            sr_q0_circle, sr_q0_label,
            sr_qf_inner, sr_qf_outer, sr_qf_label
        )
        sr_edges_group = VGroup(
            sr_start_arrow, sr_mid_arrow, sr_top_loop, sr_bot_loop
        )
        sr_labels_group = VGroup(
            sr_mid_specific, sr_top_specific, sr_bot_specific
        )

        sr_auto_group = VGroup(sr_states_group, sr_edges_group, sr_labels_group)
        sr_auto_group.scale(0.66).move_to(np.array([sr_auto_x, -0.08, 0]))

        self.play(
            Create(sr_states_group),
            Create(sr_edges_group),
            Write(sr_labels_group),
            run_time=1.5
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: Шаги вывода автомата перенос-свёртка и параллельное
        #           построение дерева вывода (изначально полностью прозрачного)
        # =====================================================================
        top_row_y = 1.85
        level_dy = 0.46
        char_dx = 0.32

        def build_sentential_row(tokens, center_x, y):
            row_group = VGroup()
            n = len(tokens)
            base_y = y - 0.10
            for idx, tok in enumerate(tokens):
                x = center_x + (idx - (n - 1) / 2.0) * char_dx
                if tok == "S'":
                    mob = MathTex("S'", font_size=23, color=YELLOW)
                elif tok == "S":
                    mob = MathTex("S", font_size=23, color=WHITE)
                else:
                    mob = MathTex(tok, font_size=23, color=BLUE_C)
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

        def set_tree_initial_opacity(rows_list, tris_dict, g_links_dict, alpha=0.0):
            for r_mob in rows_list:
                r_mob.set_opacity(alpha)
            for tri_mob, num_mob in tris_dict.values():
                tri_mob.set_stroke(opacity=alpha)
                num_mob.set_opacity(alpha)
            for lines_grp in g_links_dict.values():
                for ln in lines_grp:
                    ln.set_stroke(opacity=alpha)

        # Правый вывод слова \omega = abaabb: 0 1 1 2 2 1 2 2
        # Обращённая последовательность (перенос-свёртка): 2 2 1 2 2 1 1 0
        right_derivation_data = [
            (["S'"], None, None, None, None, [], None),
            (["S"], 0, 0, 1, 0, [], "S"),
            (["S", "a", "S", "b"], 0, 0, 4, 1, [], "SaSb"),
            (["S", "S", "a", "S", "b"], 2, 1, 4, 1, [(0, 0)], "SaSaSbb"),
            (["S", "S", r"\varepsilon"], 3, 2, 1, 2, [(0, 0), (1, 1)], "SaSabb"),
            (["S", r"\varepsilon"], 1, 1, 1, 2, [(0, 0)], "Saabb"),
            (["S", "a", "S", "b"], 0, 0, 4, 1, [], "SaSbaabb"),
            (["S", r"\varepsilon"], 2, 1, 1, 2, [(0, 0)], "Sabaabb"),
            ([r"\varepsilon"], 0, 0, 1, 2, [], "abaabb"),
        ]

        sr_rows = []
        sr_tris = {}
        sr_g_links = {}
        sr_tree_all = VGroup()

        for level_idx, (tokens, exp_idx, child_start, rhs_len, rule_num, gray_links, _) in enumerate(
            right_derivation_data
        ):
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

        # Точное выравнивание верхнего края дерева с верхним краем правил грамматики
        tree_top_shift = grammar_word_group.get_top()[1] - sr_rows[0].get_top()[1]
        sr_tree_all.shift(UP * tree_top_shift)

        # Изначально дерево полностью прозрачное (alpha = 0.0)
        set_tree_initial_opacity(sr_rows, sr_tris, sr_g_links, alpha=0.0)
        self.add(sr_tree_all)

        # Буфер конфигураций под автоматом (нижняя конфигурация на y = -2.52)
        slot_y = [-1.72, -2.12, -2.52]
        row_dy = 0.40
        sr_cfg_vdash_x = -0.05
        cfg_font_size = 19

        def build_config_line(rem_input, stack_str, rules_str, vdash_x, has_vdash=True, y=0.0):
            vdash_mob = MathTex(r"\vdash", font_size=cfg_font_size, color=WHITE)
            vdash_mob.move_to(np.array([vdash_x, y, 0]))
            if not has_vdash:
                vdash_mob.set_opacity(0.0)

            tuple_tex = rf"\langle {stack_str},\ {rem_input},\ {rules_str} \rangle"
            tuple_mob = MathTex(tuple_tex, font_size=cfg_font_size, color=BLUE_C)
            tuple_mob.next_to(vdash_mob, RIGHT, buff=0.11)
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

        sr_trace_steps = [
            (
                False, r"abaabb\$", r"\varepsilon", r"\varepsilon",
                [(sr_start_arrow, BLUE_C), (sr_q0_circle, BLUE_C), (sr_q0_label, BLUE_C)]
            ),
            (
                True, r"abaabb\$", r"S", r"2",
                [
                    (sr_top_loop, BLUE_C), (sr_rule2_lbl, BLUE_C),
                    (sr_rows[8][0], BLUE_C), (sr_tris[8][0], BLUE_C), (sr_tris[8][1], WHITE),
                    (sr_rows[7][0], WHITE), (sr_g_links[7][0], GRAY),
                    (sr_rows[6][0], WHITE)
                ]
            ),
            (
                True, r"baabb\$", r"Sa", r"2",
                [(sr_bot_loop, BLUE_C), (sr_shift_a_lbl, BLUE_C), (sr_rows[6][1], BLUE_C)]
            ),
            (
                True, r"baabb\$", r"SaS", r"22",
                [
                    (sr_top_loop, BLUE_C), (sr_rule2_lbl, BLUE_C),
                    (sr_rows[7][1], BLUE_C), (sr_tris[7][0], BLUE_C), (sr_tris[7][1], WHITE),
                    (sr_rows[6][2], WHITE)
                ]
            ),
            (
                True, r"aabb\$", r"SaSb", r"22",
                [(sr_bot_loop, BLUE_C), (sr_shift_b_lbl, BLUE_C), (sr_rows[6][3], BLUE_C)]
            ),
            (
                True, r"aabb\$", r"S", r"221",
                [
                    (sr_top_loop, BLUE_C), (sr_rule1_lbl, BLUE_C),
                    (sr_rows[6][0], WHITE), (sr_rows[6][1], BLUE_C),
                    (sr_rows[6][2], WHITE), (sr_rows[6][3], BLUE_C),
                    (sr_tris[6][0], BLUE_C), (sr_tris[6][1], WHITE),
                    (sr_rows[5][0], WHITE), (sr_g_links[5][0], GRAY),
                    (sr_rows[4][0], WHITE), (sr_g_links[4][0], GRAY),
                    (sr_rows[3][0], WHITE), (sr_g_links[3][0], GRAY),
                    (sr_rows[2][0], WHITE)
                ]
            ),
            (
                True, r"abb\$", r"Sa", r"221",
                [(sr_bot_loop, BLUE_C), (sr_shift_a_lbl, BLUE_C), (sr_rows[2][1], BLUE_C)]
            ),
            (
                True, r"abb\$", r"SaS", r"2212",
                [
                    (sr_top_loop, BLUE_C), (sr_rule2_lbl, BLUE_C),
                    (sr_rows[5][1], BLUE_C), (sr_tris[5][0], BLUE_C), (sr_tris[5][1], WHITE),
                    (sr_rows[4][1], WHITE), (sr_g_links[4][1], GRAY),
                    (sr_rows[3][1], WHITE)
                ]
            ),
            (
                True, r"bb\$", r"SaSa", r"2212",
                [(sr_bot_loop, BLUE_C), (sr_shift_a_lbl, BLUE_C), (sr_rows[3][2], BLUE_C)]
            ),
            (
                True, r"bb\$", r"SaSaS", r"22122",
                [
                    (sr_top_loop, BLUE_C), (sr_rule2_lbl, BLUE_C),
                    (sr_rows[4][2], BLUE_C), (sr_tris[4][0], BLUE_C), (sr_tris[4][1], WHITE),
                    (sr_rows[3][3], WHITE)
                ]
            ),
            (
                True, r"b\$", r"SaSaSb", r"22122",
                [(sr_bot_loop, BLUE_C), (sr_shift_b_lbl, BLUE_C), (sr_rows[3][4], BLUE_C)]
            ),
            (
                True, r"b\$", r"SaS", r"221221",
                [
                    (sr_top_loop, BLUE_C), (sr_rule1_lbl, BLUE_C),
                    (sr_rows[3][1], WHITE), (sr_rows[3][2], BLUE_C),
                    (sr_rows[3][3], WHITE), (sr_rows[3][4], BLUE_C),
                    (sr_tris[3][0], BLUE_C), (sr_tris[3][1], WHITE),
                    (sr_rows[2][2], WHITE)
                ]
            ),
            (
                True, r"\$", r"SaSb", r"221221",
                [(sr_bot_loop, BLUE_C), (sr_shift_b_lbl, BLUE_C), (sr_rows[2][3], BLUE_C)]
            ),
            (
                True, r"\$", r"S", r"2212211",
                [
                    (sr_top_loop, BLUE_C), (sr_rule1_lbl, BLUE_C),
                    (sr_rows[2][0], WHITE), (sr_rows[2][1], BLUE_C),
                    (sr_rows[2][2], WHITE), (sr_rows[2][3], BLUE_C),
                    (sr_tris[2][0], BLUE_C), (sr_tris[2][1], WHITE),
                    (sr_rows[1][0], WHITE)
                ]
            ),
            (
                True, r"\$", r"S'", r"22122110",
                [
                    (sr_top_loop, BLUE_C), (sr_rule0_lbl, BLUE_C),
                    (sr_rows[1][0], WHITE), (sr_tris[1][0], BLUE_C), (sr_tris[1][1], WHITE),
                    (sr_rows[0][0], YELLOW)
                ]
            ),
            (
                True, r"\$", r"\varepsilon", r"22122110",
                [
                    (sr_mid_arrow, BLUE_C), (sr_mid_specific, BLUE_C),
                    (sr_qf_inner, BLUE_C), (sr_qf_outer, BLUE_C), (sr_qf_label, BLUE_C),
                    (sr_rows[0][0], YELLOW)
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
        # СЛАЙД 13: Всё, кроме "ФЯиТ", пропадает
        # =====================================================================
        self.play(
            FadeOut(header_intuition),
            FadeOut(post_label),
            FadeOut(p_vgroup),
            FadeOut(p_egroup),
            FadeOut(post_seq_group),
            FadeOut(grammar_word_group),
            FadeOut(sr_auto_group),
            FadeOut(sr_tree_all),
            FadeOut(VGroup(*sr_buffer_mobs)),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 14: Заголовок "Где мы встречали восходящий разбор?"
        # =====================================================================
        header_where = Text(
            "Где мы встречали восходящий разбор?",
            font_size=32,
            color=BLUE_C
        )
        header_where.move_to(np.array([-6, 3, 0]), aligned_edge=LEFT)

        self.play(Write(header_where), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: Подзаголовок "Обратная польская нотация"
        # =====================================================================
        sub_rpn = Text(
            "Обратная польская нотация",
            font_size=26,
            color=WHITE
        )
        sub_rpn.next_to(header_where, DOWN, buff=0.32, aligned_edge=LEFT)

        self.play(Write(sub_rpn), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: В левой половине сверху — выражение ОПН (11 элементов),
        #           снизу — пустой прямоугольник (стек)
        # =====================================================================
        rpn_center_x = -3.25

        # Выражение: ((3 + 4) * 2) + (7 - (2 * 3)) = 15
        # ОПН: 3 4 + 2 * 7 2 3 * - +
        rpn_tokens_spec = [
            ("num", "3"),
            ("num", "4"),
            ("op", "+"),
            ("num", "2"),
            ("op", "*"),
            ("num", "7"),
            ("num", "2"),
            ("num", "3"),
            ("op", "*"),
            ("op", "-"),
            ("op", "+"),
        ]

        rpn_input_mobs = []
        for kind, tok in rpn_tokens_spec:
            tok_color = BLUE_C if kind == "num" else WHITE
            m = MathTex(tok, font_size=30, color=tok_color)
            rpn_input_mobs.append(m)

        rpn_input_group = VGroup(*rpn_input_mobs).arrange(RIGHT, buff=0.26)
        rpn_input_group.move_to(np.array([rpn_center_x, 1.65, 0]))

        stack_rect = Rectangle(
            width=5.2,
            height=0.68,
            color=BLUE_C,
            stroke_width=2.5
        )
        stack_rect.move_to(np.array([rpn_center_x, -2.42, 0]))

        self.play(Write(rpn_input_group), run_time=1.0)
        self.play(Create(stack_rect), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Восходящее построение дерева ОПН в порядке post-order
        #           синхронно с работой стека
        # =====================================================================
        r_rpn = 0.24
        node_font_size = 22
        op_font_size = 24
        stack_font_size = 25

        # Координаты вершин дерева (x относительно rpn_center_x)
        rpn_node_pos = {
            "n0":  np.array([rpn_center_x - 2.55, -1.58, 0]),  # 3
            "n1":  np.array([rpn_center_x - 1.55, -1.58, 0]),  # 4
            "n2":  np.array([rpn_center_x - 2.05, -0.74, 0]),  # 7 = 3 + 4
            "n3":  np.array([rpn_center_x - 0.85, -0.74, 0]),  # 2
            "n4":  np.array([rpn_center_x - 1.45,  0.10, 0]),  # 14 = 7 * 2
            "n5":  np.array([rpn_center_x + 0.85, -0.74, 0]),  # 7
            "n6":  np.array([rpn_center_x + 1.55, -1.58, 0]),  # 2
            "n7":  np.array([rpn_center_x + 2.55, -1.58, 0]),  # 3
            "n8":  np.array([rpn_center_x + 2.05, -0.74, 0]),  # 6 = 2 * 3
            "n9":  np.array([rpn_center_x + 1.45,  0.10, 0]),  # 1 = 7 - 6
            "n10": np.array([rpn_center_x + 0.00,  0.94, 0]),  # 15 = 14 + 1
        }

        # Последовательность шагов разбора ОПН
        # ("push", token_idx, node_id, value_str)
        # ("reduce", token_idx, left_id, right_id, parent_id, op_str, result_str)
        rpn_steps = [
            ("push",   0, "n0", "3"),
            ("push",   1, "n1", "4"),
            ("reduce", 2, "n0", "n1", "n2", "+", "7"),
            ("push",   3, "n3", "2"),
            ("reduce", 4, "n2", "n3", "n4", "*", "14"),
            ("push",   5, "n5", "7"),
            ("push",   6, "n6", "2"),
            ("push",   7, "n7", "3"),
            ("reduce", 8, "n6", "n7", "n8", "*", "6"),
            ("reduce", 9, "n5", "n8", "n9", "-", "1"),
            ("reduce", 10, "n4", "n9", "n10", "+", "15"),
        ]

        # Базовая линия и стартовая координата внутри стека
        stack_left_x = stack_rect.get_left()[0] + 0.32
        stack_center_y = stack_rect.get_center()[1]
        ref_digit = MathTex("0", font_size=stack_font_size)
        ref_digit.move_to(np.array([stack_left_x, stack_center_y, 0]), aligned_edge=LEFT)
        stack_baseline_y = ref_digit.get_bottom()[1]

        def make_stack_item(val_str, prev_item=None, color=RED):
            mob = MathTex(val_str, font_size=stack_font_size, color=color)
            if prev_item is None:
                mob.move_to(np.array([stack_left_x, stack_center_y, 0]), aligned_edge=LEFT)
            else:
                mob.next_to(prev_item, RIGHT, buff=0.38)
            mob.shift(UP * (stack_baseline_y - mob.get_bottom()[1]))
            return mob

        def make_rpn_node(node_id, val_str, color=RED):
            pos = rpn_node_pos[node_id]
            circle = Circle(
                radius=r_rpn,
                color=color,
                stroke_width=2.8,
                fill_opacity=0
            ).move_to(pos)
            label = MathTex(val_str, font_size=node_font_size, color=color).move_to(pos)
            return circle, label

        def make_up_arrow(child_id, parent_id, color=RED):
            start = rpn_node_pos[child_id]
            end = rpn_node_pos[parent_id]
            direction = (end - start) / np.linalg.norm(end - start)
            s_pt = start + direction * r_rpn
            e_pt = end - direction * r_rpn
            return Arrow(
                s_pt, e_pt,
                color=color,
                stroke_width=2.8,
                tip_length=0.14,
                max_tip_length_to_length_ratio=10,
                buff=0
            )

        tree_nodes = {}   # node_id -> (circle, label)
        tree_arrows = []
        tree_ops = []
        stack_mobs = []

        for step in rpn_steps:
            if step[0] == "push":
                _, tok_idx, node_id, val_str = step
                tok_mob = rpn_input_mobs[tok_idx]

                # 1. Подсвечиваем символ во входной строке, создаём красную вершину и добавляем число в стек
                c_mob, l_mob = make_rpn_node(node_id, val_str, color=RED)
                tree_nodes[node_id] = (c_mob, l_mob)

                prev_stk = stack_mobs[-1] if stack_mobs else None
                stk_mob = make_stack_item(val_str, prev_item=prev_stk, color=RED)
                stack_mobs.append(stk_mob)

                self.play(
                    tok_mob.animate.set_color(RED),
                    Create(c_mob),
                    Write(l_mob),
                    Write(stk_mob),
                    run_time=0.45
                )
                self.wait(0.35)

                # 2. Возвращаем цвета: входной символ становится полупрозрачным, вершина и стек — голубыми
                self.play(
                    tok_mob.animate.set_color(BLUE_C).set_opacity(0.35),
                    c_mob.animate.set_stroke(color=BLUE_C),
                    l_mob.animate.set_color(BLUE_C),
                    stk_mob.animate.set_color(BLUE_C),
                    run_time=0.3
                )
                self.wait(0.15)

            else:
                _, tok_idx, left_id, right_id, parent_id, op_str, res_str = step
                tok_mob = rpn_input_mobs[tok_idx]

                l_circle, l_label = tree_nodes[left_id]
                r_circle, r_label = tree_nodes[right_id]

                # Операция между двумя вершинами-операндами
                op_pos = 0.5 * (rpn_node_pos[left_id] + rpn_node_pos[right_id])
                op_mob = MathTex(op_str, font_size=op_font_size, color=RED).move_to(op_pos)
                tree_ops.append(op_mob)

                # Верхние два числа в стеке
                stk_a = stack_mobs[-2]
                stk_b = stack_mobs[-1]

                # 1. Подсвечиваем красным символ операции, обе вершины-потомки и пару чисел в стеке
                self.play(
                    tok_mob.animate.set_color(RED),
                    Write(op_mob),
                    l_circle.animate.set_stroke(color=RED),
                    l_label.animate.set_color(RED),
                    r_circle.animate.set_stroke(color=RED),
                    r_label.animate.set_color(RED),
                    stk_a.animate.set_color(RED),
                    stk_b.animate.set_color(RED),
                    run_time=0.45
                )
                self.wait(0.35)

                # 2. Красные стрелки вверх к родителю-результату + свёртка в стеке
                arr_l = make_up_arrow(left_id, parent_id, color=RED)
                arr_r = make_up_arrow(right_id, parent_id, color=RED)
                tree_arrows.extend([arr_l, arr_r])

                p_circle, p_label = make_rpn_node(parent_id, res_str, color=RED)
                tree_nodes[parent_id] = (p_circle, p_label)

                prev_before_pair = stack_mobs[-3] if len(stack_mobs) >= 3 else None
                res_stk_mob = make_stack_item(res_str, prev_item=prev_before_pair, color=RED)

                pair_group = VGroup(stk_a, stk_b)
                self.remove(stk_a, stk_b)
                self.add(pair_group)

                self.play(
                    Create(arr_l),
                    Create(arr_r),
                    Create(p_circle),
                    Write(p_label),
                    ReplacementTransform(pair_group, res_stk_mob),
                    run_time=0.55
                )
                stack_mobs = stack_mobs[:-2] + [res_stk_mob]
                self.wait(0.4)

                # 3. Возвращаем цвета: вершины, стрелки и стек — голубые; операция — белая; входной символ — полупрозрачный белый
                self.play(
                    tok_mob.animate.set_color(WHITE).set_opacity(0.35),
                    op_mob.animate.set_color(WHITE),
                    l_circle.animate.set_stroke(color=BLUE_C),
                    l_label.animate.set_color(BLUE_C),
                    r_circle.animate.set_stroke(color=BLUE_C),
                    r_label.animate.set_color(BLUE_C),
                    arr_l.animate.set_color(BLUE_C),
                    arr_r.animate.set_color(BLUE_C),
                    p_circle.animate.set_stroke(color=BLUE_C),
                    p_label.animate.set_color(BLUE_C),
                    res_stk_mob.animate.set_color(BLUE_C),
                    run_time=0.35
                )
                self.wait(0.2)

        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 18: Первое пояснение справа от ОПН
        # =====================================================================
        rpn_right_col_x = 0.25

        rpn_bullet1 = Text(
            "· Представим, что числа - это символы\n"
            "  грамматики, а операции - маркер того,\n"
            "  что необходимо совершить свёртку\n"
            "  последних двух символов грамматики\n"
            "  в символ, обозначающий их сумму.",
            font_size=19,
            color=BLUE_C,
            line_spacing=0.9
        )
        rpn_bullet1.move_to(np.array([rpn_right_col_x, 1.75, 0]), aligned_edge=UL)

        self.play(Write(rpn_bullet1), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: Второе пояснение справа
        # =====================================================================
        rpn_bullet2 = Text(
            "· Как мы знаем, это очень просто\n"
            "  моделируется при помощи стека.",
            font_size=19,
            color=BLUE_C,
            line_spacing=0.9
        )
        rpn_bullet2.next_to(rpn_bullet1, DOWN, buff=0.35, aligned_edge=LEFT)

        self.play(Write(rpn_bullet2), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: Третье пояснение справа
        # =====================================================================
        rpn_bullet3 = Text(
            "· При восходящем разборе работа со стеком\n"
            "  происходит аналогично тому, как она\n"
            "  совершается при вычислении результата\n"
            "  выражения, записанного в обратной\n"
            "  польской нотации.",
            font_size=19,
            color=BLUE_C,
            line_spacing=0.9
        )
        rpn_bullet3.next_to(rpn_bullet2, DOWN, buff=0.35, aligned_edge=LEFT)

        self.play(Write(rpn_bullet3), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Всё, кроме "ФЯиТ", затухает
        # =====================================================================
        rpn_tree_nodes_group = VGroup(*[
            mob for pair in tree_nodes.values() for mob in pair
        ])

        self.play(
            FadeOut(header_where),
            FadeOut(sub_rpn),
            FadeOut(rpn_input_group),
            FadeOut(stack_rect),
            FadeOut(rpn_tree_nodes_group),
            FadeOut(VGroup(*tree_arrows)),
            FadeOut(VGroup(*tree_ops)),
            FadeOut(VGroup(*stack_mobs)),
            FadeOut(rpn_bullet1),
            FadeOut(rpn_bullet2),
            FadeOut(rpn_bullet3),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

if __name__ == "__main__":
    scene = FormalLanguages_13_01()
    scene.render()
