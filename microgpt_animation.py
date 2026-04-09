"""
Manim animation: Step-by-step visual explanation of microgpt.py
Each scene explains one conceptual block of the algorithm.
Run with:  manim -pql microgpt_animation.py MicroGPTFull
"""
from manim import *

BLUE_DARK  = "#1565C0"
GREEN_DARK = "#2E7D32"
ORANGE_D   = "#E65100"
PURPLE_D   = "#6A1B9A"
TEAL_D     = "#00695C"
RED_D      = "#B71C1C"


# ─────────────────────────────────────────────────────────────────────────────
# Helper utilities
# ─────────────────────────────────────────────────────────────────────────────

def code_box(text, color=WHITE, font_size=20, bg=BLACK):
    """Return a Code-styled rectangle with monospace text."""
    code = Text(text, font="Monospace", font_size=font_size, color=color)
    box  = SurroundingRectangle(code, color=GREY, buff=0.18, corner_radius=0.1,
                                fill_color=bg, fill_opacity=0.85)
    return VGroup(box, code)

def label_arrow(start, end, label, color=YELLOW):
    arr = Arrow(start, end, buff=0.05, color=color, stroke_width=2,
                max_tip_length_to_length_ratio=0.15)
    lbl = Text(label, font_size=14, color=color).next_to(arr, UP, buff=0.05)
    return VGroup(arr, lbl)

def section_title(text):
    t = Text(text, font_size=30, color=YELLOW, weight=BOLD)
    line = Line(t.get_left(), t.get_right(), color=YELLOW, stroke_width=1)
    line.next_to(t, DOWN, buff=0.05)
    return VGroup(t, line)


