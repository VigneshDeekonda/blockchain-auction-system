import math
import random
import time
import tkinter as tk
from tkinter import filedialog, ttk

from PIL import Image, ImageTk

from auction import Auction

# ───────────────────────── Light theme ─────────────────────────
BG = "#f3f5fb"
CARD = "#ffffff"
FIELD = "#f7f8fc"
BORDER = "#e2e7f1"
TEXT = "#0f172a"
MUTED = "#64748b"

ACCENT = "#4f46e5"
ACCENT_HOVER = "#4338ca"
ACCENT_SOFT = "#eef0ff"
ACCENT_TEXT_SOFT = "#c7cdfc"

GREEN = "#16a34a"
GREEN_SOFT = "#dcfce7"
GREEN_DARK = "#166534"
AMBER = "#d97706"
AMBER_SOFT = "#fef3c7"
RED = "#dc2626"
RED_SOFT = "#fee2e2"

FONT = "Segoe UI"
MONO = "Consolas"


# ───────────────────────── Drawing helpers ─────────────────────────
def round_rect(canvas, x1, y1, x2, y2, r=12, **kw):
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kw)


class RButton(tk.Canvas):
    """Rounded, hoverable button drawn on a canvas."""

    PALETTE = {
        "primary": (ACCENT, ACCENT_HOVER, "white"),
        "soft": (ACCENT_SOFT, "#dfe3ff", ACCENT),
        "ghost": ("#eef1f7", "#e1e6f0", TEXT),
    }

    def __init__(self, parent, text, command, style="primary",
                 height=42, font=(FONT, 10, "bold"), parent_bg=CARD):
        super().__init__(
            parent, height=height, bg=parent_bg,
            highlightthickness=0, bd=0, cursor="hand2",
        )
        self.text = text
        self.command = command
        self.style = style
        self.h = height
        self.font = font
        self.enabled = True
        self.hovering = False
        self.bind("<Configure>", lambda _e: self.draw())
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<ButtonRelease-1>", self._click)

    def _enter(self, _e):
        self.hovering = True
        self.draw()

    def _leave(self, _e):
        self.hovering = False
        self.draw()

    def _click(self, _e):
        if self.enabled and self.command:
            self.command()

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.config(cursor="hand2" if enabled else "arrow")
        self.draw()

    def draw(self):
        self.delete("all")
        w = self.winfo_width()
        if w <= 1:
            return
        base, hover, fg = self.PALETTE[self.style]
        if not self.enabled:
            base, hover, fg = "#e8ebf2", "#e8ebf2", "#a0aabb"
        fill = hover if (self.hovering and self.enabled) else base
        round_rect(self, 1, 1, w - 1, self.h - 1, 12, fill=fill, outline=fill)
        self.create_text(
            w / 2, self.h / 2, text=self.text, fill=fg, font=self.font
        )


