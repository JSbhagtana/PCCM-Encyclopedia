"""Teaching charts for the options-basics wiki page (Claude, 2026-12-23). Hypothetical numbers only."""
from math import log, sqrt, exp, erf

OUT = "/mnt/user-data/outputs/opt/"
import os; os.makedirs(OUT, exist_ok=True)
NAVY, BLUE, SKY, RED, GREEN, GREY, INK = "#0B2545", "#1D4E89", "#60A5FA", "#9B1C1C", "#1C6B3A", "#6B7280", "#374151"
N = lambda x: 0.5 * (1 + erf(x / sqrt(2)))


def bs_call(S, K, T, sig, r=0.04):
    if T <= 0: return max(0.0, S - K)
    d1 = (log(S / K) + (r + sig * sig / 2) * T) / (sig * sqrt(T)); d2 = d1 - sig * sqrt(T)
    return S * N(d1) - K * exp(-r * T) * N(d2)


class Plot:
    """One x/y panel inside an SVG canvas."""
    def __init__(self, svg, ox, oy, w, h, xr, yr, title=None, xlab=None, ylab=None, money_y=True, xticks=None, yticks=None, shade=True):
        self.s, self.ox, self.oy, self.w, self.h, self.xr, self.yr = svg, ox, oy, w, h, xr, yr
        p = svg.p
        if shade:
            p.append(f"<rect x='{ox}' y='{self.Y(0)}' width='{w}' height='{oy+h-self.Y(0)}' fill='#FDECEC'/>")
            p.append(f"<rect x='{ox}' y='{oy}' width='{w}' height='{self.Y(0)-oy}' fill='#EAF4EC'/>")
        for v in (yticks or []):
            p.append(f"<line x1='{ox}' x2='{ox+w}' y1='{self.Y(v)}' y2='{self.Y(v)}' stroke='#E5E7EB'/>")
            lab = (("+" if v > 0 else "−" if v < 0 else "") + f"${abs(v):,}") if money_y else f"{v}"
            svg.t(ox - 6, self.Y(v) + 4, lab, 11, GREY, "end")
        for v in (xticks or []):
            svg.t(self.X(v), oy + h + 16, f"${v}", 11, GREY, "middle")
        if yr[0] < 0 < yr[1]:
            p.append(f"<line x1='{ox}' x2='{ox+w}' y1='{self.Y(0)}' y2='{self.Y(0)}' stroke='{INK}' stroke-width='1.3'/>")
        p.append(f"<rect x='{ox}' y='{oy}' width='{w}' height='{h}' fill='none' stroke='#D1D5DB'/>")
        if title: svg.t(ox + w / 2, oy - 10, title, 14, NAVY, "middle", 700)
        if xlab: svg.t(ox + w / 2, oy + h + 34, xlab, 12, INK, "middle")
        if ylab:
            cx, cy = ox - 58, oy + h / 2
            p.append(f"<text x='{cx}' y='{cy}' font-size='12' fill='{INK}' text-anchor='middle' transform='rotate(-90 {cx} {cy})'>{ylab}</text>")

    def X(self, x): return self.ox + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w
    def Y(self, y): return self.oy + (self.yr[1] - y) / (self.yr[1] - self.yr[0]) * self.h

    def line(self, pts, color=BLUE, width=3, dash=None):
        d = " ".join(f"{self.X(x):.1f},{self.Y(y):.1f}" for x, y in pts)
        da = f" stroke-dasharray='{dash}'" if dash else ""
        cid = f"c{id(self)}"
        if not getattr(self, "_clip", False):
            self.s.p.append(f"<clipPath id='{cid}'><rect x='{self.ox}' y='{self.oy}' width='{self.w}' height='{self.h}'/></clipPath>"); self._clip = True
        self.s.p.append(f"<polyline points='{d}' fill='none' stroke='{color}' stroke-width='{width}'{da} clip-path='url(#{cid})'/>")

    def vline(self, x, label=None, ly=None, anchor="start"):
        self.s.p.append(f"<line x1='{self.X(x)}' x2='{self.X(x)}' y1='{self.oy}' y2='{self.oy+self.h}' stroke='#9CA3AF' stroke-dasharray='4 4'/>")
        if label: self.s.t(self.X(x) + (5 if anchor == "start" else -5), ly or self.oy + 15, label, 11.5, NAVY, anchor, 700)

    def note(self, x, y, text, color=INK, anchor="middle", size=11.5, weight=400):
        self.s.t(self.X(x), self.Y(y), text, size, color, anchor, weight)