# ─────────────────────────────────────────────────────────────────────────────
# Scene 0 – Title card
# ─────────────────────────────────────────────────────────────────────────────
class Scene00_Title(Scene):
    def construct(self):
        title = Text("microGPT", font_size=72, color=BLUE, weight=BOLD)
        sub   = Text("The most atomic GPT in pure Python — line by line",
                     font_size=24, color=GREY_A)
        auth  = Text("@karpathy  ·  animated explanation", font_size=18, color=GREY_B)
        VGroup(title, sub, auth).arrange(DOWN, buff=0.4).move_to(ORIGIN)

        self.play(Write(title), run_time=1.2)
        self.play(FadeIn(sub, shift=UP*0.3), run_time=0.8)
        self.play(FadeIn(auth), run_time=0.5)
        self.wait(2)

        # Show the 6 conceptual blocks
        blocks = VGroup(*[
            Text(t, font_size=20, color=c)
            for t, c in [
                ("1. Dataset & Tokeniser", BLUE),
                ("2. Autograd  (Value)",   GREEN),
                ("3. Model Weights",       ORANGE),
                ("4. GPT Forward Pass",    PURPLE),
                ("5. Training Loop",       TEAL),
                ("6. Inference",           RED),
            ]
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        blocks.shift(DOWN*0.5)

        self.play(FadeOut(VGroup(title, sub, auth)))
        self.play(LaggedStart(*[FadeIn(b, shift=RIGHT*0.2) for b in blocks],
                              lag_ratio=0.15), run_time=1.8)
        self.wait(2)


# ─────────────────────────────────────────────────────────────────────────────
# Scene 1 – Dataset & Tokeniser
# ─────────────────────────────────────────────────────────────────────────────
class Scene01_DatasetTokenizer(Scene):
    def construct(self):
        title = section_title("Step 1 · Dataset & Tokeniser").to_edge(UP, buff=0.3)
        self.play(Write(title))

        # ── Dataset ──────────────────────────────────────────────────────────
        ds_code = code_box(
            'docs = [line.strip() for line in open("input.txt")]\n'
            'random.shuffle(docs)',
            color=BLUE_B, font_size=18)
        ds_code.next_to(title, DOWN, buff=0.4)
        self.play(FadeIn(ds_code))

        # show sample words
        names = ["emma", "olivia", "ava", "isabella", "sophia"]
        name_boxes = VGroup(*[
            Text(n, font="Monospace", font_size=22, color=WHITE).add(
                SurroundingRectangle(Text(n, font="Monospace", font_size=22),
                                     color=BLUE, buff=0.1, corner_radius=0.07))
            for n in names
        ]).arrange(RIGHT, buff=0.3)
        name_boxes.next_to(ds_code, DOWN, buff=0.5)
        self.play(LaggedStart(*[FadeIn(nb) for nb in name_boxes], lag_ratio=0.12))

        note = Text("32 033 names  ·  shuffled for i.i.d. training",
                    font_size=18, color=GREY_A)
        note.next_to(name_boxes, DOWN, buff=0.25)
        self.play(FadeIn(note))
        self.wait(1)

        # ── Tokeniser ─────────────────────────────────────────────────────────
        tok_code = code_box(
            "uchars = sorted(set(''.join(docs)))\n"
            "BOS = len(uchars)       # special token\n"
            "vocab_size = len(uchars) + 1",
            color=GREEN_B, font_size=18)
        tok_code.next_to(note, DOWN, buff=0.4)
        self.play(FadeIn(tok_code))

        # character → id mapping for "emma"
        word = "emma"
        chars = list(word)
        ids   = [4, 12, 12, 0]   # example indices in a-z vocab
        char_mobs = VGroup(*[Text(c, font="Monospace", font_size=28, color=YELLOW) for c in chars])
        id_mobs   = VGroup(*[Text(str(i), font="Monospace", font_size=28, color=ORANGE) for i in ids])
        char_mobs.arrange(RIGHT, buff=0.5).next_to(tok_code, DOWN, buff=0.5).shift(LEFT*1.5)
        id_mobs.arrange(RIGHT, buff=0.5).next_to(char_mobs, DOWN, buff=0.35)

        arrows = VGroup(*[
            Arrow(c.get_bottom(), i.get_top(), buff=0.05,
                  color=GREY_A, stroke_width=1.5,
                  max_tip_length_to_length_ratio=0.2)
            for c, i in zip(char_mobs, id_mobs)
        ])

        self.play(FadeIn(char_mobs))
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.15))
        self.play(LaggedStart(*[FadeIn(i) for i in id_mobs], lag_ratio=0.1))

        # show BOS wrapper  [BOS, 4, 12, 12, 0, BOS]
        bos_label = Text("[BOS, 4, 12, 12, 0, BOS]",
                         font="Monospace", font_size=22, color=TEAL)
        bos_label.next_to(id_mobs, DOWN, buff=0.35)
        self.play(Write(bos_label))
        self.wait(2)