class ResultDialog(tk.Toplevel):
    """Custom auction-result popup (replaces the default messagebox)."""

    def __init__(self, parent, auction, on_view_chain):
        super().__init__(parent)
        self.title("Auction Result")
        self.configure(bg=CARD)
        self.resizable(False, False)
        self.transient(parent)

        w, h = 420, 450
        x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
        self.geometry(f"{w}x{h}+{max(x, 0)}+{max(y, 0)}")

        winner, amount = auction.get_winner()
        chain = auction.blockchain
        valid = chain.is_valid()

        banner = tk.Canvas(
            self, width=w, height=150, bg=ACCENT_SOFT, highlightthickness=0
        )
        banner.pack(fill="x")

        rng = random.Random(7)
        colors = [ACCENT, "#f59e0b", GREEN, "#ec4899", "#06b6d4"]
        for _ in range(48):
            cx, cy = rng.randint(8, w - 8), rng.randint(8, 142)
            if 130 < cx < 290 and 14 < cy < 136:
                continue
            size = rng.randint(4, 8)
            color = rng.choice(colors)
            if rng.random() < 0.5:
                banner.create_rectangle(
                    cx, cy, cx + size, cy + size, fill=color, width=0
                )
            else:
                banner.create_oval(
                    cx, cy, cx + size, cy + size, fill=color, width=0
                )

        if winner:
            banner.create_oval(
                170, 35, 250, 115, fill="#fbbf24", outline="#f59e0b", width=3
            )
            pts = []
            for i in range(10):
                ang = -math.pi / 2 + i * math.pi / 5
                r = 24 if i % 2 == 0 else 10
                pts += [210 + r * math.cos(ang), 76 + r * math.sin(ang)]
            banner.create_polygon(pts, fill="white", outline="")
        else:
            banner.create_oval(
                170, 35, 250, 115, fill="#cbd5e1", outline="#94a3b8", width=3
            )
            banner.create_line(190, 75, 230, 75, fill="white", width=6)

        body = tk.Frame(self, bg=CARD)
        body.pack(fill="both", expand=True, padx=30, pady=(18, 22))

        if winner:
            tk.Label(
                body, text="WINNER", bg=CARD, fg=ACCENT,
                font=(FONT, 10, "bold"),
            ).pack()
            tk.Label(
                body, text=winner, bg=CARD, fg=TEXT,
                font=(FONT, 26, "bold"),
            ).pack(pady=(2, 0))
            tk.Label(
                body, text="winning bid", bg=CARD, fg=MUTED, font=(FONT, 10),
            ).pack(pady=(8, 0))
            tk.Label(
                body, text=f"{amount}", bg=CARD, fg=ACCENT,
                font=(FONT, 34, "bold"),
            ).pack()
        else:
            tk.Label(
                body, text="NO BIDS", bg=CARD, fg=MUTED,
                font=(FONT, 10, "bold"),
            ).pack()
            tk.Label(
                body, text="Auction ended without any bids.", bg=CARD,
                fg=TEXT, font=(FONT, 14, "bold"),
            ).pack(pady=(10, 30))

        tk.Label(
            body,
            text=(
                f"Recorded across {len(chain.chain)} blocks  •  "
                f"{'chain valid' if valid else 'chain tampered'}"
            ),
            bg=CARD, fg=GREEN if valid else RED, font=(FONT, 9, "bold"),
        ).pack(pady=(8, 14))

        buttons = tk.Frame(body, bg=CARD)
        buttons.pack(fill="x", side="bottom")
        buttons.grid_columnconfigure(0, weight=1, uniform="b")
        buttons.grid_columnconfigure(1, weight=1, uniform="b")

        def view():
            self.destroy()
            on_view_chain()

        RButton(buttons, "View Blockchain", view, style="soft").grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        RButton(buttons, "Close", self.destroy, style="primary").grid(
            row=0, column=1, sticky="ew", padx=(6, 0)
        )

        self.wait_visibility()
        self.grab_set()
        self.focus_set()


