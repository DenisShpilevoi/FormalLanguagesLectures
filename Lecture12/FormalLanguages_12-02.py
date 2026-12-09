from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_12_02(Slide):
    def construct(self):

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
                # Если формула начинается с '{', берём следующий за ней символ на базовой линии
                if item.tex_string.lstrip().startswith(r"\{") and len(item[0]) > 1:
                    return item[0][1].get_bottom()[1]
                return item[0][0].get_bottom()[1]
            elif isinstance(item, Text):
                # Исключаем дефисы '-', тире '—', точки '.' и маркеры '·' (у них малая высота)
                tall_glyphs = [
                    m for m in item.submobjects
                    if m.width > 1e-3 and m.height > 0.10
                ]
                if tall_glyphs:
                    # 80-й перцентиль отсекает буквы с нижними выносными элементами ('р', 'у', 'д')
                    return float(np.percentile([m.get_bottom()[1] for m in tall_glyphs], 80))
                # Для одиночного тире ("—") базовая линия лежит ниже центра на половину высоты строчной буквы
                return item.get_center()[1] - 0.07
            return item.get_bottom()[1]

        # Вспомогательная функция для ровной базовой линии в строках с Text и MathTex
        def align_inline_row(items, buff=0.12):
            group = VGroup(*items)
            ref_y = get_baseline_y(items[0])
            for i in range(1, len(items)):
                prev_item = items[i - 1]
                curr_item = items[i]
                # Уменьшаем отступ перед подстроками, начинающимися с дефиса или двоеточия (напр. "-грамматика")
                curr_buff = 0.04 if (
                    isinstance(curr_item, Text)
                    and curr_item.text.lstrip().startswith(("-", ":"))
                ) else buff
                curr_item.next_to(prev_item, RIGHT, buff=curr_buff)
                dy = ref_y - get_baseline_y(curr_item)
                curr_item.shift(UP * dy)
            return group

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
            lbl = MathTex(label_str, font_size=18, color=WHITE).move_to(lbl_pos)
            return tri, lbl

        # =====================================================================
        # СЛАЙД 1: По центру появляется надпись "Глава 2: LL-разбор"
        # =====================================================================
        chapter_title = Text(
            "Глава 2: LL(k)-грамматики",
            font_size=48,
            color=BLUE_C
        )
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
        # СЛАЙД 4: Сверху надпись "Задача:"
        # =====================================================================
        task_header = Text("Задача:", font_size=32, color=BLUE_C)
        task_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)
        self.play(Write(task_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: "Располагая конечной памятью детерминировать левый вывод."
        # =====================================================================
        slide5_text = Text(
            "Располагая ограниченными ресурсами на шаг детерминировать левый вывод.",
            font_size=18,
            color=WHITE
        )
        slide5_text.next_to(task_header, DOWN, buff=0.25, aligned_edge=LEFT)
        self.play(Write(slide5_text), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Дерево вывода в левой четверти экрана (1:3) и вывод под ним
        # =====================================================================
        tree_x = -4.75
        right_col_x = -2.75
        right_top_y = 1.0

        node_S = MathTex("S", font_size=26, color=YELLOW).move_to(np.array([tree_x, 1.65, 0]))
        tri1, lbl1 = build_labeled_triangle(tree_x, 1.45, 0.90, half_width=0.35, label_str="l")

        dots_vert = MathTex(r"\vdots", font_size=28, color=BLUE_C).move_to(np.array([tree_x, 0.55, 0]))
        tri3, lbl3 = build_labeled_triangle(tree_x, 0.20, -0.35, half_width=0.85, label_str="l")

        node_alphaj = MathTex(r"\alpha_j", font_size=26, color=BLUE_C).move_to(np.array([tree_x, -0.60, 0]))

        # Строка вывода под деревом (белым цветом): S \vdash_l \alpha_1 \vdash_l ... \vdash_l \alpha_j
        deriv_prefix = MathTex(
            r"S \vdash_l \alpha_1 \vdash_l \dots \vdash_l",
            font_size=24,
            color=WHITE
        )
        deriv_alphaj = MathTex(r"\alpha_j", font_size=24, color=WHITE)
        deriv_line_group = VGroup(deriv_prefix, deriv_alphaj).arrange(RIGHT, buff=0.14)
        deriv_line_group.move_to(np.array([-6.5, -2.15, 0]), aligned_edge=LEFT)

        self.play(Write(node_S), run_time=0.35)
        self.play(Create(tri1), Write(lbl1), Write(dots_vert), run_time=0.45)
        self.play(Create(tri3), Write(lbl3), Write(node_alphaj), run_time=0.45)
        self.play(Write(deriv_prefix), Write(deriv_alphaj), run_time=0.7)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Первая надпись в правой части экрана (3/4 ширины)
        # =====================================================================
        s7_l1 = Text(
            "· На каждом левом шаге вывода за ограниченное время",
            font_size=21,
            color=BLUE_C
        )
        s7_l2 = align_inline_row([
            Text("  по", font_size=21, color=BLUE_C),
            MathTex(r"\alpha_j", font_size=25, color=WHITE),
            Text("нужно уметь определять, какой будет", font_size=21, color=BLUE_C),
            MathTex(r"\alpha_{j+1}.", font_size=25, color=WHITE),
        ])
        slide7_group = VGroup(s7_l1, s7_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        slide7_group.move_to(np.array([right_col_x, 1.5, 0]), aligned_edge=UL)

        self.play(Write(slide7_group), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: Вторая надпись справа + превращение \alpha_j в u A \alpha
        # =====================================================================
        s8_l1 = align_inline_row([
            Text("· Т.е. в каждой сентенциальной форме", font_size=21, color=BLUE_C),
            MathTex(r"\alpha_j = u A \alpha", font_size=25, color=WHITE),
            Text("в левом", font_size=21, color=BLUE_C),
        ])
        s8_l2 = Text(
            "  выводе нужно за ограниченное время уметь определять,",
            font_size=21,
            color=BLUE_C
        )
        s8_l3_part1 = align_inline_row([
            Text("  какое правило нужно применить к", font_size=21, color=BLUE_C),
            MathTex(r"A", font_size=25, color=WHITE),
        ])

        slide8_group = VGroup(s8_l1, s8_l2, s8_l3_part1).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        slide8_group.next_to(slide7_group, DOWN, buff=0.38, aligned_edge=LEFT)

        # Новые узлы u A \alpha на месте \alpha_j в дереве слева
        tok_omega = MathTex(r"u", font_size=26, color=BLUE_C)
        tok_A = MathTex(r"A", font_size=26, color=WHITE)
        tok_alpha = MathTex(r"\alpha", font_size=26, color=BLUE_C)
        omega_A_alpha_group = VGroup(tok_omega, tok_A, tok_alpha).arrange(RIGHT, buff=0.18)
        omega_A_alpha_group.move_to(node_alphaj.get_center())

        # Превращение \alpha_j в u A \alpha в строке вывода под деревом (белым цветом)
        deriv_omega_A_alpha = MathTex(r"u", r"A", r"\alpha", font_size=24, color=WHITE)
        deriv_omega_A_alpha.next_to(deriv_prefix, RIGHT, buff=0.14)
        dy_deriv = deriv_prefix[0][0].get_bottom()[1] - deriv_omega_A_alpha[1].get_bottom()[1]
        deriv_omega_A_alpha.shift(UP * dy_deriv)

        self.play(
            Write(slide8_group),
            ReplacementTransform(node_alphaj, omega_A_alpha_group),
            ReplacementTransform(deriv_alphaj, deriv_omega_A_alpha),
            run_time=1.2
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: Дописывание фразы справа + уровень \beta с "l" +
        # съезд с дублированием u влево-вниз и \alpha вправо-вниз
        # =====================================================================
        s9_continuation = align_inline_row([
            Text("и получить", font_size=21, color=BLUE_C),
            MathTex(r"\alpha_{j+1} = u \beta \alpha .", font_size=25, color=WHITE),
        ])
        s9_continuation.next_to(s8_l3_part1, RIGHT, buff=0.12)
        dy_cont = get_baseline_y(s8_l3_part1[0]) - get_baseline_y(s9_continuation[0])
        s9_continuation.shift(UP * dy_cont)

        # Новый уровень дерева вывода из нетерминала A в строку \beta с буквой "l" внутри
        a_x = tok_A.get_center()[0]
        beta_y = -1.50
        tri_beta, lbl_beta = build_labeled_triangle(
            a_x, -0.78, -1.28, half_width=0.35, label_str="l"
        )
        tok_beta = MathTex(r"\beta", font_size=26, color=BLUE_C).move_to(np.array([a_x, beta_y, 0]))

        # Полупрозрачные копии u и \alpha остаются на старом уровне,
        # а сами u и \alpha съезжают влево-вниз и вправо-вниз на уровень \beta
        tok_omega_ghost = tok_omega.copy().set_color(WHITE).set_opacity(0.0)
        tok_alpha_ghost = tok_alpha.copy().set_color(WHITE).set_opacity(0.0)
        self.add(tok_omega_ghost, tok_alpha_ghost)

        omega_orig_pos = tok_omega.get_center()
        alpha_orig_pos = tok_alpha.get_center()

        omega_target_pos = np.array([omega_orig_pos[0] - 0.6, beta_y, 0])
        alpha_target_pos = np.array([alpha_orig_pos[0] + 0.6, beta_y, 0])

        omega_link_line = Line(
            omega_orig_pos + DOWN * 0.14,
            omega_target_pos + UP * 0.14,
            color=WHITE,
            stroke_width=2,
            stroke_opacity=0.5
        )
        alpha_link_line = Line(
            alpha_orig_pos + DOWN * 0.14,
            alpha_target_pos + UP * 0.14,
            color=WHITE,
            stroke_width=2,
            stroke_opacity=0.5
        )

        # Дописывание шага \vdash_l u \beta \alpha справа к выводу под деревом (белым цветом)
        deriv_next_step = MathTex(r"\vdash_l u \beta \alpha", font_size=24, color=WHITE)
        deriv_next_step.next_to(deriv_omega_A_alpha, RIGHT, buff=0.14)
        dy_next = deriv_prefix[0][0].get_bottom()[1] - deriv_next_step[0][0].get_bottom()[1]
        deriv_next_step.shift(UP * dy_next)

        self.play(
            Write(s9_continuation),
            Create(tri_beta),
            Write(lbl_beta),
            Write(tok_beta),
            tok_omega_ghost.animate.set_opacity(0.5),
            tok_omega.animate.move_to(omega_target_pos),
            Create(omega_link_line),
            tok_alpha_ghost.animate.set_opacity(0.5),
            tok_alpha.animate.move_to(alpha_target_pos),
            Create(alpha_link_line),
            Write(deriv_next_step),
            run_time=1.0
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Затухание текста в правой части экрана
        # =====================================================================
        self.play(
            FadeOut(slide7_group),
            FadeOut(slide8_group),
            FadeOut(s9_continuation),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: На уровне 7-го слайда белым цветом "Предложение:"
        # =====================================================================
        prop_header = Text("Предложение:", font_size=24, color=WHITE)
        prop_header.move_to(np.array([right_col_x, 1.5, 0]), aligned_edge=UL)

        self.play(Write(prop_header), run_time=0.7)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: Идея предпросмотра по k символам + подъём дерева слева
        # =====================================================================
        s12_l1 = align_inline_row([
            Text("Зафиксируем", font_size=21, color=BLUE_C),
            MathTex(r"k.", font_size=25, color=GREEN),
        ], buff=0.10)

        s12_l2 = Text(
            "При определении следующего шага левого вывода будем",
            font_size=21,
            color=BLUE_C
        )

        s12_l3 = align_inline_row([
            Text("опираться на первые", font_size=21, color=BLUE_C),
            MathTex(r"k", font_size=25, color=GREEN),
            Text("символов после", font_size=21, color=BLUE_C),
            MathTex(r"u", font_size=25, color=WHITE),
            Text("в входном слове,", font_size=21, color=BLUE_C),
        ], buff=0.10)

        s12_l4 = align_inline_row([
            Text("либо на оставшуюся часть слова, если она по длине", font_size=21, color=BLUE_C),
        ])

        s12_l5 = align_inline_row([
            Text("меньше чем", font_size=21, color=BLUE_C),
            MathTex(r"k.", font_size=25, color=GREEN),
        ], buff=0.10)

        slide12_group = VGroup(s12_l1, s12_l2, s12_l3, s12_l4, s12_l5).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        slide12_group.next_to(prop_header, DOWN, buff=0.25, aligned_edge=LEFT)

        # Надпись под выводом в левой части экрана (белым цветом, k — зелёным)
        lookahead_deriv = MathTex(
            r"\beta \alpha \vdash^* \omega_{|u| + 1} \dots \omega_{|u| + ",
            r"k",
            r"} \alpha'?",
            font_size=22,
            color=WHITE
        )
        lookahead_deriv[1].set_color(GREEN)
        lookahead_deriv.next_to(deriv_prefix, DOWN + RIGHT * 0.75, buff=0.22, aligned_edge=LEFT)

        # 1. Подъём нижней части дерева (уже со съехавшими u и \alpha) до уровня S
        shift_up_vec = UP * (node_S.get_center()[1] - tri3.get_top()[1])
        upper_tree_part = VGroup(node_S, tri1, lbl1, dots_vert)
        rising_tree_part = VGroup(
            tri3, lbl3,
            tok_omega_ghost, tok_omega, omega_link_line,
            tok_A,
            tok_alpha_ghost, tok_alpha, alpha_link_line,
            tri_beta, lbl_beta, tok_beta
        )

        self.play(
            Write(slide12_group),
            Write(lookahead_deriv),
            FadeOut(upper_tree_part, shift=shift_up_vec),
            rising_tree_part.animate.shift(shift_up_vec),
            run_time=1.2
        )

        # 2. Два треугольника, исходящие из \beta и \alpha на новый уровень вывода
        beta_x = tok_beta.get_center()[0]
        alpha_x = tok_alpha.get_center()[0]
        next_tri_top_y = tok_beta.get_center()[1] - 0.18
        next_tri_base_y = next_tri_top_y - 0.50
        next_tri_hw = 0.36

        tri_from_beta, lbl_from_beta = build_labeled_triangle(
            beta_x, next_tri_top_y, next_tri_base_y, half_width=next_tri_hw, label_str="l"
        )
        tri_from_alpha, lbl_from_alpha = build_labeled_triangle(
            alpha_x, next_tri_top_y, next_tri_base_y, half_width=next_tri_hw, label_str="l"
        )

        self.play(
            Create(tri_from_beta), Write(lbl_from_beta),
            Create(tri_from_alpha), Write(lbl_from_alpha),
            run_time=0.6
        )

        # 3. Полу-рамочка |_______| под двумя треугольниками
        box_left_x = beta_x - next_tri_hw
        box_right_x = alpha_x
        box_top_y = next_tri_base_y - 0.08
        box_bot_y = box_top_y - 0.16

        half_box = VMobject(color=WHITE, stroke_width=2)
        half_box.set_points_as_corners([
            np.array([box_left_x, box_top_y, 0]),
            np.array([box_left_x, box_bot_y, 0]),
            np.array([box_right_x, box_bot_y, 0]),
            np.array([box_right_x, box_top_y, 0]),
        ])

        # 4. Надпись \omega_{|u| + 1} \dots \omega_{|u| + k} под рамочкой
        under_box_label = MathTex(
            r"\omega_{|u| + 1} \dots \omega_{|u| + ",
            r"k",
            r"}",
            font_size=22,
            color=WHITE
        )
        under_box_label[1].set_color(GREEN)
        under_box_label.next_to(half_box, DOWN, buff=0.14)

        self.play(Create(half_box), run_time=0.5)
        self.play(Write(under_box_label), run_time=0.7)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: Неформальное определение класса LL(k)-грамматик
        # =====================================================================
        s13_l1 = Text(
            "Грамматики, в которых для принятия решения этой",
            font_size=21,
            color=BLUE_C
        )
        s13_l2 = align_inline_row([
            Text("информации достаточно, называются", font_size=21, color=BLUE_C),
            MathTex(r"LL(", r"k", r")", font_size=24, color=WHITE),
            Text("-грамматиками.", font_size=21, color=WHITE),
        ], buff=0.10)
        s13_l2[1][1].set_color(GREEN)

        slide13_group = VGroup(s13_l1, s13_l2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.14
        )
        slide13_group.next_to(slide12_group, DOWN, buff=0.35, aligned_edge=LEFT)

        self.play(Write(slide13_group), run_time=1.3)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 14: Всё кроме "ФЯиТ" затухает
        # =====================================================================
        self.play(
            FadeOut(task_header),
            FadeOut(slide5_text),
            FadeOut(rising_tree_part),
            FadeOut(tri_from_beta),
            FadeOut(lbl_from_beta),
            FadeOut(tri_from_alpha),
            FadeOut(lbl_from_alpha),
            FadeOut(half_box),
            FadeOut(under_box_label),
            FadeOut(deriv_prefix),
            FadeOut(deriv_omega_A_alpha),
            FadeOut(deriv_next_step),
            FadeOut(lookahead_deriv),
            FadeOut(prop_header),
            FadeOut(slide12_group),
            FadeOut(slide13_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: Сверху надпись "Пример"
        # =====================================================================
        ex_header = Text("Пример", font_size=32, color=BLUE_C)
        ex_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)
        self.play(Write(ex_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: Вопрос о принадлежности грамматики классу LL(1)
        # =====================================================================
        ex_question = align_inline_row([
            Text("Является ли", font_size=22, color=WHITE),
            MathTex(r"G", font_size=26, color=BLUE_C),
            Text("для языка", font_size=22, color=WHITE),
            MathTex(r"\{a^n b^n \mid n \geq 0\}", font_size=26, color=BLUE_C),
            MathTex(r"LL(1)", font_size=26, color=WHITE),
            Text("-грамматикой?", font_size=22, color=WHITE),
        ], buff=0.12)
        ex_question.next_to(ex_header, DOWN, buff=0.25, aligned_edge=LEFT)

        self.play(Write(ex_question), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Грамматика, неформальное правило и слово \omega = aabb с указателями
        # =====================================================================
        ex_tree_x = -4.75
        ex_right_x = -2.4
        ex_informal_x = 0.05

        ex_rule0 = MathTex(r"(0)\ S' \rightarrow S", font_size=30, color=BLUE_C)
        ex_rule1 = MathTex(r"(1)\ S \rightarrow aSb", font_size=30, color=BLUE_C)
        ex_rule2 = MathTex(r"(2)\ S \rightarrow \varepsilon", font_size=30, color=BLUE_C)
        ex_grammar_group = VGroup(ex_rule0, ex_rule1, ex_rule2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.22
        )
        ex_grammar_group.move_to(np.array([ex_right_x, 1.55, 0]), aligned_edge=UL)

        # Блок "Неформально:" справа от грамматики (компактно, чтобы не вылезал за экран)
        informal_header = Text("Неформально:", font_size=22, color=BLUE_C)
        informal_header2 = align_inline_row([
            MathTex(r"\forall A \in N", font_size=22, color=WHITE),
            Text("построим отображение", font_size=19, color=WHITE),
        ], buff=0.10)
        informal_header3 = align_inline_row([
            Text("из lookahead в правила", font_size=19, color=WHITE),
            MathTex(r"G:", font_size=22, color=WHITE),
        ], buff=0.10)

        inf_line1 = align_inline_row([
            Text("· lookahead =", font_size=19, color=WHITE),
            MathTex(r"a", font_size=23, color=WHITE),
            Text(": применяем", font_size=19, color=WHITE),
            MathTex(r"S \rightarrow aSb", font_size=23, color=WHITE),
        ], buff=0.10)

        inf_line2 = align_inline_row([
            Text("· lookahead =", font_size=19, color=WHITE),
            MathTex(r"b", font_size=23, color=WHITE),
            Text(": применяем", font_size=19, color=WHITE),
            MathTex(r"S \rightarrow \varepsilon", font_size=23, color=WHITE),
        ], buff=0.10)

        inf_line3 = align_inline_row([
            Text("· lookahead =", font_size=19, color=WHITE),
            MathTex(r"\varepsilon", font_size=23, color=WHITE),
            Text(": применяем", font_size=19, color=WHITE),
            MathTex(r"S \rightarrow \varepsilon", font_size=23, color=WHITE),
        ], buff=0.10)

        informal_group = VGroup(
            informal_header, informal_header2, informal_header3,
            inf_line1, inf_line2, inf_line3
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.20)
        informal_group.move_to(np.array([ex_informal_x, 1.55, 0]), aligned_edge=UL)

        # Гарантия невыхода за правый край экрана
        if informal_group.get_right()[0] > 6.65:
            informal_group.shift(LEFT * (informal_group.get_right()[0] - 6.65))

        # Слово \omega = aabb шрифтом 26 и вертикальные указатели "|"
        omega_prefix = MathTex(r"\omega =", font_size=26, color=WHITE)
        omega_prefix.next_to(ex_grammar_group, DOWN, buff=0.50, aligned_edge=LEFT)

        word_char_dx = 0.36
        first_char_x = omega_prefix.get_right()[0] + 0.42
        word_y = omega_prefix.get_center()[1]

        word_chars = VGroup()
        for idx, ch in enumerate(["a", "a", "b", "b"]):
            ch_color = GREEN if idx == 0 else BLUE_C
            ch_mob = MathTex(ch, font_size=26, color=ch_color)
            ch_mob.move_to(np.array([first_char_x + idx * word_char_dx, word_y, 0]))
            word_chars.add(ch_mob)

        boundary_x = [
            first_char_x + (i - 0.5) * word_char_dx
            for i in range(5)
        ]

        ptr_left = Line(
            np.array([boundary_x[0], word_y - 0.22, 0]),
            np.array([boundary_x[0], word_y + 0.22, 0]),
            color=YELLOW,
            stroke_width=2.5
        )
        ptr_right = Line(
            np.array([boundary_x[1], word_y - 0.22, 0]),
            np.array([boundary_x[1], word_y + 0.22, 0]),
            color=YELLOW,
            stroke_width=2.5
        )

        self.play(Write(ex_grammar_group), run_time=0.9)
        self.play(Write(informal_group), run_time=1.0)
        self.play(
            Write(omega_prefix),
            Write(word_chars),
            Create(ptr_left),
            Create(ptr_right),
            run_time=0.9
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 18: Начало дерева вывода (S' -> S), цепочка внизу и lookahead = a
        # =====================================================================
        ex_s_prime = MathTex("S'", font_size=25, color=YELLOW).move_to(np.array([ex_tree_x, 1.65, 0]))
        ex_tri1, ex_lbl1 = build_labeled_triangle(
            ex_tree_x, 1.45, 1.00, half_width=0.25, label_str="l"
        )
        ex_s1 = MathTex("S", font_size=25, color=WHITE).move_to(np.array([ex_tree_x, 0.80, 0]))

        # Цепочка вывода под деревом (S' — жёлтый, \vdash_l и S — белые)
        ex_deriv_start = MathTex(r"S'", r"\vdash_l", r"S", font_size=23)
        ex_deriv_start[0].set_color(YELLOW)
        ex_deriv_start[1].set_color(WHITE)
        ex_deriv_start[2].set_color(WHITE)
        ex_deriv_start.move_to(np.array([-6.45, -2.25, 0]), aligned_edge=LEFT)
        ex_deriv_ref_y = ex_deriv_start[2].get_bottom()[1]

        # Надпись lookahead = a (зелёным без кавычек)
        la_prefix = Text("lookahead = ", font_size=22, color=WHITE)
        la_prefix.next_to(omega_prefix, DOWN, buff=0.45, aligned_edge=LEFT)

        def make_la_val(tex_str):
            mob = MathTex(tex_str, font_size=30, color=GREEN)
            mob.next_to(la_prefix, RIGHT, buff=0.14)
            dy = get_baseline_y(la_prefix) - get_baseline_y(mob)
            mob.shift(UP * dy)
            return mob

        la_val = make_la_val("a")

        self.play(
            Write(ex_s_prime),
            Create(ex_tri1),
            Write(ex_lbl1),
            Write(ex_s1),
            Write(ex_deriv_start),
            Write(la_prefix),
            Write(la_val),
            run_time=1.0
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: Шаг вывода S -> aSb в дереве и в цепочке под ним
        # =====================================================================
        ex_tri2, ex_lbl2 = build_labeled_triangle(
            ex_tree_x, 0.60, 0.15, half_width=0.48, label_str="l"
        )
        ex_a1 = MathTex("a", font_size=25, color=BLUE_C).move_to(np.array([ex_tree_x - 0.42, -0.05, 0]))
        ex_s2 = MathTex("S", font_size=25, color=WHITE).move_to(np.array([ex_tree_x, -0.05, 0]))
        ex_b1 = MathTex("b", font_size=25, color=BLUE_C).move_to(np.array([ex_tree_x + 0.42, -0.05, 0]))

        ex_deriv_step1 = MathTex(r"\vdash_l", r"a", r"S", r"b", font_size=23)
        ex_deriv_step1[0].set_color(WHITE)
        ex_deriv_step1[1].set_color(BLUE_C)
        ex_deriv_step1[2].set_color(WHITE)
        ex_deriv_step1[3].set_color(BLUE_C)
        ex_deriv_step1.next_to(ex_deriv_start, RIGHT, buff=0.12)
        ex_deriv_step1.shift(UP * (ex_deriv_ref_y - ex_deriv_step1[2].get_bottom()[1]))

        self.play(
            Create(ex_tri2),
            Write(ex_lbl2),
            Write(ex_a1),
            Write(ex_s2),
            Write(ex_b1),
            Write(ex_deriv_step1),
            run_time=0.9
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: Подсветка красным 1-й "a", затухание, сдвиг указателей и lookahead = a
        # =====================================================================
        la_val_a2 = make_la_val("a")

        self.play(
            ex_a1.animate.set_color(RED),
            word_chars[0].animate.set_color(RED),
            ex_deriv_step1[1].animate.set_color(RED),
            run_time=0.4
        )
        self.wait(0.2)
        self.play(
            ex_a1.animate.set_color(BLUE_C).set_opacity(0.35),
            word_chars[0].animate.set_color(BLUE_C).set_opacity(0.35),
            ex_deriv_step1[1].animate.set_color(BLUE_C).set_opacity(0.35),
            ptr_left.animate.shift(RIGHT * word_char_dx),
            ptr_right.animate.shift(RIGHT * word_char_dx),
            word_chars[1].animate.set_color(GREEN),
            FadeOut(la_val, run_time=0.2),
            run_time=0.5
        )
        la_val = la_val_a2
        self.play(Write(la_val), run_time=0.45)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Следующий шаг вывода в дереве (ещё одно S -> aSb)
        # =====================================================================
        ex_tri3, ex_lbl3 = build_labeled_triangle(
            ex_tree_x, -0.25, -0.70, half_width=0.48, label_str="l"
        )
        ex_a2 = MathTex("a", font_size=25, color=BLUE_C).move_to(np.array([ex_tree_x - 0.42, -0.90, 0]))
        ex_s3 = MathTex("S", font_size=25, color=WHITE).move_to(np.array([ex_tree_x, -0.90, 0]))
        ex_b2 = MathTex("b", font_size=25, color=BLUE_C).move_to(np.array([ex_tree_x + 0.42, -0.90, 0]))

        ex_deriv_step2 = MathTex(r"\vdash_l", r"a", r"a", r"S", r"b", r"b", font_size=23)
        ex_deriv_step2[0].set_color(WHITE)
        ex_deriv_step2[1].set_color(BLUE_C).set_opacity(0.35)
        ex_deriv_step2[2].set_color(BLUE_C)
        ex_deriv_step2[3].set_color(WHITE)
        ex_deriv_step2[4].set_color(BLUE_C)
        ex_deriv_step2[5].set_color(BLUE_C)
        ex_deriv_step2.next_to(ex_deriv_step1, RIGHT, buff=0.12)
        ex_deriv_step2.shift(UP * (ex_deriv_ref_y - ex_deriv_step2[3].get_bottom()[1]))

        self.play(
            Create(ex_tri3),
            Write(ex_lbl3),
            Write(ex_a2),
            Write(ex_s3),
            Write(ex_b2),
            Write(ex_deriv_step2),
            run_time=0.9
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 22: Подсветка красным 2-й "a", затухание, сдвиг указателей и lookahead = b
        # =====================================================================
        la_val_b1 = make_la_val("b")

        self.play(
            ex_a2.animate.set_color(RED),
            word_chars[1].animate.set_color(RED),
            ex_deriv_step2[2].animate.set_color(RED),
            run_time=0.4
        )
        self.wait(0.2)
        self.play(
            ex_a2.animate.set_color(BLUE_C).set_opacity(0.35),
            word_chars[1].animate.set_color(BLUE_C).set_opacity(0.35),
            ex_deriv_step2[2].animate.set_color(BLUE_C).set_opacity(0.35),
            ptr_left.animate.shift(RIGHT * word_char_dx),
            ptr_right.animate.shift(RIGHT * word_char_dx),
            word_chars[2].animate.set_color(GREEN),
            FadeOut(la_val, run_time=0.2),
            run_time=0.5
        )
        la_val = la_val_b1
        self.play(Write(la_val), run_time=0.45)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 23: Шаг вывода S -> \varepsilon в дереве и в цепочке под ним
        # =====================================================================
        ex_tri4, ex_lbl4 = build_labeled_triangle(
            ex_tree_x, -1.10, -1.55, half_width=0.25, label_str="l"
        )
        ex_eps = MathTex(r"\varepsilon", font_size=25, color=BLUE_C).move_to(np.array([ex_tree_x, -1.75, 0]))

        ex_deriv_step3 = MathTex(r"\vdash_l", r"a", r"a", r"b", r"b", font_size=23)
        ex_deriv_step3[0].set_color(WHITE)
        ex_deriv_step3[1].set_color(BLUE_C).set_opacity(0.35)
        ex_deriv_step3[2].set_color(BLUE_C).set_opacity(0.35)
        ex_deriv_step3[3].set_color(BLUE_C)
        ex_deriv_step3[4].set_color(BLUE_C)
        ex_deriv_step3.next_to(ex_deriv_step2, RIGHT, buff=0.12)
        ex_deriv_step3.shift(UP * (ex_deriv_ref_y - ex_deriv_step3[1].get_bottom()[1]))

        self.play(
            Create(ex_tri4),
            Write(ex_lbl4),
            Write(ex_eps),
            Write(ex_deriv_step3),
            run_time=0.9
        )
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 24: Подсветка красным \varepsilon и 1-й "b", затухание, сдвиг и lookahead = b
        # =====================================================================
        la_val_b2 = make_la_val("b")

        self.play(
            ex_eps.animate.set_color(RED),
            ex_b2.animate.set_color(RED),
            word_chars[2].animate.set_color(RED),
            ex_deriv_step3[3].animate.set_color(RED),
            run_time=0.4
        )
        self.wait(0.2)
        self.play(
            ex_eps.animate.set_color(BLUE_C).set_opacity(0.35),
            ex_b2.animate.set_color(BLUE_C).set_opacity(0.35),
            word_chars[2].animate.set_color(BLUE_C).set_opacity(0.35),
            ex_deriv_step3[3].animate.set_color(BLUE_C).set_opacity(0.35),
            ptr_left.animate.shift(RIGHT * word_char_dx),
            ptr_right.animate.shift(RIGHT * word_char_dx),
            word_chars[3].animate.set_color(GREEN),
            FadeOut(la_val, run_time=0.2),
            run_time=0.5
        )
        la_val = la_val_b2
        self.play(Write(la_val), run_time=0.45)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 25: Подсветка красным 2-й "b", затухание, выход за слово и lookahead = \varepsilon
        # =====================================================================
        la_val_eps = make_la_val(r"\varepsilon")

        self.play(
            ex_b1.animate.set_color(RED),
            word_chars[3].animate.set_color(RED),
            ex_deriv_step3[4].animate.set_color(RED),
            run_time=0.4
        )
        self.wait(0.2)
        self.play(
            ex_b1.animate.set_color(BLUE_C).set_opacity(0.35),
            word_chars[3].animate.set_color(BLUE_C).set_opacity(0.35),
            ex_deriv_step3[4].animate.set_color(BLUE_C).set_opacity(0.35),
            ptr_left.animate.shift(RIGHT * word_char_dx),
            ptr_right.animate.shift(RIGHT * (word_char_dx / 3.0)),
            FadeOut(la_val, run_time=0.2),
            run_time=0.5
        )
        la_val = la_val_eps
        self.play(Write(la_val), run_time=0.45)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 26: Вывод о корректности отношения и принадлежности G классу LL(1)
        # =====================================================================
        slide26_group = align_inline_row([
            Text("1-lookahead хватает, отсюда", font_size=21, color=BLUE_C),
            MathTex(r"G", font_size=25, color=BLUE_C),
            Text("—", font_size=21, color=BLUE_C),
            MathTex(r"LL(1)", font_size=25, color=WHITE),
            Text("-грамматика.", font_size=21, color=WHITE),
        ], buff=0.12)
        slide26_group.next_to(la_prefix, DOWN, buff=0.45, aligned_edge=LEFT)

        self.play(Write(slide26_group), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 27: Переход к формальному определению LL(k)-грамматик
        # =====================================================================
        slide27_group = align_inline_row([
            Text("Формально определим", font_size=21, color=BLUE_C),
            MathTex(r"LL(", r"k", r")", font_size=25, color=WHITE),
            Text("-грамматики.", font_size=21, color=WHITE),
        ], buff=0.12)
        slide27_group[1][1].set_color(GREEN)
        slide27_group.next_to(slide26_group, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(slide27_group), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 28: Всё кроме "ФЯиТ" исчезает
        # =====================================================================
        self.play(
            FadeOut(ex_header),
            FadeOut(ex_question),
            FadeOut(ex_grammar_group),
            FadeOut(informal_group),
            FadeOut(omega_prefix),
            FadeOut(word_chars),
            FadeOut(ptr_left),
            FadeOut(ptr_right),
            FadeOut(ex_s_prime),
            FadeOut(ex_tri1),
            FadeOut(ex_lbl1),
            FadeOut(ex_s1),
            FadeOut(ex_tri2),
            FadeOut(ex_lbl2),
            FadeOut(ex_a1),
            FadeOut(ex_s2),
            FadeOut(ex_b1),
            FadeOut(ex_tri3),
            FadeOut(ex_lbl3),
            FadeOut(ex_a2),
            FadeOut(ex_s3),
            FadeOut(ex_b2),
            FadeOut(ex_tri4),
            FadeOut(ex_lbl4),
            FadeOut(ex_eps),
            FadeOut(ex_deriv_start),
            FadeOut(ex_deriv_step1),
            FadeOut(ex_deriv_step2),
            FadeOut(ex_deriv_step3),
            FadeOut(la_prefix),
            FadeOut(la_val),
            FadeOut(slide26_group),
            FadeOut(slide27_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 29: Сверху голубым "Определения"
        # =====================================================================
        defs_header = Text("Определения", font_size=32, color=BLUE_C)
        defs_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)
        self.play(Write(defs_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 30: Определение FIRST_k(\alpha)
        # =====================================================================
        first_intro = align_inline_row([
            Text("Определение.", font_size=21, color=YELLOW),
            Text("Для цепочки", font_size=21, color=WHITE),
            MathTex(r"\alpha \in (N \cup \Sigma)^*", font_size=24, color=BLUE_C),
            Text("и числа", font_size=21, color=WHITE),
            MathTex(r"k \in \mathbb{N}", font_size=24, color=GREEN),
            Text("множество:", font_size=21, color=WHITE),
        ], buff=0.12)

        first_formula = MathTex(
            r"\mathrm{FIRST}_k(\alpha) = \left\{\, \omega \in \Sigma^* \;\middle|\; "
            r"\left( \exists x : \alpha \vdash^* \omega x \;\land\; |\omega| = k \right) \;\lor\; "
            r"\left( \alpha \vdash^* \omega \;\land\; |\omega| < k \right) \,\right\}",
            font_size=23,
            color=BLUE_C
        )

        def_first_group = VGroup(first_intro, first_formula).arrange(
            DOWN, aligned_edge=LEFT, buff=0.22
        )
        def_first_group.next_to(defs_header, DOWN, buff=0.28, aligned_edge=LEFT)
        first_formula.shift(RIGHT * 0.25)

        self.play(Write(first_intro), run_time=0.9)
        self.play(Write(first_formula), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 31: Определение LL(k)-грамматики (по Ахо — Ульману)
        # =====================================================================
        llk_intro = align_inline_row([
            Text("Определение.", font_size=21, color=YELLOW),
            Text("КС-грамматика", font_size=21, color=WHITE),
            MathTex(r"G = (N, \Sigma, P, S)", font_size=24, color=BLUE_C),
            Text("называется", font_size=21, color=WHITE),
            MathTex(r"LL(", r"k", r")", font_size=24, color=WHITE),
            Text("-грамматикой, если:", font_size=21, color=WHITE),
        ], buff=0.12)
        llk_intro[4][1].set_color(GREEN)

        llk_system = MathTex(
            r"\forall A \in N,\ \forall u, x, y \in \Sigma^*,\ \forall \alpha, \beta, \gamma \in (N \cup \Sigma)^* : \quad "
            r"\left\{\begin{aligned}"
            r"&S \vdash_l^* u A \alpha \vdash_l u \beta \alpha \vdash_l^* u x, \\"
            r"&S \vdash_l^* u A \alpha \vdash_l u \gamma \alpha \vdash_l^* u y, \\"
            r"&\mathrm{FIRST}_k(x) = \mathrm{FIRST}_k(y)"
            r"\end{aligned}\right. \;\Longrightarrow\; \beta = \gamma.",
            font_size=26,
            color=BLUE_C
        )

        def_llk_group = VGroup(llk_intro, llk_system).arrange(
            DOWN, aligned_edge=LEFT, buff=0.22
        )
        # Увеличенный отступ после определения FIRST_k
        def_llk_group.next_to(def_first_group, DOWN, buff=0.48, aligned_edge=LEFT)
        llk_system.shift(RIGHT * 0.35)

        self.play(Write(llk_intro), run_time=0.9)
        self.play(Write(llk_system), run_time=1.3)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 32: Утверждение об управляющей таблице LL(k)-разбора
        # =====================================================================
        s32_l1 = align_inline_row([
            Text("· Утверждается, что для любой", font_size=20, color=BLUE_C),
            MathTex(r"LL(", r"k", r")", font_size=24, color=WHITE),
            Text("-грамматики можно построить таблицу", font_size=20, color=BLUE_C),
        ], buff=0.10)
        s32_l1[1][1].set_color(GREEN)

        s32_l2 = align_inline_row([
            MathTex(r"LL(", r"k", r")", font_size=24, color=WHITE),
            Text("-разбора, в которой детерминированный алгоритм будет проводить левый вывод.", font_size=20, color=BLUE_C),
        ], buff=0.10)
        s32_l2[0][1].set_color(GREEN)

        slide32_group = VGroup(s32_l1, s32_l2).arrange(
            DOWN * 1.5, aligned_edge=LEFT, buff=0.12
        )
        slide32_group.next_to(def_llk_group, DOWN, buff=0.28, aligned_edge=LEFT)

        self.play(Write(slide32_group), run_time=1.2)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 33: Название k-предсказывающего алгоритма разбора
        # =====================================================================
        slide33_group = align_inline_row([
            Text("· Данный алгоритм будем называть", font_size=20, color=BLUE_C),
            MathTex(r"LL(k)", font_size=24, color=GREEN),
            Text("-алгоритмом разбора.", font_size=20, color=WHITE),
        ], buff=0.10)
        slide33_group.next_to(slide32_group, DOWN, buff=0.24, aligned_edge=LEFT)

        self.play(Write(slide33_group), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 34: Всё кроме "ФЯиТ" затухает
        # =====================================================================
        self.play(
            FadeOut(defs_header),
            FadeOut(def_first_group),
            FadeOut(def_llk_group),
            FadeOut(slide32_group),
            FadeOut(slide33_group),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 35: Сверху "Свойства LL-грамматик"
        # =====================================================================
        props_header = Text("Свойства LL-грамматик", font_size=32, color=BLUE_C)
        props_header.move_to(np.array([-6, 3.1, 0]), aligned_edge=LEFT)

        self.play(Write(props_header), run_time=0.8)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 36: Утверждение 1 (однозначность LL(k)-грамматик)
        # =====================================================================
        prop1_line = align_inline_row([
            Text("Утверждение 1.", font_size=21, color=YELLOW),
            Text("Любая", font_size=21, color=WHITE),
            MathTex(r"LL(", r"k", r")", font_size=24, color=WHITE),
            Text("-грамматика является однозначной.", font_size=21, color=WHITE),
        ], buff=0.10)
        prop1_line[2][1].set_color(GREEN)
        prop1_line.next_to(props_header, DOWN, buff=0.20, aligned_edge=LEFT)

        self.play(Write(prop1_line), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 37: Доказательство утверждения 1 из определения LL(k)-грамматик
        # =====================================================================
        proof1_l1 = align_inline_row([
            Text("Доказательство.", font_size=17, color=BLUE_C),
            Text("Пусть слово", font_size=17, color=WHITE),
            MathTex(r"\omega \in L(G)", font_size=20, color=BLUE_C),
            Text("имеет два различных левых вывода.", font_size=17, color=WHITE),
        ], buff=0.08)

        proof1_l2 = align_inline_row([
            Text("Рассмотрим первый шаг, на котором они различаются (", font_size=17, color=WHITE),
            MathTex(r"\beta \neq \gamma", font_size=20, color=BLUE_C),
            Text("):", font_size=17, color=WHITE),
        ], buff=0.06)

        proof1_formula = align_inline_row([
            MathTex(
                r"S \vdash_l^* u A \alpha \vdash_l u \beta \alpha \vdash_l^* u x = \omega",
                font_size=20,
                color=BLUE_C
            ),
            Text("и", font_size=17, color=WHITE),
            MathTex(
                r"S \vdash_l^* u A \alpha \vdash_l u \gamma \alpha \vdash_l^* u x = \omega.",
                font_size=20,
                color=BLUE_C
            ),
        ], buff=0.18)

        proof1_l3 = align_inline_row([
            Text("Так как", font_size=17, color=WHITE),
            MathTex(r"\mathrm{FIRST}_k(x) = \mathrm{FIRST}_k(x),", font_size=20, color=BLUE_C),
            Text("по определению", font_size=17, color=WHITE),
            MathTex(r"LL(", r"k", r")", font_size=20, color=WHITE),
            Text("получаем", font_size=17, color=WHITE),
            MathTex(r"\beta = \gamma", font_size=20, color=BLUE_C),
            Text("— противоречие.", font_size=17, color=WHITE),
        ], buff=0.08)
        proof1_l3[3][1].set_color(GREEN)

        proof1_group = VGroup(proof1_l1, proof1_l2, proof1_formula, proof1_l3).arrange(
            DOWN, aligned_edge=LEFT, buff=0.10
        )
        proof1_group.next_to(prop1_line, DOWN, buff=0.14, aligned_edge=LEFT)
        proof1_formula.shift(RIGHT * 0.25)

        self.play(Write(proof1_l1), Write(proof1_l2), run_time=1.0)
        self.play(Write(proof1_formula), run_time=1.0)
        self.play(Write(proof1_l3), run_time=1.0)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 38: Утверждение 2 (отсутствие левой рекурсии)
        # =====================================================================
        prop2_line = align_inline_row([
            Text("Утверждение 2.", font_size=21, color=YELLOW),
            Text("Любая", font_size=21, color=WHITE),
            MathTex(r"LL(", r"k", r")", font_size=24, color=WHITE),
            Text("-грамматика не содержит левую рекурсию.", font_size=21, color=WHITE),
        ], buff=0.10)
        prop2_line[2][1].set_color(GREEN)
        prop2_line.next_to(proof1_group, DOWN, buff=0.22, aligned_edge=LEFT)

        self.play(Write(prop2_line), run_time=0.9)
        self.wait(1)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 39: Развёрнутое доказательство утверждения 2
        # =====================================================================
        proof2_l1 = align_inline_row([
            Text("Доказательство.", font_size=17, color=BLUE_C),
            Text("От противного: пусть существует", font_size=17, color=WHITE),
            MathTex(r"A \in N", font_size=19, color=BLUE_C),
            Text("такой, что", font_size=17, color=WHITE),
            MathTex(r"A \vdash_l \beta \vdash_l^* A \delta.", font_size=19, color=BLUE_C),
        ], buff=0.08)

        proof2_l2 = align_inline_row([
            Text("Из приведённости", font_size=17, color=WHITE),
            MathTex(r"G", font_size=19, color=BLUE_C),
            Text("есть достижимость", font_size=17, color=WHITE),
            MathTex(r"S \vdash_l^* u A \alpha", font_size=19, color=BLUE_C),
            Text("и выход из рекурсии", font_size=17, color=WHITE),
            MathTex(r"A \vdash_l \gamma \vdash_l^* w \in \Sigma^*", font_size=19, color=BLUE_C),
        ], buff=0.08)

        proof2_l3 = align_inline_row([
            Text("(где", font_size=17, color=WHITE),
            MathTex(r"\gamma \neq \beta", font_size=19, color=BLUE_C),
            Text("), причём", font_size=17, color=WHITE),
            MathTex(r"\delta \vdash_l^* v \in \Sigma^*,\ \alpha \vdash_l^* x \in \Sigma^*.", font_size=19,
                    color=BLUE_C),
            Text("После", font_size=17, color=WHITE),
            MathTex(r"k", font_size=19, color=GREEN),
            Text("витков цикла из формы", font_size=17, color=WHITE),
            MathTex(r"S \vdash_l^* u A \delta^k \alpha", font_size=19, color=BLUE_C),
        ], buff=0.07)

        proof2_l4 = Text(
            "построим два левых вывода: в первом сделаем ещё один виток рекурсии, а во втором сразу выйдем из неё:",
            font_size=16,
            color=WHITE
        )

        proof2_f1 = MathTex(
            r"(1)\ S \vdash_l^* u A \delta^k \alpha \vdash_l u \beta \delta^k \alpha \vdash_l^* "
            r"u A \delta^{k+1} \alpha \vdash_l u \gamma \delta^{k+1} \alpha \vdash_l^* u w v^{k+1} x,",
            font_size=19,
            color=BLUE_C
        )

        proof2_f2 = MathTex(
            r"(2)\ S \vdash_l^* u A \delta^k \alpha \vdash_l u \gamma \delta^k \alpha \vdash_l^* u w v^k x.",
            font_size=19,
            color=BLUE_C
        )

        proof2_l5 = align_inline_row([
            Text("Если", font_size=17, color=WHITE),
            MathTex(r"v = \varepsilon,", font_size=19, color=BLUE_C),
            Text("то", font_size=17, color=WHITE),
            MathTex(r"w v^{k+1} x = w x = w v^k x;", font_size=19, color=BLUE_C),
            Text("если", font_size=17, color=WHITE),
            MathTex(r"|v| \geq 1,", font_size=19, color=BLUE_C),
            Text("то общий префикс", font_size=17, color=WHITE),
            MathTex(r"w v^k", font_size=19, color=BLUE_C),
            Text("имеет длину", font_size=17, color=WHITE),
            MathTex(r"\geq k.", font_size=19, color=GREEN),
        ], buff=0.07)

        proof2_l6 = align_inline_row([
            Text("В обоих случаях", font_size=17, color=WHITE),
            MathTex(
                r"\mathrm{FIRST}_k(w v^{k+1} x) = \mathrm{FIRST}_k(w v^k x),",
                font_size=19,
                color=BLUE_C
            ),
            Text("откуда по определению", font_size=17, color=WHITE),
            MathTex(r"LL(", r"k", r"):", font_size=19, color=WHITE),
            MathTex(r"\beta = \gamma", font_size=19, color=BLUE_C),
            Text("— противоречие.", font_size=17, color=WHITE),
        ], buff=0.07)
        proof2_l6[3][1].set_color(GREEN)

        proof2_group = VGroup(
            proof2_l1, proof2_l2, proof2_l3, proof2_l4,
            proof2_f1, proof2_f2, proof2_l5, proof2_l6
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.09)
        proof2_group.next_to(prop2_line, DOWN, buff=0.14, aligned_edge=LEFT)
        proof2_f1.shift(RIGHT * 0.25)
        proof2_f2.shift(RIGHT * 0.25)

        self.play(Write(proof2_l1), Write(proof2_l2), Write(proof2_l3), run_time=1.3)
        self.play(Write(proof2_l4), Write(proof2_f1), Write(proof2_f2), run_time=1.3)
        self.play(Write(proof2_l5), Write(proof2_l6), run_time=1.2)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 40: Всё исчезает
        # =====================================================================
        self.play(
            FadeOut(props_header),
            FadeOut(prop1_line),
            FadeOut(proof1_group),
            FadeOut(prop2_line),
            FadeOut(proof2_group),
            FadeOut(short_title),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

if __name__ == "__main__":
    scene = FormalLanguages_12_02()
    scene.render()