# ─────────────────────────────────────────────────────────────────────────────
# Scene 2 – Autograd: the Value class
# ─────────────────────────────────────────────────────────────────────────────
class Scene02_Autograd(Scene):
    def construct(self):
        title = section_title("Step 2 · Autograd — the Value class").to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Concept explanation
        concept = Text(
            "Every number is wrapped in a Value node.\n"
            "Each node stores:  data  (forward)  and  grad  (backward).",
            font_size=20, color=GREY_A, line_spacing=1.4)
        concept.next_to(title, DOWN, buff=0.35)
        self.play(FadeIn(concept))
        self.wait(0.8)

        # ── Build a tiny computation graph:  L = (a * b) + c ─────────────────
        node_kw = dict(radius=0.45, fill_opacity=0.9)
        a_circ = Circle(color=BLUE,   **node_kw).shift(LEFT*3.5 + DOWN*0.5)
        b_circ = Circle(color=BLUE,   **node_kw).shift(LEFT*1.5 + DOWN*0.5)
        c_circ = Circle(color=BLUE,   **node_kw).shift(LEFT*3.5 + DOWN*2.2)
        m_circ = Circle(color=GREEN,  **node_kw).shift(LEFT*0.0 + DOWN*0.5)
        l_circ = Circle(color=ORANGE, **node_kw).shift(RIGHT*2.0 + DOWN*1.4)

        a_lbl = Text("a\ndata=2\ngrad=?", font_size=13, color=WHITE).move_to(a_circ)
        b_lbl = Text("b\ndata=3\ngrad=?", font_size=13, color=WHITE).move_to(b_circ)
        c_lbl = Text("c\ndata=1\ngrad=?", font_size=13, color=WHITE).move_to(c_circ)
        m_lbl = Text("a*b\ndata=6\ngrad=?", font_size=12, color=WHITE).move_to(m_circ)
        l_lbl = Text("L\ndata=7\ngrad=1", font_size=13, color=WHITE).move_to(l_circ)

        mul_lbl = Text("×", font_size=28, color=YELLOW).shift(LEFT*2.0 + DOWN*0.0)
        add_lbl = Text("+", font_size=28, color=YELLOW).shift(RIGHT*0.8 + DOWN*1.1)

        edges = VGroup(
            Arrow(a_circ.get_right(), m_circ.get_left(),  buff=0.05, color=GREY_A, stroke_width=1.5),
            Arrow(b_circ.get_right(), m_circ.get_left(),  buff=0.05, color=GREY_A, stroke_width=1.5),
            Arrow(m_circ.get_right(), l_circ.get_left(),  buff=0.05, color=GREY_A, stroke_width=1.5),
            Arrow(c_circ.get_right(), l_circ.get_left(),  buff=0.05, color=GREY_A, stroke_width=1.5),
        )

        graph = VGroup(a_circ, b_circ, c_circ, m_circ, l_circ,
                       a_lbl,  b_lbl,  c_lbl,  m_lbl,  l_lbl,
                       edges, mul_lbl, add_lbl)
        graph.next_to(concept, DOWN, buff=0.4)

        self.play(FadeOut(concept))
        self.play(LaggedStart(
            *[FadeIn(o) for o in [a_circ, a_lbl, b_circ, b_lbl, c_circ, c_lbl,
                                   mul_lbl, m_circ, m_lbl, add_lbl, l_circ, l_lbl]],
            lag_ratio=0.12), run_time=2)
        self.play(LaggedStart(*[GrowArrow(e) for e in edges], lag_ratio=0.15))
        self.wait(0.5)

        # ── Backward pass annotation ──────────────────────────────────────────
        back_text = Text(
            "backward():  L.grad = 1\n"
            "  → (a*b).grad += 1·1 = 1\n"
            "  → c.grad   += 1·1 = 1\n"
            "  → a.grad   += 1·b = 3\n"
            "  → b.grad   += 1·a = 2",
            font="Monospace", font_size=17, color=TEAL, line_spacing=1.3)
        back_text.to_edge(RIGHT, buff=0.4).shift(DOWN*0.5)
        self.play(Write(back_text), run_time=2)

        # update grad labels with highlights
        updates = [
            (m_lbl, "a*b\ndata=6\ngrad=1",  GREEN),
            (c_lbl, "c\ndata=1\ngrad=1",    GREEN),
            (a_lbl, "a\ndata=2\ngrad=3",    YELLOW),
            (b_lbl, "b\ndata=3\ngrad=2",    YELLOW),
        ]
        for old_mob, new_text, col in updates:
            new_mob = Text(new_text, font_size=13, color=col).move_to(old_mob)
            self.play(Transform(old_mob, new_mob), run_time=0.6)
        self.wait(2)


