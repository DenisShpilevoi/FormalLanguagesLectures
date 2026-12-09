from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_01_05(Slide):
    def construct(self):

        # ========== СЛАЙД 1: Заголовок ==========
        new_title = Text("Упрощение №3: переходы ровно по 1 символу", font_size=40, color=BLUE_C)
        new_title.shift(UP * 3.0)

        self.play(Write(new_title, run_time=0.8))
        self.wait(0.25)
        self.next_slide()

        # ========== СЛАЙД 2: Постепенное появление НКА ==========
        arrow_color = DARK_BLUE
        letter_color = BLUE_C
        main_color = BLUE
        text_color = WHITE

        # Координаты вершин НКА (сдвинуты для изначального позиционирования по центру)
        base_pos = np.array([-0.5, -1.0, 0])
        v_layout_rel = {
            0: np.array([-2.5, 0.0, 0]),
            1: np.array([0.0, 0.0, 0]),
            2: np.array([2.5, 0.0, 0]),
            3: np.array([1.25, 2.0, 0]),
            4: np.array([-1.25, 2.0, 0]),
            5: np.array([0.0, -2.0, 0])  # q_f
        }
        v_layout = {v: base_pos + v_layout_rel[v] for v in [0, 1, 2, 3, 4, 5]}

        nka_vertices = [0, 1, 2, 3, 4, 5]

        # Данные рёбер: (start, end, label, path_arc, label_shift)
        edge_data = [
            (0, 0, "a", -4.5, np.array([0.0, 1.1, 0.0])),  # Петля вверх
            (0, 1, "b", 0.0, np.array([0.0, 0.3, 0.0])),  # Прямая
            (0, 5, r"\varepsilon", 0.8, np.array([-0.3, -0.4, 0.0])),  # Дуга вниз-влево
            (1, 2, r"\varepsilon", 0.8, np.array([0.0, -0.4, 0.0])),  # Дуга (метка теперь снизу)
            (2, 1, "a", 0.6, np.array([0.0, 0.5, 0.0])),  # Дуга снизу (метка теперь сверху)
            (2, 3, "b", 0.8, np.array([0.35, 0.2, 0.0])),  # Прямая вверх (метка с другой стороны)
            (3, 1, "a", 0.8, np.array([-0.3, 0.2, 0.0])),  # Прямая по диагонали
            (1, 4, "a", 1.0, np.array([0.5, 0.2, 0.0])),  # Дуга слева (метка чуть выше)
            (4, 1, "b", 1.0, np.array([-0.5, -0.2, 0.0])),  # Дуга справа (метка чуть ниже)
            (2, 5, r"\varepsilon", -0.8, np.array([0.3, -0.4, 0.0]))  # Дуга вниз-вправо
        ]

        # Создание вершин
        vertices = {}
        vertex_labels = {}
        for v in nka_vertices:
            vertices[v] = Circle(radius=0.35, color=main_color, stroke_width=3, fill_opacity=0)
            vertices[v].move_to(v_layout[v])

            # Подписи q_0 ... q_4 и q_f
            idx = "f" if v == 5 else str(v)
            vertex_labels[v] = MathTex(f"q_{idx}", font_size=28, color=text_color)
            vertex_labels[v].move_to(v_layout[v])

        # Финальный круг только для q_f (индекс 5)
        final_circle = Circle(radius=0.45, color=main_color, stroke_width=3, fill_opacity=0)
        final_circle.move_to(v_layout[5])
        finals_group = VGroup(final_circle)

        states_group = VGroup(*[VGroup(vertices[v], vertex_labels[v]) for v in nka_vertices])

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

        for start_node, end_node, char, arc, l_shift in edge_data:
            start_pos = v_layout[start_node]
            end_pos = v_layout[end_node]

            if start_node == end_node:
                start_point = start_pos + np.array([-0.15, 0.32, 0])
                end_point = start_pos + np.array([0.15, 0.32, 0])
                arrow = Arrow(start_point, end_point, path_arc=arc, color=arrow_color, stroke_width=3,
                              tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)
                mid_point = start_pos
            else:
                direction = (end_pos - start_pos) / np.linalg.norm(end_pos - start_pos)
                start_point = start_pos + direction * 0.35
                end_point = end_pos - direction * 0.35
                arrow = Arrow(start_point, end_point, path_arc=arc, color=arrow_color, stroke_width=3,
                              tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)
                mid_point = (start_pos + end_pos) / 2

            if char == r"\varepsilon":
                label = MathTex(r"\boldsymbol{\varepsilon}", font_size=28, color=letter_color)
            else:
                label = Text(char, font_size=24, color=letter_color, weight=BOLD)

            label.move_to(mid_point + l_shift)

            edge_key = (start_node, end_node, char)
            edges[edge_key] = arrow
            labels_dict[edge_key] = label
            labels_vgroup.add(label)

        edges_group = VGroup(*edges.values())

        # Анимация постепенного появления автомата
        self.play(Create(start_arrow), run_time=0.6)
        for v in nka_vertices:
            self.play(Create(vertices[v]), Write(vertex_labels[v]), run_time=0.2)
        self.play(
            Create(edges_group, lag_ratio=0.1),
            Write(labels_vgroup, lag_ratio=0.1),
            FadeIn(finals_group),
            run_time=1.5
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 3: Теорема ==========
        statement = MarkupText(
            '<span color="#FFFF00">Теорема 1.</span> Для любого автоматного языка L(M) существует \nНКА с однобуквенными переходами.',
            font_size=24, color=WHITE
        )
        statement.move_to(UP * 2.0 + LEFT * 6.2, aligned_edge=LEFT)

        self.play(Write(statement, run_time=1.25))
        self.wait(0.25)
        self.next_slide()

        # ========== СЛАЙД 4: Сдвиг автомата ==========
        full_nka = VGroup(
            states_group, start_arrow, edges_group, labels_vgroup, finals_group
        )

        self.play(
            full_nka.animate.scale(0.8).move_to(LEFT * 3.8 + DOWN * 0.5),
            run_time=1.0
        )
        self.wait(0.25)
        self.next_slide()

        # ========== СЛАЙД 5: Идея алгоритма ==========
        idea_title = Text("Идея: алгоритм удаления ε-переходов:", font_size=24, color=YELLOW)
        idea_title.move_to(np.array([-0.75, 1.25, 0]), aligned_edge=UL)

        self.play(Write(idea_title, run_time=0.8))
        self.wait(0.25)
        self.next_slide()

        # ========== СЛАЙД 6: Шаг 1 - Стягиваем переходы ==========
        step1_text = Text("1) Стягиваем все ε-пути", font_size=18, color=WHITE)
        step1_text.next_to(idea_title, DOWN, buff=0.25, aligned_edge=LEFT)

        self.play(Write(step1_text, run_time=0.6))

        # --- Визуализация абстрактного примера 1 (Reference Automaton 1) ---
        ref_v_layout = {
            0: np.array([0.0, -1.0, 0]),
            1: np.array([1.5, -1.0, 0]),
            2: np.array([3.0, -1.0, 0]),
            3: np.array([4.5, -1.0, 0])
        }

        ref_vertices = VGroup()
        ref_labels = VGroup()
        for i in range(4):
            c = Circle(radius=0.35, color=main_color, stroke_width=3).move_to(ref_v_layout[i])
            l = MathTex(f"q_{i}", font_size=28, color=text_color).move_to(ref_v_layout[i])
            ref_vertices.add(c)
            ref_labels.add(l)

        ref_edges = VGroup()
        ref_edge_labels = VGroup()

        edge_config_ref = [(0, 1, r"\varepsilon"), (1, 2, r"\varepsilon"), (2, 3, "a")]
        for u, v, char in edge_config_ref:
            s_c = ref_v_layout[u]
            e_c = ref_v_layout[v]
            dir_vec = (e_c - s_c) / np.linalg.norm(e_c - s_c)

            arr = Arrow(s_c + dir_vec * 0.35, e_c - dir_vec * 0.35, color=arrow_color, stroke_width=3, tip_length=0.15,
                        buff=0)

            if char == r"\varepsilon":
                lbl = MathTex(r"\boldsymbol{\varepsilon}", font_size=24, color=letter_color)
            else:
                lbl = Text(char, font_size=20, color=letter_color, weight=BOLD)

            lbl.next_to(arr, UP, buff=0.05)
            ref_edges.add(arr)
            ref_edge_labels.add(lbl)

        ref_automaton = VGroup(ref_vertices, ref_labels, ref_edges, ref_edge_labels)
        ref_automaton.scale(0.85).move_to(np.array([2.5, -0.8, 0]))

        self.play(FadeIn(ref_automaton), run_time=0.8)
        self.wait(0.5)

        s_c0 = ref_vertices[0].get_center()
        s_c1 = ref_vertices[1].get_center()
        e_c3 = ref_vertices[3].get_center()

        long_arr_1 = Arrow(s_c1 + DOWN * 0.25, e_c3 + DOWN * 0.25, path_arc=0.5, color=BLUE, stroke_width=3,
                           tip_length=0.15, buff=0.1)
        long_lbl_1 = Text("a", font_size=22, color=BLUE, weight=BOLD).next_to(long_arr_1, DOWN, buff=0.05)
        long_edge_group_1 = VGroup(long_arr_1, long_lbl_1)

        self.play(
            ref_edges[1].animate.set_color(RED),
            ref_edge_labels[1].animate.set_color(RED),
            run_time=0.4
        )
        self.play(Create(long_arr_1), Write(long_lbl_1), run_time=0.8)
        self.play(
            ref_edges[1].animate.set_color(arrow_color),
            ref_edge_labels[1].animate.set_color(letter_color),
            run_time=0.3
        )
        self.wait(0.3)

        long_arr_0 = Arrow(s_c0 + DOWN * 0.35, e_c3 + DOWN * 0.35, path_arc=0.7, color=BLUE, stroke_width=3,
                           tip_length=0.15, buff=0.1)
        long_lbl_0 = Text("a", font_size=22, color=BLUE, weight=BOLD).next_to(long_arr_0, DOWN, buff=0.05)
        long_edge_group_0 = VGroup(long_arr_0, long_lbl_0)

        self.play(
            ref_edges[0].animate.set_color(RED),
            ref_edge_labels[0].animate.set_color(RED),
            ref_edges[1].animate.set_color(RED),
            ref_edge_labels[1].animate.set_color(RED),
            run_time=0.4
        )
        self.play(Create(long_arr_0), Write(long_lbl_0), run_time=0.8)
        self.play(
            ref_edges[0].animate.set_color(arrow_color),
            ref_edge_labels[0].animate.set_color(letter_color),
            ref_edges[1].animate.set_color(arrow_color),
            ref_edge_labels[1].animate.set_color(letter_color),
            run_time=0.3
        )
        self.wait(1.0)
        self.next_slide()

        all_long_edges = VGroup(long_edge_group_1, long_edge_group_0)
        self.play(FadeOut(ref_automaton), FadeOut(all_long_edges), run_time=0.8)
        self.wait(0.5)

        # --- Применение к основному автомату ---
        def create_shortcut_edge(start_v, end_v, char, path_arc, l_shift, is_loop=False):
            s_c = vertices[start_v].get_center()
            e_c = vertices[end_v].get_center()

            if is_loop:
                s_pt = s_c + np.array([-0.15, -0.32, 0])
                e_pt = s_c + np.array([0.15, -0.32, 0])
                arr = Arrow(s_pt, e_pt, path_arc=path_arc, color=RED, stroke_width=3, tip_length=0.15, buff=0)
                lbl = Text(char, font_size=20, color=RED, weight=BOLD)
                lbl.move_to(s_c + l_shift * 0.8)
            else:
                dir = (e_c - s_c) / np.linalg.norm(e_c - s_c)
                s_pt = s_c + dir * 0.28
                e_pt = e_c - dir * 0.28
                arr = Arrow(s_pt, e_pt, path_arc=path_arc, color=RED, stroke_width=3, tip_length=0.15, buff=0)
                lbl = Text(char, font_size=20, color=RED, weight=BOLD)
                lbl.move_to((s_c + e_c) / 2 + l_shift * 0.8)
            return arr, lbl

        # --- Последовательность 1: стягивание (q1, eps)->q2 и (q2, a)->q1 ---
        eps_1_2 = edges[(1, 2, r"\varepsilon")]
        lbl_eps_1_2 = labels_dict[(1, 2, r"\varepsilon")]
        edge_2_1 = edges[(2, 1, "a")]
        lbl_2_1 = labels_dict[(2, 1, "a")]

        self.play(
            eps_1_2.animate.set_color(RED), lbl_eps_1_2.animate.set_color(RED),
            run_time=0.4
        )
        self.play(
            edge_2_1.animate.set_color(RED), lbl_2_1.animate.set_color(RED),
            run_time=0.4
        )
        arr1, lbl1 = create_shortcut_edge(1, 1, "a", 4.5, np.array([0.0, -1.05, 0]), is_loop=True)
        self.play(Create(arr1), Write(lbl1), run_time=0.6)

        self.play(
            eps_1_2.animate.set_color(arrow_color), lbl_eps_1_2.animate.set_color(letter_color),
            edge_2_1.animate.set_color(arrow_color), lbl_2_1.animate.set_color(letter_color),
            run_time=0.3
        )

        self.play(
            arr1.animate.set_color(arrow_color),
            lbl1.animate.set_color(letter_color),
            run_time=0.5
        )

        self.wait(0.3)

        # --- Последовательность 2: стягивание (q1, eps)->q2 и (q2, b)->q3 ---
        edge_2_3 = edges[(2, 3, "b")]
        lbl_2_3 = labels_dict[(2, 3, "b")]

        self.play(
            eps_1_2.animate.set_color(RED), lbl_eps_1_2.animate.set_color(RED),
            run_time=0.4
        )
        self.play(
            edge_2_3.animate.set_color(RED), lbl_2_3.animate.set_color(RED),
            run_time=0.4
        )

        arr2, lbl2 = create_shortcut_edge(1, 3, "b", 0.8, np.array([0.5, -0.2, 0]))
        self.play(Create(arr2), Write(lbl2), run_time=0.6)

        self.play(
            eps_1_2.animate.set_color(arrow_color), lbl_eps_1_2.animate.set_color(letter_color),
            edge_2_3.animate.set_color(arrow_color), lbl_2_3.animate.set_color(letter_color),
            run_time=0.3
        )

        self.play(
            arr2.animate.set_color(arrow_color),
            lbl2.animate.set_color(letter_color),
            run_time=0.5
        )

        new_shortcut_edges = VGroup(arr1, arr2)
        new_shortcut_labels = VGroup(lbl1, lbl2)

        full_nka.add(new_shortcut_edges, new_shortcut_labels)

        self.wait(0.5)
        self.next_slide()

        # ========== СЛАЙД 7: Шаг 2 - Добавляем завершающие состояния ==========
        step2_text = Text("2) Пробрасываем по ε-путям завершающие состояния", font_size=18, color=WHITE)
        step2_text.next_to(step1_text, DOWN, buff=0.15, aligned_edge=LEFT)

        self.play(Write(step2_text, run_time=0.6))

        # --- Визуализация абстрактного примера 2 (Reference Automaton 2) ---
        ref2_v_layout = {
            0: np.array([0.0, -1.0, 0]),
            1: np.array([1.5, -1.0, 0]),
            2: np.array([3.0, -1.0, 0]),
            3: np.array([4.5, -1.0, 0])
        }

        ref2_circles = VGroup()
        ref2_labels = VGroup()
        for i in range(4):
            c = Circle(radius=0.35, color=main_color, stroke_width=3).move_to(ref2_v_layout[i])
            l = MathTex(f"q_{i}", font_size=28, color=text_color).move_to(ref2_v_layout[i])
            ref2_circles.add(c)
            ref2_labels.add(l)

        ref2_q3_final = Circle(radius=0.45, color=main_color, stroke_width=3).move_to(ref2_v_layout[3])
        ref2_vertices = VGroup(ref2_circles, ref2_q3_final)

        ref2_edges = VGroup()
        ref2_edge_labels = VGroup()

        edge_config_ref2 = [(0, 1, r"\varepsilon"), (1, 2, r"\varepsilon"), (2, 3, r"\varepsilon")]
        for u, v, char in edge_config_ref2:
            s_c = ref2_v_layout[u]
            e_c = ref2_v_layout[v]
            dir_vec = (e_c - s_c) / np.linalg.norm(e_c - s_c)

            arr = Arrow(s_c + dir_vec * 0.35, e_c - dir_vec * 0.35, color=arrow_color, stroke_width=3, tip_length=0.15,
                        buff=0)
            lbl = MathTex(r"\boldsymbol{\varepsilon}", font_size=24, color=letter_color).next_to(arr, UP, buff=0.05)

            ref2_edges.add(arr)
            ref2_edge_labels.add(lbl)

        ref2_automaton = VGroup(ref2_vertices, ref2_labels, ref2_edges, ref2_edge_labels)
        ref2_automaton.scale(0.85).move_to(np.array([2.5, -0.8, 0]))

        self.play(FadeIn(ref2_automaton), run_time=0.8)
        self.wait(0.5)

        # Добавление финальных состояний поочередно в абстрактном примере: q2, q1, q0
        ref2_new_finals = VGroup()
        for i in range(3):
            center = ref2_labels[i].get_center()
            fc = Circle(radius=0.45 * 0.85, color=RED, stroke_width=3).move_to(center)
            ref2_new_finals.add(fc)

        # q2
        self.play(ref2_edges[2].animate.set_color(RED), ref2_edge_labels[2].animate.set_color(RED), run_time=0.3)
        self.play(ref2_circles[2].animate.set_color(RED), Create(ref2_new_finals[2]), run_time=0.4)
        self.play(ref2_edges[2].animate.set_color(arrow_color), ref2_edge_labels[2].animate.set_color(letter_color),
                  run_time=0.3)

        # q1
        self.play(ref2_edges[1].animate.set_color(RED), ref2_edge_labels[1].animate.set_color(RED),
                  ref2_edges[2].animate.set_color(RED), ref2_edge_labels[2].animate.set_color(RED), run_time=0.3)
        self.play(ref2_circles[1].animate.set_color(RED), Create(ref2_new_finals[1]), run_time=0.4)
        self.play(ref2_edges[1].animate.set_color(arrow_color), ref2_edge_labels[1].animate.set_color(letter_color),
                  ref2_edges[2].animate.set_color(arrow_color), ref2_edge_labels[2].animate.set_color(letter_color),
                  run_time=0.3)

        # q0
        self.play(ref2_edges[0].animate.set_color(RED), ref2_edge_labels[0].animate.set_color(RED),
                  ref2_edges[1].animate.set_color(RED), ref2_edge_labels[1].animate.set_color(RED),
                  ref2_edges[2].animate.set_color(RED), ref2_edge_labels[2].animate.set_color(RED), run_time=0.3)
        self.play(ref2_circles[0].animate.set_color(RED), Create(ref2_new_finals[0]), run_time=0.4)
        self.play(ref2_edges[0].animate.set_color(arrow_color), ref2_edge_labels[0].animate.set_color(letter_color),
                  ref2_edges[1].animate.set_color(arrow_color), ref2_edge_labels[1].animate.set_color(letter_color),
                  ref2_edges[2].animate.set_color(arrow_color), ref2_edge_labels[2].animate.set_color(letter_color),
                  run_time=0.3)

        self.play(
            ref2_circles[0].animate.set_color(main_color),
            ref2_circles[1].animate.set_color(main_color),
            ref2_circles[2].animate.set_color(main_color),
            ref2_new_finals.animate.set_color(main_color),
            run_time=0.5
        )
        self.wait(1.5)
        self.next_slide()

        self.play(FadeOut(ref2_automaton), FadeOut(ref2_new_finals), run_time=0.8)
        self.wait(0.5)

        # --- Применение к основному автомату в порядке: q0, q2, q1 ---
        new_finals = VGroup()
        for v in [0, 1, 2]:
            fc = Circle(radius=0.45 * 0.8, color=RED, stroke_width=3, fill_opacity=0)
            fc.move_to(vertices[v].get_center())
            new_finals.add(fc)

        eps_0_5 = edges[(0, 5, r"\varepsilon")]
        lbl_0_5 = labels_dict[(0, 5, r"\varepsilon")]
        eps_1_2 = edges[(1, 2, r"\varepsilon")]
        lbl_1_2 = labels_dict[(1, 2, r"\varepsilon")]
        eps_2_5 = edges[(2, 5, r"\varepsilon")]
        lbl_2_5 = labels_dict[(2, 5, r"\varepsilon")]

        # 1. q0 (путь q0 -> qf)
        self.play(eps_0_5.animate.set_color(RED), lbl_0_5.animate.set_color(RED), run_time=0.4)
        self.play(vertices[0].animate.set_color(RED), Create(new_finals[0]), run_time=0.6)
        self.play(eps_0_5.animate.set_color(arrow_color), lbl_0_5.animate.set_color(letter_color),
                  vertices[0].animate.set_color(main_color), new_finals[0].animate.set_color(main_color), run_time=0.4)

        # 2. q2 (путь q2 -> qf)
        self.play(eps_2_5.animate.set_color(RED), lbl_2_5.animate.set_color(RED), run_time=0.4)
        self.play(vertices[2].animate.set_color(RED), Create(new_finals[2]), run_time=0.6)
        self.play(eps_2_5.animate.set_color(arrow_color), lbl_2_5.animate.set_color(letter_color),
                  vertices[2].animate.set_color(main_color), new_finals[2].animate.set_color(main_color), run_time=0.4)

        # 3. q1 (путь q1 -> q2 -> qf)
        self.play(eps_1_2.animate.set_color(RED), lbl_1_2.animate.set_color(RED), eps_2_5.animate.set_color(RED),
                  lbl_2_5.animate.set_color(RED), run_time=0.4)
        self.play(vertices[1].animate.set_color(RED), Create(new_finals[1]), run_time=0.6)
        self.play(eps_1_2.animate.set_color(arrow_color), lbl_1_2.animate.set_color(letter_color),
                  eps_2_5.animate.set_color(arrow_color), lbl_2_5.animate.set_color(letter_color),
                  vertices[1].animate.set_color(main_color), new_finals[1].animate.set_color(main_color), run_time=0.4)

        full_nka.add(new_finals)

        self.wait(0.5)
        self.next_slide()

        # ========== СЛАЙД 8: Шаг 3 - Удаляем ε-переходы ==========
        step3_text = Text("3) Удаляем ε-переходы", font_size=18, color=WHITE)
        step3_text.next_to(step2_text, DOWN, buff=0.15, aligned_edge=LEFT)

        self.play(Write(step3_text, run_time=0.6))

        eps_edges = VGroup(
            edges[(0, 5, r"\varepsilon")],
            edges[(1, 2, r"\varepsilon")],
            edges[(2, 5, r"\varepsilon")]
        )
        eps_labels = VGroup(
            labels_dict[(0, 5, r"\varepsilon")],
            labels_dict[(1, 2, r"\varepsilon")],
            labels_dict[(2, 5, r"\varepsilon")]
        )

        self.play(
            eps_edges.animate.set_color(RED),
            eps_labels.animate.set_color(RED),
            run_time=0.5
        )

        self.play(
            FadeOut(eps_edges),
            FadeOut(eps_labels),
            run_time=0.8
        )

        self.wait(0.5)
        self.next_slide()

        # ========== СЛАЙД 9: Шаг 4 - Удаляем недостижимые вершины ==========
        step4_text = Text("4) Удаляем недостижимые вершины", font_size=18, color=WHITE)
        step4_text.next_to(step3_text, DOWN, buff=0.15, aligned_edge=LEFT)

        self.play(Write(step4_text, run_time=0.6))

        unreachable_group = VGroup(
            vertices[5], vertex_labels[5], final_circle,
            vertices[2], vertex_labels[2], new_finals[2],
            edges[(2, 1, "a")], labels_dict[(2, 1, "a")],
            edges[(2, 3, "b")], labels_dict[(2, 3, "b")]
        )

        self.play(
            unreachable_group.animate.set_color(RED),
            run_time=0.5
        )

        self.play(
            FadeOut(unreachable_group),
            run_time=0.8
        )

        self.wait(1)
        self.next_slide()

        # ======================================================================
        # ========== СЛАЙД 11: Формально ======================================
        # ======================================================================

        # Идея и составляющие алгоритма переходят под "Теорему"
        # На месте идеи появляется "Формально:"
        idea_group = VGroup(idea_title, step1_text, step2_text, step3_text, step4_text)

        formal_title = Text("Формально:", font_size=24, color=YELLOW)
        formal_title.move_to(np.array([-2.0, 1.25, 0]), aligned_edge=UL)

        self.play(
            idea_group.animate.to_edge(DOWN).shift(LEFT * 6.5),  # Сдвигаем идею вниз под теорему
            Write(formal_title),
            run_time=1.0
        )
        self.wait(0.5)
        self.next_slide()

        # Обозначение множества достижимых вершин через эпсилон
        delta_def = VGroup(
            MathTex(r"\Delta(q, w) = \{q' \mid \langle q, w \rangle \vdash \langle q', \varepsilon \rangle\}",
                    font_size=22, color=WHITE),
            Text(" — вершины, достижимые из q по w", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.2)
        delta_def.next_to(formal_title, DOWN, buff=0.2, aligned_edge=LEFT)

        self.play(Write(delta_def, run_time=1.2))
        self.wait(0.5)
        self.next_slide()

        # Конструктивно по НКА M ...
        f_line1 = VGroup(
            Text("Конструктивно по НКА ", font_size=18, color=WHITE),
            MathTex(r"M = \langle Q, \Sigma, \Delta, q_0, F \rangle", font_size=22, color=WHITE)
        ).arrange(RIGHT, buff=0.2)

        f_line2 = VGroup(
            Text("строим НКА ", font_size=18, color=WHITE),
            MathTex(r"M' = \langle Q, \Sigma, \Delta', q_0, F' \rangle", font_size=22, color=WHITE),
            Text(", где:", font_size=18, color=WHITE)
        ).arrange(RIGHT, buff=0.2)

        f_line3 = MathTex(
            r"F' = F \cup \{ q \in Q \mid \Delta(q, \varepsilon) \cap F \neq \emptyset \}, \Delta' = \{ (q, a) \to p \mid a \in \Sigma, p \in \Delta(q, a) \}.",
            font_size=22, color=WHITE
        )

        construct_group = VGroup(f_line1, f_line2, f_line3).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        construct_group.next_to(delta_def, DOWN, buff=0.5, aligned_edge=LEFT)

        self.play(Write(construct_group, run_time=2.5))
        self.wait(1.0)
        self.next_slide()

        # Рассматривая цепочки вывода ...
        proof_text_1 = Text("Рассматриваем цепочки вывода, которые существуют при таком", font_size=16, color=WHITE)
        proof_text_2 = Text("построении M' и показываем вложенность L(M) и L(M').", font_size=16, color=WHITE)

        proof_group = VGroup(proof_text_1, proof_text_2).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        proof_group.next_to(construct_group, DOWN, buff=0.5, aligned_edge=LEFT)

        self.play(Write(proof_group, run_time=2.0))
        self.wait(1.5)
        self.next_slide()

        # ======================================================================
        # ========== СЛАЙД 12: Финал ===========================================
        # ======================================================================

        all_content = VGroup(statement, formal_title, delta_def, construct_group, proof_group, idea_group)

        self.play(
            FadeOut(full_nka),
            FadeOut(all_content),
            run_time=0.8
        )
        self.wait(0.5)

        self.play(FadeOut(new_title), run_time=0.8)
        self.wait(1)


if __name__ == "__main__":
    scene = FormalLanguages_01_05()
    scene.render()
