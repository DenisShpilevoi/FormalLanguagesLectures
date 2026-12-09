from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_01_03(Slide):
    def construct(self):

        # ========== СЛАЙД 1: Заголовок ==========
        new_title = Text("Недетерминированный конечный автомат", font_size=40, color=BLUE_C)
        new_title.shift(UP * 3.0 + LEFT * 0.25)

        self.play(Write(new_title))
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 2: Введение в определение НКА ==========
        def_intro = MarkupText(
            '<span color="#FFFF00">Определение.</span> Недетерминированный конечный автомат — это пятёрка:',
            font_size=24, color=WHITE
        )
        def_intro.next_to(new_title, DOWN, buff=0.6, aligned_edge=LEFT)
        def_intro.move_to(UP * 2.2 + LEFT * 6.2, aligned_edge=LEFT)

        formula = MathTex(r"M = \langle Q, \Sigma, \Delta, q_0, F \rangle", font_size=32, color=YELLOW)
        formula.next_to(def_intro, DOWN, buff=0.25, aligned_edge=LEFT).shift(RIGHT * 4.5)

        self.play(Write(def_intro))
        self.play(Write(formula))
        self.wait(1)
        self.next_slide()

        # Параметры и цветовая гамма НКА из NKAtoDKA
        nka_vertices = [0, 1, 2, 3, 4, 5]
        nka_edges = [
            (0, 1), (0, 2), (1, 1), (1, 3), (2, 3), (2, 4), (3, 5), (4, 5)
        ]
        edge_config = {
            (0, 1): "ab", (0, 2): "a", (1, 1): "a",
            (1, 3): "ε", (2, 3): "b",
            (2, 4): "c", (3, 5): "a, c", (4, 5): "b"
        }
        delta = 0.6
        # Координаты вершин НКА (сдвинуты в нижнюю часть экрана)
        base_pos = np.array([0.0, -1.6, 0])
        v_layout_rel = {
            0: np.array([-3.0, 0.0 - delta, 0]),
            1: np.array([-1.0, 0.8 - delta, 0]),
            2: np.array([-1.0, -0.8 - delta, 0]),
            3: np.array([1.0, 0.8 - delta, 0]),
            4: np.array([1.0, -0.8 - delta, 0]),
            5: np.array([3.0, 0.0 - delta, 0])
        }
        v_layout = {v: base_pos + v_layout_rel[v] for v in nka_vertices}

        arrow_color = DARK_BLUE
        letter_color = BLUE_C
        main_color = BLUE
        text_color = WHITE
        peach_color = "#FFDAB9"  # Персиковый цвет для бегущих слов

        # ========== СЛАЙД 3: Состояния (Q) ==========
        math_q = MathTex(r"\cdot \text{ } Q, |Q| < \infty", font_size=26, color=YELLOW)
        text_q = Text("— конечное множество состояний.", font_size=20, color=WHITE)
        item_q = VGroup(math_q, text_q).arrange(RIGHT, buff=0.2)
        item_q.next_to(formula, DOWN, buff=0.25, aligned_edge=LEFT).shift(LEFT * 2.25)

        # Создание вершин в стиле NKAtoDKA
        vertices = {}
        vertex_labels = {}
        for v in nka_vertices:
            vertices[v] = Circle(radius=0.35, color=main_color, stroke_width=3, fill_opacity=0)
            vertices[v].move_to(v_layout[v])
            vertex_labels[v] = Text(str(v), font_size=24, color=text_color, weight=BOLD)
            vertex_labels[v].move_to(v_layout[v])

        states_group = VGroup(*[VGroup(vertices[v], vertex_labels[v]) for v in nka_vertices])

        # Финальный круг для состояния 5
        final_circle = Circle(radius=0.45, color=main_color, stroke_width=3, fill_opacity=0)
        final_circle.move_to(v_layout[5])

        # Создание рёбер и подписей для Шага 5 (стиль nka_to_dka)
        edges = {}
        labels_vgroup = VGroup()
        for edge in nka_edges:
            if edge[0] == edge[1]:
                start_point = v_layout[edge[0]] + np.array([-0.15, -0.32, 0])
                end_point = v_layout[edge[0]] + np.array([0.15, -0.32, 0])
                edges[edge] = Arrow(start_point, end_point, path_arc=4.5, color=arrow_color, stroke_width=3,
                                    tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)
            else:
                start = v_layout[edge[0]]
                end = v_layout[edge[1]]
                direction = (end - start) / np.linalg.norm(end - start)
                start_point = start + direction * 0.35
                end_point = end - direction * 0.35
                edges[edge] = Arrow(start_point, end_point, color=arrow_color, stroke_width=3,
                                    tip_length=0.2, max_tip_length_to_length_ratio=10, buff=0)

        for edge, char in edge_config.items():
            if edge[0] == edge[1]:
                label = Text(char, font_size=24, color=letter_color, weight=BOLD)
                label.move_to(v_layout[edge[0]] + np.array([0, -0.95, 0]))
                labels_vgroup.add(label)
            else:
                start_pos = v_layout[edge[0]]
                end_pos = v_layout[edge[1]]
                mid_point = (start_pos + end_pos) / 2
                direction = (end_pos - start_pos) / np.linalg.norm(end_pos - start_pos)
                perp = np.array([-direction[1], direction[0], 0])
                label = Text(char, font_size=24, color=letter_color, weight=BOLD)
                label.move_to(mid_point + perp * 0.22)
                labels_vgroup.add(label)

        # Стартовая стрелка
        start_arrow = Arrow(
            v_layout[0] + np.array([-1.2, 0, 0]),
            v_layout[0] + np.array([-0.35, 0, 0]),
            color=arrow_color, stroke_width=3, buff=0,
            tip_length=0.2, max_tip_length_to_length_ratio=10
        )

        # Появление Q (Слайд 3) в стиле nka_to_dka
        self.play(Write(item_q))
        self.play(Create(start_arrow), run_time=0.6)
        for v in nka_vertices:
            self.play(Create(vertices[v]), Write(vertex_labels[v]), run_time=0.3)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 4: Алфавит (Sigma) ==========
        math_sigma = MathTex(r"\cdot \text{ } \Sigma, |\Sigma| < \infty", font_size=26, color=YELLOW)
        text_sigma = Text("— конечный входной алфавит.", font_size=20, color=WHITE)
        item_sigma = VGroup(math_sigma, text_sigma).arrange(RIGHT, buff=0.2)
        item_sigma.next_to(item_q, DOWN, buff=0.15, aligned_edge=LEFT)

        sigma_label = MathTex(r"\Sigma = \{a, b, c\}", font_size=26, color=BLUE_C)
        sigma_label.next_to(item_sigma, RIGHT, buff=0.4)

        self.play(Write(item_sigma))
        self.play(Write(sigma_label))
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 5: Функция переходов (delta) ==========
        math_delta = MathTex(r"\cdot \text{ } \Delta \subset Q \times \Sigma^* \times Q, |\Delta| < \infty",
                             font_size=26, color=YELLOW)
        text_delta = Text("— множество переходов.", font_size=20, color=WHITE)
        item_delta = VGroup(math_delta, text_delta).arrange(RIGHT, buff=0.2)
        item_delta.next_to(item_sigma, DOWN, buff=0.15, aligned_edge=LEFT)

        self.play(
            Write(item_delta),
            *[Create(edges[e]) for e in nka_edges],
            Write(labels_vgroup),
            run_time=1.2
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 6: Начальное состояние (q0) ==========
        math_q0 = MathTex(r"\cdot \text{ } q_0 \in Q", font_size=26, color=YELLOW)
        text_q0 = Text("— начальное состояние.", font_size=20, color=WHITE)
        item_q0 = VGroup(math_q0, text_q0).arrange(RIGHT, buff=0.2)
        item_q0.next_to(item_delta, DOWN, buff=0.15, aligned_edge=LEFT)

        self.play(Write(item_q0))
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 7: Множество конечных состояний (F) ==========
        math_f = MathTex(r"\cdot \text{ } F \subseteq Q", font_size=26, color=YELLOW)
        text_f = Text("— множество завершающих состояний.", font_size=20, color=WHITE)
        item_f = VGroup(math_f, text_f).arrange(RIGHT, buff=0.2)
        item_f.next_to(item_q0, DOWN, buff=0.15, aligned_edge=LEFT)

        self.play(Write(item_f), Create(final_circle))
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 8: Перемещение и масштабирование НКА ==========
        target_scale = 1 / 1.5

        nka_group = VGroup(
            states_group,
            labels_vgroup,
            *[edges[e] for e in nka_edges],
            start_arrow,
            final_circle
        )

        nka_target_pos = np.array([-3.37, -2.25, 0])

        self.play(
            FadeOut(def_intro),
            FadeOut(formula),
            FadeOut(item_q),
            FadeOut(item_sigma),
            FadeOut(sigma_label),
            FadeOut(item_delta),
            FadeOut(item_q0),
            FadeOut(item_f),
            nka_group.animate.scale(target_scale).move_to(nka_target_pos),
            run_time=1.5
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: Определение конфигурации (в левой части экрана)
        # =====================================================================
        config_intro = MarkupText(
            '<span color="#FFFF00">Определение.</span> Конфигурация в автомате',
            font_size=24, color=WHITE
        )

        config_math_1 = MathTex(r"M = \langle Q, \Sigma, \Delta, q_0, F \rangle", font_size=28, color=YELLOW)
        config_text_2 = Text(" – элемент ", font_size=24, color=WHITE)
        config_math_2 = MathTex(r"\langle q, w \rangle \in Q \times \Sigma^*.", font_size=28, color=YELLOW)
        config_row_2 = VGroup(config_math_1, config_text_2, config_math_2).arrange(RIGHT, buff=0.1)

        config_def_group = VGroup(config_intro, config_row_2).arrange(DOWN, aligned_edge=LEFT, buff=0.2)

        left_margin = -6.5
        config_def_group.next_to(new_title, DOWN, buff=1.0, aligned_edge=LEFT)
        config_def_group.shift(RIGHT * (left_margin - config_def_group.get_left()[0]))

        self.play(Write(config_def_group))
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Определение достижимости
        # =====================================================================
        reach_def_word = MarkupText('<span color="#FFFF00">Определение.</span>', font_size=24)
        reach_math_1 = MathTex(r"\vdash", font_size=28, color=YELLOW)
        reach_text_1a = Text(" – наименьшее рефлексивное", font_size=24, color=WHITE)
        reach_row_1 = VGroup(reach_def_word, reach_math_1, reach_text_1a).arrange(RIGHT, buff=0.15)

        reach_text_1b = Text("транзитивное отношение над ", font_size=24, color=WHITE)
        reach_math_2 = MathTex(r"Q \times \Sigma^*", font_size=28, color=YELLOW)
        reach_text_2 = Text("такое что:", font_size=24, color=WHITE)
        reach_row_2 = VGroup(reach_text_1b, reach_math_2, reach_text_2).arrange(RIGHT, buff=0.15)

        reach_line_2 = MathTex(
            r"\forall w \in \Sigma^* : (\langle q_1, w \rangle \to q_2) \in \Delta \implies \forall u \in \Sigma^* : \langle q_1, wu \rangle \vdash \langle q_2, u \rangle",
            font_size=28, color=YELLOW
        )

        reach_def_group = VGroup(reach_row_1, reach_row_2, reach_line_2).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        reach_def_group.next_to(config_def_group, DOWN, buff=0.6, aligned_edge=LEFT)

        self.play(Write(reach_def_group))
        self.wait(2)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Примеры
        # =====================================================================
        example_title = Text("Примеры.", font_size=28, color=YELLOW)
        example_title.move_to(np.array([2.2, 1.2, 0]), aligned_edge=LEFT)
        self.play(Write(example_title))
        self.wait(1)
        self.next_slide()

        # Формулы 1-го примера
        seq1_p1 = MathTex(r"1) \langle q_0, aba \rangle", font_size=24)
        seq1_p2 = MathTex(r"\vdash \langle q_1, a \rangle", font_size=24)
        seq1_p3 = MathTex(r"\vdash \langle q_1, \varepsilon \rangle", font_size=24)
        seq1_p4 = MathTex(r"\vdash \langle q_3, \varepsilon \rangle", font_size=24)

        seq1_group = VGroup(seq1_p1, seq1_p2, seq1_p3, seq1_p4).arrange(RIGHT, buff=0.15)
        seq1_group.next_to(example_title, DOWN, buff=0.5, aligned_edge=LEFT)

        # (2) <q_0, aba> (слово у q_0)
        flying_word = MathTex("aba", font_size=24, color=peach_color)
        flying_word.next_to(vertices[0], UP, buff=0.15)

        self.play(Write(seq1_p1), FadeIn(flying_word, shift=DOWN * 0.2))
        self.wait(1)
        self.next_slide()

        # (3) Переход 0 -> 1 по ребру (0, 1) ("aba" -> "a")
        target_word_1 = MathTex("a", font_size=24, color=peach_color).next_to(vertices[1], UP, buff=0.15)

        # Подсвечиваем ребро и вершины красным, затем возвращаем цвета
        self.play(
            vertices[0].animate.set_color(RED),
            vertices[1].animate.set_color(RED),
            edges[(0, 1)].animate.set_color(RED),
            Write(seq1_p2),
            Transform(flying_word, target_word_1),
            run_time=0.6
        )
        self.play(
            vertices[0].animate.set_color(main_color),
            vertices[1].animate.set_color(main_color),
            edges[(0, 1)].animate.set_color(arrow_color),
            run_time=0.4
        )
        self.wait(1)
        self.next_slide()

        # (4) Переход 1 -> 1 по петле (1, 1) ("a" -> "ε")
        target_word_2 = MathTex(r"\varepsilon", font_size=24, color=peach_color).next_to(vertices[1], UP, buff=0.15)

        self.play(
            vertices[1].animate.set_color(RED),
            edges[(1, 1)].animate.set_color(RED),
            Write(seq1_p3),
            Transform(flying_word, target_word_2),
            run_time=0.6
        )
        self.play(
            vertices[1].animate.set_color(main_color),
            edges[(1, 1)].animate.set_color(arrow_color),
            run_time=0.4
        )
        self.wait(1)
        self.next_slide()

        # (5) Переход 1 -> 3 по ребру (1, 3) ("ε" -> "ε")
        target_word_3 = MathTex(r"\varepsilon", font_size=24, color=peach_color).next_to(vertices[3], UP, buff=0.15)

        self.play(
            vertices[1].animate.set_color(RED),
            vertices[3].animate.set_color(RED),
            edges[(1, 3)].animate.set_color(RED),
            Write(seq1_p4),
            Transform(flying_word, target_word_3),
            run_time=0.6
        )
        self.play(
            vertices[1].animate.set_color(main_color),
            vertices[3].animate.set_color(main_color),
            edges[(1, 3)].animate.set_color(arrow_color),
            run_time=0.4
        )
        self.wait(1)
        self.next_slide()

        # Убираем слово первого примера
        self.play(FadeOut(flying_word))
        self.wait(0.5)
        self.next_slide()

        # Формулы 2-го примера
        seq2_p1 = MathTex(r"2) \langle q_2, ca \rangle", font_size=24)
        seq2_p2 = MathTex(r"\vdash \langle q_4, a \rangle", font_size=24)

        seq2_group = VGroup(seq2_p1, seq2_p2).arrange(RIGHT, buff=0.15)
        seq2_group.next_to(seq1_group, DOWN, buff=0.8, aligned_edge=LEFT).shift(UP * 0.5)

        # (6) <q_2, ca> (слово у q_2 снизу)
        flying_word_2 = MathTex("ca", font_size=24, color=peach_color)
        flying_word_2.next_to(vertices[2], DOWN, buff=0.15)

        self.play(Write(seq2_p1), FadeIn(flying_word_2, shift=UP * 0.2))
        self.wait(1)
        self.next_slide()

        # (7) Переход 2 -> 4 по ребру (2, 4) ("ca" -> "a")
        target_word_4 = MathTex("a", font_size=24, color=peach_color).next_to(vertices[4], DOWN, buff=0.15)

        self.play(
            vertices[2].animate.set_color(RED),
            vertices[4].animate.set_color(RED),
            edges[(2, 4)].animate.set_color(RED),
            Write(seq2_p2),
            Transform(flying_word_2, target_word_4),
            run_time=0.6
        )
        self.play(
            vertices[2].animate.set_color(main_color),
            vertices[4].animate.set_color(main_color),
            edges[(2, 4)].animate.set_color(arrow_color),
            run_time=0.4
        )
        self.wait(1)
        self.next_slide()

        # (8) Конец (убираем слово второго примера)
        self.play(FadeOut(flying_word_2))
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: Определение языка автомата
        # =====================================================================

        # Плавно убираем примеры и НКА
        self.play(
            FadeOut(nka_group),
            FadeOut(example_title),
            FadeOut(seq1_group),
            FadeOut(seq2_group)
        )

        # Пауза 0.5 секунд
        self.wait(0.5)

        # Формируем определение языка с добавлением слова "Определение." в начале
        lang_def_word = MarkupText('<span color="#FFFF00">Определение.</span>', font_size=24)
        lang_text = Text('Для автомата ', font_size=24, color=WHITE)
        lang_math = MathTex(r"M = \langle Q, \Sigma, \Delta, q_0, F \rangle :", font_size=28, color=YELLOW)
        lang_line_1 = VGroup(lang_def_word, lang_text, lang_math).arrange(RIGHT, buff=0.15)

        lang_line_2 = MathTex(
            r"L(M) = \{w \in \Sigma^* \mid \exists q \in F : \langle q_0, w \rangle \vdash \langle q, \varepsilon \rangle\}",
            font_size=28, color=YELLOW
        )

        # Собираем строки вместе и выравниваем по левому краю
        lang_def_group = VGroup(lang_line_1, lang_line_2).arrange(DOWN, aligned_edge=LEFT, buff=0.35)

        # Делаем отступ для второй строки (сдвиг вправо для красивой иерархии)
        lang_line_2.shift(RIGHT * 1.5)

        # Размещаем новое определение под определением достижимости
        lang_def_group.next_to(reach_def_group, DOWN, buff=0.8, aligned_edge=LEFT)

        # Показываем определение языка
        self.play(Write(lang_def_group))
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: Финал (Взлет и исчезновение определений и заголовка)
        # =====================================================================

        # Каждое определение по очереди взлетает вверх и исчезает с периодом 0.35 секунды
        self.play(
            config_def_group.animate.shift(UP * 0.5).fade(1),
            run_time=0.35
        )
        self.play(
            reach_def_group.animate.shift(UP * 0.5).fade(1),
            run_time=0.35
        )
        self.play(
            lang_def_group.animate.shift(UP * 0.5).fade(1),
            run_time=0.35
        )

        # Пауза 0.35 секунды
        self.wait(0.35)

        # Фраза "Теория автоматов" исчезает на месте
        self.play(FadeOut(new_title), run_time=0.75)
        self.wait(1)

if __name__ == "__main__":
    scene = FormalLanguages_01_03()
    scene.render()
