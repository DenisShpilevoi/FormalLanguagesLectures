from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_01_04(Slide):
    def construct(self):

        # ========== СЛАЙД 1: Заголовок ==========
        new_title = Text("Упрощение №1: |F| = 1", font_size=40, color=BLUE_C)
        new_title.shift(UP * 3.0 + LEFT * 3.25)

        self.play(Write(new_title, run_time=0.8))
        self.wait(0.25)
        self.next_slide()

        # ========== СЛАЙД 2: Постепенное появление НКА (стиль из nka_to_dka) ==========
        arrow_color = DARK_BLUE
        letter_color = BLUE_C
        main_color = BLUE
        text_color = WHITE

        # Координаты вершин НКА
        base_pos = np.array([-1.5, -0.5, 0])
        v_layout_rel = {
            0: np.array([-1.5, 0.0, 0]),
            1: np.array([1.0, 1.5, 0]),
            2: np.array([1.0, 0.0, 0]),
            3: np.array([1.0, -1.5, 0])
        }
        v_layout = {v: base_pos + v_layout_rel[v] for v in [0, 1, 2, 3]}

        nka_vertices = [0, 1, 2, 3]
        nka_edges = [(0, 1), (0, 2), (0, 3), (3, 0), (1, 2), (2, 3)]
        edge_config = {
            (0, 1): "ab",
            (0, 2): "b",
            (0, 3): "ε",
            (3, 0): "a",
            (1, 2): "bb",
            (2, 3): "c"
        }

        # Создание вершин
        vertices = {}
        vertex_labels = {}
        for v in nka_vertices:
            vertices[v] = Circle(radius=0.35, color=main_color, stroke_width=3, fill_opacity=0)
            vertices[v].move_to(v_layout[v])
            vertex_labels[v] = Text(str(v), font_size=24, color=text_color, weight=BOLD)
            vertex_labels[v].move_to(v_layout[v])

        # Финальные круги для завершающих состояний (1, 2, 3)
        final_circles = {}
        for v in [1, 2, 3]:
            final_circles[v] = Circle(radius=0.45, color=main_color, stroke_width=3, fill_opacity=0)
            final_circles[v].move_to(v_layout[v])
        finals_group = VGroup(*[final_circles[v] for v in [1, 2, 3]])

        # Стартовая стрелка
        start_arrow = Arrow(
            v_layout[0] + np.array([-1.2, 0, 0]),
            v_layout[0] + np.array([-0.35, 0, 0]),
            color=arrow_color, stroke_width=3, buff=0,
            tip_length=0.2, max_tip_length_to_length_ratio=10
        )

        # Создание рёбер и подписей
        edges = {}
        labels_dict = {}
        labels_vgroup = VGroup()

        for edge in nka_edges:
            char = edge_config[edge]
            start = v_layout[edge[0]]
            end = v_layout[edge[1]]
            direction = (end - start) / np.linalg.norm(end - start)

            start_point = start + direction * 0.35
            end_point = end - direction * 0.35

            mid_point = (start + end) / 2
            perp = np.array([-direction[1], direction[0], 0])

            if edge == (0, 3) or edge == (3, 0):
                edges[edge] = Arrow(start_point, end_point, path_arc=0.5, color=arrow_color, stroke_width=3,
                                    tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)
                label = Text(char, font_size=24, color=letter_color, weight=BOLD)
                label.move_to(mid_point + perp * 0.5)
            else:
                edges[edge] = Arrow(start_point, end_point, color=arrow_color, stroke_width=3,
                                    tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)
                label = Text(char, font_size=24, color=letter_color, weight=BOLD)
                if edge in [(1, 2), (2, 3)]:
                    label.move_to(mid_point + np.array([0.25, 0, 0]))
                else:
                    label.move_to(mid_point + perp * 0.25)

            if char == "ε":
                label = MathTex(r"\boldsymbol{\varepsilon}", font_size=28, color=letter_color).move_to(
                    label.get_center())

            labels_dict[edge] = label
            labels_vgroup.add(label)

        edges_group = VGroup(*[edges[e] for e in nka_edges])

        # Строгая анимация появления как в nka_to_dka:
        self.play(Create(start_arrow), run_time=0.6)
        for v in nka_vertices:
            self.play(Create(vertices[v]), Write(vertex_labels[v]), run_time=0.3)
        self.play(
            Create(edges_group),
            Write(labels_vgroup),
            FadeIn(finals_group),
            run_time=1.2
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 3: Утверждение ==========
        statement = MarkupText(
            '<span color="#FFFF00">Утверждение 1.</span> Для любого автоматного языка L(M) существует \nэквивалентный НКА с одним завершающим состоянием.',
            font_size=24, color=WHITE
        )
        statement.move_to(UP * 2.0 + LEFT * 6.2, aligned_edge=LEFT)

        self.play(Write(statement, run_time=1.25))
        self.wait(0.25)

        # Новая завершающая вершина справа от автомата
        v_layout[4] = base_pos + np.array([3.5, 0.0, 0])
        v4_circle = Circle(radius=0.35, color=main_color, stroke_width=3, fill_opacity=0).move_to(v_layout[4])
        v4_label = Text("4", font_size=24, color=text_color, weight=BOLD).move_to(v_layout[4])
        v4_final = Circle(radius=0.45, color=main_color, stroke_width=3, fill_opacity=0).move_to(v_layout[4])
        new_state_group = VGroup(v4_circle, v4_label, v4_final)

        # ========== СЛАЙД 4: Преобразование НКА ==========
        self.next_slide()

        self.play(
            FadeIn(new_state_group, run_time=0.5),
            FadeOut(finals_group, run_time=0.5)
        )
        self.wait(0.25)

        # Новые эпсилон-рёбра к новой вершине
        new_edges = {}
        new_labels = VGroup()
        for v in [1, 2, 3]:
            start = v_layout[v]
            end = v_layout[4]
            direction = (end - start) / np.linalg.norm(end - start)

            start_point = start + direction * 0.35
            end_point = end - direction * 0.35

            new_edges[(v, 4)] = Arrow(start_point, end_point, color=arrow_color, stroke_width=3,
                                      tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)

            mid_point = (start + end) / 2
            perp = np.array([-direction[1], direction[0], 0])
            label = MathTex(r"\boldsymbol{\varepsilon}", font_size=28, color=letter_color)

            if v == 1:
                label.move_to(mid_point + perp * 0.3)
            elif v == 2:
                label.move_to(mid_point + np.array([0.0, 0.35, 0]))
            elif v == 3:
                label.move_to(mid_point - perp * 0.3)

            new_labels.add(label)

        new_edges_group = VGroup(*[new_edges[e] for e in [(1, 4), (2, 4), (3, 4)]])

        self.play(
            Create(new_edges_group, lag_ratio=0.15),
            Write(new_labels, lag_ratio=0.15),
            run_time=0.6
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 5: Сдвиг автомата и Идея доказательства ==========

        states_group = VGroup(*[VGroup(vertices[v], vertex_labels[v]) for v in nka_vertices])
        full_nka = VGroup(
            states_group, start_arrow, edges_group, labels_vgroup,
            new_state_group, new_edges_group, new_labels
        )

        self.play(
            full_nka.animate.scale(0.8).move_to(LEFT * 3.8 + DOWN * 0.5),
            run_time=1.0
        )
        self.wait(0.25)

        idea_title = Text("Идея доказательства:", font_size=24, color=YELLOW)

        idea_1_l1 = Text("1) Добавим новое завершающее состояние", font_size=18, color=WHITE)
        idea_1_l2 = Text("на замену остальным.", font_size=18, color=WHITE)
        idea_1 = VGroup(idea_1_l1, idea_1_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.15)

        idea_2_l1 = Text("2) Добавим ε-переходы из “предыдущих“", font_size=18, color=WHITE)
        idea_2_l2 = Text("завершающих состояний в новое.", font_size=18, color=WHITE)
        idea_2 = VGroup(idea_2_l1, idea_2_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.15)

        idea_group = VGroup(idea_title, idea_1, idea_2).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        idea_group.move_to(np.array([-0.6, 1.4, 0]), aligned_edge=UL)

        self.play(Write(idea_title, run_time=0.6))

        self.play(
            Write(idea_1, run_time=1.2),
            v4_circle.animate.set_color(RED),
            v4_final.animate.set_color(RED)
        )
        self.play(
            v4_circle.animate.set_color(main_color),
            v4_final.animate.set_color(main_color),
            run_time=0.4
        )

        self.play(
            Write(idea_2, run_time=1.2),
            new_edges_group.animate.set_color(RED),
            new_labels.animate.set_color(RED)
        )
        self.play(
            new_edges_group.animate.set_color(arrow_color),
            new_labels.animate.set_color(letter_color),
            run_time=0.4
        )

        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 6: Формально ==========

        formal_title = Text("Формально:", font_size=24, color=YELLOW)

        f_line1 = VGroup(
            Text("1) Конструктивно по НКА", font_size=18, color=WHITE),
            MathTex(r"M = \langle Q, \Sigma, \Delta, q_0, F \rangle", font_size=24, color=WHITE)
        ).arrange(RIGHT, buff=0.25)

        f_line2 = VGroup(
            Text("строим НКА", font_size=18, color=WHITE),
            MathTex(r"M' = \langle Q', \Sigma, \Delta', q_0, F' \rangle", font_size=24, color=WHITE),
            Text(", где:", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.25)

        f_line3 = MathTex(
            r"Q' = Q \cup \{q_f\}, \quad F' = \{q_f\}, \quad \Delta' = \Delta \cup \{ (q, \boldsymbol{\varepsilon}) \to q_f \mid q \in F \}.",
            font_size=24, color=WHITE)

        formal_2 = Text("2) Проводим индукцию по количеству шагов вывода.", font_size=18, color=WHITE)

        formal_top = VGroup(f_line1, f_line2, f_line3).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        formal_content = VGroup(formal_top, formal_2).arrange(DOWN, aligned_edge=LEFT, buff=0.25)

        formal_group = VGroup(formal_title, formal_content).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        formal_group.next_to(idea_group, DOWN, buff=0.4, aligned_edge=LEFT)

        self.play(Write(formal_title, run_time=0.6))
        self.play(Write(formal_content, run_time=2.5))
        self.wait(1)
        self.next_slide()

        # ======================================================================
        # ========== СЛАЙД 7: Переход ко второму упрощению =====================
        # ======================================================================

        self.play(
            FadeOut(full_nka),
            FadeOut(statement),
            FadeOut(idea_group),
            FadeOut(formal_group),
            run_time=0.8
        )
        self.wait(0.2)

        new_title_2 = Text("Упрощение №2: переходы по <=1 символу", font_size=40, color=BLUE_C).move_to(new_title).shift(RIGHT * 2.75)
        self.play(ReplacementTransform(new_title, new_title_2), run_time=0.6)
        self.wait(0.25)
        self.next_slide()

        # ========== СЛАЙД 8: Снова исходный НКА ==========
        n2_v_layout = {v: base_pos + v_layout_rel[v] for v in [0, 1, 2, 3]}

        n2_vertices = {}
        n2_vertex_labels = {}
        for v in nka_vertices:
            n2_vertices[v] = Circle(radius=0.35, color=main_color, stroke_width=3, fill_opacity=0)
            n2_vertices[v].move_to(n2_v_layout[v])
            n2_vertex_labels[v] = Text(str(v), font_size=24, color=text_color, weight=BOLD)
            n2_vertex_labels[v].move_to(n2_v_layout[v])

        n2_final_circles = {}
        for v in [1, 2, 3]:
            n2_final_circles[v] = Circle(radius=0.45, color=main_color, stroke_width=3, fill_opacity=0)
            n2_final_circles[v].move_to(n2_v_layout[v])
        n2_finals_group = VGroup(*[n2_final_circles[v] for v in [1, 2, 3]])

        n2_states_group = VGroup(*[VGroup(n2_vertices[v], n2_vertex_labels[v]) for v in nka_vertices])

        n2_start_arrow = Arrow(
            n2_v_layout[0] + np.array([-1.2, 0, 0]),
            n2_v_layout[0] + np.array([-0.35, 0, 0]),
            color=arrow_color, stroke_width=3, buff=0,
            tip_length=0.2, max_tip_length_to_length_ratio=10
        )

        n2_edges = {}
        n2_labels_dict = {}
        n2_labels_vgroup = VGroup()

        for edge in nka_edges:
            char = edge_config[edge]
            start = n2_v_layout[edge[0]]
            end = n2_v_layout[edge[1]]
            direction = (end - start) / np.linalg.norm(end - start)

            start_point = start + direction * 0.35
            end_point = end - direction * 0.35
            mid_point = (start + end) / 2
            perp = np.array([-direction[1], direction[0], 0])

            if edge == (0, 3) or edge == (3, 0):
                n2_edges[edge] = Arrow(start_point, end_point, path_arc=0.5, color=arrow_color, stroke_width=3,
                                       tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)
                lbl = Text(char, font_size=24, color=letter_color, weight=BOLD)
                lbl.move_to(mid_point + perp * 0.5)
            else:
                n2_edges[edge] = Arrow(start_point, end_point, color=arrow_color, stroke_width=3,
                                       tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)
                lbl = Text(char, font_size=24, color=letter_color, weight=BOLD)
                if edge in [(1, 2), (2, 3)]:
                    lbl.move_to(mid_point + np.array([0.25, 0, 0]))
                else:
                    lbl.move_to(mid_point + perp * 0.25)

            if char == "ε":
                lbl = MathTex(r"\boldsymbol{\varepsilon}", font_size=28, color=letter_color).move_to(lbl.get_center())

            n2_labels_dict[edge] = lbl
            n2_labels_vgroup.add(lbl)

        n2_edges_group = VGroup(*[n2_edges[e] for e in nka_edges])

        # Появление второго НКА в том же стиле
        self.play(Create(n2_start_arrow), run_time=0.6)
        for v in nka_vertices:
            self.play(Create(n2_vertices[v]), Write(n2_vertex_labels[v]), run_time=0.3)
        self.play(
            Create(n2_edges_group),
            Write(n2_labels_vgroup),
            FadeIn(n2_finals_group),
            run_time=1.2
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 9: Утверждение 2 ==========
        statement_2 = MarkupText(
            '<span color="#FFFF00">Утверждение 2.</span> Для любого автоматного языка L(M) существует \nэквивалентный НКА с переходами не длиннее чем по одному символу.',
            font_size=24, color=WHITE
        )
        statement_2.move_to(UP * 2.0 + LEFT * 6.2, aligned_edge=LEFT)

        self.play(Write(statement_2, run_time=1.25))
        self.wait(0.25)
        self.next_slide()

        # ========== СЛАЙД 10: Преобразование длинных рёбер ==========
        self.play(
            FadeOut(n2_edges[(0, 1)]), FadeOut(n2_labels_dict[(0, 1)]),
            FadeOut(n2_edges[(1, 2)]), FadeOut(n2_labels_dict[(1, 2)]),
            run_time=0.6
        )
        self.wait(0.2)

        n2_v_layout[5] = (n2_v_layout[0] + n2_v_layout[1]) / 2 + np.array([-0.15, 0.35, 0])
        n2_v_layout[6] = (n2_v_layout[1] + n2_v_layout[2]) / 2 + np.array([1.5, 0, 0])

        v5_circle = Circle(radius=0.35, color=main_color, stroke_width=3, fill_opacity=0).move_to(n2_v_layout[5])
        v5_label = Text("5", font_size=24, color=text_color, weight=BOLD).move_to(n2_v_layout[5])
        v5_group = VGroup(v5_circle, v5_label)

        v6_circle = Circle(radius=0.35, color=main_color, stroke_width=3, fill_opacity=0).move_to(n2_v_layout[6])
        v6_label = Text("6", font_size=24, color=text_color, weight=BOLD).move_to(n2_v_layout[6])
        v6_group = VGroup(v6_circle, v6_label)

        new_short_config = {(0, 5): "a", (5, 1): "b", (1, 6): "b", (6, 2): "b"}
        new_short_edges = {}
        new_short_labels = {}

        for edge, char in new_short_config.items():
            start = n2_v_layout[edge[0]]
            end = n2_v_layout[edge[1]]
            direction = (end - start) / np.linalg.norm(end - start)

            start_point = start + direction * 0.35
            end_point = end - direction * 0.35
            mid_point = (start + end) / 2
            perp = np.array([-direction[1], direction[0], 0])

            new_short_edges[edge] = Arrow(start_point, end_point, color=arrow_color, stroke_width=3,
                                          tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)

            lbl = Text(char, font_size=24, color=letter_color, weight=BOLD)
            if edge in [(1, 6), (6, 2)]:
                lbl.move_to(mid_point + np.array([0.25, 0, 0]))
            else:
                lbl.move_to(mid_point + perp * 0.25)

            new_short_labels[edge] = lbl

        new_short_edges_group = VGroup(*new_short_edges.values())
        new_short_labels_group = VGroup(*new_short_labels.values())

        self.play(FadeIn(v5_group), FadeIn(v6_group), run_time=0.6)
        self.play(
            Create(new_short_edges_group, lag_ratio=0.15),
            Write(new_short_labels_group, lag_ratio=0.15),
            run_time=0.8
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 11: Сдвиг автомата и Идея доказательства 2 ==========
        kept_edges = VGroup(*[n2_edges[e] for e in [(0, 2), (0, 3), (3, 0), (2, 3)]])
        kept_labels = VGroup(*[n2_labels_dict[e] for e in [(0, 2), (0, 3), (3, 0), (2, 3)]])

        full_nka_2 = VGroup(
            n2_states_group, n2_start_arrow, n2_finals_group,
            kept_edges, kept_labels,
            v5_group, v6_group,
            new_short_edges_group, new_short_labels_group
        )

        self.play(
            full_nka_2.animate.scale(0.8).move_to(LEFT * 4.0 + DOWN * 0.75),
            run_time=1.0
        )
        self.wait(0.25)

        idea_title_2 = Text("Идея доказательства:", font_size=24, color=YELLOW)

        idea2_1 = VGroup(
            Text("1) Каждый переход по", font_size=18, color=WHITE),
            MathTex(r"\omega : |\omega| > 1", font_size=22, color=WHITE),
            Text("разобъём на", font_size=18, color=WHITE),
            MathTex(r"|\omega|", font_size=22, color=WHITE),
            Text("переходов.", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.1)

        idea2_2 = VGroup(
            Text("2) Между переходами заведём", font_size=18, color=WHITE),
            MathTex(r"|\omega| - 1", font_size=22, color=WHITE),
            Text("новое состояние.", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.1)

        idea_group_2 = VGroup(idea_title_2, idea2_1, idea2_2).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        idea_group_2.move_to(np.array([-1.0, 1.4, 0]), aligned_edge=UL)

        self.play(Write(idea_title_2, run_time=0.6))

        self.play(
            Write(idea2_1, run_time=1.2),
            new_short_edges_group.animate.set_color(RED),
            new_short_labels_group.animate.set_color(RED)
        )
        self.play(
            new_short_edges_group.animate.set_color(arrow_color),
            new_short_labels_group.animate.set_color(letter_color),
            run_time=0.4
        )

        self.play(
            Write(idea2_2, run_time=1.2),
            v5_circle.animate.set_color(RED), v5_label.animate.set_color(RED),
            v6_circle.animate.set_color(RED), v6_label.animate.set_color(RED)
        )
        self.play(
            v5_circle.animate.set_color(main_color), v5_label.animate.set_color(text_color),
            v6_circle.animate.set_color(main_color), v6_label.animate.set_color(text_color),
            run_time=0.4
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 12: Формально 2 ==========
        formal_title_2 = Text("Формально:", font_size=24, color=YELLOW)

        f2_line1 = VGroup(
            Text("1) Конструктивно по НКА", font_size=18, color=WHITE),
            MathTex(r"M = \langle Q, \Sigma, \Delta, q_0, F \rangle", font_size=24, color=WHITE)
        ).arrange(RIGHT, buff=0.25)

        f2_line2 = VGroup(
            Text("строим НКА", font_size=18, color=WHITE),
            MathTex(r"M' = \langle Q', \Sigma, \Delta', q_0, F \rangle", font_size=24, color=WHITE),
            Text(", где:", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.25)

        f2_line3 = VGroup(
            Text("каждый переход ", font_size=18, color=WHITE),
            MathTex(r"(q, a_1 \dots a_k, p) \in \Delta", font_size=24, color=WHITE),
            Text(" при ", font_size=18, color=WHITE),
            MathTex(r"k > 1", font_size=24, color=WHITE)
        ).arrange(RIGHT, buff=0.15)

        f2_line4 = VGroup(
            Text("заменяется на цепь ", font_size=18, color=WHITE),
            MathTex(r"(q, a_1) \to q_1 , \dots , (q_{k-1}, a_k) \to p", font_size=24, color=WHITE)
        ).arrange(RIGHT, buff=0.15)

        f2_line5 = VGroup(
            Text("с добавлением состояний ", font_size=18, color=WHITE),
            MathTex(r"q_1, \dots, q_{k-1}", font_size=24, color=WHITE),
            Text(" в ", font_size=18, color=WHITE),
            MathTex(r"Q'", font_size=24, color=WHITE),
            Text(".", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.15)

        formal_2_text = Text("2) Проводим индукцию по количеству шагов вывода.", font_size=18, color=WHITE)

        formal_top_2 = VGroup(f2_line1, f2_line2, f2_line3, f2_line4, f2_line5).arrange(DOWN, aligned_edge=LEFT,
                                                                                        buff=0.15)
        formal_content_2 = VGroup(formal_top_2, formal_2_text).arrange(DOWN, aligned_edge=LEFT, buff=0.25)

        formal_group_2 = VGroup(formal_title_2, formal_content_2).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        formal_group_2.next_to(idea_group_2, DOWN, buff=0.4, aligned_edge=LEFT)

        self.play(Write(formal_title_2, run_time=0.6))
        self.play(Write(formal_content_2, run_time=3.5))
        self.wait(1)

        # ======================================================================
        # ========== СЛАЙД 13: Финал ===========================================
        # ======================================================================
        self.next_slide()

        self.play(
            FadeOut(full_nka_2),
            FadeOut(statement_2),
            FadeOut(idea_group_2),
            FadeOut(formal_group_2),
            run_time=0.8
        )
        self.wait(0.5)

        self.play(FadeOut(new_title_2), run_time=0.8)
        self.wait(1)


if __name__ == "__main__":
    scene = FormalLanguages_01_04()
    scene.render()
