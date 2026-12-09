from manim import *
from manim_slides import Slide


class FormalLanguages_01_01(Slide):
    def construct(self):
        # ========== СЛАЙД 1: Заголовок (выше на 1/3 экрана) ==========
        title = Text("Формальные языки и трансляции",
                     font_size=48, color=BLUE)
        title.shift(UP * 1.5)
        self.play(Write(title))
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 2: Лектор и тема (выше на 1/3 экрана) ==========
        lecturer = Text("Лектор: Ахтямов Павел",
                        font_size=32, color=WHITE)
        lecturer.next_to(title, DOWN, buff=0.8)

        institute = Text("МФТИ ФПМИ",
                         font_size=28, color=WHITE)
        institute.next_to(lecturer, DOWN, buff=0.4)

        subtopic = Text("Введение. Теория автоматов",
                        font_size=36, color=BLUE_C)
        subtopic.next_to(institute, DOWN, buff=0.8)

        self.play(Write(lecturer), Write(institute), Write(subtopic), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 3: Всё исчезает ==========
        self.play(
            FadeOut(title, shift=DOWN),
            FadeOut(lecturer, shift=DOWN),
            FadeOut(institute, shift=DOWN),
            FadeOut(subtopic, shift=DOWN),
            run_time=1.0
        )
        self.wait(0.5)
        self.next_slide()

        # ========== СЛАЙД 4: Появление "ФЯиТ" и "Введение." ==========
        short_title = Text("ФЯиТ", font_size=20, color=BLUE)
        short_title.move_to(np.array([-6, -3, 0]))
        self.play(Write(short_title), run_time=0.8)

        intro_part = Text("Введение.", font_size=32, color=BLUE_C)
        intro_part.move_to(np.array([-5, 3, 0]))
        self.play(Write(intro_part), run_time=0.8)

        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 5: Дописывание " О чём курс?" ==========
        rest_phrase = Text("О чём курс?", font_size=32, color=BLUE_C)
        rest_phrase.next_to(intro_part, RIGHT, buff=0.3)
        rest_phrase.align_to(intro_part, DOWN)

        self.play(Write(rest_phrase), run_time=0.8)

        full_phrase = VGroup(intro_part, rest_phrase)

        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 6: "Математическое обоснование этапов компиляции" ==========
        math_justification = Text("Математическое обоснование этапов компиляции",
                                  font_size=32, color=BLUE_C)
        math_justification.next_to(full_phrase, DOWN, buff=0.45)
        math_justification.align_to(full_phrase, LEFT)

        self.play(Write(math_justification), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 7: Код на C (построчно, левая граница x = -5) ==========
        line1 = Text("#include <stdio.h>", font_size=24, font="Cousine", color=GREEN)
        line2 = Text("", font_size=24, font="Cousine", color=GREEN)  # пустая строка
        line3 = Text("int main() {", font_size=24, font="Cousine", color=GREEN)
        line4 = Text('printf("Hello, world!\\n");', font_size=24, font="Cousine", color=GREEN)
        line5 = Text("return 0;", font_size=24, font="Cousine", color=GREEN)
        line6 = Text("}", font_size=24, font="Cousine", color=GREEN)

        left_x = -6
        indent = 0.8
        start_y = math_justification.get_bottom()[1] - 0.6
        line_height = 0.45

        line1.move_to(np.array([left_x, start_y, 0]), aligned_edge=LEFT)
        line2.move_to(np.array([left_x, start_y - line_height, 0]), aligned_edge=LEFT)
        line3.move_to(np.array([left_x, start_y - line_height * 2, 0]), aligned_edge=LEFT)
        line4.move_to(np.array([left_x + indent, start_y - line_height * 3, 0]), aligned_edge=LEFT)
        line5.move_to(np.array([left_x + indent, start_y - line_height * 4, 0]), aligned_edge=LEFT)
        line6.move_to(np.array([left_x, start_y - line_height * 5, 0]), aligned_edge=LEFT)

        # Показываем код построчно
        self.play(Write(line1), run_time=0.5)
        self.play(Write(line2), run_time=0.1)
        self.play(Write(line3), run_time=0.5)
        self.play(Write(line4), run_time=0.5)
        self.play(Write(line5), run_time=0.5)
        self.play(Write(line6), run_time=0.3)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 8: Токенизация (справа, ниже) ==========
        token_box = Rectangle(
            width=3,
            height=4,
            color=WHITE,
            stroke_width=2,
            fill_opacity=0
        )
        token_box.to_edge(RIGHT, buff=0.8)
        token_box.shift(DOWN * 1.25)

        token_title = Text("Токенизация:", font_size=28, color=BLUE_C)
        token_title.next_to(token_box, UP, buff=0.3)
        token_title.align_to(token_box, LEFT)

        tokens = [
            "keyword (k)",
            "identifier (i)",
            "constant (c)",
            "string-literal (s)",
            "operator (o)",
            "punctuator (p)"
        ]

        token_items = VGroup()
        for i, token in enumerate(tokens):
            t = Text(token, font_size=20, color=BLUE_C)
            t.next_to(token_box.get_top(), DOWN, buff=0.35 + i * 0.6)
            t.align_to(token_box, LEFT)
            t.shift(RIGHT * 0.3)
            token_items.add(t)

        self.play(Create(token_box), Write(token_title), run_time=0.8)
        self.play(Write(token_items), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 9: Преобразование строк кода в токены ==========
        replacements = [
            ("#include <stdio.h>", ""),  # пустая строка
            ("int main() {", "k    i p p p"),
            ("printf(\"Hello, world!\\n\");", "i     p       s       p p"),
            ("return 0;", "k    c p"),
            ("}", "p")
        ]

        lines_to_transform = [line1, line3, line4, line5, line6]

        for line, (original, replacement) in zip(lines_to_transform, replacements):
            if replacement == "":
                # Просто исчезаем на месте
                self.play(FadeOut(line), run_time=0.3)
            else:
                new_line = Text(replacement, font_size=24, font="Courier", color=YELLOW)
                new_line.move_to(line.get_left(), aligned_edge=LEFT)
                self.play(Transform(line, new_line), run_time=0.3)
            self.wait(0.1)

        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 10: Сборка токенов в одну строку снизу ==========
        # Удаляем таблицу токенизации
        self.play(
            FadeOut(token_box),
            FadeOut(token_title),
            FadeOut(token_items),
            run_time=0.5
        )
        self.wait(0.3)

        # Создаём пустую строку под последней строкой кода (line6)
        result_group = VGroup()
        base_pos = line6.get_center() + DOWN * 0.6
        base_pos[0] = line6.get_left()[0]

        # Строки для сбора: line3, line4, line5, line6 (line1 уже исчезла в слайде 9)
        lines_to_collect = [line3, line4, line5, line6]
        token_lines = [
            "k i p p p",
            "i p s p p",
            "k c p",
            "p"
        ]

        for token_text, line in zip(token_lines, lines_to_collect):
            # Исчезновение исходной строки
            self.play(FadeOut(line, shift=UP), run_time=0.2)
            # Создаём новый объект с текстом токена
            new_token = Text(token_text, font_size=24, font="Courier", color=YELLOW)
            if len(result_group) == 0:
                new_token.move_to(base_pos, aligned_edge=LEFT)
                self.play(Write(new_token), run_time=0.3)
            else:
                new_token.next_to(result_group, RIGHT, buff=0.2)
                self.play(Write(new_token), run_time=0.3)
            result_group.add(new_token)
            self.wait(0.1)

        # line1 уже была скрыта в слайде 9, поэтому повторное скрытие не требуется
        self.wait(2)
        self.next_slide()

        # ========== НАДПИСЬ ЛЕКСИЧЕСКИЙ АНАЛИЗ ==========
        lex_analysis_title = Text("Лексический анализ:", font_size=28, color=BLUE_C)
        lex_analysis_sub = Text("Теория автоматов + конечные преобразования", font_size=24, color=WHITE)
        lex_analysis_group = VGroup(lex_analysis_title, lex_analysis_sub).arrange(DOWN, buff=0.2)
        lex_analysis_group.next_to(token_box, UP, buff=0.5)  # позиционируем на месте исчезнувшей таблицы
        # Но token_box уже удалён, поэтому используем координаты, где была таблица
        # Упростим: разместим справа от кода, примерно там же, где была таблица
        lex_analysis_group.to_edge(RIGHT, buff=0.8)
        lex_analysis_group.shift(DOWN * 1.5)  # подстроим
        self.play(Write(lex_analysis_group), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 11: Построение AST ==========

        # Удаляем надпись лексического анализа
        self.play(FadeOut(lex_analysis_group), run_time=0.5)
        self.wait(0.3)

        ast_box = Rectangle(
            width=6.35,
            height=4,
            color=WHITE,
            stroke_width=2,
            fill_opacity=0
        )
        ast_box.to_edge(RIGHT, buff=0.8)
        ast_box.shift(DOWN * 1.25)

        ast_title = Text("Построение AST-дерева", font_size=28, color=BLUE_C)
        ast_title.next_to(ast_box, UP, buff=0.3)
        ast_title.align_to(ast_box, LEFT)

        rules = [
            "Program ::= FunctionDefinition",
            "FunctionDefinition ::= k i p p Block",
            "Block ::= p StatementList p",
            "StatementList ::= Statement StatementList | ε",
            "Statement ::= ExpressionStatement | ReturnStatement",
            "ExpressionStatement ::= Expression p",
            "ReturnStatement ::= k Expression p",
            "Expression ::= Primary",
            "Primary ::= i | c | s | i p ExpressionList p",
            "ExpressionList ::= Expression | ExpressionList p Expression"
        ]

        rule_items = VGroup()
        for i, rule in enumerate(rules):
            r = Text(rule, font_size=14, color=BLUE_C, font="Courier")
            r.next_to(ast_box.get_top(), DOWN, buff=0.25 + i * 0.375)
            r.align_to(ast_box, LEFT)
            r.shift(RIGHT * 0.3)
            rule_items.add(r)

        # Параллельно: появление окна AST и сдвиг жёлтой строки токенов вниз
        self.play(
            Create(ast_box),
            Write(ast_title),
            Write(rule_items),
            result_group.animate.shift(DOWN * 0.8),  # сдвиг строки токенов
            run_time=2.0
        )
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 12: Сокращение нетерминалов и сжатие окна ==========
        new_rules = [
            "Pm → FD",
            "FD → k i p p Bl",
            "Bl → p SL p",
            "SL → St SL | ε",
            "St → ES | RS",
            "ES → Ex p",
            "RS → k Ex p",
            "Ex → Pr",
            "Pr → i | c | s | i p EL p",
            "EL → Ex | EL p Ex"
        ]

        # 1) Исчезаем старый текст правил
        self.play(FadeOut(rule_items), run_time=0.5)

        # Превращение заголовка
        new_title = Text("КС-грамматика:", font_size=28, color=BLUE_C)
        new_title.move_to(ast_title.get_center())
        new_title.shift(RIGHT * 0.75)
        self.play(Transform(ast_title, new_title), run_time=0.5)

        # 2) Уменьшаем ширину прямоугольника (высота не меняется) и сдвигаем строку токенов
        new_width = 3.0
        new_ast_box = Rectangle(
            width=new_width,
            height=ast_box.height,
            color=WHITE,
            stroke_width=2,
            fill_opacity=0
        )
        new_ast_box.move_to(ast_box.get_center())
        self.play(
            Transform(ast_box, new_ast_box),
            result_group.animate.shift(DOWN * 0.65 + RIGHT * 1),  # сдвиг токенов вниз и вправо
            run_time=0.8
        )

        # 3) Создаём новый текст правил, выровненный по левому краю нового прямоугольника
        new_rule_items = VGroup()
        left_margin = 0.3
        for i, rule in enumerate(new_rules):
            r = Text(rule, font_size=14, color=BLUE_C, font="Courier")
            x = new_ast_box.get_left()[0] + left_margin
            y = new_ast_box.get_top()[1] - 0.25 - i * 0.375
            r.move_to(np.array([x, y, 0]), aligned_edge=LEFT)
            new_rule_items.add(r)

        self.play(Write(new_rule_items), run_time=1.2)
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 13: Построение дерева вывода (раскраска) ==========
        # Определяем множества терминалов и нетерминалов
        terminals = {'k', 'i', 'p', 'c', 's', 'ε', '|', '(', ')', '{', '}', ';'}
        nonterminals = {'FD', 'Bl', 'SL', 'St', 'ES', 'RS', 'Ex', 'Pr', 'EL'}
        start_nonterminal = 'Pm'  # красный

        def colorize_grammar_line(line: str) -> MarkupText:
            import re
            tokens = re.findall(r'[a-zA-Zε|(){};]+|\s+', line)
            colored_parts = []
            for token in tokens:
                if token.isspace():
                    colored_parts.append(token)
                else:
                    if token in nonterminals:
                        colored_parts.append(f'<span color="#FFA500">{token}</span>')  # оранжевый
                    elif token == start_nonterminal:
                        colored_parts.append(f'<span color="#FF0000">{token}</span>')  # красный
                    else:
                        colored_parts.append(f'<span color="#FFFF00">{token}</span>')  # жёлтый
            return MarkupText(''.join(colored_parts), font_size=20, font="Courier")

        # Строки (без ведущих пробелов – отступы задаются отдельно)
        lines_data = [
            "Pm",
            "FD",
            "k i p p Bl",
            "p SL p",
            "St SL",
            "ES  St SL",
            "Ex p   RS ε",
            "Pr   k Ex p",
            "i p EL p    Pr",
            "Ex       c",
            "Pr",
            "s"
        ]

        # Индивидуальные отступы слева (в единицах координат) для каждой строки
        left_offsets = [
            3.5,  # Pm
            3.5,  # FD
            2.8,  # k i p p Bl
            3.8,  # p SL p
            3.8,  # St SL
            3.6,  # ES  St SL
            3.4,  # Ex p   RS  ε
            3.4,  # Pr   k Ex p
            2.8,  # i p EL p    Pr
            3.5,  # Ex      c
            3.6,  # Pr
            3.7  # s
        ]

        # Базовые координаты – используем result_group (жёлтая строка токенов) как ориентир
        if len(result_group) > 0:
            base_y = result_group.get_bottom()[1] + 4.4
        else:
            base_y = ast_box.get_bottom()[1] + 4.1

        left_x = -6  # базовый левый край
        line_height = 0.35

        grammar_lines = VGroup()
        connection_lines = VGroup()  # группа для хранения всех соединительных линий

        # Настройка соединений: (parent_index, child_index, parent_x_offset, child_x_offset)
        connection_config = [
            (0, 1, 0.15, 0.15),  # Pm → FD

            (1, 2, 0.15, 0.1),  # FD → Bl (Bl находится после "k i p p ")
            (1, 2, 0.15, 0.4),  # FD → Bl (Bl находится после "k i p p ")
            (1, 2, 0.15, 0.7),  # FD → Bl (Bl находится после "k i p p ")
            (1, 2, 0.15, 1.0),  # FD → Bl (Bl находится после "k i p p ")
            (1, 2, 0.15, 1.3),  # FD → Bl (Bl находится после "k i p p ")

            (2, 11, 0.1, -2.5),  # Bl → p SL p (указываем на SL)
            (2, 11, 0.4, -2.1),  # Bl → p SL p (указываем на SL)
            (2, 11, 0.7, -1.7),  # Bl → p SL p (указываем на SL)
            (2, 11, 1.0, -1.3),  # Bl → p SL p (указываем на SL)
            (2, 3, 1.3, 0.1),  # Bl → p SL p (указываем на SL)
            (2, 3, 1.3, 0.45),  # Bl → p SL p (указываем на SL)
            (2, 3, 1.3, 0.8),  # Bl → p SL p (указываем на SL)

            (3, 4, 0.45, 0.15),  # SL → St
            (3, 4, 0.45, 0.55),  # SL → St
            (3, 11, 0.1, -0.9),  # SL → St
            (3, 11, 0.8, 2.3),  # SL → St

            (4, 5, 0.15, 0.125),  # St → ES
            (4, 5, 0.55, 0.725),  # SL → St (второй вариант: рекурсивная связь SL)
            (4, 5, 0.55, 1.25),  # SL → St (второй вариант: рекурсивная связь SL)

            (5, 6, 0.125, 0.2),  # ES → Ex
            (5, 6, 0.125, 0.5),  # St → RS
            (5, 6, 0.725, 1.2),  # ES → Ex
            (5, 6, 1.25, 1.55),  # St → RS

            (6, 7, 1.2, 0.85),  # Ex → Pr
            (6, 7, 1.2, 1.2),  # Ex → Pr
            (6, 7, 1.2, 1.55),  # Ex → Pr
            (6, 7, 0.2, 0.175),  # Ex → Pr
            (6, 11, 0.5, 0.825),  # Ex → Pr

            (7, 8, 0.175, 0.1),  # Ex → Pr (другой Ex)
            (7, 8, 0.175, 0.35),  # Ex → Pr (другой Ex)
            (7, 8, 0.175, 0.725),  # Pr → EL
            (7, 8, 0.175, 1.1),  # Ex → Pr (другой Ex)
            (7, 8, 1.2, 1.9),  # Ex → Pr (другой Ex)
            (7, 11, 0.85, 1.175),  # Ex → Pr (другой Ex)
            (7, 11, 1.55, 1.95),  # Ex → Pr (другой Ex)

            (8, 9, 0.725, 0.175),  # EL → Ex
            (8, 9, 1.9, 1.4),  # EL → Ex
            (8, 11, 0.1, -0.65),  # EL → Ex
            (8, 11, 0.35, -0.35),  # EL → Ex
            (8, 11, 1.1, 0.5),  # EL → Ex

            (9, 11, 1.4, 1.525),  # Ex → Pr
            (9, 10, 0.175, 0.1),  # Ex → Pr

            (10, 11, 0.1, 0.05),  # Pr → s
        ]

        def get_point(line, x_offset):
            return line.get_left() + RIGHT * x_offset

        for i, line_str in enumerate(lines_data):
            line = colorize_grammar_line(line_str)
            x = left_x + left_offsets[i]
            y = base_y - i * line_height
            line.move_to(np.array([x, y, 0]), aligned_edge=LEFT)
            grammar_lines.add(line)

        # Появляем строки последовательно и рисуем соединения
        for i, line in enumerate(grammar_lines):
            self.play(Write(line), run_time=0.3)
            for conn in connection_config:
                p_idx, c_idx, p_off, c_off = conn
                if c_idx == i:
                    parent_line = grammar_lines[p_idx]
                    start = get_point(parent_line, p_off)
                    end = get_point(line, c_off)
                    line_conn = Line(start, end, color=GRAY, stroke_width=1.5, stroke_opacity=0.5)
                    connection_lines.add(line_conn)
                    self.play(Create(line_conn), run_time=0.075)
            self.wait(0.05)

        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 14: Синтаксический анализ ==========
        # Исчезает таблица грамматики (ast_box и её содержимое)
        self.play(
            FadeOut(ast_box),
            FadeOut(new_rule_items),
            FadeOut(ast_title),
            run_time=0.5
        )
        self.wait(0.3)

        syntax_title = Text("Синтаксический анализ:", font_size=28, color=BLUE_C)
        syntax_sub = Text("КС-грамматики + алгоритмы разбора", font_size=24, color=WHITE)
        syntax_group = VGroup(syntax_title, syntax_sub).arrange(DOWN, buff=0.2)
        syntax_group.move_to(ast_box.get_center())
        self.play(Write(syntax_group), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 15: Завершение ==========
        # Исчезает "О чём курс?" и все остальные элементы
        animations = [FadeOut(rest_phrase)]
        for obj in [math_justification, syntax_group, result_group, connection_lines]:
            animations.append(FadeOut(obj))
        for line in grammar_lines:
            animations.append(FadeOut(line))

        self.play(*animations, run_time=0.5)
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 16: Список литературы (заголовок) ==========
        literature_title = Text("Список литературы:", font_size=32, color=BLUE_C)
        literature_title.next_to(intro_part, RIGHT, buff=0.3)
        literature_title.align_to(intro_part, DOWN)
        self.play(Write(literature_title), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # ========== СЛАЙД 17: Пункты списка литературы (оформленный с переносами) ==========
        books = [
            ("М.Р. Пентус", "Математическая теория формальных языков.\n"),
            ("А. Ахо, Д. Ульман", "Теория синтаксического анализа,\nперевода и компиляции, том 1, 2."),
            ("А. Ахо, Р. Сети, Д. Ульман", "Компиляторы: принципы,\nпостроение и анализ (aka Dragon Book)"),
            ("В. Пырэу, Н. Ефанов", "Формальные языки (ДРАФТ)")
        ]

        book_items = VGroup()
        left_x = -5.5
        start_y = literature_title.get_bottom()[1] - 0.6
        line_height = 1.2  # увеличенный отступ между книгами

        for i, (author, title) in enumerate(books):
            formatted = f'<span color="#FFFF00" weight="bold">{author}</span>. {title}'
            b = MarkupText(formatted, font_size=22, color=WHITE, font="Noto Sans", line_spacing=0.8)
            b.move_to(np.array([left_x, start_y - i * line_height, 0]), aligned_edge=LEFT)
            book_items.add(b)

        for b in book_items:
            self.play(Write(b), run_time=0.7)
            self.wait(0.3)

        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 18: Очистка экрана и появление "Теория автоматов." ==========
        # Исчезает всё, кроме "ФЯиТ" (short_title)
        # Убираем rest_phrase, чтобы он не появлялся
        objects_to_fade = [intro_part, literature_title, book_items, short_title]
        self.play(*[FadeOut(obj) for obj in objects_to_fade if obj is not None], run_time=0.5)
        self.wait(0.5)
        self.next_slide()

        # Появление надписи в центре
        theory_title = Text("Теория автоматов.", font_size=48, color=BLUE_C)
        theory_title.move_to(ORIGIN)
        self.play(Write(theory_title), run_time=0.8)
        self.wait(2)
        self.next_slide()

        # ========== СЛАЙД 19: Исчезновение "Теория автоматов." ==========
        self.play(FadeOut(theory_title), run_time=0.5)
        self.wait(1)
        self.next_slide()

if __name__ == "__main__":
    scene = FormalLanguages_01_01()
    scene.render()