# ─────────────────────────────────────────────────────────────────────────────
# Scene 3 – Model weights / state_dict
# ─────────────────────────────────────────────────────────────────────────────
class Scene03_Weights(Scene):
    def construct(self):
        title = section_title("Step 3 · Model Weights (state_dict)").to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Architecture hyper-params
        params_text = VGroup(
            Text("n_layer  = 1   (Transformer depth)",    font_size=20, color=BLUE),
            Text("n_embd   = 16  (embedding dimension)",  font_size=20, color=GREEN),
            Text("block_size = 16 (max context length)",  font_size=20, color=ORANGE),
            Text("n_head   = 4   (attention heads)",      font_size=20, color=PURPLE),
            Text("head_dim = 4   (= n_embd / n_head)",    font_size=20, color=TEAL),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        params_text.next_to(title, DOWN, buff=0.4).shift(LEFT*2)
        self.play(LaggedStart(*[FadeIn(p, shift=RIGHT*0.15) for p in params_text],
                              lag_ratio=0.15), run_time=1.5)
        self.wait(0.5)

        # Weight table
        weights = [
            ("wte",           "vocab_size × n_embd",   "token embeddings"),
            ("wpe",           "block_size × n_embd",   "position embeddings"),
            ("layer0.attn_wq","n_embd × n_embd",       "query projection"),
            ("layer0.attn_wk","n_embd × n_embd",       "key projection"),
            ("layer0.attn_wv","n_embd × n_embd",       "value projection"),
            ("layer0.attn_wo","n_embd × n_embd",       "output projection"),
            ("layer0.mlp_fc1","4·n_embd × n_embd",     "MLP expand"),
            ("layer0.mlp_fc2","n_embd × 4·n_embd",     "MLP contract"),
            ("lm_head",       "vocab_size × n_embd",   "language-model head"),
        ]

        rows = VGroup()
        for name, shape, desc in weights:
            row = VGroup(
                Text(name,  font="Monospace", font_size=15, color=YELLOW),
                Text(shape, font="Monospace", font_size=15, color=ORANGE),
                Text(desc,  font_size=15, color=GREY_A),
            ).arrange(RIGHT, buff=0.4)
            rows.add(row)

        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        rows.to_edge(RIGHT, buff=0.6).shift(DOWN*0.2)
        header = Text("name          shape              purpose",
                      font="Monospace", font_size=15, color=WHITE)
        header.next_to(rows, UP, buff=0.1, aligned_edge=LEFT)
        hr = Line(header.get_left(), header.get_right(), color=GREY, stroke_width=0.8)
        hr.next_to(header, DOWN, buff=0.04)

        self.play(FadeIn(header), FadeIn(hr))
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.1), run_time=1.8)

        total = Text("Total: 4 192 scalar Value parameters",
                     font_size=18, color=GREEN, weight=BOLD)
        total.to_edge(DOWN, buff=0.3)
        self.play(Write(total))
        self.wait(2)