class SVG:
    def __init__(self, w, h, title, foot="Illustration by Claude · hypothetical numbers, not a recommendation"):
        self.w, self.h, self.foot = w, h, foot
        self.p = [f"<rect width='{w}' height='{h}' fill='white'/>"]
        self.t(w / 2, 28, title, 17, NAVY, "middle", 700)

    def t(self, x, y, s, size=12, color=INK, anchor="start", weight=400):
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.p.append(f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' fill='{color}' text-anchor='{anchor}' font-weight='{weight}'>{s}</text>")

    def save(self, name):
        self.t(10, self.h - 6, self.foot, 10, GREY)
        open(OUT + name, "w").write(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.w} {self.h}' width='{self.w}' height='{self.h}' font-family='Helvetica, Arial, sans-serif'>" + "".join(self.p) + "</svg>")


# 1. The four basic positions -------------------------------------------------------
s = SVG(900, 720, "The four basic option positions at expiration (strike $100, premium $5)")
K, P = 100, 5
panels = [("Long call: BUY a call", lambda x: max(0, x - K) - P, "Max loss: the $5 you paid", "Profit if price > $105", RED, GREEN),
          ("Short call: SELL a call", lambda x: P - max(0, x - K), "Max gain: the $5 you collected", "Loss grows without limit above $105", GREEN, RED),
          ("Long put: BUY a put", lambda x: max(0, K - x) - P, "Max loss: the $5 you paid", "Profit if price < $95", RED, GREEN),
          ("Short put: SELL a put", lambda x: P - max(0, K - x), "Max gain: the $5 you collected", "Loss grows as price falls below $95", GREEN, RED)]
for i, (title, f, n1, n2, c1, c2) in enumerate(panels):
    ox, oy = 110 + (i % 2) * 420, 80 + (i // 2) * 310
    pl = Plot(s, ox, oy, 340, 220, (70, 130), (-30, 30), title, "Stock price at expiration" if i >= 2 else None,
              "Profit / loss per share" if i % 2 == 0 else None, True, [70, 85, 100, 115, 130], [-30, -20, -10, 0, 10, 20, 30])
    pl.line([(x, f(x)) for x in (70, 100, 130)])
    pl.vline(100, "Strike", oy + 14)
    be = 105 if i in (0, 1) else 95
    s.p.append(f"<circle cx='{pl.X(be)}' cy='{pl.Y(0)}' r='4.5' fill='{BLUE}'/>")
    pl.note(be + (9 if i in (0, 1) else -9), [-6, 4, -6, 4][i], f"break-even ${be}", NAVY, "middle", 11, 700)
    s.t(ox + 170, oy + 252 if i < 2 else oy + 262 + 14, "", 1)
    # explanatory notes under each panel title area (top-left corner inside panel)
    s.t(ox + 6, oy + 205, n1, 11, c1, "start", 600)
    s.t(ox + 6 if i < 2 else ox + 334, oy + 33, n2, 11, c2, "start" if i < 2 else "end", 600)
s.save("four-basic-positions.svg")

# 2. The user's example ---------------------------------------------------------------
s = SVG(860, 450, "Your example: long call, strike $155, premium $35 (1 contract = 100 shares)")
K, P = 155, 35
pl = Plot(s, 100, 60, 720, 300, (100, 260), (-4000, 7000), None, "Stock price on the expiration date", "Profit or loss per contract",
          True, list(range(100, 261, 20)), list(range(-4000, 7001, 1000)))
pl.line([(x, (max(0, x - K) - P) * 100) for x in (100, K, 260)])
pl.vline(150, "Today $150", 76, "end"); pl.vline(K, "Strike $155", 76); pl.vline(K + P, "Break-even $190", 96)
s.p.append(f"<circle cx='{pl.X(190)}' cy='{pl.Y(0)}' r='5' fill='{BLUE}'/>")
pl.note(128, -2900, "At or below $155: lose all $3,500", RED)
pl.note(150, -1300, "$155–$190: partial loss", RED, "middle")
pl.note(205, 4600, "Above $190: +$100 for every $1", GREEN)
s.save("long-call-example.svg")

# 3. Value before expiration vs at expiration (time value) ------------------------------
s = SVG(860, 470, "Before the deadline the option is worth more than at expiration (time value)")
pl = Plot(s, 100, 60, 720, 310, (110, 230), (-4000, 6000), None, "Stock price", "Profit or loss per contract (paid $3,500)",
          True, list(range(110, 231, 20)), list(range(-4000, 6001, 1000)))
xs = [110 + i for i in range(121)]
for T, col, w, lab, lx in [(1.0, SKY, 2.5, "today (1 year left)", 220), (0.25, "#2F6FBF", 2.5, "3 months left", 214), (0, NAVY, 3.5, "at expiration", 205)]:
    pts = [(x, (bs_call(x, 155, T, 0.60) - 35) * 100) for x in xs]
    pl.line(pts, col, w)
    k = [1.0, 0.25, 0].index(T)
    s.p.append(f"<line x1='{pl.X(113)}' x2='{pl.X(119)}' y1='{pl.Y(5400 - k*450)}' y2='{pl.Y(5400 - k*450)}' stroke='{col}' stroke-width='{w}'/>")
    s.t(pl.X(120), pl.Y(5400 - k*450) + 4, lab, 11.5, col, "start", 700)
pl.vline(150, "Today $150", 76, "end"); pl.vline(190, "Break-even at expiration $190", 76)
pl.note(132, 2000, "With time left, the option can be sold", INK, "middle", 11.5)
pl.note(132, 1400, "for a profit well below $190.", INK, "middle", 11.5)
s.foot = "Illustration by Claude · Black-Scholes value with 60% implied volatility, 4% rate · real prices will differ"
s.save("time-value-curves.svg")

# 4. Premium vs time to expiration ---------------------------------------------------------
s = SVG(860, 400, "More time costs more: premium for a $155 call on a $150 stock")
data = [("1 month", 1 / 12), ("3 months", 0.25), ("6 months", 0.5), ("1 year", 1), ("2 years", 2)]
pl = Plot(s, 100, 60, 720, 250, (0, 5), (0, 60), None, None, "Premium per share", True, None, [0, 10, 20, 30, 40, 50, 60], shade=False)
for i, (lab, T) in enumerate(data):
    v = bs_call(150, 155, T, 0.60)
    x0, x1 = pl.X(i + 0.18), pl.X(i + 0.82)
    s.p.append(f"<rect x='{x0:.1f}' y='{pl.Y(v):.1f}' width='{x1-x0:.1f}' height='{pl.Y(0)-pl.Y(v):.1f}' fill='{SKY if T != 1 else BLUE}' rx='4'/>")
    s.t((x0 + x1) / 2, pl.Y(v) - 8, f"${v:.0f}", 13, NAVY, "middle", 700)
    s.t((x0 + x1) / 2, pl.Y(v) - 24, f"break-even ${155+v:.0f}", 11, GREY, "middle")
    s.t((x0 + x1) / 2, 60 + 250 + 18, lab, 12, INK, "middle", 600)
s.foot = "Illustration by Claude · Black-Scholes at 60% implied volatility, 4% rate · a 1-year call lands near your $35"
s.save("premium-vs-time.svg")

# 5. Long call vs bull call spread -------------------------------------------------------------
s = SVG(860, 450, "Cheaper alternative: a bull call spread (buy the $155 call, sell a $190 call)")
pl = Plot(s, 100, 60, 720, 300, (100, 260), (-4000, 7000), None, "Stock price on the expiration date", "Profit or loss per contract",
          True, list(range(100, 261, 20)), list(range(-4000, 7001, 1000)))
pl.line([(x, (max(0, x - 155) - 35) * 100) for x in (100, 155, 260)], SKY, 3, "7 5")
c190 = bs_call(150, 190, 1, 0.60)
net = 35 - c190
pl.line([(x, (max(0, x - 155) - max(0, x - 190) - net) * 100) for x in (100, 155, 190, 260)], BLUE, 3.5)
pl.vline(155 + net, f"Spread break-even ≈ ${155+net:.0f}", 76)
pl.note(222, 6300, "Long call alone (dashed)", "#2F6FBF", "middle", 11.5, 700)
pl.note(178, 3900, f"Spread: profit capped at ≈ ${(35-net)*100:,.0f}", BLUE, "middle", 11.5, 700)
pl.note(128, -2500, f"Spread max loss ≈ ${net*100:,.0f} (vs $3,500)", RED)
s.foot = f"Illustration by Claude · the $190 call is priced with the same model (≈ ${c190:.0f}) · real quotes will differ"
s.save("bull-call-spread.svg")
print("net debit", round(net, 2), "c190", round(c190, 2))