# ───────────────────────── Main app ─────────────────────────
class AuctionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Blockchain Auction System")
        self.root.geometry("1100x740")
        self.root.minsize(1000, 680)
        self.root.resizable(True, True)
        self.root.configure(bg=BG)
        self.fullscreen = False
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)
        self.maximize()

        self.auction = Auction()
        self.duration = 30
        self.time_left = self.duration
        self.timer_id = None
        self.auction_started = False
        self.item_image = None
        self.photo = None
        self.chain_window = None
        self.chain_container = None
        self.chain_status = None

        self.setup_styles()
        self.build_header()

        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=26, pady=(4, 22))
        body.grid_columnconfigure(0, weight=2, uniform="cols", minsize=400)
        body.grid_columnconfigure(1, weight=3, uniform="cols")
        body.grid_rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 18))

        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")

        self.build_item_card(left)
        self.build_bid_card(left)
        self.build_stats(right)
        self.build_history(right)

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    # ───────────────────── Window state ─────────────────────
    def maximize(self):
        try:
            self.root.state("zoomed")  # Windows / macOS
        except tk.TclError:
            try:
                self.root.attributes("-zoomed", True)  # Linux
            except tk.TclError:
                pass

    def toggle_fullscreen(self, _event=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def exit_fullscreen(self, _event=None):
        if self.fullscreen:
            self.fullscreen = False
            self.root.attributes("-fullscreen", False)

    # ───────────────────── Styles & building blocks ─────────────────────
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.layout(
            "Auction.Treeview",
            [("Treeview.treearea", {"sticky": "nswe"})],
        )
        style.configure(
            "Auction.Treeview",
            background=CARD,
            fieldbackground=CARD,
            foreground=TEXT,
            rowheight=34,
            borderwidth=0,
            font=(FONT, 10),
        )
        style.map(
            "Auction.Treeview",
            background=[("selected", ACCENT_SOFT)],
            foreground=[("selected", ACCENT)],
        )
        style.configure(
            "Auction.Treeview.Heading",
            background="#f1f4fa",
            foreground=MUTED,
            relief="flat",
            borderwidth=0,
            font=(FONT, 8, "bold"),
            padding=(10, 9),
        )
        style.map("Auction.Treeview.Heading", background=[("active", "#f1f4fa")])
        style.configure(
            "Auction.Vertical.TScrollbar",
            background="#d5dbe8",
            troughcolor=CARD,
            bordercolor=CARD,
            lightcolor="#d5dbe8",
            darkcolor="#d5dbe8",
            arrowcolor=MUTED,
            relief="flat",
        )

    def make_card(self, parent, title, right_text=None, expand=False,
                  pady=(0, 14)):
        outer = tk.Frame(parent, bg=BORDER)
        outer.pack(fill="both" if expand else "x", expand=expand, pady=pady)
        card = tk.Frame(outer, bg=CARD)
        card.pack(fill="both", expand=True, padx=1, pady=1)

        head = tk.Frame(card, bg=CARD)
        head.pack(fill="x", padx=18, pady=(14, 10))
        tk.Label(
            head, text=title.upper(), bg=CARD, fg=MUTED,
            font=(FONT, 8, "bold"),
        ).pack(side="left")
        if right_text:
            tk.Label(
                head, text=right_text, bg=CARD, fg=MUTED, font=(FONT, 8),
            ).pack(side="right")

        body = tk.Frame(card, bg=CARD)
        body.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        return body

    def make_field(self, parent, label):
        tk.Label(
            parent, text=label, bg=CARD, fg=MUTED,
            font=(FONT, 8, "bold"), anchor="w",
        ).pack(fill="x", pady=(0, 4))

        wrap = tk.Frame(parent, bg=BORDER)
        wrap.pack(fill="x", pady=(0, 10))
        inner = tk.Frame(wrap, bg=FIELD)
        inner.pack(fill="x", padx=1, pady=1)

        entry = tk.Entry(
            inner, bg=FIELD, fg=TEXT, insertbackground=TEXT,
            disabledbackground="#eceff5", disabledforeground=MUTED,
            relief="flat", bd=0, font=(FONT, 12),
        )
        entry.pack(fill="x", padx=12, pady=9)
        entry._wrap = wrap
        entry._inner = inner
        entry.bind("<FocusIn>", lambda _e: wrap.config(bg=ACCENT))
        entry.bind("<FocusOut>", lambda _e: wrap.config(bg=BORDER))
        return entry

    def set_pill(self, text, kind):
        bg, fg = {
            "waiting": (AMBER_SOFT, AMBER),
            "live": (GREEN_SOFT, GREEN_DARK),
            "closed": (RED_SOFT, RED),
        }[kind]
        self.live_pill.config(text=text, bg=bg, fg=fg)

    def set_status(self, text, kind="info"):
        bg, fg = {
            "info": (FIELD, MUTED),
            "ok": (GREEN_SOFT, GREEN_DARK),
            "error": (RED_SOFT, RED),
        }[kind]
        self.status_label.config(text=text, bg=bg, fg=fg)

    # ───────────────────────── Layout ─────────────────────────
    def build_header(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=26, pady=(22, 14))

        logo = tk.Canvas(
            header, width=48, height=48, bg=BG, highlightthickness=0
        )
        logo.pack(side="left")
        round_rect(logo, 1, 1, 47, 47, 14, fill=ACCENT, outline=ACCENT)
        round_rect(logo, 10, 17, 28, 31, 7, fill="", outline="white", width=3)
        round_rect(logo, 20, 17, 38, 31, 7, fill="", outline="white", width=3)

        titles = tk.Frame(header, bg=BG)
        titles.pack(side="left", padx=14)
        tk.Label(
            titles, text="Blockchain Auction", bg=BG, fg=TEXT,
            font=(FONT, 20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            titles,
            text="Every bid is hashed, linked and recorded on-chain.",
            bg=BG, fg=MUTED, font=(FONT, 10),
        ).pack(anchor="w")

        self.live_pill = tk.Label(
            header, text="", font=(FONT, 9, "bold"), padx=14, pady=7,
        )
        self.live_pill.pack(side="right")
        self.set_pill("●  WAITING FOR FIRST BID", "waiting")

    def build_item_card(self, parent):
        body = self.make_card(parent, "Auction item", expand=True)

        self.image_canvas = tk.Canvas(
            body, height=170, bg=FIELD, highlightthickness=0
        )
        self.image_canvas.pack(fill="both", expand=True)
        self.image_canvas.bind("<Configure>", lambda _e: self.render_item())

        RButton(
            body, "Upload Item Image", self.upload_image,
            style="soft", height=40,
        ).pack(fill="x", pady=(12, 0))

    def render_item(self):
        c = self.image_canvas
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w <= 1:
            return

        if self.item_image is not None:
            img = self.item_image.copy()
            img.thumbnail((max(w - 16, 10), max(h - 16, 10)))
            self.photo = ImageTk.PhotoImage(img)
            c.create_image(w / 2, h / 2, image=self.photo)
            return

        c.create_rectangle(
            8, 8, w - 8, h - 8, outline="#c5cde0", dash=(5, 4), width=1
        )
        cx, cy = w / 2, h / 2 - 18
        c.create_polygon(
            cx - 30, cy + 20, cx - 8, cy - 12, cx + 4, cy + 4,
            cx + 14, cy - 6, cx + 32, cy + 20,
            fill="#cbd3e4", outline="",
        )
        c.create_oval(cx + 12, cy - 26, cx + 26, cy - 12, fill="#cbd3e4", width=0)
        c.create_text(
            cx, cy + 46, text="No item image selected",
            fill=MUTED, font=(FONT, 10, "bold"),
        )
        c.create_text(
            cx, cy + 64, text="PNG, JPG or GIF",
            fill="#9aa5ba", font=(FONT, 8),
        )

    def build_bid_card(self, parent):
        body = self.make_card(parent, "Place your bid", pady=(0, 0))

        self.name_entry = self.make_field(body, "BIDDER NAME")
        self.bid_entry = self.make_field(body, "BID AMOUNT")
        self.bid_entry.bind("<Return>", lambda _e: self.place_bid())

        chips = tk.Frame(body, bg=CARD)
        chips.pack(fill="x")
        self.chips = []
        for i, step in enumerate((10, 50, 100)):
            chips.grid_columnconfigure(i, weight=1, uniform="chip")
            chip = RButton(
                chips, f"+ {step}", lambda s=step: self.quick_raise(s),
                style="ghost", height=32, font=(FONT, 9, "bold"),
            )
            chip.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 4, 4 if i < 2 else 0))
            self.chips.append(chip)

        self.bid_button = RButton(
            body, "Place Bid", self.place_bid,
            height=46, font=(FONT, 12, "bold"),
        )
        self.bid_button.pack(fill="x", pady=(14, 0))

        self.status_label = tk.Label(
            body, text="", font=(FONT, 10), wraplength=330,
            justify="left", anchor="w", padx=12, pady=8,
        )
        self.status_label.pack(fill="x", pady=(12, 0))
        self.status_label.bind(
            "<Configure>",
            lambda e: self.status_label.config(wraplength=max(e.width - 28, 100)),
        )
        self.set_status("Upload an item and place the first bid.", "info")

    def build_stats(self, parent):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", pady=(0, 14))
        row.grid_columnconfigure(0, weight=1, uniform="stat")
        row.grid_columnconfigure(1, weight=1, uniform="stat")

        # Highest bid tile (solid accent)
        bid_tile = tk.Frame(row, bg=ACCENT)
        bid_tile.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        tk.Label(
            bid_tile, text="HIGHEST BID", bg=ACCENT, fg=ACCENT_TEXT_SOFT,
            font=(FONT, 8, "bold"),
        ).pack(anchor="w", padx=22, pady=(20, 0))
        self.highest_label = tk.Label(
            bid_tile, text="0", bg=ACCENT, fg="white",
            font=(FONT, 40, "bold"),
        )
        self.highest_label.pack(anchor="w", padx=22)
        self.leader_label = tk.Label(
            bid_tile, text="No leader yet", bg=ACCENT, fg="white",
            font=(FONT, 11, "bold"),
        )
        self.leader_label.pack(anchor="w", padx=22)
        self.bids_label = tk.Label(
            bid_tile, text="0 bids placed", bg=ACCENT, fg=ACCENT_TEXT_SOFT,
            font=(FONT, 9),
        )
        self.bids_label.pack(anchor="w", padx=22, pady=(2, 20))

        # Timer tile with progress ring
        timer_outer = tk.Frame(row, bg=BORDER)
        timer_outer.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        timer_tile = tk.Frame(timer_outer, bg=CARD)
        timer_tile.pack(fill="both", expand=True, padx=1, pady=1)

        self.ring = tk.Canvas(
            timer_tile, width=120, height=120, bg=CARD, highlightthickness=0
        )
        self.ring.pack(side="left", padx=(20, 10), pady=14)

        text_side = tk.Frame(timer_tile, bg=CARD)
        text_side.pack(side="left", fill="both", expand=True, padx=(4, 16))
        tk.Label(
            text_side, text="TIME REMAINING", bg=CARD, fg=MUTED,
            font=(FONT, 8, "bold"),
        ).pack(anchor="w", pady=(34, 4))
        self.timer_caption = tk.Label(
            text_side, text="Starts after the first bid", bg=CARD, fg=TEXT,
            font=(FONT, 11, "bold"), wraplength=150, justify="left",
        )
        self.timer_caption.pack(anchor="w")
        tk.Label(
            text_side, text="Resets on every new bid", bg=CARD, fg=MUTED,
            font=(FONT, 9),
        ).pack(anchor="w", pady=(2, 0))

        self.draw_timer()

    def build_history(self, parent):
        body = self.make_card(
            parent, "Bid history", right_text="newest first",
            expand=True, pady=(0, 0),
        )

        wrap = tk.Frame(body, bg=CARD, highlightthickness=1,
                        highlightbackground=BORDER)
        wrap.pack(fill="both", expand=True)

        columns = ("no", "bidder", "amount", "time")
        self.history = ttk.Treeview(
            wrap, columns=columns, show="headings",
            style="Auction.Treeview", selectmode="browse",
        )
        self.history.heading("no", text="#")
        self.history.heading("bidder", text="BIDDER", anchor="w")
        self.history.heading("amount", text="AMOUNT", anchor="e")
        self.history.heading("time", text="TIME")
        self.history.column("no", width=54, anchor="center", stretch=False)
        self.history.column("bidder", width=230, anchor="w")
        self.history.column("amount", width=110, anchor="e")
        self.history.column("time", width=100, anchor="center")
        self.history.tag_configure(
            "leader", background=GREEN_SOFT, foreground=GREEN_DARK
        )

        scroll = ttk.Scrollbar(
            wrap, orient="vertical", command=self.history.yview,
            style="Auction.Vertical.TScrollbar",
        )
        self.history.configure(yscrollcommand=scroll.set)
        self.history.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.empty_label = tk.Label(
            wrap, text="No bids yet.\nBe the first to bid!",
            bg=CARD, fg="#9aa5ba", font=(FONT, 11), justify="center",
        )
        self.empty_label.place(relx=0.5, rely=0.58, anchor="center")

        RButton(
            body, "View Blockchain", self.view_blockchain, style="soft",
            height=44,
        ).pack(fill="x", pady=(14, 0))

    # ───────────────────── Timer ring ─────────────────────
    def timer_color(self):
        if self.time_left <= 5:
            return RED
        if self.time_left <= 10:
            return AMBER
        return GREEN

    def draw_timer(self):
        c = self.ring
        c.delete("all")
        pad = 10
        c.create_oval(pad, pad, 120 - pad, 120 - pad, outline="#e9edf6", width=10)

        ratio = 0 if self.auction.auction_ended else max(
            0, min(1, self.time_left / self.duration)
        )
        if ratio > 0:
            c.create_arc(
                pad, pad, 120 - pad, 120 - pad,
                start=90, extent=-359.9 * ratio, style="arc",
                outline=self.timer_color(), width=10,
            )
        c.create_text(
            60, 56, text=str(max(self.time_left, 0)),
            font=(FONT, 26, "bold"), fill=TEXT,
        )
        c.create_text(60, 82, text="seconds", font=(FONT, 8), fill=MUTED)

    # ───────────────────────── Actions ─────────────────────────
    def upload_image(self):
        path = filedialog.askopenfilename(
            title="Select auction item image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif")],
        )

        if not path:
            return

        try:
            image = Image.open(path)
            image.load()
            self.item_image = image
            self.render_item()
        except Exception as error:
            self.set_status(f"Could not load image: {error}", "error")

    def quick_raise(self, step):
        new_amount = self.auction.current_highest_bid + step
        self.bid_entry.delete(0, tk.END)
        self.bid_entry.insert(0, str(new_amount))
        self.bid_entry.focus_set()

    def place_bid(self):
        if self.auction.auction_ended:
            self.set_status("The auction has ended.", "error")
            return

        name = self.name_entry.get().strip()

        try:
            amount = int(self.bid_entry.get())
            if amount <= 0:
                raise ValueError
        except ValueError:
            self.set_status("Enter a positive whole-number bid.", "error")
            return

        success, message = self.auction.place_bid(name, amount)
        self.set_status(message, "ok" if success else "error")

        if not success:
            return

        self.auction_started = True
        count = len(self.auction.bids)
        self.highest_label.config(text=f"{self.auction.current_highest_bid}")
        self.leader_label.config(text=f"Leading: {self.auction.highest_bidder}")
        self.bids_label.config(
            text=f"{count} bid{'s' if count != 1 else ''} placed"
        )
        self.set_pill("●  AUCTION LIVE", "live")
        self.timer_caption.config(text="Auction in progress")

        self.empty_label.place_forget()
        for item in self.history.get_children():
            self.history.item(item, tags=())
        self.history.insert(
            "", 0,
            values=(count, name, amount, time.strftime("%H:%M:%S")),
            tags=("leader",),
        )

        self.bid_entry.delete(0, tk.END)

        # Start or reset the countdown after every valid bid.
        self.time_left = self.duration
        self.draw_timer()

        if self.timer_id is None:
            self.update_timer()

        self.refresh_chain_window()

    def update_timer(self):
        if self.auction.auction_ended:
            self.timer_id = None
            return

        if self.time_left <= 0:
            self.timer_id = None
            self.finish_auction()
            return

        self.draw_timer()
        self.time_left -= 1

        self.timer_id = self.root.after(1000, self.update_timer)

    def finish_auction(self):
        self.auction.end_auction()

        for entry in (self.name_entry, self.bid_entry):
            entry.config(state="disabled")
            entry._inner.config(bg="#eceff5")
            entry._wrap.config(bg=BORDER)
        self.bid_button.set_enabled(False)
        for chip in self.chips:
            chip.set_enabled(False)

        winner, amount = self.auction.get_winner()
        if winner is None:
            self.set_status("Auction ended without any bids.", "info")
        else:
            self.set_status(f"Winner: {winner} with a bid of {amount}", "ok")

        self.time_left = 0
        self.draw_timer()
        self.timer_caption.config(text="Auction closed")
        self.set_pill("●  AUCTION CLOSED", "closed")

        ResultDialog(self.root, self.auction, self.view_blockchain)

    # ───────────────────── Blockchain window ─────────────────────
    def view_blockchain(self):
        if self.chain_window is not None and self.chain_window.winfo_exists():
            self.chain_window.lift()
            self.refresh_chain_window()
            return

        window = tk.Toplevel(self.root)
        window.title("Blockchain Records")
        window.geometry("760x640")
        window.configure(bg=BG)
        self.chain_window = window

        top = tk.Frame(window, bg=BG)
        top.pack(fill="x", padx=24, pady=(20, 4))
        titles = tk.Frame(top, bg=BG)
        titles.pack(side="left")
        tk.Label(
            titles, text="Blockchain Ledger", bg=BG, fg=TEXT,
            font=(FONT, 18, "bold"),
        ).pack(anchor="w")
        tk.Label(
            titles, text="Newest block first. Each block stores the hash of the one before it.",
            bg=BG, fg=MUTED, font=(FONT, 9),
        ).pack(anchor="w")
        self.chain_status = tk.Label(
            top, text="", font=(FONT, 9, "bold"), padx=14, pady=7,
        )
        self.chain_status.pack(side="right")

        area = tk.Frame(window, bg=BG)
        area.pack(fill="both", expand=True, padx=24, pady=(12, 18))

        canvas = tk.Canvas(area, bg=BG, highlightthickness=0)
        scroll = ttk.Scrollbar(
            area, orient="vertical", command=canvas.yview,
            style="Auction.Vertical.TScrollbar",
        )
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        container = tk.Frame(canvas, bg=BG)
        win_id = canvas.create_window((0, 0), window=container, anchor="nw")
        container.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfig(win_id, width=e.width),
        )
        window.bind(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"),
        )

        self.chain_container = container
        self.refresh_chain_window()

    def refresh_chain_window(self):
        if (
            self.chain_window is None
            or not self.chain_window.winfo_exists()
            or self.chain_container is None
        ):
            return

        for child in self.chain_container.winfo_children():
            child.destroy()

        valid = self.auction.blockchain.is_valid()
        if valid:
            self.chain_status.config(
                text="✔  CHAIN VALID", bg=GREEN_SOFT, fg=GREEN_DARK
            )
        else:
            self.chain_status.config(
                text="✖  CHAIN TAMPERED", bg=RED_SOFT, fg=RED
            )

        blocks = list(reversed(self.auction.blockchain.chain))
        for i, block in enumerate(blocks):
            self.build_block_card(block)
            if i < len(blocks) - 1:
                tk.Frame(
                    self.chain_container, bg="#cfd6e6", width=2, height=14
                ).pack(anchor="w", padx=26)

    def build_block_card(self, block):
        outer = tk.Frame(self.chain_container, bg=BORDER)
        outer.pack(fill="x", padx=(0, 10))
        card = tk.Frame(outer, bg=CARD)
        card.pack(fill="x", padx=1, pady=1)

        genesis = block["index"] == 1
        tk.Frame(card, bg=MUTED if genesis else ACCENT, width=5).pack(
            side="left", fill="y"
        )
        body = tk.Frame(card, bg=CARD)
        body.pack(side="left", fill="x", expand=True, padx=16, pady=12)

        head = tk.Frame(body, bg=CARD)
        head.pack(fill="x", pady=(0, 8))
        tk.Label(
            head,
            text=f"BLOCK #{block['index']}" + ("  ·  GENESIS" if genesis else ""),
            bg=ACCENT_SOFT, fg=ACCENT, font=(FONT, 9, "bold"),
            padx=10, pady=3,
        ).pack(side="left")
        tk.Label(
            head,
            text=time.strftime(
                "%d %b %Y  %H:%M:%S", time.localtime(block["timestamp"])
            ),
            bg=CARD, fg=MUTED, font=(FONT, 9),
        ).pack(side="right")

        def field(label, value, color=TEXT):
            tk.Label(
                body, text=label, bg=CARD, fg=MUTED, anchor="w",
                font=(FONT, 8, "bold"),
            ).pack(fill="x", pady=(4, 0))
            tk.Label(
                body, text=value, bg=CARD, fg=color, anchor="w",
                justify="left", wraplength=580, font=(MONO, 9),
            ).pack(fill="x")

        field("PREVIOUS HASH", block["previous_hash"], MUTED)
        field("HASH", block["hash"], TEXT)

        tk.Label(
            body, text="TRANSACTIONS", bg=CARD, fg=MUTED, anchor="w",
            font=(FONT, 8, "bold"),
        ).pack(fill="x", pady=(8, 3))
        if block["transactions"]:
            for tx in block["transactions"]:
                tk.Label(
                    body, text=f"{tx['bidder']}  bid  {tx['amount']}",
                    bg=GREEN_SOFT, fg=GREEN_DARK, font=(FONT, 10, "bold"),
                    padx=10, pady=4,
                ).pack(anchor="w")
        else:
            tk.Label(
                body, text="No transactions", bg="#eef1f7", fg=MUTED,
                font=(FONT, 10), padx=10, pady=4,
            ).pack(anchor="w")

    def close_app(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AuctionGUI(root)
    root.mainloop()