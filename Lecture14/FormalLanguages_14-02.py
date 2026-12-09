from manim import *
from manim_slides import Slide
import numpy as np


class FormalLanguages_13_05(Slide):
    def construct(self):
        # =====================================================================
        # ГЛОБАЛЬНАЯ НАСТРОЙКА ТЕКСТА (ровный кернинг и точная базовая линия)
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

                self._raw_text = cleaned_text
                self._base_font_size = font_size
                self._oversample = oversample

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

        baseline_cache = {}

        def get_baseline_y(item):
            if isinstance(item, MathTex):
                tex_parts = tuple(s for s in getattr(item, "tex_strings", [item.tex_string]) if s)
                fs = getattr(item, "font_size", DEFAULT_FONT_SIZE)
                key = ("math", tex_parts, fs)
                if key not in baseline_cache:
                    try:
                        probe = MathTex(r"\mathrm{H}", *tex_parts, font_size=fs)
                        if len(probe) > 1:
                            probe_h = probe[0]
                            rest_probe = VGroup(*probe[1:])
                            baseline_cache[key] = (
                                probe_h.get_bottom()[1] - rest_probe.get_bottom()[1],
                                rest_probe.height
                            )
                        else:
                            baseline_cache[key] = None
                    except Exception:
                        baseline_cache[key] = None

                cached = baseline_cache[key]
                if cached is not None:
                    delta_y, ref_h = cached
                    scale_y = (item.height / ref_h) if ref_h > 1e-4 else 1.0
                    return item.get_bottom()[1] + scale_y * delta_y
                return item[0][0].get_bottom()[1]

            elif isinstance(item, Text):
                first_line = item._raw_text.split("\n")[0].strip()
                visible_item = [m for m in item.submobjects if m.width > 1e-4 or m.height > 1e-4]
                if visible_item and first_line:
                    key = ("text", first_line, item._base_font_size)
                    if key not in baseline_cache:
                        probe = mn.Text(
                            "H " + first_line,
                            font_size=item._base_font_size * item._oversample
                        ).scale(1.0 / item._oversample)
                        visible_probe = [m for m in probe.submobjects if m.width > 1e-4 or m.height > 1e-4]
                        if len(visible_probe) > 1:
                            probe_h = visible_probe[0]
                            rest_probe = VGroup(*visible_probe[1:])
                            baseline_cache[key] = (
                                probe_h.get_bottom()[1] - rest_probe.get_bottom()[1],
                                rest_probe.height
                            )
                        else:
                            baseline_cache[key] = None

                    cached = baseline_cache[key]
                    if cached is not None:
                        delta_y, ref_h = cached
                        item_box = VGroup(*visible_item)
                        scale_y = (item_box.height / ref_h) if ref_h > 1e-4 else 1.0
                        return item_box.get_bottom()[1] + scale_y * delta_y
                return item.get_bottom()[1]

            return item.get_bottom()[1]

        def align_inline_row(items, buff=0.10):
            group = VGroup(*items)
            ref_y = get_baseline_y(items[0])
            for i in range(1, len(items)):
                prev_item = items[i - 1]
                curr_item = items[i]
                curr_buff = 0.04 if (
                    isinstance(curr_item, Text)
                    and curr_item.text.lstrip().startswith(("-", ":", ",", ";", ".", ")", "?"))
                ) else buff
                curr_item.next_to(prev_item, RIGHT, buff=curr_buff)
                dy = ref_y - get_baseline_y(curr_item)
                curr_item.shift(UP * dy)
            return group

        def fit_w(mob, max_w):
            if mob.width > max_w:
                mob.scale_to_fit_width(max_w)
            return mob

        def make_lr_item(lhs, b1, b2, la, font_size=18):
            parts = [rf"[{lhs} \rightarrow "]
            colors = [WHITE]
            if b1:
                parts.append(b1)
                colors.append(BLUE_C)
            parts.append(r"\cdot")
            colors.append(RED)
            if b2:
                parts.append(b2)
                colors.append(WHITE)
            parts.append(r",\ ")
            colors.append(WHITE)
            parts.append(la)
            colors.append(GREEN)
            parts.append(r"]")
            colors.append(WHITE)
            mob = MathTex(*parts, font_size=font_size)
            for sub, col in zip(mob, colors):
                sub.set_color(col)
            return mob

        def build_labeled_triangle(top_x, top_y, base_y, left_x, right_x, label_str="r", color=BLUE_C):
            top_pt = np.array([top_x, top_y, 0])
            bl_pt = np.array([left_x, base_y, 0])
            br_pt = np.array([right_x, base_y, 0])
            tri = Polygon(top_pt, bl_pt, br_pt, color=color, stroke_width=2.0)
            lbl_pos = np.array([
                (top_x + left_x + right_x) / 3.0,
                base_y + 0.36 * (top_y - base_y),
                0
            ])
            lbl = MathTex(label_str, font_size=15, color=WHITE).move_to(lbl_pos)
            return tri, lbl

        def build_half_box(left_x, right_x, top_y, height=0.11, color=WHITE):
            bot_y = top_y - height
            box = VMobject(color=color, stroke_width=2.0)
            box.set_points_as_corners([
                np.array([left_x, top_y, 0]),
                np.array([left_x, bot_y, 0]),
                np.array([right_x, bot_y, 0]),
                np.array([right_x, top_y, 0]),
            ])
            return box

        # =====================================================================
        # СЛАЙД 1: По центру появляется "Глава 9:" / "Управляющая таблица LR(k)-разбором"
        # =====================================================================
        ch_line1 = Text("Глава 9:", font_size=44, color=BLUE_C)
        ch_line2 = align_inline_row([
            Text("Управляющая таблица", font_size=38, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=44, color=BLUE_C),
            Text("-разбором", font_size=38, color=BLUE_C),
        ], buff=0.12)
        ch_line2[1][1].set_color(GREEN)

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
        # СЛАЙД 4: Сверху надпись "План"
        # =====================================================================
        top_header = Text("План", font_size=32, color=BLUE_C)
        top_header.move_to(np.array([-6, 3.25, 0]), aligned_edge=LEFT)
        self.play(Write(top_header), run_time=0.8)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 5: Под ним "Нам нужно уметь:"
        # =====================================================================
        left_x = -6.0
        max_left_w = 3.55

        plan_intro = Text("Нам нужно уметь:", font_size=20, color=WHITE)
        plan_intro.next_to(top_header, DOWN, buff=0.20, aligned_edge=LEFT)
        self.play(Write(plan_intro), run_time=0.8)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 6: Слева — "1) Для активного префикса собрать все допустимые ситуации;"
        #          Справа — вертикальные правила грамматики и ниже таблица разбора
        #          По центру — окно ситуаций с треугольником от T_0 и \gamma = \varepsilon
        # =====================================================================
        p1_l1 = align_inline_row([
            Text("1)", font_size=17, color=WHITE),
            Text("Для активного префикса", font_size=17, color=BLUE_C),
        ], buff=0.07)
        p1_l2 = Text("собрать все допустимые", font_size=17, color=BLUE_C)
        p1_l3 = Text("ситуации;", font_size=17, color=BLUE_C)
        plan_item_1 = VGroup(p1_l1, p1_l2, p1_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        p1_l2.shift(RIGHT * 0.24)
        p1_l3.shift(RIGHT * 0.24)
        fit_w(plan_item_1, max_left_w)
        plan_item_1.next_to(plan_intro, DOWN, buff=0.20, aligned_edge=LEFT)

        # --- Правая часть: правила грамматики вертикально и ниже таблица LR(1)-разбора ---
        right_cx = 3.75

        gram_r0 = MathTex(r"(0)\ S' \rightarrow S", font_size=19, color=BLUE_C)
        gram_r1 = MathTex(r"(1)\ S \rightarrow SaSb", font_size=19, color=BLUE_C)
        gram_r2 = MathTex(r"(2)\ S \rightarrow \varepsilon", font_size=19, color=BLUE_C)
        gram_group = VGroup(gram_r0, gram_r1, gram_r2).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        gram_group.move_to(np.array([right_cx, 2.95, 0]))

        tbl_w = 5.10
        tbl_h = 3.60
        tbl_left = right_cx - tbl_w / 2.0   # 1.20
        tbl_right = right_cx + tbl_w / 2.0  # 6.30
        tbl_top = 2.15
        tbl_bot = tbl_top - tbl_h           # -1.45

        lr_num_rows = 10  # 0: f/g, 1: a,b,eps|a,b,S, 2..9: T_0..T_7
        lr_num_cols = 7   # 0: состояние, 1..3: f(a,b,eps), 4..6: g(a,b,S)
        lr_col_widths = [0.66, 0.74, 0.74, 0.74, 0.74, 0.74, 0.74]
        lr_row_h = tbl_h / lr_num_rows      # 0.36

        lr_col_edges_x = [tbl_left]
        for cw in lr_col_widths:
            lr_col_edges_x.append(lr_col_edges_x[-1] + cw)
        lr_col_centers_x = [
            0.5 * (lr_col_edges_x[c] + lr_col_edges_x[c + 1])
            for c in range(lr_num_cols)
        ]
        lr_row_centers_y = [
            tbl_top - (r + 0.5) * lr_row_h
            for r in range(lr_num_rows)
        ]

        # Палитра таблицы
        DARKEST_BLUE = "#051124"
        LIGHT_HDR_BLUE = "#143A66"
        DARK_CELL_GREY = "#161616"
        INTER_CELL_GREY = "#2C2C2C"
        ERROR_CELL_RED = "#7A1C1C"

        lr_data_w = lr_col_edges_x[7] - lr_col_edges_x[1]
        lr_data_cx = 0.5 * (lr_col_edges_x[1] + lr_col_edges_x[7])

        lr_bgs_group = VGroup(
            Rectangle(
                width=lr_col_widths[0], height=lr_row_h,
                stroke_width=0, fill_color=DARK_CELL_GREY, fill_opacity=1.0
            ).move_to(np.array([lr_col_centers_x[0], lr_row_centers_y[0], 0])),
            Rectangle(
                width=lr_data_w, height=2 * lr_row_h,
                stroke_width=0, fill_color=DARKEST_BLUE, fill_opacity=1.0
            ).move_to(np.array([lr_data_cx, tbl_top - lr_row_h, 0])),
            Rectangle(
                width=lr_col_widths[0], height=9 * lr_row_h,
                stroke_width=0, fill_color=DARKEST_BLUE, fill_opacity=1.0
            ).move_to(np.array([lr_col_centers_x[0], tbl_top - 5.5 * lr_row_h, 0])),
        ).set_z_index(0)

        lr_grid_lines = VGroup()
        lr_grid_lines.add(Rectangle(
            width=tbl_w,
            height=tbl_h,
            color=BLUE_C,
            stroke_width=2.2
        ).move_to(np.array([right_cx, 0.5 * (tbl_top + tbl_bot), 0])))

        for r in range(1, lr_num_rows):
            y_ln = tbl_top - r * lr_row_h
            sw = 2.0 if r == 2 else 1.3
            lr_grid_lines.add(Line(
                np.array([tbl_left, y_ln, 0]),
                np.array([tbl_right, y_ln, 0]),
                color=BLUE_C,
                stroke_width=sw,
                stroke_opacity=0.85 if r == 2 else 0.55
            ))

        for c in range(1, lr_num_cols):
            x_ln = lr_col_edges_x[c]
            y_start = tbl_top if c in (1, 4) else (tbl_top - lr_row_h)
            sw = 2.2 if c == 4 else 1.3
            lr_grid_lines.add(Line(
                np.array([x_ln, y_start, 0]),
                np.array([x_ln, tbl_bot, 0]),
                color=BLUE_C,
                stroke_width=sw,
                stroke_opacity=0.90 if c == 4 else 0.55
            ))
        lr_grid_lines.set_z_index(2)

        lr_table_rows_data = [
            ("T_0", "r2", "", "r2", "", "", "T_1"),
            ("T_1", "s", "", r"\mathrm{acc}", "T_2", "", ""),
            ("T_2", "r2", "r2", "", "", "", "T_3"),
            ("T_3", "s", "s", "", "T_4", "T_5", ""),
            ("T_4", "r2", "r2", "", "", "", "T_6"),
            ("T_5", "r1", "", "r1", "", "", ""),
            ("T_6", "s", "s", "", "T_4", "T_7", ""),
            ("T_7", "r1", "r1", "", "", "", ""),
        ]

        state_label_mobs = []
        lr_entries_group = VGroup(
            Text("LR(1)", font_size=13, color=WHITE).move_to(
                np.array([lr_col_centers_x[0], lr_row_centers_y[0], 0])
            ),
            MathTex("f", font_size=20, color=WHITE).move_to(
                np.array([0.5 * (lr_col_edges_x[1] + lr_col_edges_x[4]), lr_row_centers_y[0], 0])
            ),
            MathTex("g", font_size=20, color=WHITE).move_to(
                np.array([0.5 * (lr_col_edges_x[4] + lr_col_edges_x[7]), lr_row_centers_y[0], 0])
            ),
        )

        sub_hdr_texs = ["a", "b", r"\varepsilon", "a", "b", "S"]
        for c_i, tex_s in enumerate(sub_hdr_texs, start=1):
            hdr_col = BLUE_C if tex_s in ("a", "b", r"\varepsilon") else WHITE
            lr_entries_group.add(
                MathTex(tex_s, font_size=18, color=hdr_col).move_to(
                    np.array([lr_col_centers_x[c_i], lr_row_centers_y[1], 0])
                )
            )

        for idx_s, row_vals in enumerate(lr_table_rows_data):
            r = 2 + idx_s
            for c, val in enumerate(row_vals):
                if not val:
                    continue
                if c == 0:
                    col, fs = YELLOW, 18
                elif c >= 4:
                    col, fs = YELLOW, 17
                elif "acc" in val:
                    col, fs = GREEN, 16
                else:
                    col, fs = WHITE, 17
                m = MathTex(val, font_size=fs, color=col).move_to(
                    np.array([lr_col_centers_x[c], lr_row_centers_y[r], 0])
                )
                lr_entries_group.add(m)
                if c == 0:
                    state_label_mobs.append(m)

        lr_entries_group.set_z_index(5)

        # --- Голубой прямоугольник с треугольником от T_0, подогнанный по ширине и высоте ---
        r_t0 = 2
        r_t1 = 3
        y_t0 = lr_row_centers_y[r_t0]
        y_t1 = lr_row_centers_y[r_t1]

        def build_t0_situations():
            grp = VGroup(
                make_lr_item("S'", "", "S", r"\varepsilon", font_size=18),      # 0
                make_lr_item("S", "", "SaSb", r"\varepsilon", font_size=18),    # 1
                make_lr_item("S", "", "SaSb", "a", font_size=18),               # 2
                make_lr_item("S", "", "", r"\varepsilon", font_size=18),        # 3
                make_lr_item("S", "", "", "a", font_size=18),                   # 4
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.11)
            grp.set_z_index(4)
            return grp

        def build_t1_situations():
            grp = VGroup(
                make_lr_item("S'", "S", "", r"\varepsilon", font_size=18),
                make_lr_item("S", "S", "aSb", r"\varepsilon", font_size=18),
                make_lr_item("S", "S", "aSb", "a", font_size=18),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.11)
            grp.set_z_index(4)
            return grp

        t0_situations = build_t0_situations()
        t1_situations = build_t1_situations()

        box_pad_x = 0.22
        box_pad_y = 0.16
        hdr_h = 0.42

        box_w = max(t0_situations.width, t1_situations.width) + 2 * box_pad_x
        box_right = 0.45
        box_left = box_right - box_w
        box_cx = 0.5 * (box_left + box_right)
        box_top = 0.65
        div_y = box_top - hdr_h
        hdr_cy = 0.5 * (box_top + div_y)

        body_h_t0 = t0_situations.height + 2 * box_pad_y
        body_h_t1 = t1_situations.height + 2 * box_pad_y
        box_h_t0 = hdr_h + body_h_t0
        box_h_t1 = hdr_h + body_h_t1
        box_bot_t0 = box_top - box_h_t0
        box_bot_t1 = box_top - box_h_t1
        body_cy_t0 = div_y - body_h_t0 / 2.0
        body_cy_t1 = div_y - body_h_t1 / 2.0

        t0_situations.move_to(np.array([box_cx, body_cy_t0, 0]))
        t1_situations.move_to(np.array([box_cx, body_cy_t1, 0]))

        def make_blue_box(h):
            return Rectangle(
                width=box_w,
                height=h,
                color=BLUE_C,
                stroke_width=2.3
            ).move_to(np.array([box_cx, box_top - h / 2.0, 0])).set_z_index(10)

        def make_blue_tri(bot_y, target_y):
            return Polygon(
                np.array([box_right, box_top - 0.04, 0]),
                np.array([box_right, bot_y + 0.22, 0]),
                np.array([tbl_left, target_y, 0]),
                color=BLUE_C,
                stroke_width=2.1
            ).set_z_index(10)

        blue_box = make_blue_box(box_h_t0)
        blue_div = Line(
            np.array([box_left, div_y, 0]),
            np.array([box_right, div_y, 0]),
            color=BLUE_C,
            stroke_width=2.1
        ).set_z_index(10)
        blue_tri = make_blue_tri(box_bot_t0, y_t0)

        # Маски обрезки сверху и снизу (для плавной прокрутки ситуаций внутри окна)
        mask_h = 2.60
        top_mask = Rectangle(
            width=box_w - 0.04,
            height=mask_h,
            stroke_width=0,
            fill_color=BLACK,
            fill_opacity=1.0
        ).move_to(np.array([box_cx, div_y + mask_h / 2.0 + 0.01, 0])).set_z_index(6)

        bot_mask = Rectangle(
            width=box_w - 0.04,
            height=mask_h,
            stroke_width=0,
            fill_color=BLACK,
            fill_opacity=1.0
        ).move_to(np.array([box_cx, box_bot_t0 - mask_h / 2.0 - 0.01, 0])).set_z_index(6)

        def make_box_header(val_tex, val_col=BLUE_C):
            m = MathTex(r"\gamma = ", val_tex, font_size=20)
            m[0].set_color(WHITE)
            m[1].set_color(val_col)
            m.move_to(np.array([box_cx, hdr_cy, 0]))
            m.set_z_index(8)
            return m

        box_hdr_t0 = make_box_header(r"\varepsilon", BLUE_C)

        self.add(top_mask, bot_mask)

        self.play(
            Write(plan_item_1),
            Write(gram_group),
            FadeIn(lr_bgs_group),
            Create(lr_grid_lines),
            Write(lr_entries_group),
            run_time=1.3
        )
        self.play(
            state_label_mobs[0].animate.set_color(RED),
            Create(blue_box),
            Create(blue_div),
            Create(blue_tri),
            Write(box_hdr_t0),
            Write(t0_situations),
            run_time=1.1
        )
        self.play(state_label_mobs[0].animate.set_color(YELLOW), run_time=0.35)
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 7: Слева — "2) Построить все множества допустимых ситуаций и переходы между ними;"
        #          Справа — подсветка пересечений T_0 с (a, b, S); на (T_0, S) = T_1
        #          подсвечиваются красным ситуации с ·S, треугольник съезжает к T_1,
        #          окно подгоняется по высоте под T_1, затем обратная анимация
        # =====================================================================
        p2_l1 = align_inline_row([
            Text("2)", font_size=17, color=WHITE),
            Text("Построить все множества", font_size=17, color=BLUE_C),
        ], buff=0.07)
        p2_l2 = Text("допустимых ситуаций и", font_size=17, color=BLUE_C)
        p2_l3 = Text("переходы между ними;", font_size=17, color=BLUE_C)
        plan_item_2 = VGroup(p2_l1, p2_l2, p2_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        p2_l2.shift(RIGHT * 0.24)
        p2_l3.shift(RIGHT * 0.24)
        fit_w(plan_item_2, max_left_w)
        plan_item_2.next_to(plan_item_1, DOWN, buff=0.20, aligned_edge=LEFT)

        self.play(Write(plan_item_2), run_time=1.0)
        self.wait(0.4)

        hl_row_hdr = Rectangle(
            width=lr_col_widths[0], height=lr_row_h,
            stroke_width=0, fill_color=LIGHT_HDR_BLUE, fill_opacity=1.0
        ).set_z_index(1.0)
        hl_row_bar = Rectangle(
            width=lr_data_w, height=lr_row_h,
            stroke_width=0, fill_color=DARK_CELL_GREY, fill_opacity=1.0
        ).set_z_index(0.5)
        hl_col_hdr = Rectangle(
            width=lr_col_widths[1], height=lr_row_h,
            stroke_width=0, fill_color=LIGHT_HDR_BLUE, fill_opacity=1.0
        ).set_z_index(1.0)
        hl_col_bar = Rectangle(
            width=lr_col_widths[1], height=8 * lr_row_h,
            stroke_width=0, fill_color=DARK_CELL_GREY, fill_opacity=1.0
        ).set_z_index(0.5)
        hl_inter = Rectangle(
            width=lr_col_widths[1], height=lr_row_h,
            stroke_width=0, fill_color=INTER_CELL_GREY, fill_opacity=1.0
        ).set_z_index(1.0)

        hl_row_hdr.move_to(np.array([lr_col_centers_x[0], lr_row_centers_y[r_t0], 0]))
        hl_row_bar.move_to(np.array([lr_data_cx, lr_row_centers_y[r_t0], 0]))

        self.play(
            FadeIn(hl_row_hdr),
            FadeIn(hl_row_bar),
            state_label_mobs[0].animate.set_color(RED),
            run_time=0.50
        )
        self.wait(0.35)

        readout_pos = np.array([right_cx, tbl_bot - 0.45, 0])

        def make_table_readout(fn_tex, st_tex, arg_tex, arg_col, res_tex, res_col):
            m = MathTex(rf"{fn_tex}(", st_tex, r",\, ", arg_tex, r") = ", res_tex, font_size=21)
            m[0].set_color(WHITE)
            m[1].set_color(YELLOW)
            m[2].set_color(WHITE)
            m[3].set_color(arg_col)
            m[4].set_color(WHITE)
            m[5].set_color(res_col)
            m.move_to(readout_pos)
            return m

        # 1) Пересечения T_0 с символами a и b (в таблице g)
        for col_idx, sym_tex in [(4, "a"), (5, "b")]:
            hl_col_hdr.move_to(np.array([lr_col_centers_x[col_idx], lr_row_centers_y[1], 0]))
            hl_col_bar.move_to(np.array([lr_col_centers_x[col_idx], tbl_top - 6.0 * lr_row_h, 0]))
            hl_inter.move_to(np.array([lr_col_centers_x[col_idx], lr_row_centers_y[r_t0], 0])).set_fill(
                ERROR_CELL_RED, opacity=1.0
            )
            readout_mob = make_table_readout("g", "T_0", sym_tex, BLUE_C, r"\mathrm{error}", RED)

            self.play(
                FadeIn(hl_col_hdr),
                FadeIn(hl_col_bar),
                FadeIn(hl_inter),
                Write(readout_mob),
                run_time=0.50
            )
            self.wait(0.45)
            self.play(
                FadeOut(hl_col_hdr),
                FadeOut(hl_col_bar),
                FadeOut(hl_inter),
                FadeOut(readout_mob),
                run_time=0.35
            )

        # 2) Пересечение T_0 и S -> переход в T_1 (подсветка ситуаций с ·S красным)
        hl_col_hdr.move_to(np.array([lr_col_centers_x[6], lr_row_centers_y[1], 0]))
        hl_col_bar.move_to(np.array([lr_col_centers_x[6], tbl_top - 6.0 * lr_row_h, 0]))
        hl_inter.move_to(np.array([lr_col_centers_x[6], lr_row_centers_y[r_t0], 0])).set_fill(
            INTER_CELL_GREY, opacity=1.0
        )
        readout_s = make_table_readout("g", "T_0", "S", WHITE, "T_1", YELLOW)

        self.play(
            FadeIn(hl_col_hdr),
            FadeIn(hl_col_bar),
            FadeIn(hl_inter),
            Write(readout_s),
            state_label_mobs[1].animate.set_color(RED),
            t0_situations[0].animate.set_color(RED),
            t0_situations[1].animate.set_color(RED),
            t0_situations[2].animate.set_color(RED),
            run_time=0.55
        )
        self.wait(0.45)

        scroll_dy = 1.45
        box_hdr_t1 = make_box_header("S", WHITE)
        t1_situations_in = build_t1_situations().move_to(np.array([box_cx, body_cy_t1, 0]))

        self.play(
            Transform(blue_box, make_blue_box(box_h_t1)),
            Transform(blue_tri, make_blue_tri(box_bot_t1, y_t1)),
            bot_mask.animate.move_to(np.array([box_cx, box_bot_t1 - mask_h / 2.0 - 0.01, 0])),
            ReplacementTransform(box_hdr_t0, box_hdr_t1),
            FadeOut(t0_situations, shift=UP * scroll_dy),
            FadeIn(t1_situations_in, shift=UP * scroll_dy),
            run_time=1.05
        )
        self.wait(1.0)

        # 3) Обратная анимация: возврат окна и треугольника к T_0, \gamma = \varepsilon и ситуаций T_0
        box_hdr_t0_back = make_box_header(r"\varepsilon", BLUE_C)
        t0_situations_back = build_t0_situations().move_to(np.array([box_cx, body_cy_t0, 0]))

        self.play(
            Transform(blue_box, make_blue_box(box_h_t0)),
            Transform(blue_tri, make_blue_tri(box_bot_t0, y_t0)),
            bot_mask.animate.move_to(np.array([box_cx, box_bot_t0 - mask_h / 2.0 - 0.01, 0])),
            ReplacementTransform(box_hdr_t1, box_hdr_t0_back),
            FadeOut(t1_situations_in, shift=DOWN * scroll_dy),
            FadeIn(t0_situations_back, shift=DOWN * scroll_dy),
            FadeOut(hl_col_hdr),
            FadeOut(hl_col_bar),
            FadeOut(hl_inter),
            FadeOut(readout_s),
            state_label_mobs[1].animate.set_color(YELLOW),
            run_time=1.05
        )
        box_hdr_t0 = box_hdr_t0_back
        t0_situations = t0_situations_back

        self.play(
            FadeOut(hl_row_hdr),
            FadeOut(hl_row_bar),
            state_label_mobs[0].animate.set_color(YELLOW),
            run_time=0.40
        )
        self.wait(0.6)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 8: Слева — "3) Для каждого множества допустимых ситуаций прописать
        #                    действия при каждом k-lookahead."
        #          Справа — визуализация действий f на T_0 с красной подсветкой
        #                   порождающих ситуаций в окне
        # =====================================================================
        p3_l1 = align_inline_row([
            Text("3)", font_size=17, color=WHITE),
            Text("Для каждого множества", font_size=17, color=BLUE_C),
        ], buff=0.07)
        p3_l2 = Text("допустимых ситуаций", font_size=17, color=BLUE_C)
        p3_l3 = Text("прописать действия при", font_size=17, color=BLUE_C)
        p3_l4 = align_inline_row([
            Text("каждом", font_size=17, color=BLUE_C),
            MathTex(r"k", font_size=21, color=GREEN),
            Text("-lookahead.", font_size=17, color=BLUE_C),
        ], buff=0.05)
        plan_item_3 = VGroup(p3_l1, p3_l2, p3_l3, p3_l4).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        for ln in (p3_l2, p3_l3, p3_l4):
            ln.shift(RIGHT * 0.24)
        fit_w(plan_item_3, max_left_w)
        plan_item_3.next_to(plan_item_2, DOWN, buff=0.20, aligned_edge=LEFT)

        self.play(Write(plan_item_3), run_time=1.0)
        self.wait(0.4)

        self.play(
            FadeIn(hl_row_hdr),
            FadeIn(hl_row_bar),
            state_label_mobs[0].animate.set_color(RED),
            run_time=0.50
        )
        self.wait(0.35)

        f_demo_specs = [
            (1, "a", "r2", WHITE, INTER_CELL_GREY, [4]),                  # [S -> ·, a]
            (2, "b", r"\mathrm{error}", RED, ERROR_CELL_RED, []),         # нет ситуации
            (3, r"\varepsilon", "r2", WHITE, INTER_CELL_GREY, [3]),       # [S -> ·, \varepsilon]
        ]

        prev_readout = None
        for col_idx, la_tex, res_tex, res_col, inter_col, sit_indices in f_demo_specs:
            hl_col_hdr.move_to(np.array([lr_col_centers_x[col_idx], lr_row_centers_y[1], 0]))
            hl_col_bar.move_to(np.array([lr_col_centers_x[col_idx], tbl_top - 6.0 * lr_row_h, 0]))
            hl_inter.move_to(np.array([lr_col_centers_x[col_idx], lr_row_centers_y[r_t0], 0])).set_fill(
                inter_col, opacity=1.0
            )
            readout_mob = make_table_readout("f", "T_0", la_tex, GREEN, res_tex, res_col)

            anims_in = [
                FadeIn(hl_col_hdr),
                FadeIn(hl_col_bar),
                FadeIn(hl_inter),
                Write(readout_mob),
            ]
            if prev_readout is not None:
                anims_in.append(FadeOut(prev_readout))

            saved_cols = []
            for idx_sit in sit_indices:
                sit_mob = t0_situations[idx_sit]
                saved_cols.append((sit_mob, [sub.get_color() for sub in sit_mob]))
                anims_in.append(sit_mob.animate.set_color(RED))

            self.play(*anims_in, run_time=0.55)
            self.wait(0.65)

            anims_out = [
                FadeOut(hl_col_hdr),
                FadeOut(hl_col_bar),
                FadeOut(hl_inter),
            ]
            for sit_mob, orig_cols in saved_cols:
                for sub, col in zip(sit_mob, orig_cols):
                    anims_out.append(sub.animate.set_color(col))

            self.play(*anims_out, run_time=0.38)
            prev_readout = readout_mob

        self.play(
            FadeOut(hl_row_hdr),
            FadeOut(hl_row_bar),
            FadeOut(prev_readout),
            state_label_mobs[0].animate.set_color(YELLOW),
            run_time=0.45
        )
        self.wait(0.6)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 9: "Приступим!"
        # =====================================================================
        lets_start = Text("Приступим!", font_size=23, color=WHITE)
        lets_start.next_to(plan_item_3, DOWN, buff=0.28, aligned_edge=LEFT)
        self.play(Write(lets_start), run_time=0.8)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 10: Всё кроме "ФЯиТ" исчезает
        # =====================================================================
        self.remove(top_mask, bot_mask)
        self.play(
            FadeOut(top_header),
            FadeOut(plan_intro),
            FadeOut(plan_item_1),
            FadeOut(plan_item_2),
            FadeOut(plan_item_3),
            FadeOut(lets_start),
            FadeOut(gram_group),
            FadeOut(lr_bgs_group),
            FadeOut(lr_grid_lines),
            FadeOut(lr_entries_group),
            FadeOut(blue_box),
            FadeOut(blue_div),
            FadeOut(blue_tri),
            FadeOut(box_hdr_t0),
            FadeOut(t0_situations),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 11: Сверху "Множество допустимых ситуаций"
        # =====================================================================
        max_full_w = 12.2
        top_hdr_11 = Text("Множество допустимых ситуаций", font_size=28, color=BLUE_C)
        top_hdr_11.move_to(np.array([-6.0, 3.36, 0]), aligned_edge=LEFT)

        self.play(Write(top_hdr_11), run_time=0.9)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 12: Постановка задачи — Вход и Выход Алгоритма 5.8 (Ахо — Ульман)
        # =====================================================================
        s12_l1 = align_inline_row([
            Text("Наша задача — по КС-грамматике", font_size=16, color=BLUE_C),
            MathTex(r"G = (N, \Sigma, P, S)", font_size=19, color=WHITE),
            Text("и активному префиксу", font_size=16, color=BLUE_C),
            MathTex(r"\gamma \in (N \cup \Sigma)^*", font_size=19, color=WHITE),
        ], buff=0.07)
        s12_l2 = align_inline_row([
            Text("определить множество всех допустимых для", font_size=16, color=BLUE_C),
            MathTex(r"\gamma", font_size=19, color=WHITE),
            Text("ситуаций", font_size=16, color=BLUE_C),
            MathTex(r"V_k^G(\gamma)", font_size=19, color=WHITE),
            Text("(кратко", font_size=16, color=BLUE_C),
            MathTex(r"V_k(\gamma)", font_size=19, color=WHITE),
            Text(").", font_size=16, color=BLUE_C),
        ], buff=0.07)
        s12_task = VGroup(s12_l1, s12_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        fit_w(s12_task, max_full_w)
        s12_task.next_to(top_hdr_11, DOWN, buff=0.12, aligned_edge=LEFT)

        self.play(Write(s12_task), run_time=1.1)
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 13: "Начнём с \gamma = \varepsilon"
        # =====================================================================
        s13_start = align_inline_row([
            Text("Начнём с", font_size=17, color=WHITE),
            MathTex(r"\gamma = \varepsilon", font_size=20, color=BLUE_C),
            Text("— построим", font_size=17, color=WHITE),
            MathTex(r"V_k(\varepsilon).", font_size=20, color=BLUE_C),
        ], buff=0.08)
        s13_start.next_to(s12_task, DOWN, buff=0.12, aligned_edge=LEFT)

        self.play(Write(s13_start), run_time=0.9)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # Геометрия двухколоночной раскладки для Алгоритма 5.8 (Слайды 14–20)
        # Слева — постепенная сборка пунктов Алгоритма 5.8 (нотация Ахо — Ульмана);
        # Справа — визуализация каждого шага при помощи деревьев правого вывода
        # =====================================================================
        alg_max_w = 6.35
        alg_indent = 0.22
        tree_cx = 3.60
        tree_max_w = 5.60

        # =====================================================================
        # СЛАЙД 14: Шаг (1)(а) Алгоритма 5.8 — база V_k(\varepsilon) и дерево S => \cdot \alpha
        # =====================================================================
        alg1_hdr = align_inline_row([
            Text("(1)", font_size=15, color=BLUE_C),
            Text("Построим", font_size=15, color=BLUE_C),
            MathTex(r"V_k(\varepsilon)", font_size=17, color=WHITE),
            Text("так:", font_size=15, color=BLUE_C),
        ], buff=0.07)
        alg1_hdr.next_to(s13_start, DOWN, buff=0.14, aligned_edge=LEFT)

        alg1_a_l1 = align_inline_row([
            Text("(а)", font_size=13, color=BLUE_C),
            Text("Если", font_size=13, color=WHITE),
            MathTex(r"S \rightarrow \alpha \in P,", font_size=16, color=BLUE_C),
            Text("включить", font_size=13, color=WHITE),
            make_lr_item("S", "", r"\alpha", r"\varepsilon", font_size=16),
            Text("в", font_size=13, color=WHITE),
            MathTex(r"V_k(\varepsilon).", font_size=16, color=WHITE),
        ], buff=0.06)
        alg1_a = VGroup(alg1_a_l1)
        fit_w(alg1_a, alg_max_w - alg_indent)
        alg1_a.next_to(alg1_hdr, DOWN, buff=0.07, aligned_edge=LEFT)
        alg1_a.shift(RIGHT * alg_indent)

        # Дерево 14: S => \cdot \alpha (хвост w = \varepsilon)
        t14_yS = 1.40
        t14_yB = 0.42
        t14_S = MathTex("S", font_size=24, color=YELLOW).move_to(np.array([tree_cx, t14_yS, 0]))
        t14_dot = MathTex(r"\cdot", font_size=34, color=RED).move_to(np.array([tree_cx - 0.24, t14_yB - 0.02, 0]))
        t14_alpha = MathTex(r"\alpha", font_size=23, color=RED).move_to(np.array([tree_cx + 0.12, t14_yB, 0]))
        t14_tri, t14_lbl = build_labeled_triangle(
            tree_cx, t14_yS - 0.14, t14_yB + 0.15, tree_cx - 0.48, tree_cx + 0.48, label_str="r", color=RED
        )
        t14_lbl.set_color(RED)

        t14_br_y = t14_yB - 0.22
        t14_box_g = build_half_box(tree_cx - 1.15, tree_cx - 0.36, t14_br_y, 0.11, BLUE_C)
        t14_lbl_g = MathTex(r"\gamma = \varepsilon", font_size=16, color=BLUE_C).next_to(t14_box_g, DOWN, buff=0.06)
        t14_box_w = build_half_box(tree_cx + 0.45, tree_cx + 1.25, t14_br_y, 0.11, GREEN)
        t14_lbl_w = MathTex(r"w = \varepsilon", font_size=16, color=GREEN).next_to(t14_box_w, DOWN, buff=0.06)
        t14_lbl_w.shift(UP * (get_baseline_y(t14_lbl_g) - get_baseline_y(t14_lbl_w)))

        t14_deriv = align_inline_row([
            Text("Вывод:", font_size=15, color=BLUE_C),
            MathTex(r"S \vdash_r \alpha = \varepsilon \cdot \alpha \cdot \varepsilon", font_size=18, color=WHITE),
        ], buff=0.08).move_to(np.array([tree_cx, -0.58, 0]))

        t14_res = align_inline_row([
            MathTex(r"\Longrightarrow", font_size=18, color=BLUE_C),
            make_lr_item("S", "", r"\alpha", r"\varepsilon", font_size=19),
            MathTex(r"\in V_k(\varepsilon)", font_size=19, color=WHITE),
        ], buff=0.08).move_to(np.array([tree_cx, -1.04, 0]))

        tree14_group = VGroup(
            t14_S, t14_tri, t14_lbl, t14_dot, t14_alpha,
            t14_box_g, t14_lbl_g, t14_box_w, t14_lbl_w,
            t14_deriv, t14_res
        )

        self.play(
            Write(alg1_hdr),
            Write(alg1_a),
            run_time=1.0
        )
        self.play(
            Write(t14_S),
            Create(t14_tri), Write(t14_lbl),
            Write(t14_dot), Write(t14_alpha),
            Create(t14_box_g), Write(t14_lbl_g),
            Create(t14_box_w), Write(t14_lbl_w),
            Write(t14_deriv),
            Write(t14_res),
            run_time=1.2
        )
        self.play(
            t14_tri.animate.set_stroke(color=BLUE_C),
            t14_lbl.animate.set_color(WHITE),
            t14_alpha.animate.set_color(WHITE),
            run_time=0.45
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 15: Шаг (1)(б) — пополнение V_k(\varepsilon) и рост поддерева B -> \beta
        # =====================================================================
        alg1_b_l1 = align_inline_row([
            Text("(б)", font_size=13, color=BLUE_C),
            Text("Если ситуация", font_size=13, color=WHITE),
            make_lr_item("A", "", r"B\alpha", "u", font_size=16),
            Text("уже включена в", font_size=13, color=WHITE),
            MathTex(r"V_k(\varepsilon)", font_size=16, color=WHITE),
        ], buff=0.05)
        alg1_b_l2 = align_inline_row([
            Text("и", font_size=13, color=WHITE),
            MathTex(r"B \rightarrow \beta \in P,", font_size=16, color=BLUE_C),
            Text("то для каждой цепочки", font_size=13, color=WHITE),
            MathTex(r"x \in \mathrm{FIRST}_k(\alpha u)", font_size=16, color=GREEN),
        ], buff=0.05)
        alg1_b_l3 = align_inline_row([
            Text("включить", font_size=13, color=WHITE),
            make_lr_item("B", "", r"\beta", "x", font_size=16),
            Text("в", font_size=13, color=WHITE),
            MathTex(r"V_k(\varepsilon)", font_size=16, color=WHITE),
            Text("(если её там ещё нет).", font_size=13, color=WHITE),
        ], buff=0.05)
        alg1_b = VGroup(alg1_b_l1, alg1_b_l2, alg1_b_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        alg1_b_l2.shift(RIGHT * 0.24)
        alg1_b_l3.shift(RIGHT * 0.24)
        fit_w(alg1_b, alg_max_w - alg_indent)
        alg1_b.next_to(alg1_a, DOWN, buff=0.08, aligned_edge=LEFT)

        # Дерево 15 (часть 1): S =>* A w => \cdot B \alpha u...
        t15_y0 = 1.65
        t15_y1 = 0.92
        t15_y2 = 0.14
        t15_y3 = -0.66

        t15_S = MathTex("S", font_size=22, color=YELLOW).move_to(np.array([tree_cx, t15_y0, 0]))
        t15_A = MathTex("A", font_size=22, color=WHITE).move_to(np.array([tree_cx - 0.65, t15_y1, 0]))
        t15_w = MathTex("w", font_size=21, color=GREEN).move_to(np.array([tree_cx + 1.05, t15_y1, 0]))
        t15_w.shift(UP * (get_baseline_y(t15_A) - get_baseline_y(t15_w)))
        t15_tri0, t15_lbl0 = build_labeled_triangle(
            tree_cx, t15_y0 - 0.13, t15_y1 + 0.14, tree_cx - 0.85, tree_cx + 1.22, label_str="r"
        )

        t15_dot1 = MathTex(r"\cdot", font_size=30, color=RED).move_to(np.array([tree_cx - 1.28, t15_y2 - 0.02, 0]))
        t15_B = MathTex("B", font_size=21, color=WHITE).move_to(np.array([tree_cx - 0.96, t15_y2, 0]))
        t15_alpha = MathTex(r"\alpha", font_size=21, color=WHITE).move_to(np.array([tree_cx - 0.22, t15_y2, 0]))
        t15_u = MathTex(r"u", r"\,\dots", font_size=20)
        t15_u[0].set_color(GREEN)
        t15_u[1].set_color(BLUE_C).set_opacity(0.45)
        t15_u.move_to(np.array([tree_cx + 1.05, t15_y2, 0]))
        t15_alpha.shift(UP * (get_baseline_y(t15_B) - get_baseline_y(t15_alpha)))
        t15_u.shift(UP * (get_baseline_y(t15_B) - get_baseline_y(t15_u[0])))

        t15_tri1, t15_lbl1 = build_labeled_triangle(
            tree_cx - 0.65, t15_y1 - 0.13, t15_y2 + 0.14, tree_cx - 1.16, tree_cx - 0.04, label_str="r"
        )
        t15_ln_w = Line(
            np.array([tree_cx + 1.05, t15_y1 - 0.13, 0]),
            np.array([tree_cx + 1.05, t15_y2 + 0.14, 0]),
            color=WHITE, stroke_width=1.6, stroke_opacity=0.45
        )
        t15_sit_old = align_inline_row([
            Text("В", font_size=14, color=BLUE_C),
            MathTex(r"V_k(\varepsilon):", font_size=17, color=WHITE),
            make_lr_item("A", "", r"B\alpha", "u", font_size=17),
        ], buff=0.07).move_to(np.array([tree_cx, -1.78, 0]))

        # Дерево 15 (часть 2): раскрытие B -> \beta и появление x \in FIRST_k(\alpha u)
        t15_dot2 = MathTex(r"\cdot", font_size=30, color=RED).move_to(np.array([tree_cx - 1.32, t15_y3 - 0.02, 0]))
        t15_beta = MathTex(r"\beta", font_size=21, color=RED).move_to(np.array([tree_cx - 0.96, t15_y3, 0]))
        t15_alpha2 = MathTex(r"\alpha", font_size=21, color=WHITE).move_to(np.array([tree_cx - 0.22, t15_y3, 0]))
        t15_u2 = MathTex(r"u", r"\,\dots", font_size=20)
        t15_u2[0].set_color(GREEN)
        t15_u2[1].set_color(BLUE_C).set_opacity(0.45)
        t15_u2.move_to(np.array([tree_cx + 1.05, t15_y3, 0]))
        t15_alpha2.shift(UP * (get_baseline_y(t15_beta) - get_baseline_y(t15_alpha2)))
        t15_u2.shift(UP * (get_baseline_y(t15_beta) - get_baseline_y(t15_u2[0])))

        t15_tri2, t15_lbl2 = build_labeled_triangle(
            tree_cx - 0.96, t15_y2 - 0.13, t15_y3 + 0.14, tree_cx - 1.24, tree_cx - 0.68, label_str="r", color=RED
        )
        t15_lbl2.set_color(RED)
        t15_ln_a = Line(
            np.array([tree_cx - 0.22, t15_y2 - 0.13, 0]),
            np.array([tree_cx - 0.22, t15_y3 + 0.14, 0]),
            color=WHITE, stroke_width=1.6, stroke_opacity=0.45
        )
        t15_ln_u = Line(
            np.array([tree_cx + 1.05, t15_y2 - 0.13, 0]),
            np.array([tree_cx + 1.05, t15_y3 + 0.14, 0]),
            color=WHITE, stroke_width=1.6, stroke_opacity=0.45
        )

        t15_br_y = t15_y3 - 0.20
        t15_box_x = build_half_box(
            t15_alpha2.get_left()[0] - 0.06, t15_u2.get_right()[0] + 0.04, t15_br_y, 0.11, GREEN
        )
        t15_lbl_x = MathTex(r"x \in \mathrm{FIRST}_k(\alpha u)", font_size=16, color=GREEN).next_to(
            t15_box_x, DOWN, buff=0.06
        )

        t15_sit_new = align_inline_row([
            Text("Включаем:", font_size=14, color=BLUE_C),
            make_lr_item("B", "", r"\beta", "x", font_size=18),
            MathTex(r"\in V_k(\varepsilon)", font_size=17, color=WHITE),
        ], buff=0.07).move_to(np.array([tree_cx, -2.22, 0]))

        self.play(
            FadeOut(tree14_group),
            Write(alg1_b),
            run_time=1.0
        )
        self.play(
            Write(t15_S), Create(t15_tri0), Write(t15_lbl0),
            Write(t15_A), Write(t15_w),
            Create(t15_tri1), Write(t15_lbl1), Create(t15_ln_w),
            Write(t15_dot1), Write(t15_B), Write(t15_alpha), Write(t15_u),
            Write(t15_sit_old),
            run_time=1.1
        )
        self.wait(0.4)
        self.play(
            t15_B.animate.set_color(RED),
            Create(t15_tri2), Write(t15_lbl2),
            Create(t15_ln_a), Create(t15_ln_u),
            Write(t15_dot2), Write(t15_beta), Write(t15_alpha2), Write(t15_u2),
            Create(t15_box_x), Write(t15_lbl_x),
            Write(t15_sit_new),
            run_time=1.2
        )
        self.play(
            t15_B.animate.set_color(WHITE),
            t15_beta.animate.set_color(WHITE),
            t15_tri2.animate.set_stroke(color=BLUE_C),
            t15_lbl2.animate.set_color(WHITE),
            run_time=0.45
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 16: Шаг (1)(в) — повторение шага (б) до насыщения (спуск по левому краю)
        # =====================================================================
        alg1_c_l1 = align_inline_row([
            Text("(в)", font_size=13, color=BLUE_C),
            Text("Повторять шаг (б) до тех пор, пока в", font_size=13, color=WHITE),
            MathTex(r"V_k(\varepsilon)", font_size=16, color=WHITE),
        ], buff=0.05)
        alg1_c_l2 = Text(
            "нельзя будет включить новую ситуацию.",
            font_size=13,
            color=WHITE
        )
        alg1_c = VGroup(alg1_c_l1, alg1_c_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        alg1_c_l2.shift(RIGHT * 0.24)
        fit_w(alg1_c, alg_max_w - alg_indent)
        alg1_c.next_to(alg1_b, DOWN, buff=0.07, aligned_edge=LEFT)

        # Дальнейший спуск из \beta (если \beta начинается с нетерминала):
        # сначала красный импульс (возврат к (б)), затем спокойный BLUE_C
        t16_y4 = -1.32
        t16_tri3, t16_lbl3 = build_labeled_triangle(
            tree_cx - 0.96, t15_y3 - 0.13, t16_y4 + 0.13, tree_cx - 1.22, tree_cx - 0.70, label_str="r", color=RED
        )
        t16_lbl3.set_color(RED)
        t16_dots = MathTex(r"\vdots", font_size=20, color=RED).move_to(np.array([tree_cx - 0.96, t16_y4 - 0.04, 0]))

        t16_note = align_inline_row([
            Text("Множество всех", font_size=14, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=16, color=WHITE),
            Text("-ситуаций конечно", font_size=14, color=BLUE_C),
            MathTex(r"\Rightarrow", font_size=16, color=BLUE_C),
            Text("шаг завершится.", font_size=14, color=BLUE_C),
        ], buff=0.06)
        t16_note[1][1].set_color(GREEN)
        fit_w(t16_note, tree_max_w)
        t16_note.move_to(np.array([tree_cx, -2.68, 0]))

        tree15_all = VGroup(
            t15_S, t15_tri0, t15_lbl0, t15_A, t15_w,
            t15_tri1, t15_lbl1, t15_ln_w, t15_dot1, t15_B, t15_alpha, t15_u,
            t15_tri2, t15_lbl2, t15_ln_a, t15_ln_u, t15_dot2, t15_beta, t15_alpha2, t15_u2,
            t15_box_x, t15_lbl_x, t15_sit_old, t15_sit_new,
            t16_tri3, t16_lbl3, t16_dots, t16_note
        )

        self.play(
            Write(alg1_c),
            alg1_b_l1[0].animate.set_color(RED),
            Create(t16_tri3), Write(t16_lbl3), Write(t16_dots),
            Write(t16_note),
            run_time=1.05
        )
        self.play(
            alg1_b_l1[0].animate.set_color(BLUE_C),
            t16_tri3.animate.set_stroke(color=BLUE_C, opacity=0.70),
            t16_lbl3.animate.set_color(WHITE).set_opacity(0.70),
            t16_dots.animate.set_color(BLUE_C).set_opacity(0.70),
            run_time=0.45
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 17: Метод Алгоритма 5.8 для \gamma = X_1 X_2 ... X_n:
        #           V_k(\varepsilon), V_k(X_1), ..., V_k(X_1 X_2 ... X_n)
        #           и заголовок шага (2)
        # =====================================================================
        s17_method = align_inline_row([
            Text("Метод:", font_size=15, color=BLUE_C),
            Text("для", font_size=15, color=WHITE),
            MathTex(r"\gamma = X_1 X_2 \dots X_n", font_size=18, color=WHITE),
            Text("построим", font_size=15, color=WHITE),
            MathTex(r"V_k(\varepsilon),\ V_k(X_1),\ V_k(X_1 X_2),\ \dots,\ V_k(X_1 X_2 \dots X_n).", font_size=18, color=BLUE_C),
        ], buff=0.07)
        fit_w(s17_method, max_full_w)
        s17_method.move_to(s13_start.get_left(), aligned_edge=LEFT)

        alg2_hdr_l1 = align_inline_row([
            Text("(2)", font_size=14, color=BLUE_C),
            Text("Допустим, что уже построено", font_size=14, color=BLUE_C),
            MathTex(r"V_k(X_1 X_2 \dots X_{i-1})", font_size=16, color=WHITE),
            Text("для", font_size=14, color=BLUE_C),
            MathTex(r"i \leq n.", font_size=16, color=WHITE),
        ], buff=0.06)
        alg2_hdr_l2 = align_inline_row([
            Text("Построим", font_size=14, color=BLUE_C),
            MathTex(r"V_k(X_1 X_2 \dots X_i):", font_size=16, color=WHITE),
        ], buff=0.06)
        alg2_hdr = VGroup(alg2_hdr_l1, alg2_hdr_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        alg2_hdr_l2.shift(RIGHT * 0.26)
        fit_w(alg2_hdr, alg_max_w)
        alg2_hdr.next_to(alg1_c, DOWN, buff=0.14, aligned_edge=LEFT)
        alg2_hdr.align_to(alg1_hdr, LEFT)

        # Визуальная цепочка переходов в верхней части правой колонки (без жёлтых рамок)
        def make_chain_box(tex_s, border_col=BLUE_C, txt_col=WHITE):
            t = MathTex(tex_s, font_size=16, color=txt_col)
            r = SurroundingRectangle(t, color=border_col, buff=0.10, stroke_width=1.8)
            return VGroup(r, t)

        ch_b0 = make_chain_box(r"V_k(\varepsilon)", border_col=BLUE_C, txt_col=WHITE)
        ch_dots = MathTex(r"\dots", font_size=18, color=BLUE_C)
        ch_bm1 = make_chain_box(r"V_k(X_1 \dots X_{i-1})", border_col=BLUE_C, txt_col=WHITE)
        ch_bi = make_chain_box(r"V_k(X_1 \dots X_i)", border_col=RED, txt_col=RED)

        ch_arr1 = Arrow(ORIGIN, RIGHT * 0.45, color=BLUE_C, stroke_width=1.8, tip_length=0.12, buff=0.05)
        ch_arr2 = Arrow(ORIGIN, RIGHT * 0.45, color=BLUE_C, stroke_width=1.8, tip_length=0.12, buff=0.05)
        ch_arr3 = Arrow(ORIGIN, RIGHT * 0.65, color=RED, stroke_width=2.2, tip_length=0.14, buff=0.05)

        chain_row = VGroup(ch_b0, ch_arr1, ch_dots, ch_arr2, ch_bm1, ch_arr3, ch_bi).arrange(
            RIGHT, buff=0.08
        )
        fit_w(chain_row, tree_max_w)
        chain_row.move_to(np.array([tree_cx, 1.48, 0]))

        ch_lbl_xi = MathTex(r"X_i", font_size=17, color=RED).next_to(ch_arr3, UP, buff=0.05)
        chain17_group = VGroup(chain_row, ch_lbl_xi)

        self.play(
            FadeOut(tree15_all),
            ReplacementTransform(s13_start, s17_method),
            Write(alg2_hdr),
            FadeIn(chain17_group),
            run_time=1.2
        )
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 18: Шаг (2)(а) — сдвиг точки через X_i (визуализация на дереве)
        # =====================================================================
        alg2_a_l1 = align_inline_row([
            Text("(а)", font_size=13, color=BLUE_C),
            Text("Если", font_size=13, color=WHITE),
            make_lr_item("A", r"\alpha", r"X_i\beta", "u", font_size=16),
            MathTex(r"\in V_k(X_1 \dots X_{i-1}),", font_size=16, color=WHITE),
        ], buff=0.05)
        alg2_a_l2 = align_inline_row([
            Text("включить", font_size=13, color=WHITE),
            make_lr_item("A", r"\alpha X_i", r"\beta", "u", font_size=16),
            Text("в", font_size=13, color=WHITE),
            MathTex(r"V_k(X_1 \dots X_i).", font_size=16, color=WHITE),
        ], buff=0.05)
        alg2_a = VGroup(alg2_a_l1, alg2_a_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        alg2_a_l2.shift(RIGHT * 0.24)
        fit_w(alg2_a, alg_max_w - alg_indent)
        alg2_a.next_to(alg2_hdr, DOWN, buff=0.07, aligned_edge=LEFT)
        alg2_a.shift(RIGHT * alg_indent)

        # Дерево 18 под цепочкой: S =>* \eta A w => \eta \alpha \cdot X_i \beta u...
        t18_y0 = 0.72
        t18_y1 = -0.02
        t18_y2 = -0.82

        t18_S = MathTex("S", font_size=22, color=YELLOW).move_to(np.array([tree_cx, t18_y0, 0]))
        t18_eta = MathTex(r"\eta", font_size=20, color=BLUE_C).move_to(np.array([tree_cx - 1.25, t18_y1, 0]))
        t18_A = MathTex("A", font_size=21, color=WHITE).move_to(np.array([tree_cx, t18_y1, 0]))
        t18_w = MathTex("w", font_size=20, color=GREEN).move_to(np.array([tree_cx + 1.35, t18_y1, 0]))
        ref18_1 = get_baseline_y(t18_A)
        t18_eta.shift(UP * (ref18_1 - get_baseline_y(t18_eta)))
        t18_w.shift(UP * (ref18_1 - get_baseline_y(t18_w)))

        t18_tri0, t18_lbl0 = build_labeled_triangle(
            tree_cx, t18_y0 - 0.13, t18_y1 + 0.14, tree_cx - 1.45, tree_cx + 1.52, label_str="r"
        )

        t18_eta2 = MathTex(r"\eta", font_size=20, color=BLUE_C).move_to(np.array([tree_cx - 1.55, t18_y2, 0]))
        t18_al = MathTex(r"\alpha", font_size=20, color=BLUE_C).move_to(np.array([tree_cx - 0.85, t18_y2, 0]))
        t18_dot = MathTex(r"\cdot", font_size=30, color=RED).move_to(np.array([tree_cx - 0.44, t18_y2 - 0.02, 0]))
        t18_Xi = MathTex(r"X_i", font_size=20, color=WHITE).move_to(np.array([tree_cx - 0.02, t18_y2, 0]))
        t18_be = MathTex(r"\beta", font_size=20, color=WHITE).move_to(np.array([tree_cx + 0.68, t18_y2, 0]))
        t18_u = MathTex(r"u", r"\,\dots", font_size=19)
        t18_u[0].set_color(GREEN)
        t18_u[1].set_color(BLUE_C).set_opacity(0.45)
        t18_u.move_to(np.array([tree_cx + 1.58, t18_y2, 0]))

        ref18_2 = get_baseline_y(t18_al)
        for m_al in (t18_eta2, t18_Xi, t18_be):
            m_al.shift(UP * (ref18_2 - get_baseline_y(m_al)))
        t18_u.shift(UP * (ref18_2 - get_baseline_y(t18_u[0])))

        t18_tri1, t18_lbl1 = build_labeled_triangle(
            tree_cx, t18_y1 - 0.13, t18_y2 + 0.14,
            t18_al.get_left()[0] - 0.06, t18_be.get_right()[0] + 0.06, label_str="r"
        )
        t18_ln_eta = Line(
            np.array([tree_cx - 1.25, t18_y1 - 0.13, 0]),
            np.array([tree_cx - 1.55, t18_y2 + 0.14, 0]),
            color=WHITE, stroke_width=1.6, stroke_opacity=0.45
        )
        t18_ln_w = Line(
            np.array([tree_cx + 1.35, t18_y1 - 0.13, 0]),
            np.array([tree_cx + 1.58, t18_y2 + 0.14, 0]),
            color=WHITE, stroke_width=1.6, stroke_opacity=0.45
        )

        t18_br_y = t18_y2 - 0.20
        t18_box_g = build_half_box(
            t18_eta2.get_left()[0] - 0.06, t18_al.get_right()[0] + 0.06, t18_br_y, 0.11, BLUE_C
        )
        t18_lbl_g = MathTex(r"X_1 \dots X_{i-1}", font_size=16, color=BLUE_C).next_to(t18_box_g, DOWN, buff=0.06)

        t18_sit_before = align_inline_row([
            make_lr_item("A", r"\alpha", r"X_i\beta", "u", font_size=18),
            MathTex(r"\in V_k(X_1 \dots X_{i-1})", font_size=18, color=WHITE),
        ], buff=0.07).move_to(np.array([tree_cx, -2.18, 0]))

        self.play(Write(alg2_a), run_time=1.0)
        self.play(
            Write(t18_S), Create(t18_tri0), Write(t18_lbl0),
            Write(t18_eta), Write(t18_A), Write(t18_w),
            Create(t18_tri1), Write(t18_lbl1), Create(t18_ln_eta), Create(t18_ln_w),
            Write(t18_eta2), Write(t18_al), Write(t18_dot), Write(t18_Xi), Write(t18_be), Write(t18_u),
            Create(t18_box_g), Write(t18_lbl_g),
            Write(t18_sit_before),
            run_time=1.2
        )
        self.wait(0.5)

        # Красная вспышка X_i, сдвиг точки через X_i и расширение активного префикса до X_1 ... X_i
        self.play(t18_Xi.animate.set_color(RED), run_time=0.35)

        t18_box_g_after = build_half_box(
            t18_eta2.get_left()[0] - 0.06, t18_Xi.get_right()[0] + 0.06, t18_br_y, 0.11, BLUE_C
        )
        t18_lbl_g_after = MathTex(r"X_1 \dots X_i", font_size=16, color=BLUE_C).next_to(
            t18_box_g_after, DOWN, buff=0.06
        )
        t18_sit_after = align_inline_row([
            make_lr_item("A", r"\alpha X_i", r"\beta", "u", font_size=18),
            MathTex(r"\in V_k(X_1 \dots X_i)", font_size=18, color=WHITE),
        ], buff=0.07).move_to(np.array([tree_cx, -2.18, 0]))

        self.play(
            t18_dot.animate.set_x(tree_cx + 0.34),
            t18_Xi.animate.set_color(BLUE_C),
            Transform(t18_box_g, t18_box_g_after),
            ReplacementTransform(t18_lbl_g, t18_lbl_g_after),
            ReplacementTransform(t18_sit_before, t18_sit_after),
            run_time=1.05
        )
        self.wait(1.0)

        tree18_all = VGroup(
            t18_S, t18_tri0, t18_lbl0, t18_eta, t18_A, t18_w,
            t18_tri1, t18_lbl1, t18_ln_eta, t18_ln_w,
            t18_eta2, t18_al, t18_dot, t18_Xi, t18_be, t18_u,
            t18_box_g, t18_lbl_g_after, t18_sit_after
        )
        self.next_slide()

        # =====================================================================
        # СЛАЙД 19: Шаги (2)(б) и (2)(в) — пополнение V_k(X_1 ... X_i)
        #           и рост поддерева B -> \cdot \delta справа от X_1 ... X_i
        # =====================================================================
        alg2_b_l1 = align_inline_row([
            Text("(б)", font_size=13, color=BLUE_C),
            Text("Если", font_size=13, color=WHITE),
            make_lr_item("A", r"\alpha", r"B\beta", "u", font_size=16),
            Text("уже включена в", font_size=13, color=WHITE),
            MathTex(r"V_k(X_1 \dots X_i)", font_size=15, color=WHITE),
        ], buff=0.05)
        alg2_b_l2 = align_inline_row([
            Text("и", font_size=13, color=WHITE),
            MathTex(r"B \rightarrow \delta \in P,", font_size=16, color=BLUE_C),
            Text("включить", font_size=13, color=WHITE),
            make_lr_item("B", "", r"\delta", "x", font_size=16),
        ], buff=0.05)
        alg2_b_l3 = align_inline_row([
            Text("для всех", font_size=13, color=WHITE),
            MathTex(r"x \in \mathrm{FIRST}_k(\beta u)", font_size=16, color=GREEN),
            Text("(если её там ещё нет).", font_size=13, color=WHITE),
        ], buff=0.05)
        alg2_b = VGroup(alg2_b_l1, alg2_b_l2, alg2_b_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        alg2_b_l2.shift(RIGHT * 0.24)
        alg2_b_l3.shift(RIGHT * 0.24)
        fit_w(alg2_b, alg_max_w - alg_indent)
        alg2_b.next_to(alg2_a, DOWN, buff=0.07, aligned_edge=LEFT)

        alg2_c_l1 = align_inline_row([
            Text("(в)", font_size=13, color=BLUE_C),
            Text("Повторять шаг (б) до тех пор, пока в", font_size=13, color=WHITE),
            MathTex(r"V_k(X_1 \dots X_i)", font_size=15, color=WHITE),
        ], buff=0.05)
        alg2_c_l2 = Text(
            "нельзя будет включить новую ситуацию.",
            font_size=13,
            color=WHITE
        )
        alg2_c = VGroup(alg2_c_l1, alg2_c_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        alg2_c_l2.shift(RIGHT * 0.24)
        fit_w(alg2_c, alg_max_w - alg_indent)
        alg2_c.next_to(alg2_b, DOWN, buff=0.06, aligned_edge=LEFT)

        # Дерево 19: S =>* \eta A w => \eta \alpha \cdot B \beta u... => \eta \alpha (\cdot \delta) \beta u...
        t19_y0 = 0.78
        t19_y1 = 0.14
        t19_y2 = -0.54
        t19_y3 = -1.24

        t19_S = MathTex("S", font_size=21, color=YELLOW).move_to(np.array([tree_cx, t19_y0, 0]))
        t19_eta = MathTex(r"\eta", font_size=19, color=BLUE_C).move_to(np.array([tree_cx - 1.30, t19_y1, 0]))
        t19_A = MathTex("A", font_size=20, color=WHITE).move_to(np.array([tree_cx - 0.08, t19_y1, 0]))
        t19_w = MathTex("w", font_size=19, color=GREEN).move_to(np.array([tree_cx + 1.35, t19_y1, 0]))
        ref19_1 = get_baseline_y(t19_A)
        t19_eta.shift(UP * (ref19_1 - get_baseline_y(t19_eta)))
        t19_w.shift(UP * (ref19_1 - get_baseline_y(t19_w)))

        t19_tri0, t19_lbl0 = build_labeled_triangle(
            tree_cx, t19_y0 - 0.12, t19_y1 + 0.13, tree_cx - 1.48, tree_cx + 1.52, label_str="r"
        )

        t19_eta2 = MathTex(r"\eta", font_size=19, color=BLUE_C).move_to(np.array([tree_cx - 1.58, t19_y2, 0]))
        t19_al = MathTex(r"\alpha", font_size=19, color=BLUE_C).move_to(np.array([tree_cx - 0.92, t19_y2, 0]))
        t19_dot1 = MathTex(r"\cdot", font_size=28, color=RED).move_to(np.array([tree_cx - 0.52, t19_y2 - 0.02, 0]))
        t19_B = MathTex("B", font_size=19, color=WHITE).move_to(np.array([tree_cx - 0.16, t19_y2, 0]))
        t19_be = MathTex(r"\beta", font_size=19, color=WHITE).move_to(np.array([tree_cx + 0.52, t19_y2, 0]))
        t19_u = MathTex(r"u", r"\,\dots", font_size=18)
        t19_u[0].set_color(GREEN)
        t19_u[1].set_color(BLUE_C).set_opacity(0.45)
        t19_u.move_to(np.array([tree_cx + 1.52, t19_y2, 0]))

        ref19_2 = get_baseline_y(t19_al)
        for m_al in (t19_eta2, t19_B, t19_be):
            m_al.shift(UP * (ref19_2 - get_baseline_y(m_al)))
        t19_u.shift(UP * (ref19_2 - get_baseline_y(t19_u[0])))

        t19_tri1, t19_lbl1 = build_labeled_triangle(
            tree_cx - 0.08, t19_y1 - 0.12, t19_y2 + 0.13,
            t19_al.get_left()[0] - 0.05, t19_be.get_right()[0] + 0.05, label_str="r"
        )
        t19_ln_eta1 = Line(
            np.array([tree_cx - 1.30, t19_y1 - 0.12, 0]),
            np.array([tree_cx - 1.58, t19_y2 + 0.13, 0]),
            color=WHITE, stroke_width=1.5, stroke_opacity=0.45
        )
        t19_ln_w1 = Line(
            np.array([tree_cx + 1.35, t19_y1 - 0.12, 0]),
            np.array([tree_cx + 1.52, t19_y2 + 0.13, 0]),
            color=WHITE, stroke_width=1.5, stroke_opacity=0.45
        )

        # Раскрытие B -> \delta на уровне t19_y3
        t19_eta3 = MathTex(r"\eta", font_size=19, color=BLUE_C).move_to(np.array([tree_cx - 1.58, t19_y3, 0]))
        t19_al3 = MathTex(r"\alpha", font_size=19, color=BLUE_C).move_to(np.array([tree_cx - 0.92, t19_y3, 0]))
        t19_dot2 = MathTex(r"\cdot", font_size=28, color=RED).move_to(np.array([tree_cx - 0.50, t19_y3 - 0.02, 0]))
        t19_de = MathTex(r"\delta", font_size=19, color=RED).move_to(np.array([tree_cx - 0.16, t19_y3, 0]))
        t19_be3 = MathTex(r"\beta", font_size=19, color=WHITE).move_to(np.array([tree_cx + 0.52, t19_y3, 0]))
        t19_u3 = MathTex(r"u", r"\,\dots", font_size=18)
        t19_u3[0].set_color(GREEN)
        t19_u3[1].set_color(BLUE_C).set_opacity(0.45)
        t19_u3.move_to(np.array([tree_cx + 1.52, t19_y3, 0]))

        ref19_3 = get_baseline_y(t19_al3)
        for m_al in (t19_eta3, t19_de, t19_be3):
            m_al.shift(UP * (ref19_3 - get_baseline_y(m_al)))
        t19_u3.shift(UP * (ref19_3 - get_baseline_y(t19_u3[0])))

        t19_tri2, t19_lbl2 = build_labeled_triangle(
            tree_cx - 0.16, t19_y2 - 0.12, t19_y3 + 0.13,
            tree_cx - 0.42, tree_cx + 0.10, label_str="r", color=RED
        )
        t19_lbl2.set_color(RED)
        t19_links2 = VGroup(
            Line(np.array([tree_cx - 1.58, t19_y2 - 0.12, 0]), np.array([tree_cx - 1.58, t19_y3 + 0.13, 0]), color=WHITE, stroke_width=1.4, stroke_opacity=0.45),
            Line(np.array([tree_cx - 0.92, t19_y2 - 0.12, 0]), np.array([tree_cx - 0.92, t19_y3 + 0.13, 0]), color=WHITE, stroke_width=1.4, stroke_opacity=0.45),
            Line(np.array([tree_cx + 0.52, t19_y2 - 0.12, 0]), np.array([tree_cx + 0.52, t19_y3 + 0.13, 0]), color=WHITE, stroke_width=1.4, stroke_opacity=0.45),
            Line(np.array([tree_cx + 1.52, t19_y2 - 0.12, 0]), np.array([tree_cx + 1.52, t19_y3 + 0.13, 0]), color=WHITE, stroke_width=1.4, stroke_opacity=0.45),
        )

        t19_br_y = t19_y3 - 0.18
        t19_box_g = build_half_box(
            t19_eta3.get_left()[0] - 0.05, t19_al3.get_right()[0] + 0.05, t19_br_y, 0.10, BLUE_C
        )
        t19_lbl_g = MathTex(r"X_1 \dots X_i", font_size=15, color=BLUE_C).next_to(t19_box_g, DOWN, buff=0.05)

        t19_box_x = build_half_box(
            t19_be3.get_left()[0] - 0.05, t19_u3.get_right()[0] + 0.04, t19_br_y, 0.10, GREEN
        )
        t19_lbl_x = MathTex(r"x \in \mathrm{FIRST}_k(\beta u)", font_size=15, color=GREEN).next_to(
            t19_box_x, DOWN, buff=0.05
        )
        t19_lbl_x.shift(UP * (get_baseline_y(t19_lbl_g) - get_baseline_y(t19_lbl_x)))

        t19_res = align_inline_row([
            MathTex(r"\Longrightarrow", font_size=17, color=BLUE_C),
            make_lr_item("B", "", r"\delta", "x", font_size=18),
            MathTex(r"\in V_k(X_1 \dots X_i)", font_size=18, color=WHITE),
        ], buff=0.07).move_to(np.array([tree_cx, -2.42, 0]))

        self.play(
            FadeOut(tree18_all),
            Write(alg2_b),
            run_time=1.0
        )
        self.play(
            Write(t19_S), Create(t19_tri0), Write(t19_lbl0),
            Write(t19_eta), Write(t19_A), Write(t19_w),
            Create(t19_tri1), Write(t19_lbl1), Create(t19_ln_eta1), Create(t19_ln_w1),
            Write(t19_eta2), Write(t19_al), Write(t19_dot1), Write(t19_B), Write(t19_be), Write(t19_u),
            run_time=1.0
        )
        self.wait(0.4)
        self.play(
            t19_B.animate.set_color(RED),
            Create(t19_tri2), Write(t19_lbl2), Create(t19_links2),
            Write(t19_eta3), Write(t19_al3), Write(t19_dot2), Write(t19_de), Write(t19_be3), Write(t19_u3),
            Create(t19_box_g), Write(t19_lbl_g),
            Create(t19_box_x), Write(t19_lbl_x),
            Write(t19_res),
            Write(alg2_c),
            run_time=1.3
        )
        self.play(
            t19_B.animate.set_color(WHITE),
            t19_de.animate.set_color(WHITE),
            t19_tri2.animate.set_stroke(color=BLUE_C),
            t19_lbl2.animate.set_color(WHITE),
            run_time=0.45
        )
        self.wait(1.2)

        tree19_all = VGroup(
            t19_S, t19_tri0, t19_lbl0, t19_eta, t19_A, t19_w,
            t19_tri1, t19_lbl1, t19_ln_eta1, t19_ln_w1,
            t19_eta2, t19_al, t19_dot1, t19_B, t19_be, t19_u,
            t19_tri2, t19_lbl2, t19_links2,
            t19_eta3, t19_al3, t19_dot2, t19_de, t19_be3, t19_u3,
            t19_box_g, t19_lbl_g, t19_box_x, t19_lbl_x, t19_res
        )
        self.next_slide()

        # =====================================================================
        # СЛАЙД 20: Итог — Алгоритм 5.8 (Ахо — Ульман) и связь с функцией g
        # =====================================================================
        s20_title = Text("Алгоритм 5.8 (Ахо — Ульман)", font_size=18, color=YELLOW)

        s20_p1_l1 = align_inline_row([
            Text("·", font_size=15, color=WHITE),
            Text("Шаг (1):", font_size=15, color=WHITE),
            MathTex(r"V_k(\varepsilon)", font_size=17, color=BLUE_C),
            Text("даёт начальное", font_size=14, color=BLUE_C),
        ], buff=0.06)
        s20_p1_l2 = align_inline_row([
            Text("множество допустимых ситуаций", font_size=14, color=BLUE_C),
            MathTex(r"T_0.", font_size=17, color=YELLOW),
        ], buff=0.06)
        s20_p1_l2.shift(RIGHT * 0.22)

        s20_p2_l1 = align_inline_row([
            Text("·", font_size=15, color=WHITE),
            Text("Шаг (2):", font_size=15, color=WHITE),
            MathTex(r"V_k(X_1 \dots X_i)", font_size=16, color=BLUE_C),
            Text("однозначно", font_size=14, color=BLUE_C),
        ], buff=0.06)
        s20_p2_l2 = align_inline_row([
            Text("строится по", font_size=14, color=BLUE_C),
            MathTex(r"V_k(X_1 \dots X_{i-1})", font_size=16, color=WHITE),
            Text("и", font_size=14, color=BLUE_C),
            MathTex(r"X_i \in N \cup \Sigma.", font_size=16, color=WHITE),
        ], buff=0.06)
        s20_p2_l2.shift(RIGHT * 0.22)

        s20_p3_l1 = align_inline_row([
            Text("·", font_size=15, color=WHITE),
            Text("Функция перехода", font_size=15, color=WHITE),
            MathTex(r"g:", font_size=17, color=WHITE),
        ], buff=0.06)
        s20_p3_l2 = align_inline_row([
            Text("для", font_size=14, color=BLUE_C),
            MathTex(r"T = V_k(\gamma)", font_size=16, color=WHITE),
            Text("полагаем", font_size=14, color=BLUE_C),
            MathTex(r"g(T, X) = V_k(\gamma X)", font_size=16, color=WHITE),
        ], buff=0.06)
        s20_p3_l3 = align_inline_row([
            Text("(если", font_size=14, color=BLUE_C),
            MathTex(r"V_k(\gamma X) \neq \varnothing", font_size=16, color=WHITE),
            Text(").", font_size=14, color=BLUE_C),
        ], buff=0.06)
        s20_p3_l2.shift(RIGHT * 0.22)
        s20_p3_l3.shift(RIGHT * 0.22)

        s20_body = VGroup(
            s20_title,
            s20_p1_l1, s20_p1_l2,
            s20_p2_l1, s20_p2_l2,
            s20_p3_l1, s20_p3_l2, s20_p3_l3
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        fit_w(s20_body, tree_max_w - 0.36)
        s20_body.move_to(np.array([tree_cx, -0.78, 0]))
        s20_box = SurroundingRectangle(s20_body, color=BLUE_C, buff=0.20, stroke_width=2.0)
        s20_summary = VGroup(s20_box, s20_body)

        self.play(
            FadeOut(tree19_all),
            ch_bi[0].animate.set_stroke(color=BLUE_C),
            ch_bi[1].animate.set_color(WHITE),
            ch_arr3.animate.set_color(BLUE_C),
            ch_lbl_xi.animate.set_color(WHITE),
            Create(s20_box),
            Write(s20_body),
            run_time=1.3
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 21: Всё кроме "ФЯиТ" исчезает
        # =====================================================================
        self.play(
            FadeOut(top_hdr_11),
            FadeOut(s12_task),
            FadeOut(s17_method),
            FadeOut(alg1_hdr),
            FadeOut(alg1_a),
            FadeOut(alg1_b),
            FadeOut(alg1_c),
            FadeOut(alg2_hdr),
            FadeOut(alg2_a),
            FadeOut(alg2_b),
            FadeOut(alg2_c),
            FadeOut(chain17_group),
            FadeOut(s20_summary),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 22: Заголовок "Пример", правила грамматики (верхний левый блок)
        #           и лента пояснений на 3 строки (верхний правый блок)
        # =====================================================================
        ex_hdr_22 = Text("Пример", font_size=28, color=BLUE_C)
        ex_hdr_22.move_to(np.array([-6.25, 3.35, 0]), aligned_edge=LEFT)

        # Верхний левый блок: правила грамматики G и k = 1
        ex22_r0 = MathTex(r"(0)\ S' \rightarrow S", font_size=20, color=BLUE_C)
        ex22_r1 = MathTex(r"(1)\ S \rightarrow SaSb", font_size=20, color=BLUE_C)
        ex22_r2 = MathTex(r"(2)\ S \rightarrow \varepsilon", font_size=20, color=BLUE_C)
        ex22_k = MathTex(r"k = 1", font_size=20, color=GREEN)
        ex22_gram = VGroup(ex22_r0, ex22_r1, ex22_r2, ex22_k).arrange(
            DOWN, aligned_edge=LEFT, buff=0.11
        )
        ex22_gram.move_to(np.array([-6.25, 2.84, 0]), aligned_edge=UL)

        # Верхний правый блок: лента пояснений (максимум 3 строки на экране)
        log_left = -3.25
        log_right = 6.45
        log_top = 2.86
        log_bot = 1.06
        log_w = log_right - log_left  # 9.70
        log_h = log_top - log_bot  # 1.80
        log_cx = 0.5 * (log_left + log_right)
        log_cy = 0.5 * (log_top + log_bot)
        log_inner_w = log_w - 0.36

        log_frame = Rectangle(
            width=log_w,
            height=log_h,
            color=BLUE_C,
            stroke_width=1.4,
            stroke_opacity=0.35
        ).move_to(np.array([log_cx, log_cy, 0]))

        log_slot_ys = [2.50, 1.96, 1.42]
        log_lines = []

        def make_log_line(items_list):
            row = align_inline_row(items_list, buff=0.07)
            fit_w(row, log_inner_w)
            return row

        def push_log_anims(new_line_mob):
            anims = []
            removed_oldest = None
            new_line_mob.move_to(np.array([log_left + 0.18, log_slot_ys[-1], 0]), aligned_edge=LEFT)
            if len(log_lines) < 3:
                new_line_mob.set_y(log_slot_ys[len(log_lines)])
                if log_lines:
                    anims.append(log_lines[-1].animate.set_opacity(0.45))
                anims.append(FadeIn(new_line_mob, shift=UP * 0.22))
                log_lines.append(new_line_mob)
            else:
                removed_oldest = log_lines.pop(0)
                anims.append(FadeOut(removed_oldest, shift=UP * 0.28))
                anims.append(log_lines[0].animate.set_y(log_slot_ys[0]).set_opacity(0.45))
                anims.append(log_lines[1].animate.set_y(log_slot_ys[1]).set_opacity(0.45))
                new_line_mob.set_y(log_slot_ys[2])
                anims.append(FadeIn(new_line_mob, shift=UP * 0.28))
                log_lines.append(new_line_mob)
            return anims, removed_oldest

        # Геометрия 4 нижних синих блоков для V_1(\varepsilon), V_1(S), V_1(Sa), V_1(SaS)
        slot_w = 2.95
        slot_gap = 0.30
        slot_start_x = -6.25
        slot_lefts = [slot_start_x + i * (slot_w + slot_gap) for i in range(4)]
        slot_cxs = [lx + slot_w / 2.0 for lx in slot_lefts]

        sb_top = 0.62
        sb_bot = -2.52
        sb_h = sb_top - sb_bot  # 3.14
        sb_cy = 0.5 * (sb_top + sb_bot)
        sb_div_y = 0.16
        sb_hdr_cy = 0.5 * (sb_top + sb_div_y)  # 0.39
        sb_item_y0 = -0.14
        sb_item_dy = 0.40

        def make_set_box(slot_idx, hdr_tex, border_col=BLUE_C, hdr_col=WHITE):
            cx = slot_cxs[slot_idx]
            lx = slot_lefts[slot_idx]
            rx = lx + slot_w
            rect = Rectangle(
                width=slot_w,
                height=sb_h,
                color=border_col,
                stroke_width=2.1
            ).move_to(np.array([cx, sb_cy, 0]))
            div = Line(
                np.array([lx, sb_div_y, 0]),
                np.array([rx, sb_div_y, 0]),
                color=border_col,
                stroke_width=1.9
            )
            hdr = MathTex(hdr_tex, font_size=21, color=hdr_col).move_to(
                np.array([cx, sb_hdr_cy, 0])
            )
            return rect, div, hdr

        def make_slot_arrow(from_slot, sym_tex, arrow_col=BLUE_C, lbl_col=WHITE):
            x_start = slot_lefts[from_slot] + slot_w + 0.02
            x_end = slot_lefts[from_slot + 1] - 0.02
            arr = Arrow(
                np.array([x_start, sb_hdr_cy, 0]),
                np.array([x_end, sb_hdr_cy, 0]),
                color=arrow_col,
                stroke_width=2.2,
                tip_length=0.11,
                max_tip_length_to_length_ratio=10,
                buff=0.0
            )
            lbl = MathTex(sym_tex, font_size=19, color=lbl_col).move_to(
                np.array([0.5 * (x_start + x_end), sb_top + 0.20, 0])
            )
            return arr, lbl

        def make_box_item(slot_idx, row_idx, lhs, b1, b2, la):
            mob = make_lr_item(lhs, b1, b2, la, font_size=18)
            fit_w(mob, slot_w - 0.28)
            mob.move_to(
                np.array([slot_lefts[slot_idx] + 0.16, sb_item_y0 - row_idx * sb_item_dy, 0]),
                aligned_edge=LEFT
            )
            return mob

        # Красная подсветка исходных ситуаций и правил (без жёлтых рамок)
        active_hl_saved = {}

        def update_red_hl_anims(new_src_mobs):
            anims = []
            new_ids = {id(m) for m in new_src_mobs}
            for mid in list(active_hl_saved.keys()):
                if mid not in new_ids:
                    _, saved_pairs = active_hl_saved.pop(mid)
                    for sub, col in saved_pairs:
                        anims.append(sub.animate.set_color(col))
            for m in new_src_mobs:
                mid = id(m)
                if mid not in active_hl_saved:
                    subs = list(m.submobjects) if len(m.submobjects) > 0 else [m]
                    active_hl_saved[mid] = (m, [(s, s.get_color()) for s in subs])
                    anims.append(m.animate.set_color(RED))
            return anims

        def step_add_item(
                slot_idx, row_idx, lhs, b1, b2, la, log_items_list,
                src_mobs=(), extra_anims=None
        ):
            new_item = make_box_item(slot_idx, row_idx, lhs, b1, b2, la)
            log_row = make_log_line(log_items_list)
            log_anims, removed_oldest = push_log_anims(log_row)
            anims = log_anims + update_red_hl_anims(src_mobs)
            if extra_anims:
                anims.extend(extra_anims)
            anims.append(Write(new_item))
            self.play(*anims, run_time=0.90)
            if removed_oldest is not None:
                self.remove(removed_oldest)
            self.wait(0.8)
            self.next_slide()
            return new_item

        self.play(
            Write(ex_hdr_22),
            Write(ex22_gram),
            Create(log_frame),
            run_time=1.0
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙДЫ 23–27: Пошаговое построение V_1(\varepsilon) (Блок 1)
        # =====================================================================
        b0_rect, b0_div, b0_hdr = make_set_box(0, r"V_1(\varepsilon)")

        # Слайд 23: (1)(а) -> [S' -> · S, \varepsilon]
        v0_0 = step_add_item(
            0, 0, "S'", "", "S", r"\varepsilon",
            [
                Text("(1)(а):", font_size=14, color=BLUE_C),
                Text("по правилу", font_size=14, color=WHITE),
                MathTex(r"(0)\ S' \rightarrow S", font_size=16, color=BLUE_C),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S'", "", "S", r"\varepsilon", font_size=16),
            ],
            src_mobs=[ex22_r0],
            extra_anims=[Create(b0_rect), Create(b0_div), Write(b0_hdr)]
        )

        # Слайд 24: (1)(б) из [S' -> · S, \varepsilon] и (1) -> [S -> · SaSb, \varepsilon]
        v0_1 = step_add_item(
            0, 1, "S", "", "SaSb", r"\varepsilon",
            [
                Text("(1)(б):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S'", "", "S", r"\varepsilon", font_size=16),
                Text("и", font_size=14, color=WHITE),
                MathTex(r"(1),", font_size=16, color=BLUE_C),
                MathTex(r"\mathrm{FIRST}_1(\varepsilon)=\{\varepsilon\}", font_size=15, color=GREEN),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "", "SaSb", r"\varepsilon", font_size=16),
            ],
            src_mobs=[v0_0, ex22_r1]
        )

        # Слайд 25: (1)(б) из [S' -> · S, \varepsilon] и (2) -> [S -> ·, \varepsilon]
        v0_2 = step_add_item(
            0, 2, "S", "", "", r"\varepsilon",
            [
                Text("(1)(б):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S'", "", "S", r"\varepsilon", font_size=16),
                Text("и", font_size=14, color=WHITE),
                MathTex(r"(2),", font_size=16, color=BLUE_C),
                MathTex(r"\mathrm{FIRST}_1(\varepsilon)=\{\varepsilon\}", font_size=15, color=GREEN),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "", "", r"\varepsilon", font_size=16),
            ],
            src_mobs=[v0_0, ex22_r2]
        )

        # Слайд 26: (1)(б) из [S -> · SaSb, \varepsilon] и (1) -> [S -> · SaSb, a]
        v0_3 = step_add_item(
            0, 3, "S", "", "SaSb", "a",
            [
                Text("(1)(б):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "", "SaSb", r"\varepsilon", font_size=16),
                Text("и", font_size=14, color=WHITE),
                MathTex(r"(1),", font_size=16, color=BLUE_C),
                MathTex(r"\mathrm{FIRST}_1(aSb)=\{a\}", font_size=15, color=GREEN),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "", "SaSb", "a", font_size=16),
            ],
            src_mobs=[v0_1, ex22_r1]
        )

        # Слайд 27: (1)(б) из [S -> · SaSb, \varepsilon] и (2) -> [S -> ·, a]
        v0_4 = step_add_item(
            0, 4, "S", "", "", "a",
            [
                Text("(1)(б):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "", "SaSb", r"\varepsilon", font_size=16),
                Text("и", font_size=14, color=WHITE),
                MathTex(r"(2),", font_size=16, color=BLUE_C),
                MathTex(r"\mathrm{FIRST}_1(aSb)=\{a\}", font_size=15, color=GREEN),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "", "", "a", font_size=16),
            ],
            src_mobs=[v0_1, ex22_r2]
        )

        # =====================================================================
        # СЛАЙДЫ 28–29: Проверка пустых множеств V_1(a) = \varnothing и V_1(b) = \varnothing
        # =====================================================================
        b1_rect, b1_div, b1_hdr_a = make_set_box(1, r"V_1(a)", border_col=RED, hdr_col=RED)
        arr01, arr01_lbl_a = make_slot_arrow(0, "a", arrow_col=RED, lbl_col=RED)
        empty1_mob = MathTex(r"\varnothing", font_size=34, color=RED).move_to(
            np.array([slot_cxs[1], 0.5 * (sb_div_y + sb_bot), 0])
        )

        log_va = make_log_line([
            Text("(2)(а):", font_size=14, color=RED),
            Text("в", font_size=14, color=WHITE),
            MathTex(r"V_1(\varepsilon)", font_size=16, color=BLUE_C),
            Text("нет ситуаций с", font_size=14, color=WHITE),
            MathTex(r"\cdot a", font_size=17, color=RED),
            MathTex(r"\Rightarrow", font_size=16, color=WHITE),
            MathTex(r"V_1(a) = \varnothing", font_size=16, color=RED),
        ])
        log_anims_28, old_28 = push_log_anims(log_va)
        self.play(
            *log_anims_28,
            *update_red_hl_anims([]),
            Create(arr01), Write(arr01_lbl_a),
            Create(b1_rect), Create(b1_div), Write(b1_hdr_a),
            Write(empty1_mob),
            run_time=0.90
        )
        if old_28 is not None:
            self.remove(old_28)
        self.wait(0.8)
        self.next_slide()

        # Слайд 29: V_1(b) = \varnothing
        b1_hdr_b = MathTex(r"V_1(b)", font_size=21, color=RED).move_to(b1_hdr_a.get_center())
        arr01_lbl_b = MathTex("b", font_size=19, color=RED).move_to(arr01_lbl_a.get_center())
        log_vb = make_log_line([
            Text("(2)(а):", font_size=14, color=RED),
            Text("в", font_size=14, color=WHITE),
            MathTex(r"V_1(\varepsilon)", font_size=16, color=BLUE_C),
            Text("нет ситуаций с", font_size=14, color=WHITE),
            MathTex(r"\cdot b", font_size=17, color=RED),
            MathTex(r"\Rightarrow", font_size=16, color=WHITE),
            MathTex(r"V_1(b) = \varnothing", font_size=16, color=RED),
        ])
        log_anims_29, old_29 = push_log_anims(log_vb)
        self.play(
            *log_anims_29,
            ReplacementTransform(b1_hdr_a, b1_hdr_b),
            ReplacementTransform(arr01_lbl_a, arr01_lbl_b),
            run_time=0.85
        )
        if old_29 is not None:
            self.remove(old_29)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙДЫ 30–32: Пошаговое построение V_1(S) (Блок 2)
        # =====================================================================
        b1_hdr_S = MathTex(r"V_1(S)", font_size=21, color=WHITE).move_to(b1_hdr_b.get_center())
        arr01_lbl_S = MathTex("S", font_size=19, color=WHITE).move_to(arr01_lbl_b.get_center())

        # Слайд 30: (2)(а) из [S' -> · S, \varepsilon] -> [S' -> S ·, \varepsilon]
        v1_0 = step_add_item(
            1, 0, "S'", "S", "", r"\varepsilon",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S'", "", "S", r"\varepsilon", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("S", font_size=16, color=WHITE),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S'", "S", "", r"\varepsilon", font_size=16),
            ],
            src_mobs=[v0_0],
            extra_anims=[
                b1_rect.animate.set_color(BLUE_C),
                b1_div.animate.set_color(BLUE_C),
                arr01.animate.set_color(BLUE_C),
                ReplacementTransform(b1_hdr_b, b1_hdr_S),
                ReplacementTransform(arr01_lbl_b, arr01_lbl_S),
                FadeOut(empty1_mob),
            ]
        )

        # Слайд 31: (2)(а) из [S -> · SaSb, \varepsilon] -> [S -> S · aSb, \varepsilon]
        v1_1 = step_add_item(
            1, 1, "S", "S", "aSb", r"\varepsilon",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "", "SaSb", r"\varepsilon", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("S", font_size=16, color=WHITE),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "S", "aSb", r"\varepsilon", font_size=16),
            ],
            src_mobs=[v0_1]
        )

        # Слайд 32: (2)(а) из [S -> · SaSb, a] -> [S -> S · aSb, a]
        v1_2 = step_add_item(
            1, 2, "S", "S", "aSb", "a",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "", "SaSb", "a", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("S", font_size=16, color=WHITE),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "S", "aSb", "a", font_size=16),
            ],
            src_mobs=[v0_3]
        )

        # =====================================================================
        # СЛАЙДЫ 33–34: Проверка пустых множеств V_1(Sb) = \varnothing и V_1(SS) = \varnothing
        # =====================================================================
        b2_rect, b2_div, b2_hdr_Sb = make_set_box(2, r"V_1(Sb)", border_col=RED, hdr_col=RED)
        arr12, arr12_lbl_b = make_slot_arrow(1, "b", arrow_col=RED, lbl_col=RED)
        empty2_mob = MathTex(r"\varnothing", font_size=34, color=RED).move_to(
            np.array([slot_cxs[2], 0.5 * (sb_div_y + sb_bot), 0])
        )

        log_vsb = make_log_line([
            Text("(2)(а):", font_size=14, color=RED),
            Text("в", font_size=14, color=WHITE),
            MathTex(r"V_1(S)", font_size=16, color=BLUE_C),
            Text("нет ситуаций с", font_size=14, color=WHITE),
            MathTex(r"\cdot b", font_size=17, color=RED),
            MathTex(r"\Rightarrow", font_size=16, color=WHITE),
            MathTex(r"V_1(Sb) = \varnothing", font_size=16, color=RED),
        ])
        log_anims_33, old_33 = push_log_anims(log_vsb)
        self.play(
            *log_anims_33,
            *update_red_hl_anims([]),
            Create(arr12), Write(arr12_lbl_b),
            Create(b2_rect), Create(b2_div), Write(b2_hdr_Sb),
            Write(empty2_mob),
            run_time=0.90
        )
        if old_33 is not None:
            self.remove(old_33)
        self.wait(0.8)
        self.next_slide()

        # Слайд 34: V_1(SS) = \varnothing
        b2_hdr_SS = MathTex(r"V_1(SS)", font_size=21, color=RED).move_to(b2_hdr_Sb.get_center())
        arr12_lbl_S = MathTex("S", font_size=19, color=RED).move_to(arr12_lbl_b.get_center())
        log_vss = make_log_line([
            Text("(2)(а):", font_size=14, color=RED),
            Text("в", font_size=14, color=WHITE),
            MathTex(r"V_1(S)", font_size=16, color=BLUE_C),
            Text("нет ситуаций с", font_size=14, color=WHITE),
            MathTex(r"\cdot S", font_size=17, color=RED),
            MathTex(r"\Rightarrow", font_size=16, color=WHITE),
            MathTex(r"V_1(SS) = \varnothing", font_size=16, color=RED),
        ])
        log_anims_34, old_34 = push_log_anims(log_vss)
        self.play(
            *log_anims_34,
            ReplacementTransform(b2_hdr_Sb, b2_hdr_SS),
            ReplacementTransform(arr12_lbl_b, arr12_lbl_S),
            run_time=0.85
        )
        if old_34 is not None:
            self.remove(old_34)
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙДЫ 35–40: Пошаговое построение V_1(Sa) (Блок 3)
        # =====================================================================
        b2_hdr_Sa = MathTex(r"V_1(Sa)", font_size=21, color=WHITE).move_to(b2_hdr_SS.get_center())
        arr12_lbl_a = MathTex("a", font_size=19, color=BLUE_C).move_to(arr12_lbl_S.get_center())

        # Слайд 35: (2)(а) из [S -> S · aSb, \varepsilon] -> [S -> Sa · Sb, \varepsilon]
        v2_0 = step_add_item(
            2, 0, "S", "Sa", "Sb", r"\varepsilon",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "S", "aSb", r"\varepsilon", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("a", font_size=16, color=BLUE_C),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "Sa", "Sb", r"\varepsilon", font_size=16),
            ],
            src_mobs=[v1_1],
            extra_anims=[
                b2_rect.animate.set_color(BLUE_C),
                b2_div.animate.set_color(BLUE_C),
                arr12.animate.set_color(BLUE_C),
                ReplacementTransform(b2_hdr_SS, b2_hdr_Sa),
                ReplacementTransform(arr12_lbl_S, arr12_lbl_a),
                FadeOut(empty2_mob),
            ]
        )

        # Слайд 36: (2)(а) из [S -> S · aSb, a] -> [S -> Sa · Sb, a]
        v2_1 = step_add_item(
            2, 1, "S", "Sa", "Sb", "a",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "S", "aSb", "a", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("a", font_size=16, color=BLUE_C),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "Sa", "Sb", "a", font_size=16),
            ],
            src_mobs=[v1_2]
        )

        # Слайд 37: (2)(б) из [S -> Sa · Sb, \varepsilon] и (1) -> [S -> · SaSb, b]
        v2_2 = step_add_item(
            2, 2, "S", "", "SaSb", "b",
            [
                Text("(2)(б):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "Sa", "Sb", r"\varepsilon", font_size=16),
                Text("и", font_size=14, color=WHITE),
                MathTex(r"(1),", font_size=16, color=BLUE_C),
                MathTex(r"\mathrm{FIRST}_1(b)=\{b\}", font_size=15, color=GREEN),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "", "SaSb", "b", font_size=16),
            ],
            src_mobs=[v2_0, ex22_r1]
        )

        # Слайд 38: (2)(б) из [S -> Sa · Sb, \varepsilon] и (2) -> [S -> ·, b]
        v2_3 = step_add_item(
            2, 3, "S", "", "", "b",
            [
                Text("(2)(б):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "Sa", "Sb", r"\varepsilon", font_size=16),
                Text("и", font_size=14, color=WHITE),
                MathTex(r"(2),", font_size=16, color=BLUE_C),
                MathTex(r"\mathrm{FIRST}_1(b)=\{b\}", font_size=15, color=GREEN),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "", "", "b", font_size=16),
            ],
            src_mobs=[v2_0, ex22_r2]
        )

        # Слайд 39: (2)(б) из [S -> · SaSb, b] и (1) -> [S -> · SaSb, a]
        v2_4 = step_add_item(
            2, 4, "S", "", "SaSb", "a",
            [
                Text("(2)(б):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "", "SaSb", "b", font_size=16),
                Text("и", font_size=14, color=WHITE),
                MathTex(r"(1),", font_size=16, color=BLUE_C),
                MathTex(r"\mathrm{FIRST}_1(aSbb)=\{a\}", font_size=15, color=GREEN),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "", "SaSb", "a", font_size=16),
            ],
            src_mobs=[v2_2, ex22_r1]
        )

        # Слайд 40: (2)(б) из [S -> · SaSb, b] и (2) -> [S -> ·, a]
        v2_5 = step_add_item(
            2, 5, "S", "", "", "a",
            [
                Text("(2)(б):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "", "SaSb", "b", font_size=16),
                Text("и", font_size=14, color=WHITE),
                MathTex(r"(2),", font_size=16, color=BLUE_C),
                MathTex(r"\mathrm{FIRST}_1(aSbb)=\{a\}", font_size=15, color=GREEN),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "", "", "a", font_size=16),
            ],
            src_mobs=[v2_2, ex22_r2]
        )

        # =====================================================================
        # СЛАЙДЫ 41–44: Пошаговое построение V_1(SaS) (Блок 4)
        # =====================================================================
        b3_rect, b3_div, b3_hdr = make_set_box(3, r"V_1(SaS)")
        arr23, arr23_lbl_S = make_slot_arrow(2, "S", arrow_col=BLUE_C, lbl_col=WHITE)

        # Слайд 41: (2)(а) из [S -> Sa · Sb, \varepsilon] -> [S -> SaS · b, \varepsilon]
        v3_0 = step_add_item(
            3, 0, "S", "SaS", "b", r"\varepsilon",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "Sa", "Sb", r"\varepsilon", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("S", font_size=16, color=WHITE),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "SaS", "b", r"\varepsilon", font_size=16),
            ],
            src_mobs=[v2_0],
            extra_anims=[
                Create(arr23), Write(arr23_lbl_S),
                Create(b3_rect), Create(b3_div), Write(b3_hdr),
            ]
        )

        # Слайд 42: (2)(а) из [S -> Sa · Sb, a] -> [S -> SaS · b, a]
        v3_1 = step_add_item(
            3, 1, "S", "SaS", "b", "a",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "Sa", "Sb", "a", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("S", font_size=16, color=WHITE),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "SaS", "b", "a", font_size=16),
            ],
            src_mobs=[v2_1]
        )

        # Слайд 43: (2)(а) из [S -> · SaSb, b] -> [S -> S · aSb, b]
        v3_2 = step_add_item(
            3, 2, "S", "S", "aSb", "b",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "", "SaSb", "b", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("S", font_size=16, color=WHITE),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "S", "aSb", "b", font_size=16),
            ],
            src_mobs=[v2_2]
        )

        # Слайд 44: (2)(а) из [S -> · SaSb, a] -> [S -> S · aSb, a]
        v3_3 = step_add_item(
            3, 3, "S", "S", "aSb", "a",
            [
                Text("(2)(а):", font_size=14, color=BLUE_C),
                Text("из", font_size=14, color=WHITE),
                make_lr_item("S", "", "SaSb", "a", font_size=16),
                Text("по", font_size=14, color=WHITE),
                MathTex("S", font_size=16, color=WHITE),
                MathTex(r"\Rightarrow", font_size=16, color=WHITE),
                make_lr_item("S", "S", "aSb", "a", font_size=16),
            ],
            src_mobs=[v2_4]
        )

        # =====================================================================
        # СЛАЙД 45: Снятие последней подсветки и вывод под блоками ситуаций —
        #           переход к Алгоритму 5.9
        # =====================================================================
        s45_l1 = Text(
            "Фактически — этот пример является визуализацией алгоритма поиска",
            font_size=16,
            color=WHITE
        )
        s45_l2 = Text(
            "всех множеств допустимых ситуаций. Сформулируем его.",
            font_size=16,
            color=WHITE
        )
        s45_note = VGroup(s45_l1, s45_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        fit_w(s45_note, 11.20)
        s45_note.move_to(np.array([-4.90, -3.02, 0]), aligned_edge=LEFT)

        self.play(
            *update_red_hl_anims([]),
            Write(s45_note),
            run_time=1.1
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 46: Всё кроме "ФЯиТ" исчезает
        # =====================================================================
        self.play(
            FadeOut(ex_hdr_22),
            FadeOut(ex22_gram),
            FadeOut(log_frame),
            *[FadeOut(ln) for ln in log_lines],
            FadeOut(b0_rect), FadeOut(b0_div), FadeOut(b0_hdr),
            FadeOut(v0_0), FadeOut(v0_1), FadeOut(v0_2), FadeOut(v0_3), FadeOut(v0_4),
            FadeOut(arr01), FadeOut(arr01_lbl_S),
            FadeOut(b1_rect), FadeOut(b1_div), FadeOut(b1_hdr_S),
            FadeOut(v1_0), FadeOut(v1_1), FadeOut(v1_2),
            FadeOut(arr12), FadeOut(arr12_lbl_a),
            FadeOut(b2_rect), FadeOut(b2_div), FadeOut(b2_hdr_Sa),
            FadeOut(v2_0), FadeOut(v2_1), FadeOut(v2_2), FadeOut(v2_3), FadeOut(v2_4), FadeOut(v2_5),
            FadeOut(arr23), FadeOut(arr23_lbl_S),
            FadeOut(b3_rect), FadeOut(b3_div), FadeOut(b3_hdr),
            FadeOut(v3_0), FadeOut(v3_1), FadeOut(v3_2), FadeOut(v3_3),
            FadeOut(s45_note),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 47: Алгоритм 5.9 (Ахо — Ульман) — заголовок, Вход, Выход, Метод
        # =====================================================================
        alg59_hdr = Text("Система множеств допустимых ситуаций", font_size=28, color=BLUE_C)
        alg59_hdr.move_to(np.array([-6.0, 3.32, 0]), aligned_edge=LEFT)

        alg59_title = align_inline_row([
            Text("Алгоритм 5.9.", font_size=18, color=YELLOW),
            Text("Система множеств допустимых", font_size=18, color=WHITE),
            MathTex(r"LR(", r"k", r")", font_size=21, color=WHITE),
            Text("-ситуаций для", font_size=18, color=WHITE),
            MathTex(r"G.", font_size=21, color=BLUE_C),
        ], buff=0.08)
        alg59_title[2][1].set_color(GREEN)
        fit_w(alg59_title, max_full_w)
        alg59_title.next_to(alg59_hdr, DOWN, buff=0.22, aligned_edge=LEFT)

        alg59_in = align_inline_row([
            Text("Вход.", font_size=17, color=BLUE_C),
            Text("КС-грамматика", font_size=17, color=WHITE),
            MathTex(r"G = (N, \Sigma, P, S)", font_size=20, color=BLUE_C),
            Text("и целое число", font_size=17, color=WHITE),
            MathTex(r"k.", font_size=20, color=GREEN),
        ], buff=0.08)
        fit_w(alg59_in, max_full_w)
        alg59_in.next_to(alg59_title, DOWN, buff=0.16, aligned_edge=LEFT)

        alg59_out = align_inline_row([
            Text("Выход.", font_size=17, color=BLUE_C),
            MathTex(r"\mathcal{S} = \{\mathcal{A} \mid \mathcal{A} = V_k(\gamma)", font_size=20, color=BLUE_C),
            Text("и", font_size=17, color=WHITE),
            MathTex(r"\gamma", font_size=20, color=BLUE_C),
            Text("— активный префикс грамматики", font_size=17, color=WHITE),
            MathTex(r"G\}.", font_size=20, color=BLUE_C),
        ], buff=0.08)
        fit_w(alg59_out, max_full_w)
        alg59_out.next_to(alg59_in, DOWN, buff=0.12, aligned_edge=LEFT)

        alg59_method = align_inline_row([
            Text("Метод.", font_size=17, color=BLUE_C),
            Text("Вначале система", font_size=17, color=WHITE),
            MathTex(r"\mathcal{S}", font_size=20, color=BLUE_C),
            Text("пуста.", font_size=17, color=WHITE),
        ], buff=0.08)
        alg59_method.next_to(alg59_out, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(alg59_hdr), run_time=0.8)
        self.play(Write(alg59_title), run_time=0.9)
        self.play(Write(alg59_in), Write(alg59_out), run_time=1.2)
        self.play(Write(alg59_method), run_time=0.8)
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 48: Шаг (1) Алгоритма 5.9
        # =====================================================================
        alg59_s1 = align_inline_row([
            Text("(1)", font_size=17, color=BLUE_C),
            Text("Поместить", font_size=17, color=WHITE),
            MathTex(r"V_k(\varepsilon)", font_size=20, color=BLUE_C),
            Text("в", font_size=17, color=WHITE),
            MathTex(r"\mathcal{S}.", font_size=20, color=BLUE_C),
            Text("Множество", font_size=17, color=WHITE),
            MathTex(r"V_k(\varepsilon)", font_size=20, color=BLUE_C),
            Text("вначале «не отмечено».", font_size=17, color=WHITE),
        ], buff=0.08)
        fit_w(alg59_s1, max_full_w)
        alg59_s1.next_to(alg59_method, DOWN, buff=0.20, aligned_edge=LEFT)

        self.play(Write(alg59_s1), run_time=1.1)
        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 49: Шаг (2) Алгоритма 5.9
        # =====================================================================
        alg59_indent = 0.34

        alg59_s2_l1 = align_inline_row([
            Text("(2)", font_size=17, color=BLUE_C),
            Text("Если множество ситуаций", font_size=17, color=WHITE),
            MathTex(r"\mathcal{A}", font_size=20, color=BLUE_C),
            Text("системы", font_size=17, color=WHITE),
            MathTex(r"\mathcal{S}", font_size=20, color=BLUE_C),
            Text("не отмечено, отметить", font_size=17, color=WHITE),
            MathTex(r"\mathcal{A},", font_size=20, color=BLUE_C),
        ], buff=0.08)
        alg59_s2_l2 = align_inline_row([
            Text("вычислив для каждого", font_size=17, color=WHITE),
            MathTex(r"X \in (N \cup \Sigma)", font_size=20, color=BLUE_C),
            Text("значение", font_size=17, color=WHITE),
            MathTex(r"\mathrm{GOTO}(\mathcal{A}, X)", font_size=20, color=BLUE_C),
            Text("(с помощью алгоритма 5.8).", font_size=16, color=WHITE),
        ], buff=0.08)
        alg59_s2_l3 = align_inline_row([
            Text("Если множество", font_size=17, color=WHITE),
            MathTex(r"\mathcal{A}' = \mathrm{GOTO}(\mathcal{A}, X)", font_size=20, color=BLUE_C),
            Text("не пусто и ещё не включено в", font_size=17, color=WHITE),
            MathTex(r"\mathcal{S},", font_size=20, color=BLUE_C),
        ], buff=0.08)
        alg59_s2_l4 = align_inline_row([
            Text("то включить его в", font_size=17, color=WHITE),
            MathTex(r"\mathcal{S}", font_size=20, color=BLUE_C),
            Text("в качестве неотмеченного множества ситуаций.", font_size=17, color=WHITE),
        ], buff=0.08)

        alg59_s2 = VGroup(alg59_s2_l1, alg59_s2_l2, alg59_s2_l3, alg59_s2_l4).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08
        )
        for ln in (alg59_s2_l2, alg59_s2_l3, alg59_s2_l4):
            ln.shift(RIGHT * alg59_indent)
        fit_w(alg59_s2, max_full_w)
        alg59_s2.next_to(alg59_s1, DOWN, buff=0.18, aligned_edge=LEFT)

        self.play(Write(alg59_s2), run_time=1.5)
        self.wait(1.2)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 50: Шаг (3) Алгоритма 5.9 и конечность процесса
        # =====================================================================
        alg59_s3 = align_inline_row([
            Text("(3)", font_size=17, color=BLUE_C),
            Text("Повторять шаг (2) до тех пор, пока все множества системы", font_size=17, color=WHITE),
            MathTex(r"\mathcal{S}", font_size=20, color=BLUE_C),
            Text("не будут отмечены.", font_size=17, color=WHITE),
        ], buff=0.08)
        fit_w(alg59_s3, max_full_w)
        alg59_s3.next_to(alg59_s2, DOWN, buff=0.18, aligned_edge=LEFT)

        alg59_fin = align_inline_row([
            Text("Число всех", font_size=16, color=BLUE_C),
            MathTex(r"LR(", r"k", r")", font_size=19, color=WHITE),
            Text("-ситуаций конечно", font_size=16, color=BLUE_C),
            MathTex(r"\Rightarrow", font_size=19, color=BLUE_C),
            Text("система", font_size=16, color=BLUE_C),
            MathTex(r"\mathcal{S}", font_size=19, color=WHITE),
            Text("конечна и алгоритм всегда завершается.", font_size=16, color=BLUE_C),
        ], buff=0.07)
        alg59_fin[1][1].set_color(GREEN)
        fit_w(alg59_fin, max_full_w)
        alg59_fin.next_to(alg59_s3, DOWN, buff=0.26, aligned_edge=LEFT)

        self.play(Write(alg59_s3), run_time=1.1)
        self.play(Write(alg59_fin), run_time=1.0)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 51: Очистка экрана перед примером построения всей системы \mathcal{S}
        # =====================================================================
        self.play(
            FadeOut(alg59_hdr),
            FadeOut(alg59_title),
            FadeOut(alg59_in),
            FadeOut(alg59_out),
            FadeOut(alg59_method),
            FadeOut(alg59_s1),
            FadeOut(alg59_s2),
            FadeOut(alg59_s3),
            FadeOut(alg59_fin),
            run_time=0.8
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙДЫ 52–60: Пример работы Алгоритма 5.9 — построение всех 8 множеств
        #               допустимых ситуаций для G: S'->S, S->SaSb, S->\varepsilon
        # =====================================================================
        ex59_hdr = align_inline_row([
            Text("Пример:", font_size=24, color=BLUE_C),
            Text("построение системы", font_size=21, color=WHITE),
            MathTex(r"\mathcal{S}", font_size=24, color=BLUE_C),
        ], buff=0.09)
        ex59_hdr.move_to(np.array([-6.55, 3.45, 0]), aligned_edge=LEFT)

        ex59_gram = MathTex(
            r"(0)\ S' \rightarrow S,\quad (1)\ S \rightarrow SaSb,\quad (2)\ S \rightarrow \varepsilon,\quad ",
            r"k = 1",
            font_size=19
        )
        ex59_gram[0].set_color(BLUE_C)
        ex59_gram[1].set_color(GREEN)
        ex59_gram.move_to(np.array([6.55, 3.45, 0]), aligned_edge=RIGHT)
        ex59_gram.shift(UP * (get_baseline_y(ex59_hdr[0]) - get_baseline_y(ex59_gram[0])))

        # Геометрия сетки 2 x 4 для 8 прямоугольников множеств
        g_w = 2.95
        g_gap_x = 0.433
        g_lefts = [-6.55 + c * (g_w + g_gap_x) for c in range(4)]
        g_cxs = [lx + g_w / 2.0 for lx in g_lefts]

        g_h = 2.34
        g_hdr_h = 0.36
        g_row_tops = [2.50, -0.18]
        g_item_dy = 0.30

        status_y = 2.94
        curr_status = [None]

        def make_status_line(items_list):
            row = align_inline_row(items_list, buff=0.07)
            fit_w(row, 13.10)
            row.move_to(np.array([-6.55, status_y, 0]), aligned_edge=LEFT)
            return row

        def build_grid_box_parts(idx, hdr_tex, items_specs):
            row_i = idx // 4
            col_i = idx % 4
            lx = g_lefts[col_i]
            cx = g_cxs[col_i]
            top_y = g_row_tops[row_i]
            cy = top_y - g_h / 2.0
            div_y = top_y - g_hdr_h
            hdr_cy = top_y - g_hdr_h / 2.0

            rect = Rectangle(
                width=g_w,
                height=g_h,
                color=BLUE_C,
                stroke_width=2.0
            ).move_to(np.array([cx, cy, 0]))

            div = Line(
                np.array([lx, div_y, 0]),
                np.array([lx + g_w, div_y, 0]),
                color=BLUE_C,
                stroke_width=1.8
            )

            hdr = MathTex(hdr_tex, font_size=18, color=WHITE).move_to(
                np.array([cx - 0.14, hdr_cy, 0])
            )

            items_grp = VGroup()
            y0 = div_y - 0.22
            for r_j, (lhs, b1, b2, la) in enumerate(items_specs):
                it = make_lr_item(lhs, b1, b2, la, font_size=15)
                fit_w(it, g_w - 0.24)
                it.move_to(np.array([lx + 0.14, y0 - r_j * g_item_dy, 0]), aligned_edge=LEFT)
                items_grp.add(it)

            chk = MathTex(r"\checkmark", font_size=18, color=GREEN).move_to(
                np.array([lx + g_w - 0.24, hdr_cy, 0])
            )
            return rect, div, hdr, items_grp, chk

        all_sets_data = [
            (r"V_1(\varepsilon)", [
                ("S'", "", "S", r"\varepsilon"),
                ("S", "", "SaSb", r"\varepsilon"),
                ("S", "", "", r"\varepsilon"),
                ("S", "", "SaSb", "a"),
                ("S", "", "", "a"),
            ]),
            (r"V_1(S)", [
                ("S'", "S", "", r"\varepsilon"),
                ("S", "S", "aSb", r"\varepsilon"),
                ("S", "S", "aSb", "a"),
            ]),
            (r"V_1(Sa)", [
                ("S", "Sa", "Sb", r"\varepsilon"),
                ("S", "Sa", "Sb", "a"),
                ("S", "", "SaSb", "b"),
                ("S", "", "", "b"),
                ("S", "", "SaSb", "a"),
                ("S", "", "", "a"),
            ]),
            (r"V_1(SaS)", [
                ("S", "SaS", "b", r"\varepsilon"),
                ("S", "SaS", "b", "a"),
                ("S", "S", "aSb", "b"),
                ("S", "S", "aSb", "a"),
            ]),
            (r"V_1(SaSa)", [
                ("S", "Sa", "Sb", "b"),
                ("S", "Sa", "Sb", "a"),
                ("S", "", "SaSb", "b"),
                ("S", "", "", "b"),
                ("S", "", "SaSb", "a"),
                ("S", "", "", "a"),
            ]),
            (r"V_1(SaSb)", [
                ("S", "SaSb", "", r"\varepsilon"),
                ("S", "SaSb", "", "a"),
            ]),
            (r"V_1(SaSaS)", [
                ("S", "SaS", "b", "b"),
                ("S", "SaS", "b", "a"),
                ("S", "S", "aSb", "b"),
                ("S", "S", "aSb", "a"),
            ]),
            (r"V_1(SaSaSb)", [
                ("S", "SaSb", "", "b"),
                ("S", "SaSb", "", "a"),
            ]),
        ]

        grid_boxes = {}
        grid_parts = {}

        def reveal_box(idx, extra_anims=None):
            hdr_tex, items_specs = all_sets_data[idx]
            rect, div, hdr, items_grp, chk = build_grid_box_parts(idx, hdr_tex, items_specs)
            anims = [Create(rect), Create(div), Write(hdr), Write(items_grp)]
            if extra_anims:
                anims.extend(extra_anims)
            self.play(*anims, run_time=1.05)
            self.remove(rect, div, hdr, items_grp)
            grp = VGroup(rect, div, hdr, items_grp)
            self.add(grp)
            grid_boxes[idx] = grp
            grid_parts[idx] = (rect, div, hdr, items_grp, chk)
            return grp

        def run_alg59_mark_step(src_idx, status_items, new_indices=(), reuse_indices=()):
            new_st = make_status_line(status_items)
            src_grp = grid_boxes[src_idx]
            src_rect, src_div, src_hdr, _, src_chk = grid_parts[src_idx]

            st_anims = [
                src_rect.animate.set_color(RED),
                src_div.animate.set_color(RED),
                src_hdr.animate.set_color(RED),
                FadeIn(new_st),
            ]
            if curr_status[0] is not None:
                st_anims.append(FadeOut(curr_status[0]))
            curr_status[0] = new_st
            self.play(*st_anims, run_time=0.60)

            if reuse_indices:
                reuse_on = []
                for r_idx in reuse_indices:
                    r_rect, r_div, r_hdr, _, _ = grid_parts[r_idx]
                    reuse_on.extend([
                        r_rect.animate.set_color(GREEN),
                        r_div.animate.set_color(GREEN),
                        r_hdr.animate.set_color(GREEN),
                    ])
                self.play(*reuse_on, run_time=0.50)
                self.wait(0.45)

            if new_indices:
                parts_list = []
                create_anims = []
                for n_idx in new_indices:
                    hdr_tex, items_specs = all_sets_data[n_idx]
                    rect, div, hdr, items_grp, chk = build_grid_box_parts(n_idx, hdr_tex, items_specs)
                    parts_list.append((n_idx, rect, div, hdr, items_grp, chk))
                    create_anims.extend([Create(rect), Create(div), Write(hdr), Write(items_grp)])
                self.play(*create_anims, run_time=1.05)
                for n_idx, rect, div, hdr, items_grp, chk in parts_list:
                    self.remove(rect, div, hdr, items_grp)
                    grp = VGroup(rect, div, hdr, items_grp)
                    self.add(grp)
                    grid_boxes[n_idx] = grp
                    grid_parts[n_idx] = (rect, div, hdr, items_grp, chk)

            finish_anims = [
                FadeIn(src_chk),
                src_rect.animate.set_color(BLUE_C),
                src_div.animate.set_color(BLUE_C),
                src_hdr.animate.set_color(WHITE),
            ]
            for r_idx in reuse_indices:
                r_rect, r_div, r_hdr, _, _ = grid_parts[r_idx]
                finish_anims.extend([
                    r_rect.animate.set_color(BLUE_C),
                    r_div.animate.set_color(BLUE_C),
                    r_hdr.animate.set_color(WHITE),
                ])

            self.play(*finish_anims, run_time=0.48)
            self.remove(src_chk)
            src_grp.add(src_chk)
            self.wait(0.8)
            self.next_slide()

        # Слайд 52: Шаг (1) — помещаем V_1(\varepsilon) в \mathcal{S} (не отмечено)
        st52 = make_status_line([
            Text("(1):", font_size=15, color=BLUE_C),
            Text("помещаем", font_size=15, color=WHITE),
            MathTex(r"V_1(\varepsilon)", font_size=17, color=BLUE_C),
            Text("в", font_size=15, color=WHITE),
            MathTex(r"\mathcal{S}", font_size=17, color=BLUE_C),
            Text("(не отмечено).", font_size=15, color=WHITE),
        ])
        curr_status[0] = st52
        reveal_box(0, extra_anims=[Write(ex59_hdr), Write(ex59_gram), FadeIn(st52)])
        self.wait(0.8)
        self.next_slide()

        # Слайд 53: Отмечаем V_1(\varepsilon) -> добавляем V_1(S)
        run_alg59_mark_step(
            0,
            [
                Text("(2) Отмечаем", font_size=15, color=BLUE_C),
                MathTex(r"V_1(\varepsilon):", font_size=17, color=RED),
                MathTex(r"\mathrm{GOTO}(a)=\mathrm{GOTO}(b)=\varnothing,", font_size=16, color=RED),
                MathTex(r"\mathrm{GOTO}(S)=V_1(S)", font_size=16, color=BLUE_C),
                Text("(добавляем).", font_size=15, color=WHITE),
            ],
            new_indices=(1,)
        )

        # Слайд 54: Отмечаем V_1(S) -> добавляем V_1(Sa)
        run_alg59_mark_step(
            1,
            [
                Text("(2) Отмечаем", font_size=15, color=BLUE_C),
                MathTex(r"V_1(S):", font_size=17, color=RED),
                MathTex(r"\mathrm{GOTO}(a)=V_1(Sa)", font_size=16, color=BLUE_C),
                Text("(добавляем),", font_size=15, color=WHITE),
                MathTex(r"\mathrm{GOTO}(b)=\mathrm{GOTO}(S)=\varnothing.", font_size=16, color=RED),
            ],
            new_indices=(2,)
        )

        # Слайд 55: Отмечаем V_1(Sa) -> добавляем V_1(SaS)
        run_alg59_mark_step(
            2,
            [
                Text("(2) Отмечаем", font_size=15, color=BLUE_C),
                MathTex(r"V_1(Sa):", font_size=17, color=RED),
                MathTex(r"\mathrm{GOTO}(a)=\mathrm{GOTO}(b)=\varnothing,", font_size=16, color=RED),
                MathTex(r"\mathrm{GOTO}(S)=V_1(SaS)", font_size=16, color=BLUE_C),
                Text("(добавляем).", font_size=15, color=WHITE),
            ],
            new_indices=(3,)
        )

        # Слайд 56: Отмечаем V_1(SaS) -> добавляем V_1(SaSa) и V_1(SaSb)
        run_alg59_mark_step(
            3,
            [
                Text("(2) Отмечаем", font_size=15, color=BLUE_C),
                MathTex(r"V_1(SaS):", font_size=17, color=RED),
                MathTex(r"\mathrm{GOTO}(a)=V_1(SaSa),\ \mathrm{GOTO}(b)=V_1(SaSb)", font_size=16, color=BLUE_C),
                Text("(добавляем),", font_size=15, color=WHITE),
                MathTex(r"\mathrm{GOTO}(S)=\varnothing.", font_size=16, color=RED),
            ],
            new_indices=(4, 5)
        )

        # Слайд 57: Отмечаем V_1(SaSa) -> добавляем V_1(SaSaS)
        run_alg59_mark_step(
            4,
            [
                Text("(2) Отмечаем", font_size=15, color=BLUE_C),
                MathTex(r"V_1(SaSa):", font_size=17, color=RED),
                MathTex(r"\mathrm{GOTO}(a)=\mathrm{GOTO}(b)=\varnothing,", font_size=16, color=RED),
                MathTex(r"\mathrm{GOTO}(S)=V_1(SaSaS)", font_size=16, color=BLUE_C),
                Text("(добавляем).", font_size=15, color=WHITE),
            ],
            new_indices=(6,)
        )

        # Слайд 58: Отмечаем V_1(SaSb) -> все переходы пусты
        run_alg59_mark_step(
            5,
            [
                Text("(2) Отмечаем", font_size=15, color=BLUE_C),
                MathTex(r"V_1(SaSb):", font_size=17, color=RED),
                MathTex(r"\mathrm{GOTO}(a)=\mathrm{GOTO}(b)=\mathrm{GOTO}(S)=\varnothing.", font_size=16, color=RED),
            ]
        )

        # Слайд 59: Отмечаем V_1(SaSaS) -> GOTO(a) = V_1(SaSa) (уже в \mathcal{S}), GOTO(b) = V_1(SaSaSb)
        run_alg59_mark_step(
            6,
            [
                Text("(2) Отмечаем", font_size=15, color=BLUE_C),
                MathTex(r"V_1(SaSaS):", font_size=17, color=RED),
                MathTex(r"\mathrm{GOTO}(a)=V_1(SaSa)", font_size=16, color=GREEN),
                Text("(уже в", font_size=15, color=WHITE),
                MathTex(r"\mathcal{S}", font_size=17, color=BLUE_C),
                Text("),", font_size=15, color=WHITE),
                MathTex(r"\mathrm{GOTO}(b)=V_1(SaSaSb)", font_size=16, color=BLUE_C),
                Text("(добавляем).", font_size=15, color=WHITE),
            ],
            new_indices=(7,),
            reuse_indices=(4,)
        )

        # Слайд 60: Отмечаем V_1(SaSaSb) -> все переходы пусты, алгоритм завершён
        run_alg59_mark_step(
            7,
            [
                Text("(2)–(3) Отмечаем", font_size=15, color=BLUE_C),
                MathTex(r"V_1(SaSaSb):", font_size=17, color=RED),
                MathTex(r"\mathrm{GOTO}(a)=\mathrm{GOTO}(b)=\mathrm{GOTO}(S)=\varnothing.", font_size=16, color=RED),
                Text("Все множества отмечены!", font_size=15, color=WHITE),
            ]
        )

        # =====================================================================
        # СЛАЙД 61: Итоговая подпись под множествами и их сжатие к своим центрам
        #           с превращением в состояния T_0, T_1, ..., T_7
        # =====================================================================
        s61_l1 = align_inline_row([
            Text("Эти множества и будут ядрами в таблице разбора, а", font_size=16, color=WHITE),
            MathTex(r"\mathrm{GOTO}", font_size=19, color=BLUE_C),
            Text("— готовая таблица переходов.", font_size=16, color=WHITE),
        ], buff=0.07)
        s61_l2 = Text(
            "Осталось прописать, как в них нужно действовать.",
            font_size=16,
            color=BLUE_C
        )
        s61_note = VGroup(s61_l1, s61_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        fit_w(s61_note, 11.20)
        s61_note.move_to(np.array([-4.90, -3.00, 0]), aligned_edge=LEFT)

        self.play(Write(s61_note), run_time=1.2)
        self.wait(1.0)

        t_state_mobs = VGroup()
        collapse_anims = []
        if curr_status[0] is not None:
            collapse_anims.append(FadeOut(curr_status[0]))
            curr_status[0] = None

        for idx in range(8):
            box_grp = grid_boxes[idx]
            t_lbl = MathTex(rf"T_{idx}", font_size=42, color=YELLOW).move_to(box_grp.get_center())
            t_state_mobs.add(t_lbl)
            collapse_anims.append(ReplacementTransform(box_grp, t_lbl))

        self.play(*collapse_anims, run_time=1.35)
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 62: Заголовок "Заполнение таблицы разбора", исчезновение
        #           предыдущих заголовков и подписи; T_0..T_7 выстраиваются
        #           в вертикальную башню в столбце будущей таблицы разбора
        # =====================================================================
        act_hdr_62 = Text("Заполнение таблицы разбора", font_size=28, color=BLUE_C)
        act_hdr_62.move_to(np.array([-6.0, 3.32, 0]), aligned_edge=LEFT)

        act_tbl_left = -3.50
        act_col_widths = [0.62, 0.66, 0.66, 0.66, 0.66, 0.66, 0.66]
        act_tbl_w = sum(act_col_widths)  # 4.58
        act_tbl_right = act_tbl_left + act_tbl_w  # 1.08
        act_tbl_cx = 0.5 * (act_tbl_left + act_tbl_right)

        act_tbl_top = 2.65
        act_tbl_h = 4.40
        act_tbl_bot = act_tbl_top - act_tbl_h  # -1.75
        act_num_rows = 10
        act_num_cols = 7
        act_row_h = act_tbl_h / act_num_rows  # 0.44

        act_col_edges_x = [act_tbl_left]
        for cw in act_col_widths:
            act_col_edges_x.append(act_col_edges_x[-1] + cw)
        act_col_cx = [
            0.5 * (act_col_edges_x[c] + act_col_edges_x[c + 1])
            for c in range(act_num_cols)
        ]
        act_row_cy = [
            act_tbl_top - (r + 0.5) * act_row_h
            for r in range(act_num_rows)
        ]

        act_state_mobs = []
        tower_anims = []
        for idx in range(8):
            target_t = MathTex(rf"T_{idx}", font_size=19, color=YELLOW).move_to(
                np.array([act_col_cx[0], act_row_cy[2 + idx], 0])
            ).set_z_index(5)
            act_state_mobs.append(target_t)
            tower_anims.append(ReplacementTransform(t_state_mobs[idx], target_t))

        self.play(
            FadeOut(ex59_hdr),
            FadeOut(ex59_gram),
            FadeOut(s61_note),
            Write(act_hdr_62),
            *tower_anims,
            run_time=1.25
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 63: Появление пустой таблицы разбора (заполнены только T_0..T_7
        #           и верхние заголовки f, g, a, b, \varepsilon | a, b, S)
        # =====================================================================
        act_data_w = act_col_edges_x[7] - act_col_edges_x[1]
        act_data_cx = 0.5 * (act_col_edges_x[1] + act_col_edges_x[7])

        act_bgs_group = VGroup(
            Rectangle(
                width=act_col_widths[0], height=act_row_h,
                stroke_width=0, fill_color=DARK_CELL_GREY, fill_opacity=1.0
            ).move_to(np.array([act_col_cx[0], act_row_cy[0], 0])),
            Rectangle(
                width=act_data_w, height=2 * act_row_h,
                stroke_width=0, fill_color=DARKEST_BLUE, fill_opacity=1.0
            ).move_to(np.array([act_data_cx, act_tbl_top - act_row_h, 0])),
            Rectangle(
                width=act_col_widths[0], height=9 * act_row_h,
                stroke_width=0, fill_color=DARKEST_BLUE, fill_opacity=1.0
            ).move_to(np.array([act_col_cx[0], act_tbl_top - 5.5 * act_row_h, 0])),
        ).set_z_index(0)

        act_grid_lines = VGroup()
        act_grid_lines.add(Rectangle(
            width=act_tbl_w,
            height=act_tbl_h,
            color=BLUE_C,
            stroke_width=2.2
        ).move_to(np.array([act_tbl_cx, 0.5 * (act_tbl_top + act_tbl_bot), 0])))

        for r in range(1, act_num_rows):
            y_ln = act_tbl_top - r * act_row_h
            sw = 2.0 if r == 2 else 1.3
            act_grid_lines.add(Line(
                np.array([act_tbl_left, y_ln, 0]),
                np.array([act_tbl_right, y_ln, 0]),
                color=BLUE_C,
                stroke_width=sw,
                stroke_opacity=0.85 if r == 2 else 0.55
            ))

        for c in range(1, act_num_cols):
            x_ln = act_col_edges_x[c]
            y_start = act_tbl_top if c in (1, 4) else (act_tbl_top - act_row_h)
            sw = 2.2 if c == 4 else 1.3
            act_grid_lines.add(Line(
                np.array([x_ln, y_start, 0]),
                np.array([x_ln, act_tbl_bot, 0]),
                color=BLUE_C,
                stroke_width=sw,
                stroke_opacity=0.90 if c == 4 else 0.55
            ))
        act_grid_lines.set_z_index(2)

        act_hdr_entries = VGroup(
            Text("LR(1)", font_size=13, color=WHITE).move_to(
                np.array([act_col_cx[0], act_row_cy[0], 0])
            ),
            MathTex("f", font_size=21, color=WHITE).move_to(
                np.array([0.5 * (act_col_edges_x[1] + act_col_edges_x[4]), act_row_cy[0], 0])
            ),
            MathTex("g", font_size=21, color=WHITE).move_to(
                np.array([0.5 * (act_col_edges_x[4] + act_col_edges_x[7]), act_row_cy[0], 0])
            ),
        )
        for c_i, tex_s in enumerate(["a", "b", r"\varepsilon", "a", "b", "S"], start=1):
            hdr_col = BLUE_C if tex_s in ("a", "b", r"\varepsilon") else WHITE
            act_hdr_entries.add(
                MathTex(tex_s, font_size=19, color=hdr_col).move_to(
                    np.array([act_col_cx[c_i], act_row_cy[1], 0])
                )
            )
        act_hdr_entries.set_z_index(5)

        self.play(
            FadeIn(act_bgs_group),
            Create(act_grid_lines),
            Write(act_hdr_entries),
            run_time=1.2
        )
        self.wait(0.8)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 64: Справа — алгоритм построения таблицы действий f;
        #           слева — окно просмотра ситуаций и треугольник к T_0
        # =====================================================================
        alg_f_left = 1.42
        alg_f_max_w = 5.35
        rule_indent = 0.24

        alg_f_hdr = align_inline_row([
            Text("Построение таблицы действий", font_size=19, color=BLUE_C),
            MathTex("f", font_size=22, color=WHITE),
        ], buff=0.08)
        fit_w(alg_f_hdr, alg_f_max_w)
        alg_f_hdr.move_to(np.array([alg_f_left, act_tbl_top, 0]), aligned_edge=UL)

        alg_f_sub = align_inline_row([
            Text("Для", font_size=14, color=WHITE),
            MathTex(r"T", r" = V_k(\gamma)", font_size=16),
            Text("и", font_size=14, color=WHITE),
            MathTex(r"u \in \Sigma^{\leq k}:", font_size=16, color=GREEN),
        ], buff=0.07)
        alg_f_sub[1][0].set_color(YELLOW)
        alg_f_sub[1][1].set_color(BLUE_C)
        alg_f_sub.next_to(alg_f_hdr, DOWN, buff=0.12, aligned_edge=LEFT)

        # Пункт 1: shift
        rf1_l1 = align_inline_row([
            Text("1)", font_size=14, color=BLUE_C),
            MathTex(r"f(", r"T", r", ", r"u", r") = s", font_size=16),
            Text("(", font_size=14, color=BLUE_C),
            MathTex(r"\mathrm{shift}", font_size=16, color=WHITE),
            Text("), если", font_size=14, color=BLUE_C),
        ], buff=0.06)
        rf1_l1[1][0].set_color(WHITE)
        rf1_l1[1][1].set_color(YELLOW)
        rf1_l1[1][2].set_color(WHITE)
        rf1_l1[1][3].set_color(GREEN)
        rf1_l1[1][4].set_color(WHITE)

        rf1_l2 = align_inline_row([
            make_lr_item("A", r"\beta_1", r"\beta_2", "v", font_size=15),
            MathTex(r"\in ", r"T", r",\ \beta_2 \neq \varepsilon", font_size=15),
        ], buff=0.05)
        rf1_l2[1][0].set_color(WHITE)
        rf1_l2[1][1].set_color(YELLOW)
        rf1_l2[1][2].set_color(WHITE)

        rf1_l3 = align_inline_row([
            Text("и", font_size=14, color=BLUE_C),
            MathTex(r"u \in \mathrm{EFF}_k(\beta_2 v);", font_size=15, color=GREEN),
        ], buff=0.06)
        alg_f_rule_shift = VGroup(rf1_l1, rf1_l2, rf1_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        rf1_l2.shift(RIGHT * rule_indent)
        rf1_l3.shift(RIGHT * rule_indent)
        fit_w(alg_f_rule_shift, alg_f_max_w)

        # Пункт 2: reduce i
        rf2_l1 = align_inline_row([
            Text("2)", font_size=14, color=BLUE_C),
            MathTex(r"f(", r"T", r", ", r"u", r") = r i", font_size=16),
            Text("(", font_size=14, color=BLUE_C),
            MathTex(r"\mathrm{reduce}\ i", font_size=16, color=WHITE),
            Text("), если", font_size=14, color=BLUE_C),
        ], buff=0.06)
        rf2_l1[1][0].set_color(WHITE)
        rf2_l1[1][1].set_color(YELLOW)
        rf2_l1[1][2].set_color(WHITE)
        rf2_l1[1][3].set_color(GREEN)
        rf2_l1[1][4].set_color(WHITE)

        rf2_l2 = align_inline_row([
            make_lr_item("A", r"\beta", "", "u", font_size=15),
            MathTex(r"\in ", r"T", font_size=15),
        ], buff=0.05)
        rf2_l2[1][0].set_color(WHITE)
        rf2_l2[1][1].set_color(YELLOW)

        rf2_l3 = align_inline_row([
            Text("и", font_size=14, color=BLUE_C),
            MathTex(r"(i)\ A \rightarrow \beta \in P\ (i \geq 1);", font_size=15, color=BLUE_C),
        ], buff=0.06)
        alg_f_rule_reduce = VGroup(rf2_l1, rf2_l2, rf2_l3).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        rf2_l2.shift(RIGHT * rule_indent)
        rf2_l3.shift(RIGHT * rule_indent)
        fit_w(alg_f_rule_reduce, alg_f_max_w)

        # Пункт 3: accept
        rf3_l1 = align_inline_row([
            Text("3)", font_size=14, color=BLUE_C),
            MathTex(r"f(", r"T", r", ", r"\varepsilon", r") = ", r"\mathrm{acc}", font_size=16),
            Text("(", font_size=14, color=BLUE_C),
            MathTex(r"\mathrm{accept}", font_size=16, color=GREEN),
            Text("), если", font_size=14, color=BLUE_C),
        ], buff=0.06)
        rf3_l1[1][0].set_color(WHITE)
        rf3_l1[1][1].set_color(YELLOW)
        rf3_l1[1][2].set_color(WHITE)
        rf3_l1[1][3].set_color(GREEN)
        rf3_l1[1][4].set_color(WHITE)
        rf3_l1[1][5].set_color(GREEN)

        rf3_l2 = align_inline_row([
            make_lr_item("S'", "S", "", r"\varepsilon", font_size=15),
            MathTex(r"\in ", r"T", font_size=15),
            Text("и", font_size=14, color=BLUE_C),
            MathTex(r"u = \varepsilon;", font_size=15, color=GREEN),
        ], buff=0.05)
        rf3_l2[1][0].set_color(WHITE)
        rf3_l2[1][1].set_color(YELLOW)

        alg_f_rule_acc = VGroup(rf3_l1, rf3_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        rf3_l2.shift(RIGHT * rule_indent)
        fit_w(alg_f_rule_acc, alg_f_max_w)

        # Пункт 4: error
        rf4_l1 = align_inline_row([
            Text("4)", font_size=14, color=BLUE_C),
            MathTex(r"f(", r"T", r", ", r"u", r") = ", r"\mathrm{error}", font_size=16),
            Text("в остальных случаях", font_size=14, color=BLUE_C),
        ], buff=0.06)
        rf4_l1[1][0].set_color(WHITE)
        rf4_l1[1][1].set_color(YELLOW)
        rf4_l1[1][2].set_color(WHITE)
        rf4_l1[1][3].set_color(GREEN)
        rf4_l1[1][4].set_color(WHITE)
        rf4_l1[1][5].set_color(RED)

        rf4_l2 = Text("(клетка остаётся пустой).", font_size=14, color=BLUE_C)
        alg_f_rule_err = VGroup(rf4_l1, rf4_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        rf4_l2.shift(RIGHT * rule_indent)
        fit_w(alg_f_rule_err, alg_f_max_w)

        alg_f_rules_list = [alg_f_rule_shift, alg_f_rule_reduce, alg_f_rule_acc, alg_f_rule_err]
        alg_f_rules_grp = VGroup(*alg_f_rules_list).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        alg_f_rules_grp.next_to(alg_f_sub, DOWN, buff=0.14, aligned_edge=LEFT)

        alg_f_gram = MathTex(
            r"(0)\ S' \rightarrow S,\quad (1)\ S \rightarrow SaSb,\quad (2)\ S \rightarrow \varepsilon",
            font_size=16,
            color=BLUE_C
        )
        fit_w(alg_f_gram, alg_f_max_w)
        alg_f_gram.next_to(alg_f_rules_grp, DOWN, buff=0.22, aligned_edge=LEFT)

        alg_f_panel = VGroup(alg_f_hdr, alg_f_sub, alg_f_rules_grp, alg_f_gram)

        # --- Левое окно просмотра ситуаций (динамическая высота + треугольник к T_i) ---
        gamma_tokens_list = [
            [r"\varepsilon"],
            ["S"],
            ["S", "a"],
            ["S", "a", "S"],
            ["S", "a", "S", "a"],
            ["S", "a", "S", "b"],
            ["S", "a", "S", "a", "S"],
            ["S", "a", "S", "a", "S", "b"],
        ]

        def build_act_situations(idx_state):
            _, items_specs = all_sets_data[idx_state]
            grp = VGroup(*[
                make_lr_item(lhs, b1, b2, la, font_size=16)
                for lhs, b1, b2, la in items_specs
            ]).arrange(DOWN, aligned_edge=LEFT, buff=0.09)
            grp.set_z_index(4)
            return grp

        probe_sits = [build_act_situations(i) for i in range(8)]
        act_pad_x = 0.18
        act_pad_y = 0.14
        act_hdr_h = 0.38

        act_box_w = max(g.width for g in probe_sits) + 2 * act_pad_x
        act_box_right = -4.25
        act_box_left = act_box_right - act_box_w
        act_box_cx = 0.5 * (act_box_left + act_box_right)
        act_box_top = 1.32
        act_div_y = act_box_top - act_hdr_h
        act_hdr_cy = 0.5 * (act_box_top + act_div_y)

        act_body_hs = [g.height + 2 * act_pad_y for g in probe_sits]
        act_box_hs = [act_hdr_h + bh for bh in act_body_hs]
        act_box_bots = [act_box_top - h for h in act_box_hs]
        act_body_cys = [act_div_y - bh / 2.0 for bh in act_body_hs]

        def make_act_box(h):
            return Rectangle(
                width=act_box_w,
                height=h,
                color=BLUE_C,
                stroke_width=2.2
            ).move_to(np.array([act_box_cx, act_box_top - h / 2.0, 0])).set_z_index(10)

        def make_act_tri(bot_y, target_y):
            return Polygon(
                np.array([act_box_right, act_box_top - 0.08, 0]),
                np.array([act_box_right, bot_y + 0.18, 0]),
                np.array([act_tbl_left, target_y, 0]),
                color=BLUE_C,
                stroke_width=2.0
            ).set_z_index(10)

        def make_act_box_hdr(idx_state):
            toks = gamma_tokens_list[idx_state]
            parts = [r"\gamma = "] + toks
            m = MathTex(*parts, font_size=18)
            m[0].set_color(WHITE)
            for j, tok in enumerate(toks, start=1):
                m[j].set_color(WHITE if tok == "S" else BLUE_C)
            fit_w(m, act_box_w - 0.22)
            m.move_to(np.array([act_box_cx, act_hdr_cy, 0]))
            m.set_z_index(8)
            return m

        act_box = make_act_box(act_box_hs[0])
        act_div = Line(
            np.array([act_box_left, act_div_y, 0]),
            np.array([act_box_right, act_div_y, 0]),
            color=BLUE_C,
            stroke_width=2.0
        ).set_z_index(10)
        act_tri = make_act_tri(act_box_bots[0], act_row_cy[2])

        # Маски обрезки сверху и снизу (не перекрывают "ФЯиТ" внизу)
        act_mask_h = 1.40
        act_top_mask = Rectangle(
            width=act_box_w - 0.04,
            height=act_mask_h,
            stroke_width=0,
            fill_color=BLACK,
            fill_opacity=1.0
        ).move_to(np.array([act_box_cx, act_div_y + act_mask_h / 2.0 + 0.01, 0])).set_z_index(6)

        act_bot_mask = Rectangle(
            width=act_box_w - 0.04,
            height=act_mask_h,
            stroke_width=0,
            fill_color=BLACK,
            fill_opacity=1.0
        ).move_to(np.array([act_box_cx, act_box_bots[0] - act_mask_h / 2.0 - 0.01, 0])).set_z_index(6)

        curr_act_hdr = make_act_box_hdr(0)
        curr_act_sits = probe_sits[0].move_to(np.array([act_box_cx, act_body_cys[0], 0]))
        self.add(act_top_mask, act_bot_mask)

        self.play(
            Write(alg_f_panel),
            Create(act_box),
            Create(act_div),
            Create(act_tri),
            Write(curr_act_hdr),
            Write(curr_act_sits),
            run_time=1.4
        )
        # Сохраняем эталонное состояние каждого пункта правила (цвета всех глифов Text и MathTex)
        for rule_grp in alg_f_rules_list:
            rule_grp.save_state()

        self.wait(1.0)
        self.next_slide()

        # =====================================================================
        # СЛАЙДЫ 65–72: Последовательный обход T_0..T_7 треугольником и окном
        #               ситуаций с заполнением таблицы действий f
        # =====================================================================
        act_hl_row_hdr = Rectangle(
            width=act_col_widths[0], height=act_row_h,
            stroke_width=0, fill_color=LIGHT_HDR_BLUE, fill_opacity=1.0
        ).set_z_index(1.0)
        act_hl_row_bar = Rectangle(
            width=act_data_w, height=act_row_h,
            stroke_width=0, fill_color=DARK_CELL_GREY, fill_opacity=1.0
        ).set_z_index(0.5)
        act_hl_col_hdr = Rectangle(
            width=act_col_widths[1], height=act_row_h,
            stroke_width=0, fill_color=LIGHT_HDR_BLUE, fill_opacity=1.0
        ).set_z_index(1.0)
        act_hl_col_bar = Rectangle(
            width=act_col_widths[1], height=8 * act_row_h,
            stroke_width=0, fill_color=DARK_CELL_GREY, fill_opacity=1.0
        ).set_z_index(0.5)
        act_hl_inter = Rectangle(
            width=act_col_widths[1], height=act_row_h,
            stroke_width=0, fill_color=INTER_CELL_GREY, fill_opacity=1.0
        ).set_z_index(1.0)

        act_readout_pos = np.array([act_tbl_cx, act_tbl_bot - 0.44, 0])

        def make_act_note(st_idx, la_tex, res_tex, res_col, eff_tex=None):
            parts = []
            cols = []
            if eff_tex is not None:
                parts.extend([eff_tex, r" \Rightarrow "])
                cols.extend([GREEN, WHITE])
            parts.extend([r"f(", rf"T_{st_idx}", r",\, ", la_tex, r") = ", res_tex])
            cols.extend([WHITE, YELLOW, WHITE, GREEN, WHITE, res_col])
            m = MathTex(*parts, font_size=18)
            for sub, c in zip(m, cols):
                sub.set_color(c)
            m.move_to(act_readout_pos)
            return m

        # Спецификация заполнения f по состояниям T_0..T_7:
        # (col_idx, la_tex, cell_tex, cell_color, sit_indices, rule_idx, eff_tex)
        # rule_idx: 0 -> shift, 1 -> reduce, 2 -> accept
        action_fill_plan = [
            # T_0: V_1(\varepsilon)
            [
                (1, "a", "r2", WHITE, [4], 1, None),
                (3, r"\varepsilon", "r2", WHITE, [2], 1, None),
            ],
            # T_1: V_1(S)
            [
                (1, "a", "s", WHITE, [1, 2], 0, r"\mathrm{EFF}_1(aSb)=\{a\}"),
                (3, r"\varepsilon", r"\mathrm{acc}", GREEN, [0], 2, None),
            ],
            # T_2: V_1(Sa)
            [
                (1, "a", "r2", WHITE, [5], 1, None),
                (2, "b", "r2", WHITE, [3], 1, None),
            ],
            # T_3: V_1(SaS)
            [
                (1, "a", "s", WHITE, [2, 3], 0, r"\mathrm{EFF}_1(aSb)=\{a\}"),
                (2, "b", "s", WHITE, [0, 1], 0, r"\mathrm{EFF}_1(b)=\{b\}"),
            ],
            # T_4: V_1(SaSa)
            [
                (1, "a", "r2", WHITE, [5], 1, None),
                (2, "b", "r2", WHITE, [3], 1, None),
            ],
            # T_5: V_1(SaSb)
            [
                (1, "a", "r1", WHITE, [1], 1, None),
                (3, r"\varepsilon", "r1", WHITE, [0], 1, None),
            ],
            # T_6: V_1(SaSaS)
            [
                (1, "a", "s", WHITE, [2, 3], 0, r"\mathrm{EFF}_1(aSb)=\{a\}"),
                (2, "b", "s", WHITE, [0, 1], 0, r"\mathrm{EFF}_1(b)=\{b\}"),
            ],
            # T_7: V_1(SaSaSb)
            [
                (1, "a", "r1", WHITE, [1], 1, None),
                (2, "b", "r1", WHITE, [0], 1, None),
            ],
        ]

        filled_f_entries = VGroup()
        act_scroll_dy = 1.15

        for st_idx in range(8):
            r_row = 2 + st_idx
            y_row = act_row_cy[r_row]

            # Для T_1..T_7 съезжаем треугольником, подгоняем окно и прокручиваем ситуации
            if st_idx > 0:
                next_hdr = make_act_box_hdr(st_idx)
                next_sits = probe_sits[st_idx].move_to(np.array([act_box_cx, act_body_cys[st_idx], 0]))
                self.play(
                    Transform(act_box, make_act_box(act_box_hs[st_idx])),
                    Transform(act_tri, make_act_tri(act_box_bots[st_idx], y_row)),
                    act_bot_mask.animate.move_to(
                        np.array([act_box_cx, act_box_bots[st_idx] - act_mask_h / 2.0 - 0.01, 0])
                    ),
                    ReplacementTransform(curr_act_hdr, next_hdr),
                    FadeOut(curr_act_sits, shift=UP * act_scroll_dy),
                    FadeIn(next_sits, shift=UP * act_scroll_dy),
                    run_time=0.80
                )
                curr_act_hdr = next_hdr
                curr_act_sits = next_sits

            for sit_m in curr_act_sits:
                sit_m.save_state()

            # Подсвечиваем строку текущего состояния T_i
            act_hl_row_hdr.move_to(np.array([act_col_cx[0], y_row, 0]))
            act_hl_row_bar.move_to(np.array([act_data_cx, y_row, 0]))
            self.play(
                FadeIn(act_hl_row_hdr),
                FadeIn(act_hl_row_bar),
                act_state_mobs[st_idx].animate.set_color(RED),
                run_time=0.38
            )

            # Просматриваем порождающие ситуации, подсвечиваем сработавший пункт красным и заполняем f
            for col_idx, la_tex, cell_tex, cell_col, sit_indices, rule_idx, eff_tex in action_fill_plan[st_idx]:
                act_hl_col_hdr.move_to(np.array([act_col_cx[col_idx], act_row_cy[1], 0]))
                act_hl_col_bar.move_to(np.array([act_col_cx[col_idx], act_tbl_top - 6.0 * act_row_h, 0]))
                act_hl_inter.move_to(np.array([act_col_cx[col_idx], y_row, 0]))

                cell_fs = 16 if "acc" in cell_tex else 18
                cell_mob = MathTex(cell_tex, font_size=cell_fs, color=cell_col).move_to(
                    np.array([act_col_cx[col_idx], y_row, 0])
                ).set_z_index(5)
                filled_f_entries.add(cell_mob)

                note_mob = make_act_note(st_idx, la_tex, cell_tex, cell_col, eff_tex=eff_tex)
                hl_sit_anims = [curr_act_sits[idx_s].animate.set_color(RED) for idx_s in sit_indices]

                self.play(
                    FadeIn(act_hl_col_hdr),
                    FadeIn(act_hl_col_bar),
                    FadeIn(act_hl_inter),
                    alg_f_rules_list[rule_idx].animate.set_color(RED),
                    Write(cell_mob),
                    Write(note_mob),
                    *hl_sit_anims,
                    run_time=0.55
                )
                self.wait(0.55)

                restore_anims = [
                                    FadeOut(act_hl_col_hdr),
                                    FadeOut(act_hl_col_bar),
                                    FadeOut(act_hl_inter),
                                    FadeOut(note_mob),
                                    Restore(alg_f_rules_list[rule_idx]),
                                ] + [Restore(curr_act_sits[idx_s]) for idx_s in sit_indices]

                self.play(*restore_anims, run_time=0.35)

            # Снимаем подсветку строки T_i
            self.play(
                FadeOut(act_hl_row_hdr),
                FadeOut(act_hl_row_bar),
                act_state_mobs[st_idx].animate.set_color(YELLOW),
                run_time=0.35
            )
            self.wait(0.45)
            self.next_slide()

        # =====================================================================
        # СЛАЙД 73: Переносим готовые переходы GOTO в таблицу g —
        #           полная управляющая LR(1)-таблица собрана
        # =====================================================================
        g_fill_specs = [
            (0, 6, "T_1"),
            (1, 4, "T_2"),
            (2, 6, "T_3"),
            (3, 4, "T_4"),
            (3, 5, "T_5"),
            (4, 6, "T_6"),
            (6, 4, "T_4"),
            (6, 5, "T_7"),
        ]
        filled_g_entries = VGroup(*[
            MathTex(val, font_size=18, color=YELLOW).move_to(
                np.array([act_col_cx[c_i], act_row_cy[2 + st_i], 0])
            ).set_z_index(5)
            for st_i, c_i, val in g_fill_specs
        ])

        g_done_note = align_inline_row([
            Text("Добавляем переходы", font_size=16, color=BLUE_C),
            MathTex(r"g = \mathrm{GOTO}", font_size=19, color=WHITE),
            Text("— управляющая таблица готова!", font_size=16, color=WHITE),
        ], buff=0.07)
        g_done_note.move_to(np.array([act_tbl_cx, act_tbl_bot - 0.52, 0]))

        self.remove(act_top_mask, act_bot_mask)
        self.play(
            FadeOut(act_box),
            FadeOut(act_div),
            FadeOut(act_tri),
            FadeOut(curr_act_hdr),
            FadeOut(curr_act_sits),
            Write(filled_g_entries),
            Write(g_done_note),
            run_time=1.2
        )
        self.wait(1.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 74: Всё исчезает
        # =====================================================================
        self.play(
            FadeOut(act_hdr_62),
            FadeOut(act_bgs_group),
            FadeOut(act_grid_lines),
            FadeOut(act_hdr_entries),
            *[FadeOut(m) for m in act_state_mobs],
            FadeOut(filled_f_entries),
            FadeOut(filled_g_entries),
            FadeOut(alg_f_panel),
            FadeOut(g_done_note),
            FadeOut(short_title),
            run_time=0.9
        )
        self.wait(0.5)
        self.next_slide()

        # =====================================================================
        # СЛАЙД 75: "Спасибо за внимание!"
        # =====================================================================
        thanks_text = Text("Спасибо за внимание!", font_size=44, color=BLUE_C)
        thanks_text.move_to(ORIGIN)
        self.play(Write(thanks_text), run_time=1.0)
        self.wait(2.0)
        self.next_slide()


if __name__ == "__main__":
    scene = FormalLanguages_13_05()
    scene.render()
