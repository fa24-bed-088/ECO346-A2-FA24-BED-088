"""ECO346 Assignment 2, FA24-BED-088. Run from the repository root:
   python code/assignment2.py"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
OUT = Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(exist_ok=True)

FOCUS = "TCD"
SIX = ["TCD", "JPN", "ALB", "DZA", "MLT", "PAK"]
NAME = {"TCD": "Chad", "JPN": "Japan", "ALB": "Albania",
        "DZA": "Algeria", "MLT": "Malta", "PAK": "Pakistan"}
COLOR = dict(zip(SIX, ["#2a78d6", "#008300", "#e87ba4",
                       "#eda100", "#1baf7a", "#eb6834"]))
BASE_YEAR = 2003          # Chad began exporting oil
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"

plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "savefig.bbox": "tight",
})


def save(fig, name):
    fig.savefig(OUT / f"{name}.svg")
    plt.close(fig)


def spread(values, gap):
    """Move label positions apart so that no two are closer than gap."""
    order = np.argsort(values)
    pos = np.array(values, float)[order]
    for _ in range(500):
        for i in range(1, len(pos)):
            short = gap - (pos[i] - pos[i - 1])
            if short > 0:
                pos[i - 1] -= short / 2
                pos[i] += short / 2
    out = np.empty_like(pos)
    out[order] = pos
    return out


def money(v, _=None):
    return f"{v:,.0f}"


# ---------------- cross-section (Questions 1-2) ----------------
wdi = pd.read_csv(BASE + "wdi_multi.csv")
IND = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet",
       "lfp_female", "fertility", "urban"]
LABEL = {"gdppc_ppp": "GDP per capita (log)", "life_exp": "Life expectancy",
         "u5mr": "Under-5 mortality", "ter_gross": "Tertiary enrollment",
         "internet": "Internet use", "lfp_female": "Women in labor force",
         "fertility": "Fertility", "urban": "Urban population"}
cs = (wdi[wdi.year.between(2019, 2024)].sort_values("year")
      .groupby("iso3")[IND].last().dropna())
assert len(cs) == 137, len(cs)

# ---------------- Question 1 ----------------
POSTS = {"gdppc_ppp": (np.log(100), np.log(75000)), "life_exp": (20, 85),
         "u5mr": (200, 0), "ter_gross": (0, 100), "internet": (0, 100),
         "lfp_female": (0, 100)}
score = pd.DataFrame(index=cs.index)
for col, (lo, hi) in POSTS.items():
    x = np.log(cs[col]) if col == "gdppc_ppp" else cs[col]
    score[col] = ((x - lo) / (hi - lo)).clip(0, 1)
five = list(POSTS)[:5]
index = pd.DataFrame({
    "I1": score[five].mean(axis=1),
    "I2": score[five].prod(axis=1) ** (1 / 5),
    "I3": score[list(POSTS)].mean(axis=1)})
rank = index.rank(ascending=False, method="min").astype(int)
table = rank.loc[SIX]

fig, ax = plt.subplots(figsize=(8, 7))
xs = [0, 1, 2]
cols = ["I2", "I1", "I3"]       # I1 in the middle: each side is one change
ends = {c: spread(table[c].values, 6) for c in ("I2", "I3")}
for k, iso in enumerate(SIX):
    y = table.loc[iso, cols].values
    ax.plot(xs, y, color=COLOR[iso], lw=2, marker="o", ms=7)
    ax.text(-0.08, ends["I2"][k], f"{NAME[iso]}  {y[0]}", ha="right",
            va="center")
    ax.text(2.08, ends["I3"][k], f"{y[2]}  {NAME[iso]}", ha="left",
            va="center")
    below = iso == "ALB"        # keeps Albania's number clear of Japan's
    ax.annotate(str(y[1]), (1, y[1]), xytext=(0, -14 if below else 7),
                ha="center",
                textcoords="offset points", fontsize=8, color=MUTED)
ax.set_xticks(xs, ["I2\ngeometric, 5", "I1\narithmetic, 5",
                   "I3\narithmetic, 6"])
ax.set_xlim(-0.65, 2.65)
ax.set_ylim(142, -4)
ax.set_yticks([])
ax.spines[["left", "bottom"]].set_visible(False)
ax.tick_params(length=0)
for x in xs:
    ax.axvline(x, color=GRID, lw=1, zorder=0)
ax.set_title("Figure 1. World rank out of 137 under three indices "
             "(1 = highest)", loc="left")
save(fig, "figure1_ranks")

# ---------------- Question 2 ----------------
data = cs.assign(gdppc_ppp=np.log(cs.gdppc_ppp))
rho = data.corr(method="spearman")
dist = squareform((1 - rho).values, checks=False)
order = leaves_list(linkage(dist, method="average",
                            optimal_ordering=True))
r = rho.iloc[order, order]
cmap = LinearSegmentedColormap.from_list(
    "bwr", ["#b2302f", "#e34948", "#f0efec", "#2a78d6", "#14498c"])
fig, ax = plt.subplots(figsize=(8, 6.5))
im = ax.imshow(r, cmap=cmap, vmin=-1, vmax=1)
names = [LABEL[c] for c in r.columns]
ax.set_xticks(range(8), names, rotation=45, ha="right")
ax.set_yticks(range(8), names)
for i in range(8):
    for j in range(8):
        v = r.iat[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8,
                color="white" if abs(v) > 0.55 else INK)
ax.spines[:].set_visible(False)
ax.tick_params(length=0)
fig.colorbar(im, ax=ax, shrink=0.8, label="Spearman correlation")
ax.set_title("Figure 2a. Rank correlations, 137 countries", loc="left")
save(fig, "figure2a_heatmap")

short = ["GDP (log)", "Life expectancy", "Child survival", "Tertiary",
         "Internet", "Women's work"]
median = score.median()
fig, axes = plt.subplots(2, 3, figsize=(11, 6.5), sharex=True, sharey=True)
y = np.arange(6)
for ax, iso in zip(axes.flat, SIX):
    vals = score.loc[iso, list(POSTS)]
    ax.barh(y, vals, color=COLOR[iso], height=0.65)
    ax.plot(median.values, y, "|", color=INK, ms=14, mew=2,
            label="Median of 137 countries")
    for yy, v in zip(y, vals):
        ax.text(max(v, median.iloc[yy]) + 0.025, yy, f"{v:.2f}",
                va="center", fontsize=8)
    ax.set_title(NAME[iso], loc="left")
    ax.set_yticks(y, short)
    ax.set_xlim(0, 1.16)
    ax.set_xticks([0, 0.5, 1])
    ax.tick_params(length=0)
axes[0, 0].invert_yaxis()
fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper right",
           frameon=False)
fig.suptitle("Figure 2b. Goalpost scores (0 to 1) of the six countries",
             x=0.01, ha="left")
fig.tight_layout()
save(fig, "figure2b_profiles")

# ---------------- panel (Questions 3-4) ----------------
mpd = pd.read_csv(BASE + "mpd2023.csv")
mpd = mpd[mpd.year.between(1950, 2022)]
panel = mpd.pivot(index="year", columns="countrycode",
                  values="gdppc").dropna(axis=1)
panel = panel.drop(columns=["RUS", "SUN", "CSK", "YUG"], errors="ignore")
assert panel.shape == (73, 141), panel.shape

# ---------------- Question 3 ----------------
s = panel[FOCUS]
growth = 100 * (np.log(s[2022]) - np.log(s[1950])) / 72
logs = np.log(s)
ma = logs.rolling(5, center=True).mean()     # ends in 2020 by construction


def hp(series, lam=100):
    n = len(series)
    d = np.diff(np.eye(n), 2, axis=0)
    return pd.Series(np.linalg.solve(np.eye(n) + lam * d.T @ d,
                                     series.values), index=series.index)


trend = hp(logs)
fig, ax = plt.subplots(2, 2, figsize=(11, 7.5))
c = COLOR[FOCUS]
a, b, cc, d = ax.flat
a.plot(s, color=c, lw=2)
a.set_title("(a) Level, linear axis", loc="left")
a.set_ylim(0)
b.plot(s, color=c, lw=2)
b.set_yscale("log")
b.set_title("(b) Level, log axis", loc="left")
ticks = [t for t in (500, 750, 1000, 1500, 2000, 3000, 4000)
         if s.min() * .9 < t < s.max() * 1.1]
b.set_yticks(ticks, [money(t) for t in ticks])
b.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
for p in (a, b):
    p.set_ylabel("GDP per capita (2011 US$)")
    p.yaxis.set_major_formatter(money)
cc.plot(100 * s / s[BASE_YEAR], color=c, lw=2)
cc.axhline(100, color=MUTED, lw=1, ls="--")
cc.axvline(BASE_YEAR, color=GRID, lw=1)
cc.set_title(f"(c) Index, {BASE_YEAR} = 100", loc="left")
cc.set_ylabel("Index")
d.plot(logs, color="#a9a8a3", lw=1.2, label="Log GDP per capita")
d.plot(ma, color=c, lw=2, label="Centered 5-year average")
d.plot(trend, color="#eb6834", lw=2, ls="--", label="HP trend (λ = 100)")
d.set_title("(d) Trend and cycle", loc="left")
d.set_ylabel("Natural log")
d.legend(frameon=False, fontsize=8)
for p in ax.flat:
    p.grid(axis="y", color=GRID, lw=0.7)
fig.suptitle("Figure 3. Chad, GDP per capita, 1950–2022", x=0.01, ha="left")
fig.tight_layout()
save(fig, "figure3_chad")

# ---------------- Question 4 ----------------
fig, ax = plt.subplots(figsize=(10, 6.5))
ax.plot(panel.index, panel.values, color="#c9c8c3", lw=0.5, alpha=0.6)
for iso in SIX:
    ax.plot(panel[iso], color=COLOR[iso], lw=2.2)
ax.set_yscale("log")
ax.yaxis.set_major_formatter(money)
last = np.log(panel.loc[2022, SIX].values)
for iso, yy in zip(SIX, np.exp(spread(last, 0.19))):
    ax.annotate(NAME[iso], (2022, panel.loc[2022, iso]), xytext=(2025, yy),
                va="center", arrowprops=dict(arrowstyle="-", lw=1,
                                             color=COLOR[iso]))
ax.set_xlim(1950, 2034)
ax.set_xticks(range(1950, 2021, 10))
ax.set_ylabel("GDP per capita (2011 US$, log scale)")
ax.set_title("Figure 4a. Six countries among all 141 (grey)", loc="left")
save(fig, "figure4a_trajectories")

double = {}
fig, ax = plt.subplots(figsize=(10, 6))
curves = {}
for iso in SIX:
    hit = panel.index[panel[iso] >= 2 * panel.loc[1950, iso]]
    if len(hit) == 0:
        continue
    t0 = int(hit[0])
    double[iso] = t0
    w = panel.loc[t0 - 10:t0 + 25, iso]
    curves[iso] = pd.Series(100 * w.values / panel.loc[t0, iso],
                            index=w.index - t0)
for iso, v in curves.items():
    ax.plot(v, color=COLOR[iso], lw=2, label=f"{NAME[iso]} ({double[iso]})")
ends = spread([v.iloc[-1] for v in curves.values()], 9)
for (iso, v), yy in zip(curves.items(), ends):
    ax.annotate(NAME[iso], (v.index[-1], v.iloc[-1]),
                xytext=(v.index[-1] + 1.2, yy), va="center",
                arrowprops=dict(arrowstyle="-", lw=1, color=COLOR[iso]))
ax.axvline(0, color=MUTED, lw=1, ls="--")
ax.axhline(100, color=GRID, lw=1)
ax.set_xlim(-10, 31)
ax.set_xticks(range(-10, 26, 5))
ax.set_xlabel("Years from the doubling year (t = 0)")
ax.set_ylabel("GDP per capita, index (t = 0 is 100)")
ax.legend(frameon=False, title="Country (doubling year)")
never = [NAME[i] for i in SIX if i not in double]
if never:
    ax.text(0.99, 0.02, "Never doubled by 2022: " + ", ".join(never),
            transform=ax.transAxes, ha="right", fontsize=8)
ax.set_title("Figure 4b. Event time around the doubling year", loc="left")
save(fig, "figure4b_event_time")

lp = np.log(panel)
sd6, sdall = lp[SIX].std(axis=1), lp.std(axis=1)    # sample SD (n - 1)
fig, ax = plt.subplots(figsize=(10, 5.5))
for v, col, lab in [(sd6, "#2a78d6", "Six countries"),
                    (sdall, "#eb6834", "All 141 countries")]:
    ax.plot(v, color=col, lw=2, label=lab)
    up = col == "#eb6834"
    ax.text(2023, v.iloc[-1] + (0.04 if up else -0.04), lab, va="center")
    for yr in (1950, 2022):
        ax.annotate(f"{v[yr]:.2f}", (yr, v[yr]),
                    xytext=(0, 7 if (up or yr == 1950) else -13),
                    textcoords="offset points", ha="center", fontsize=8)
ax.set_xlim(1948, 2038)
ax.set_xticks(range(1950, 2021, 10))
ax.set_ylim(0)
ax.set_ylabel("Standard deviation of log GDP per capita")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.legend(frameon=False, loc="lower right")
ax.set_title("Figure 4c. Sigma convergence", loc="left")
save(fig, "figure4c_sigma")

# ---------------- numbers to report ----------------
print("Q1 ranks\n", table.rename(index=NAME))
print("\nScores\n", score.loc[SIX].round(3))
print("\nRaw values\n", cs.loc[SIX].round(1).T)
print("\nQ2 mean |rho| with the other indicators\n",
      ((rho.abs().sum() - 1) / 7).sort_values().round(3))
print("\nSpearman\n", rho.round(2).to_string())
print(f"\nQ3 base year {BASE_YEAR}; average growth {growth:.2f}%")
print(pd.DataFrame({"gdppc": s, "log": logs, "ma5": ma, "hp": trend})
      .loc[[1950, 1980, 2000, 2003, 2004, 2005] + list(range(2014, 2023))]
      .round(3))
print("min", s.idxmin(), s.min(), "max", s.idxmax(), s.max())
print("\nQ4 doubling years", double)
print(panel.loc[[1950, 2022], SIX].round(0))
print(f"SD six: {sd6[1950]:.2f} -> {sd6[2022]:.2f}; "
      f"all: {sdall[1950]:.2f} -> {sdall[2022]:.2f}")
print("population SD six:", lp[SIX].std(axis=1, ddof=0)[[1950, 2022]].round(2).to_dict())
print("SD six by decade\n", sd6.loc[range(1950, 2021, 10)].round(2).to_dict())
