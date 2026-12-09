from manim import *
from manim_slides import Slide

class FormalLanguages_01_02(Slide):
    def construct(self):
        # ========== СЛАЙД 1: Заголовок ==========
        title = Text("Основные понятия формальных языков",
                     font_size=40, color=BLUE_C)
        title.shift(UP * 3.0)
        self.play(Write(title))
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 2: Определение алфавита ==========
        def_part1 = MarkupText(
            '<span color="#FFFF00">Определение.</span> Алфавит – конечное непустое множество элементов, '
            'которые ',
            font_size=20, color=WHITE
        )
        def_part1.next_to(title, DOWN, buff=0.6, aligned_edge=LEFT)
        self.play(Write(def_part1), run_time=1.0)

        def_part2 = Text(
            "называются символами. Записывается следующим образом: ",
            font_size=20, color=WHITE
        )
        def_part2.next_to(def_part1, DOWN, buff=0.2, aligned_edge=LEFT)
        self.play(Write(def_part2), run_time=0.5)

        formula1 = MathTex(
            r"\Sigma = \{a_i \mid i \in \mathbb{N}\}",
            font_size=32, color=YELLOW
        )
        formula1.next_to(def_part2, RIGHT, buff=0.1, aligned_edge=DOWN)
        self.play(Write(formula1), run_time=0.8)

        slide2_content = VGroup(def_part1, def_part2, formula1)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 3: Пример алфавита для арифметических выражений ==========
        ex3_text = Text(
            "Примеры:\n\nАлфавит для арифметических выражений:",
            font_size=24, color=WHITE
        )
        ex3_text.next_to(slide2_content, DOWN * 1.3, buff=0.6, aligned_edge=LEFT)
        self.play(Write(ex3_text), run_time=0.8)

        ex3_formula = MathTex(
            r"\Sigma = \{0, 1, \ldots, 9, +, -, *, /, (, )\}",
            font_size=32, color=YELLOW
        )
        ex3_formula.next_to(ex3_text, DOWN, buff=0.3, aligned_edge=LEFT)
        self.play(Write(ex3_formula), run_time=1.0)

        slide3_content = VGroup(ex3_text, ex3_formula)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 4: Пример алфавита для 16-чной системы ==========
        ex4_text = Text(
            "Алфавит для множества чисел в 16-чной системе счисления:",
            font_size=20, color=WHITE
        )
        ex4_text.next_to(slide3_content, DOWN, buff=0.6, aligned_edge=LEFT)
        self.play(Write(ex4_text), run_time=0.8)

        ex4_formula = MathTex(
            r"\Sigma = \{0, 1, \ldots, 9, A, B, \ldots, F\}",
            font_size=32, color=YELLOW
        )
        ex4_formula.next_to(ex4_text, DOWN, buff=0.3, aligned_edge=LEFT)
        self.play(Write(ex4_formula), run_time=1.0)

        slide4_content = VGroup(ex4_text, ex4_formula)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 5: Исчезновение примеров ==========
        self.play(
            FadeOut(slide3_content),
            FadeOut(slide4_content),
            run_time=0.5
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 6: Определение слова ==========
        word_part1 = MarkupText(
            '<span color="#FFFF00">Определение.</span> Слово в алфавите Σ – конечная цепочка символов из Σ.',
            font_size=20, color=WHITE
        )
        word_part1.next_to(slide2_content, DOWN, buff=0.6, aligned_edge=LEFT)
        self.play(Write(word_part1), run_time=1.0)

        word_part2 = Text(
            "Записывается следующим образом: ",
            font_size=20, color=WHITE
        )
        word_part2.next_to(word_part1, DOWN, buff=0.2, aligned_edge=LEFT)
        self.play(Write(word_part2), run_time=0.5)

        formula2 = MathTex(
            r"\omega = a_1 a_2 \ldots a_n,\ a_i \in \Sigma, n \in \mathbb{N}.",
            font_size=32, color=YELLOW
        )
        formula2.next_to(word_part2, RIGHT, buff=0.1, aligned_edge=DOWN)
        self.play(Write(formula2), run_time=0.8)

        word_group = VGroup(word_part1, word_part2, formula2)

        # Поднимаем определение алфавита (исчезает) и определение слова (смещается вверх)
        self.play(
            FadeOut(slide2_content, shift=UP * 1.4),
            word_group.animate.shift(UP * 1.4),
            run_time=1
        )

        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 7: Первый пример слова (арифметика) ==========
        arith_alpha = MathTex(
            r"\Sigma = \{0, 1, \ldots, 9, +, -, *, /, (, )\}",
            font_size=32, color=YELLOW
        )
        arith_alpha.next_to(word_group, DOWN, buff=0.8, aligned_edge=LEFT)
        self.play(Write(arith_alpha), run_time=1.0)

        arith_word_text = Text("Пример слова:", font_size=20, color=WHITE)
        arith_word_text.next_to(arith_alpha, DOWN, buff=0.3, aligned_edge=LEFT)
        self.play(Write(arith_word_text), run_time=0.5)

        arith_word = MathTex(r"(12 + 3) * 4", font_size=32, color=GREEN)
        arith_word.next_to(arith_word_text, RIGHT, buff=0.2, aligned_edge=DOWN)
        self.play(Write(arith_word), run_time=0.8)

        example1_group = VGroup(arith_alpha, arith_word_text, arith_word)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 8: Второй пример слова (16-ричное) ==========
        hex_alpha = MathTex(
            r"\Sigma = \{0, 1, \ldots, 9, A, B, \ldots, F\}",
            font_size=32, color=YELLOW
        )
        hex_alpha.next_to(example1_group, DOWN, buff=0.8, aligned_edge=LEFT)
        self.play(Write(hex_alpha), run_time=1.0)

        hex_word_text = Text("Пример слова:", font_size=20, color=WHITE)
        hex_word_text.next_to(hex_alpha, DOWN, buff=0.3, aligned_edge=LEFT)
        self.play(Write(hex_word_text), run_time=0.5)

        hex_word = MathTex(r"3A7F", font_size=32, color=GREEN)
        hex_word.next_to(hex_word_text, RIGHT, buff=0.2, aligned_edge=DOWN)
        self.play(Write(hex_word), run_time=0.8)

        example2_group = VGroup(hex_alpha, hex_word_text, hex_word)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 9: Исчезновение примеров слов ==========
        self.play(
            FadeOut(example1_group),
            FadeOut(example2_group),
            run_time=0.8
        )
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 10: Определение множества всех слов ==========
        all_words_def = MarkupText(
            '<span color="#FFFF00">Определение.</span> Множество всех слов над алфавитом',
            font_size=20, color=WHITE
        )
        all_words_formula = MathTex(
            r"\Sigma \text{ } : \text{ } \Sigma^* = \bigcup_{k=0}^\infty \Sigma^k",
            font_size=32, color=YELLOW
        )

        # Размещаем их последовательно
        all_words_def.next_to(word_group, DOWN, buff=0.8, aligned_edge=LEFT)
        all_words_formula.next_to(all_words_def, RIGHT * 0.7, buff=0.5)

        self.play(Write(all_words_def))
        self.play(Write(all_words_formula))

        # Присваиваем результат этой переменной, чтобы слайд 11 видел её
        slide10_group = VGroup(all_words_def, all_words_formula)
        self.wait(1)

        # Анимация: исчезновение определения слова, смещение нового определения вверх
        self.play(
            FadeOut(word_group, shift=UP * 1.4),
            slide10_group.animate.shift(UP * 1.4),
            run_time=1
        )

        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 11: Пустое слово ==========
        empty_word_formula = MathTex(
            r"\Sigma^0 = \varepsilon",
            font_size=32, color=YELLOW
        )
        empty_word_formula.next_to(slide10_group, DOWN, buff=0.5, aligned_edge=LEFT)
        self.play(Write(empty_word_formula), run_time=0.8)

        empty_word_text = Text(
            "– пустое слово (слово длины 0)",
            font_size=20, color=WHITE
        )
        empty_word_text.next_to(empty_word_formula, RIGHT, buff=0.2, aligned_edge=DOWN)
        self.play(Write(empty_word_text), run_time=0.8)

        slide11_group = VGroup(empty_word_formula, empty_word_text)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 12: Формальный язык ==========
        lang_text = Text("Подмножество ", font_size=20, color=WHITE)
        lang_formula = MathTex(r"L \subset \Sigma^*", font_size=32, color=YELLOW)
        lang_text2 = Text(" – формальный язык в алфавите ", font_size=20, color=WHITE)
        lang_sigma = MathTex(r"\Sigma", font_size=32, color=YELLOW)

        lang_group = VGroup(lang_text, lang_formula, lang_text2, lang_sigma)
        lang_group.arrange(RIGHT, buff=0.1, aligned_edge=DOWN)
        lang_group.next_to(slide11_group, DOWN, buff=0.5, aligned_edge=LEFT)
        self.play(Write(lang_group), run_time=1.0)

        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 13: Переход к свойствам ==========
        self.play(*[FadeOut(mob) for mob in self.mobjects])

        # Заголовок
        new_title = Text("Свойства формальных языков", font_size=40, color=BLUE_C)
        new_title.shift(UP * 3.0 + LEFT * 1.5)
        self.play(Write(new_title))

        self.wait(2)
        self.next_slide()

        # Описание замкнутости
        closure_text = Text("Множество формальных языков замкнуто относительно:", font_size=24, color=WHITE)
        closure_text.next_to(new_title, DOWN, buff=0.6).shift(RIGHT * 0.5)
        self.play(Write(closure_text))

        self.wait(2)
        self.next_slide()

        # Заголовок операций (сдвинут вправо)
        ops_header = Text("1. Теоретико-множественных операций. L1 и L2 - формальные языки.",
                          font_size=20, color=WHITE)
        ops_header.next_to(closure_text, DOWN, buff=0.5, aligned_edge=LEFT).shift(RIGHT * 0.5)
        self.play(Write(ops_header))

        self.wait(2)
        self.next_slide()

        # Формулы операций (увеличен сдвиг вправо до 2.5)
        op1 = MathTex(r"L_1 \cup L_2 = \{w \mid w \in L_1 \lor w \in L_2\}", font_size=28, color=YELLOW)
        op1_desc = Text(" – тоже формальный язык;", font_size=20)
        group1 = VGroup(op1, op1_desc).arrange(RIGHT, buff=0.2)
        group1.next_to(ops_header, DOWN, buff=0.5, aligned_edge=LEFT).shift(RIGHT * 0.5 + UP * 0.1)

        op2 = MathTex(r"\overline{L_1} = \{\omega \in \Sigma^* \mid \omega \notin L_1\}", font_size=28, color=YELLOW)
        op2_desc = Text(" – тоже формальный язык;", font_size=20)
        group2 = VGroup(op2, op2_desc).arrange(RIGHT, buff=0.2)
        group2.next_to(group1, DOWN, buff=0.4, aligned_edge=LEFT).shift(RIGHT * 0 + UP * 0.1)

        # Текст остальных операций (также сдвинут вправо)
        other_ops = Text("Все остальные операции выводятся через представленные.", font_size=20, color=WHITE)
        other_ops.next_to(group2, DOWN, buff=0.4, aligned_edge=LEFT).shift(RIGHT * 0 + UP * 0.1)

        # ... (продолжение кода слайда 13)
        self.play(Write(group1), Write(group2), Write(other_ops))
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 14: Конкатенация языков ==========
        # Удаляем предыдущие элементы операций, оставляя заголовок и описание


        ops_header_2 = Text("2. Конкатенация:", font_size=20, color=WHITE)
        ops_header_2.next_to(other_ops, DOWN, buff=0.5, aligned_edge=LEFT).shift(RIGHT * (-0.5))
        self.play(Write(ops_header_2))

        concat_formula = MathTex(
            r"L_1 L_2 = \{w_1 w_2 \mid w_1 \in L_1 \land w_2 \in L_2\}",
            font_size=28, color=YELLOW
        )
        concat_desc = Text(" – тоже формальный язык;", font_size=20)
        group_concat = VGroup(concat_formula, concat_desc).arrange(RIGHT, buff=0.2)
        group_concat.next_to(ops_header_2, LEFT, buff=0.4, aligned_edge=LEFT).shift(RIGHT * 7.3)

        self.play(Write(group_concat))
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 15: Итерация Клини ==========
        ops_header_3 = Text("3. Итерация Клини:", font_size=20, color=WHITE)
        ops_header_3.next_to(group_concat, DOWN, buff=0.5, aligned_edge=LEFT).shift(RIGHT * (-2.6))
        self.play(Write(ops_header_3))

        star_formula = MathTex(
            r"L_1^* = \bigcup_{i=0}^\infty L_1^i",
            font_size=28, color=YELLOW
        )
        star_desc = Text(" – тоже формальный язык.", font_size=20)
        group_star = VGroup(star_formula, star_desc).arrange(RIGHT, buff=0.2)
        group_star.next_to(ops_header_3, LEFT, buff=0.4, aligned_edge=LEFT).shift(RIGHT * 6.3)

        self.play(Write(group_star))
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 16: Финальная анимация исчезновения ==========
        # Исчезновение строк по очереди (улетают вверх)
        self.play(FadeOut(group_star, ops_header_3, shift=UP * 0.5), run_time=0.35)

        self.play(FadeOut(group_concat, ops_header_2, shift=UP * 0.5), run_time=0.35)

        self.play(FadeOut(other_ops, shift=UP * 0.5), run_time=0.35)
        self.play(FadeOut(group2, shift=UP * 0.5), run_time=0.35)
        self.play(FadeOut(group1, shift=UP * 0.5), run_time=0.35)
        self.play(FadeOut(ops_header, shift=UP * 0.5), run_time=0.35)

        self.play(FadeOut(closure_text, shift=UP * 0.5), run_time=0.35)

        self.wait(0.35)

        # Заголовок исчезает на месте
        self.play(FadeOut(new_title), run_time=0.75)

        self.wait(1)

if __name__ == "__main__":
    scene = FormalLanguages_01_02()
    scene.render()