# ─────────────────────────────────────────────────────────────────────────────
# Scene 4 – GPT Forward Pass
# ─────────────────────────────────────────────────────────────────────────────
class Scene04_ForwardPass(Scene):
    def construct(self):
        title = section_title("Step 4 · GPT Forward Pass").to_edge(UP, buff=0.3)
        self.play(Write(title))

        # ── Block diagram ─────────────────────────────────────────────────────
        block_w, block_h = 3.2, 0.65
        blocks_data = [
            ("Token + Pos Embedding",  BLUE),
            ("RMSNorm",                GREY),
            ("Multi-Head Attention",   PURPLE),
            ("+ Residual",             TEAL),
            ("RMSNorm",                GREY),
            ("MLP  (fc1 → ReLU → fc2)", ORANGE),
            ("+ Residual",             TEAL),
            ("LM Head → logits",       GREEN),
        ]

        rects = VGroup()
        labels = VGroup()
        for i, (name, color) in enumerate(blocks_data):
            rect = Rectangle(width=block_w, height=block_h,
                             color=color, fill_color=color,
                             fill_opacity=0.25, stroke_width=1.5)
            lbl  = Text(name, font_size=17, color=color).move_to(rect)
            rects.add(rect)
            labels.add(lbl)

        rects.arrange(DOWN, buff=0.12)
        for rect, lbl in zip(rects, labels):
            lbl.move_to(rect)

        diagram = VGroup(rects, labels)
        diagram.scale(0.88).next_to(title, DOWN, buff=0.35).to_edge(LEFT, buff=1.0)

        self.play(LaggedStart(
            *[FadeIn(VGroup(r, l)) for r, l in zip(rects, labels)],
            lag_ratio=0.13), run_time=2.0)

        # flowing arrows between blocks
        flow_arrows = VGroup(*[
            Arrow(rects[i].get_bottom(), rects[i+1].get_top(),
                  buff=0.04, stroke_width=1.5, color=WHITE,
                  max_tip_length_to_length_ratio=0.18)
            for i in range(len(rects)-1)
        ])
        self.play(LaggedStart(*[GrowArrow(a) for a in flow_arrows], lag_ratio=0.12))

        # ── Attention detail ──────────────────────────────────────────────────
        attn_title = Text("Inside Multi-Head Attention",
                          font_size=21, color=PURPLE, weight=BOLD)
        attn_title.to_edge(RIGHT, buff=0.5).shift(UP*2.8)
        self.play(FadeIn(attn_title))

        attn_lines = [
            ("q = linear(x, Wq)",                 YELLOW),
            ("k = linear(x, Wk)",                 YELLOW),
            ("v = linear(x, Wv)",                 YELLOW),
            ("score = q·k / √head_dim",            ORANGE),
            ("weights = softmax(scores)",           GREEN),
            ("out = weights · v",                  BLUE),
            ("x = linear(out, Wo)",                WHITE),
        ]
        attn_mobs = VGroup(*[
            Text(t, font="Monospace", font_size=16, color=c)
            for t, c in attn_lines
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        attn_mobs.next_to(attn_title, DOWN, buff=0.3).to_edge(RIGHT, buff=0.5)
        self.play(LaggedStart(*[Write(m) for m in attn_mobs], lag_ratio=0.15), run_time=2)

        # causal mask note
        mask_note = Text("Causal: each token attends only to\n"
                         "itself and previous tokens (KV cache).",
                         font_size=15, color=TEAL, line_spacing=1.3)
        mask_note.next_to(attn_mobs, DOWN, buff=0.3)
        self.play(FadeIn(mask_note))
        self.wait(2)


# ─────────────────────────────────────────────────────────────────────────────
# Scene 5 – Training Loop & Adam
# ─────────────────────────────────────────────────────────────────────────────
class Scene05_Training(Scene):
    def construct(self):
        title = section_title("Step 5 · Training Loop & Adam").to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Training loop steps
        steps_data = [
            ("1. Pick document",           "doc = docs[step % len(docs)]",      BLUE),
            ("2. Tokenise + BOS wrap",     "tokens = [BOS] + encode(doc) + [BOS]", GREEN),
            ("3. Forward → logits",        "logits = gpt(token_id, pos_id, ...)", ORANGE),
            ("4. Cross-entropy loss",      "loss = -log(probs[target_id])",       RED),
            ("5. Backward",                "loss.backward()   # fills .grad",     PURPLE),
            ("6. Adam update",             "p.data -= lr * m̂ / (√v̂ + ε)",       TEAL),
            ("7. Zero grads",              "p.grad = 0  for all p",               GREY_A),
        ]

        for i, (name, code, color) in enumerate(steps_data):
            name_mob = Text(name, font_size=18, color=color, weight=BOLD)
            code_mob = Text(code, font="Monospace", font_size=15, color=WHITE)
            row = VGroup(name_mob, code_mob).arrange(RIGHT, buff=0.5, aligned_edge=LEFT)
            row.next_to(title, DOWN, buff=0.3 + i * 0.7).to_edge(LEFT, buff=0.6)
            self.play(FadeIn(name_mob, shift=RIGHT*0.1), FadeIn(code_mob), run_time=0.4)

        self.wait(0.5)

        # Adam formula box
        adam_box = code_box(
            "m = β₁·m + (1-β₁)·grad          # momentum\n"
            "v = β₂·v + (1-β₂)·grad²         # variance\n"
            "m̂ = m / (1 - β₁^t)              # bias correction\n"
            "v̂ = v / (1 - β₂^t)\n"
            "param -= lr · m̂ / (√v̂ + ε)     # update",
            color=TEAL, font_size=16)
        adam_box.to_edge(RIGHT, buff=0.4).shift(DOWN*0.5)
        adam_title = Text("Adam Optimizer  (β₁=0.85, β₂=0.99)",
                          font_size=17, color=TEAL, weight=BOLD)
        adam_title.next_to(adam_box, UP, buff=0.15)
        self.play(FadeIn(adam_title), FadeIn(adam_box))

        # Loss curve (fake data illustrating decay)
        ax = Axes(
            x_range=[0, 1000, 200],
            y_range=[1.5, 4.0, 0.5],
            x_length=3.8, y_length=1.8,
            axis_config={"color": GREY_A, "stroke_width": 1.5,
                         "include_tip": False, "font_size": 13},
        )
        ax_labels = ax.get_axis_labels(
            Text("step", font_size=13), Text("loss", font_size=13))
        curve = ax.plot(lambda x: 3.5 * (0.997**x) + 1.5 * (0.993**x) * 0.3,
                        color=YELLOW, stroke_width=2)
        chart = VGroup(ax, ax_labels, curve)
        chart.next_to(adam_box, DOWN, buff=0.35)
        self.play(Create(ax), FadeIn(ax_labels))
        self.play(Create(curve), run_time=1.5)
        self.wait(2)


# ─────────────────────────────────────────────────────────────────────────────
# Scene 6 – Inference / Sampling
# ─────────────────────────────────────────────────────────────────────────────
class Scene06_Inference(Scene):
    def construct(self):
        title = section_title("Step 6 · Inference — sampling new names").to_edge(UP, buff=0.3)
        self.play(Write(title))

        # Sampling loop explanation
        algo = VGroup(
            Text("Start: token_id = BOS",               font_size=19, color=BLUE),
            Text("Loop up to block_size steps:",         font_size=19, color=WHITE),
            Text("  1. Forward pass → logits",           font_size=19, color=GREEN),
            Text("  2. logits / temperature  (sharpen)", font_size=19, color=ORANGE),
            Text("  3. softmax → probabilities",         font_size=19, color=YELLOW),
            Text("  4. random.choices() → next token",  font_size=19, color=PURPLE),
            Text("  5. if token == BOS → stop",          font_size=19, color=RED),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        algo.next_to(title, DOWN, buff=0.4).to_edge(LEFT, buff=0.8)
        self.play(LaggedStart(*[FadeIn(l, shift=RIGHT*0.1) for l in algo],
                              lag_ratio=0.15), run_time=2)

        # Temperature effect visualisation
        temp_title = Text("Effect of temperature", font_size=18, color=ORANGE, weight=BOLD)
        temp_title.to_edge(RIGHT, buff=0.5).shift(UP*2.5)
        self.play(FadeIn(temp_title))

        def bar_chart(probs, color, label):
            bars = VGroup(*[
                Rectangle(width=0.3, height=p*3,
                          fill_color=color, fill_opacity=0.8,
                          stroke_color=color, stroke_width=1)
                for p in probs
            ]).arrange(RIGHT, buff=0.08, aligned_edge=DOWN)
            lbl = Text(label, font_size=15, color=color).next_to(bars, DOWN, buff=0.1)
            return VGroup(bars, lbl)

        probs_low  = [0.55, 0.22, 0.12, 0.07, 0.04]  # low temperature
        probs_high = [0.28, 0.24, 0.21, 0.16, 0.11]  # high temperature
        probs_mid  = [0.40, 0.25, 0.18, 0.11, 0.06]  # medium

        chart_low  = bar_chart(probs_low,  GREEN,  "T=0.3\n(focused)")
        chart_mid  = bar_chart(probs_mid,  YELLOW, "T=0.5\n(balanced)")
        chart_high = bar_chart(probs_high, RED,    "T=1.0\n(creative)")

        charts = VGroup(chart_low, chart_mid, chart_high).arrange(RIGHT, buff=0.5)
        charts.next_to(temp_title, DOWN, buff=0.35)
        self.play(LaggedStart(*[FadeIn(c) for c in charts], lag_ratio=0.25), run_time=1.5)

        # Sample names output
        sample_names = ["emma", "ava", "lila", "noah", "zara",
                        "mira", "aria", "luna", "ivy",  "eden"]
        samples_mobs = VGroup(*[
            Text(n, font="Monospace", font_size=18, color=TEAL) for n in sample_names
        ]).arrange_in_grid(2, 5, buff=0.35)
        samples_mobs.to_edge(DOWN, buff=0.5)

        out_label = Text("Generated names:", font_size=17, color=GREY_A)
        out_label.next_to(samples_mobs, UP, buff=0.2)
        self.play(FadeIn(out_label))
        self.play(LaggedStart(*[FadeIn(n, shift=UP*0.15) for n in samples_mobs],
                              lag_ratio=0.1), run_time=1.5)
        self.wait(2)


# ─────────────────────────────────────────────────────────────────────────────
# Scene 7 – Full Architecture Summary
# ─────────────────────────────────────────────────────────────────────────────
class Scene07_Summary(Scene):
    def construct(self):
        title = section_title("Full Pipeline at a Glance").to_edge(UP, buff=0.3)
        self.play(Write(title))

        pipeline = [
            ("names.txt",           "Dataset",         BLUE),
            ("char → token id",     "Tokeniser",       GREEN),
            ("Value graph",         "Autograd",        ORANGE),
            ("Emb + Attn + MLP",    "GPT forward",     PURPLE),
            ("cross-entropy",       "Loss",            RED),
            ("loss.backward()",     "Gradients",       YELLOW),
            ("Adam p.data -=",      "Weight update",   TEAL),
            ("random.choices()",    "Inference",       BLUE_D),
        ]

        nodes = VGroup()
        for code, label, color in pipeline:
            circ = Circle(radius=0.55, color=color,
                          fill_color=color, fill_opacity=0.25, stroke_width=2)
            lbl1 = Text(label, font_size=13, color=color, weight=BOLD)
            lbl2 = Text(code,  font="Monospace", font_size=11, color=WHITE)
            VGroup(lbl1, lbl2).arrange(DOWN, buff=0.04).move_to(circ)
            nodes.add(VGroup(circ, lbl1, lbl2))

        nodes.arrange_in_grid(2, 4, buff=0.5)
        nodes.next_to(title, DOWN, buff=0.5)
        self.play(LaggedStart(*[FadeIn(n) for n in nodes], lag_ratio=0.1), run_time=2)

        # arrows left-to-right top row
        for i in range(3):
            arr = Arrow(nodes[i].get_right(), nodes[i+1].get_left(),
                        buff=0.05, color=GREY_A, stroke_width=1.5,
                        max_tip_length_to_length_ratio=0.15)
            self.play(GrowArrow(arr), run_time=0.3)
        # arrow from node[3] down to node[4]
        arr_down = Arrow(nodes[3].get_bottom(), nodes[4].get_top(),
                         buff=0.05, color=GREY_A, stroke_width=1.5,
                         max_tip_length_to_length_ratio=0.15)
        self.play(GrowArrow(arr_down), run_time=0.3)
        # arrows right-to-left bottom row
        for i in range(4, 7):
            arr = Arrow(nodes[i].get_right(), nodes[i+1].get_left(),
                        buff=0.05, color=GREY_A, stroke_width=1.5,
                        max_tip_length_to_length_ratio=0.15)
            self.play(GrowArrow(arr), run_time=0.3)

        closing = Text("~150 lines of pure Python · zero dependencies · full GPT",
                       font_size=20, color=YELLOW, weight=BOLD)
        closing.to_edge(DOWN, buff=0.35)
        self.play(Write(closing))
        self.wait(3)


# ─────────────────────────────────────────────────────────────────────────────
# Composite: renders all scenes in one go
# ─────────────────────────────────────────────────────────────────────────────
class MicroGPTFull(Scene):
    """Run all scenes back-to-back as a single video."""

    def construct(self):
        scenes = [
            Scene00_Title,
            Scene01_DatasetTokenizer,
            Scene02_Autograd,
            Scene03_Weights,
            Scene04_ForwardPass,
            Scene05_Training,
            Scene06_Inference,
            Scene07_Summary,
        ]
        for SceneClass in scenes:
            s = SceneClass()
            s.renderer = self.renderer
            s.camera   = self.camera
            s.construct()
            self.clear()
            self.wait(0.3)
