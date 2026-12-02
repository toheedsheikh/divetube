"""Numbers and charts for the README, computed from dataset/divetube_grounded.csv.

python analysis/findings.py            prints every number used in the README
python analysis/findings.py --charts   also redraws the charts in docs/
python analysis/findings.py --table    also prints the small-software table
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dataset" / "divetube_grounded.csv"
DOCS = ROOT / "docs"

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

CHANNELS = {
    "SEO / search / app store": r"seo|search|google|aso|app store|blog|programmatic",
    "X / Twitter, build in public": r"twitter|\bx\b|x/|build in public",
    "Paid ads": r"paid|\bads\b|advertis",
    "Personal network or audience": r"network|audience|word of mouth|referral|newsletter|linkedin|community|discord",
    "Short-form video": r"tiktok|short-form|reels|shorts|ugc",
    "Product Hunt / launches": r"product hunt|launch",
    "YouTube": r"youtube",
    "Reddit": r"reddit",
    "Influencers / creators": r"influencer|creator",
}

MODELS = {
    "Subscription": r"subscription",
    "Sponsorships, ads, affiliate": r"sponsor|\bads\b|affiliate|listings",
    "Services / retainers": r"retainer|service|agency|freelance",
    "Physical products": r"physical|dtc|e-commerce",
    "One-time sales (courses, ebooks, licences)": r"course|ebook|one-time|lifetime|book|pass|template",
}


def load():
    d = pd.read_csv(DATA)
    d = d[d["is_case_study"]]
    # a business featured in two videos counts once
    dup = d["duplicate_business"].fillna("")
    return d[~(dup.ne("") & dup.duplicated())].copy()


def num(d, field):
    return pd.to_numeric(d[f"{field}_value"], errors="coerce")


def count_matches(series, patterns):
    s = series.dropna().str.lower()
    return len(s), {k: int(s.str.contains(p).sum()) for k, p in patterns.items()}


def facts(d):
    out = {"case studies": len(d)}

    fund = d["funding_value"].dropna().str.lower()
    out["funding stated"] = len(fund)
    out["bootstrapped"] = int(fund.str.contains("bootstrap").sum())
    out["started on the side"] = int(fund.str.contains("side|part-time|college").sum())

    n_models, models = count_matches(d["model_value"], MODELS)
    out["model stated"] = n_models
    out.update({f"model: {k}": v for k, v in models.items()})

    team = num(d, "team").dropna()
    out["team stated"] = len(team)
    out["solo"] = int((team <= 1).sum())
    out["team of 5 or fewer"] = int((team <= 5).sum())

    rev = num(d, "rev").dropna()
    out["revenue stated"] = len(rev)
    out["median revenue / month"] = rev.median()
    out["revenue >= $10K / month"] = int((rev >= 10_000).sum())

    both = pd.DataFrame({"team": num(d, "team"), "rev": num(d, "rev")}).dropna()
    out["median revenue, solo"] = both[both.team <= 1].rev.median()
    out["median revenue, 2+ people"] = both[both.team > 1].rev.median()

    build = num(d, "build").dropna()
    out["build time stated"] = len(build)
    out["median build time (months)"] = build.median()
    out["built in a month or less"] = int((build <= 1).sum())

    ftr = num(d, "ftr").dropna()
    out["first revenue time stated"] = len(ftr)
    out["median time to first revenue (months)"] = ftr.median()

    age = num(d, "age").dropna()
    out["age stated"] = len(age)
    out["median months since launch at reported revenue"] = age.median()

    start = num(d, "start").dropna()
    out["start cost stated"] = len(start)
    out["median start cost"] = start.median()
    out["start cost under $1,000"] = int((start < 1000).sum())

    rc = pd.DataFrame({"rev": num(d, "rev"), "mcost": num(d, "mcost")}).dropna()
    out["running cost and revenue stated"] = len(rc)
    out["median running cost as % of revenue"] = 100 * (rc.mcost / rc.rev).median()

    margin = num(d, "margin").dropna()
    out["margin stated"] = len(margin)
    out["median stated margin %"] = margin.median()

    n_ch, ch = count_matches(d["channel_value"], CHANNELS)
    out["channel stated"] = n_ch
    out.update({f"channel: {k}": v for k, v in ch.items()})

    # comparisons between fields (Spearman rank correlation, only rows that have both)
    rev_all = num(d, "rev")
    for field in ("team", "build", "age", "start"):
        pair = pd.DataFrame({"rev": rev_all, "x": num(d, field)}).dropna()
        out[f"revenue vs {field}: spearman"] = pair.corr("spearman").iloc[0, 1]
        out[f"revenue vs {field}: n"] = len(pair)

    channel = d["channel_value"].fillna("").str.lower()
    for k, p in CHANNELS.items():
        r = rev_all[channel.str.contains(p)].dropna()
        out[f"median revenue, channel {k}"] = r.median()
        out[f"n, channel {k}"] = len(r)

    software = d["category"].isin(SOFTWARE)
    out["median revenue, software"] = rev_all[software].median()
    out["n, software"] = int(rev_all[software].notna().sum())
    out["median revenue, not software"] = rev_all[~software].median()
    out["n, not software"] = int(rev_all[~software].notna().sum())

    side = fund_all = d["funding_value"].fillna("").str.lower()
    side = fund_all.str.contains("side|part-time|college")
    full = fund_all.str.contains("bootstrap") & ~side
    out["median revenue, side project"] = rev_all[side].median()
    out["n, side project"] = int(rev_all[side].notna().sum())
    out["median revenue, bootstrapped full time"] = rev_all[full].median()
    out["n, bootstrapped full time"] = int(rev_all[full].notna().sum())

    out["first revenue within a week"] = int((ftr <= 0.25).sum())

    exits = d.assign(x=num(d, "exit")).dropna(subset=["x"])
    out["exits"] = len(exits)
    out["smallest exit"] = exits.x.min()
    out["largest exit"] = exits.x.max()

    ai = d["what"].fillna("").str.lower().str.contains(r"\bai\b")
    out["AI products"] = int(ai.sum())
    out["median revenue, AI"] = rev_all[ai].median()
    out["median revenue, not AI"] = rev_all[~ai].median()
    return out


def _style(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=INK2, length=0)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _bars(path, title, subtitle, counts, total):
    import matplotlib.pyplot as plt
    items = sorted(counts.items(), key=lambda kv: kv[1])
    fig, ax = plt.subplots(figsize=(8, 0.45 * len(items) + 1.4), dpi=150)
    ax.barh([k for k, _ in items], [v for _, v in items], color=BLUE, height=0.6)
    for i, (_, v) in enumerate(items):
        ax.text(v + total * 0.01, i, f"{v}", va="center", color=INK, fontsize=9)
    _style(ax)
    ax.tick_params(axis="y", colors=INK, labelsize=9.5)
    fig.suptitle(title, x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
    ax.set_title(subtitle, loc="left", color=INK2, fontsize=9)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def charts(d):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker  # noqa: F401
    DOCS.mkdir(exist_ok=True)

    n, ch = count_matches(d["channel_value"], CHANNELS)
    _bars(DOCS / "channels.png", "How they got customers",
          f"Businesses naming each channel, out of the {n} that said. One business can name several.", ch, n)

    n, models = count_matches(d["model_value"], MODELS)
    _bars(DOCS / "models.png", "How they make money",
          f"Out of the {n} businesses that said. Some combine more than one.", models, n)

    # build time vs time since launch, months, log scale
    build, age = num(d, "build").dropna(), num(d, "age").dropna()
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=150)
    for y, s, color, label in [(1, build, BLUE, "Time to build and launch"),
                               (0, age, ORANGE, "Time since launch when the revenue was reported")]:
        jitter = (pd.Series(range(len(s))) % 5 - 2) * 0.05
        ax.scatter(s.clip(lower=0.1), y + jitter.values, s=26, color=color, alpha=0.75,
                   edgecolor="white", linewidth=0.8)
        ax.plot([s.median()] * 2, [y - 0.25, y + 0.25], color=INK, linewidth=2)
        ax.text(s.median() * 1.08, y - 0.32, f"median {s.median():g} months", fontsize=8.5, color=INK)
        ax.text(0.1, y + 0.33, f"{label} (n={len(s)})", fontsize=9.5, color=INK)
    ax.set_xscale("log")
    ax.set_xticks([0.25, 1, 3, 12, 36, 120])
    ax.set_xticklabels(["1 week", "1 month", "3 months", "1 year", "3 years", "10 years"])
    ax.set_yticks([])
    ax.set_xlim(0.09, 250)
    ax.set_ylim(-0.55, 1.6)
    _style(ax)
    fig.suptitle("Quick to build, slow to grow", x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(DOCS / "build_vs_age.png")
    plt.close(fig)

    # revenue by team size
    t = pd.DataFrame({"team": num(d, "team"), "rev": num(d, "rev")}).dropna()
    buckets = [("Solo", t.team <= 1), ("2 people", t.team == 2),
               ("3 to 5", (t.team >= 3) & (t.team <= 5)), ("6 or more", t.team >= 6)]
    fig, ax = plt.subplots(figsize=(8, 3.4), dpi=150)
    for i, (label, mask) in enumerate(buckets):
        med = t[mask].rev.median()
        ax.barh(i, med, color=BLUE, height=0.6)
        ax.text(med + 4000, i, f"${med/1e3:,.0f}K  (n={int(mask.sum())})", va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(buckets)), [b[0] for b in buckets])
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v/1e3:g}K"))
    _style(ax)
    ax.tick_params(axis="y", colors=INK, labelsize=9.5)
    fig.suptitle("Median monthly revenue by team size", x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
    ax.set_title(f"{len(t)} businesses that gave both numbers", loc="left", color=INK2, fontsize=9)
    fig.tight_layout()
    fig.savefig(DOCS / "team_vs_revenue.png")
    plt.close(fig)

    # build time vs revenue
    b = pd.DataFrame({"build": num(d, "build"), "rev": num(d, "rev")}).dropna()
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
    ax.scatter(b.build.clip(lower=0.03), b.rev, s=40, color=BLUE, edgecolor="white", linewidth=1.5)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([0.03, 0.25, 1, 3, 12, 36])
    ax.set_xticklabels(["1 day", "1 week", "1 month", "3 months", "1 year", "3 years"])
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda v, _: f"${v/1e6:g}M" if v >= 1e6 else f"${v/1e3:g}K"))
    ax.set_xlabel("Time to build and launch", color=INK2, fontsize=9)
    ax.set_ylabel("Revenue per month", color=INK2, fontsize=9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=INK2)
    fig.suptitle("Build time against revenue", x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
    ax.set_title(f"{len(b)} businesses. No visible pattern: a one-week build does as well as a one-year build.",
                 loc="left", color=INK2, fontsize=9, pad=10)
    fig.tight_layout()
    fig.savefig(DOCS / "build_vs_revenue.png")
    plt.close(fig)

    # running cost vs revenue
    rc = pd.DataFrame({"rev": num(d, "rev"), "mcost": num(d, "mcost")}).dropna()
    rc = rc[(rc.rev > 0) & (rc.mcost > 0)]
    fig, ax = plt.subplots(figsize=(7, 5), dpi=150)
    lo, hi = 10, 3e6
    for frac, label, x in [(1, "costs = revenue", 4e5), (0.1, "costs = 10% of revenue", 2.8e6), (0.01, "1%", 2.8e6)]:
        ax.plot([lo / frac, hi], [lo, hi * frac], color=GRID if frac != 0.1 else "#bbbbbb",
                linewidth=1, linestyle="--", zorder=0)
        ax.text(x, x * frac * 1.5, label, fontsize=8, color=INK2, ha="right")
    ax.scatter(rc.rev, rc.mcost, s=40, color=BLUE, edgecolor="white", linewidth=1.5, zorder=3)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(3e3, 3e6)
    ax.set_ylim(10, 1e6)
    money = matplotlib.ticker.FuncFormatter(lambda v, _: f"${v/1e6:g}M" if v >= 1e6 else f"${v/1e3:g}K" if v >= 1e3 else f"${v:g}")
    ax.xaxis.set_major_formatter(money)
    ax.yaxis.set_major_formatter(money)
    ax.set_xlabel("Revenue per month (USD)", color=INK2, fontsize=9)
    ax.set_ylabel("Running costs per month (USD)", color=INK2, fontsize=9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=INK2)
    fig.suptitle("Running costs against revenue", x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
    ax.set_title(f"{len(rc)} businesses that gave both numbers. Running costs rarely include salaries.",
                 loc="left", color=INK2, fontsize=9, pad=12)
    fig.tight_layout()
    fig.savefig(DOCS / "cost_vs_revenue.png")
    plt.close(fig)


SOFTWARE = {"saas", "saas_api", "saas_plugin", "saas_portfolio", "mobile_app", "mobile_app_portfolio",
            "browser_extension", "desktop_app", "directory_website", "game"}


CATEGORY_GROUPS = {
    "SaaS": r"^saas",
    "Mobile apps": r"^mobile",
    "Content, media, newsletters": r"content|media|newsletter|creator",
    "Agencies and services": r"agency|service",
    "Physical products": r"physical",
    "App flipping": r"flipping",
}


def _bar_values(path, title, subtitle, labels, values, texts, xfmt=None):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 0.45 * len(labels) + 1.4), dpi=150)
    ax.barh(range(len(labels)), values, color=BLUE, height=0.6)
    span = max(values)
    for i, (v, t) in enumerate(zip(values, texts)):
        ax.text(v + span * 0.01, i, t, va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_xlim(0, span * 1.18)
    if xfmt is not None:
        ax.xaxis.set_major_formatter(xfmt)
    _style(ax)
    ax.tick_params(axis="y", colors=INK, labelsize=9.5)
    fig.suptitle(title, x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
    ax.set_title(subtitle, loc="left", color=INK2, fontsize=9)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return ax


def more_charts(d):
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    plt.rcParams["text.parse_math"] = False  # labels contain dollar signs
    money = matplotlib.ticker.FuncFormatter(lambda v, _: f"${v/1e6:g}M" if v >= 1e6 else f"${v/1e3:g}K")
    rev = num(d, "rev")

    # spread of reported revenue
    r = rev.dropna()
    edges = [0, 10e3, 30e3, 100e3, 300e3, 1e6, float("inf")]
    labels = ["Under $10K", "$10K to $30K", "$30K to $100K", "$100K to $300K", "$300K to $1M", "$1M or more"]
    counts = pd.cut(r, edges, right=False, labels=labels).value_counts().reindex(labels)
    _bar_values(DOCS / "revenue_spread.png", "Reported monthly revenue",
                f"{len(r)} businesses. Starter Story features founders who made it.",
                labels, counts.tolist(), [str(c) for c in counts])

    # funding
    f = d["funding_value"].dropna().str.lower()
    side = f.str.contains("side|part-time|college")
    boot = f.str.contains("bootstrap")
    groups = {"Bootstrapped, full time": int((boot & ~side).sum()),
              "Bootstrapped, started on the side": int((boot & side).sum()),
              "Raised money or other": int((~boot).sum())}
    _bar_values(DOCS / "funding.png", "How they funded it", f"{len(f)} founders who said",
                list(groups), list(groups.values()), [str(v) for v in groups.values()])

    # business types
    cat = d["category"].fillna("")
    groups = {k: int(cat.str.contains(p).sum()) for k, p in CATEGORY_GROUPS.items()}
    groups["Other"] = len(d) - sum(groups.values())
    _bar_values(DOCS / "business_types.png", "What kind of businesses", f"All {len(d)} case studies",
                list(groups), list(groups.values()), [str(v) for v in groups.values()])

    # median revenue by channel
    channel = d["channel_value"].fillna("").str.lower()
    rows = []
    for k, p in CHANNELS.items():
        x = rev[channel.str.contains(p)].dropna()
        rows.append((k, x.median(), len(x)))
    rows.sort(key=lambda t: -t[1])
    ax = _bar_values(DOCS / "channel_revenue.png", "Median monthly revenue by growth channel",
                     "Businesses can use more than one channel, so the groups overlap. Small samples.",
                     [t[0] for t in rows], [t[1] for t in rows], [f"${t[1]/1e3:,.0f}K  (n={t[2]})" for t in rows], xfmt=money)

    # group comparisons
    fund_all = d["funding_value"].fillna("").str.lower()
    side_all = fund_all.str.contains("side|part-time|college")
    ai = d["what"].fillna("").str.lower().str.contains(r"\bai\b")
    software = d["category"].isin(SOFTWARE)
    pairs = [("Software", software, "Everything else", ~software),
             ("Side project", side_all, "Bootstrapped full time", fund_all.str.contains("bootstrap") & ~side_all),
             ("AI product", ai, "Not AI", ~ai)]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), dpi=150, sharey=True)
    for ax, (a, ma, b, mb) in zip(axes, pairs):
        va, vb = rev[ma].dropna(), rev[mb].dropna()
        ax.bar([0, 1], [va.median(), vb.median()], color=[BLUE, ORANGE], width=0.6)
        for x, v in [(0, va), (1, vb)]:
            ax.text(x, v.median() * 1.03, f"${v.median()/1e3:,.0f}K\nn={len(v)}", ha="center", fontsize=8.5, color=INK)
        ax.set_xticks([0, 1], [a, b], fontsize=8.5, color=INK)
        for side_ in ("top", "right", "left"):
            ax.spines[side_].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.yaxis.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=INK2, length=0)
        ax.yaxis.set_major_formatter(money)
    axes[0].set_ylim(0, 125e3)
    fig.suptitle("Median monthly revenue, side by side", x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(DOCS / "group_compare.png")
    plt.close(fig)

    # revenue vs months since launch
    g = pd.DataFrame({"age": num(d, "age"), "rev": rev}).dropna()
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
    ax.scatter(g.age.clip(lower=0.5), g.rev, s=40, color=BLUE, edgecolor="white", linewidth=1.5)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([1, 3, 6, 12, 24, 60, 120])
    ax.set_xticklabels(["1 month", "3", "6", "1 year", "2", "5", "10 years"])
    ax.yaxis.set_major_formatter(money)
    ax.set_xlabel("Time since launch when the revenue was reported", color=INK2, fontsize=9)
    ax.set_ylabel("Revenue per month", color=INK2, fontsize=9)
    for side_ in ("top", "right"):
        ax.spines[side_].set_visible(False)
    ax.tick_params(colors=INK2)
    fig.suptitle("Revenue against time since launch", x=0.02, ha="left", color=INK, fontsize=12, fontweight="bold")
    ax.set_title(f"{len(g)} businesses. Older businesses tend to report more, with a lot of spread.",
                 loc="left", color=INK2, fontsize=9, pad=10)
    fig.tight_layout()
    fig.savefig(DOCS / "revenue_vs_age.png")
    plt.close(fig)

    # time to first revenue
    t = num(d, "ftr").dropna()
    edges = [0, 0.25, 1, 3, 12, float("inf")]
    labels = ["Within a week", "1 week to 1 month", "1 to 3 months", "3 to 12 months", "Over a year"]
    counts = pd.cut(t, edges, right=True, include_lowest=True, labels=labels).value_counts().reindex(labels)
    _bar_values(DOCS / "first_revenue.png", "Time from starting to the first paying customer",
                f"{len(t)} founders who said", labels, counts.tolist(), [str(c) for c in counts])

    # data coverage
    names = {"founder": "Founder", "business": "Business", "channel": "Growth channel", "rev": "Revenue / month",
             "model": "Business model", "age": "Months since launch", "team": "Team size", "funding": "Funding",
             "build": "Build time", "mcost": "Running costs", "margin": "Margin", "ftr": "Time to first revenue",
             "start": "Start cost", "rev_total": "Total revenue", "exit": "Exit price", "profit": "Profit"}
    rows = []
    for f_, label in names.items():
        st = d[f"{f_}_status"].value_counts()
        rows.append((label, st.get("explicit", 0), st.get("inferred", 0), st.get("missing", 0)))
    fig, ax = plt.subplots(figsize=(8, 5.6), dpi=150)
    for i, (label, e, inf, m) in enumerate(rows):
        ax.barh(i, e, color=BLUE, height=0.65, edgecolor="white", linewidth=2)
        ax.barh(i, inf, left=e, color=ORANGE, height=0.65, edgecolor="white", linewidth=2)
        ax.barh(i, m, left=e + inf, color="#d9d9d9", height=0.65, edgecolor="white", linewidth=2)
    ax.set_yticks(range(len(rows)), [r_[0] for r_ in rows])
    ax.invert_yaxis()
    _style(ax)
    ax.tick_params(axis="y", colors=INK, labelsize=9.5)
    ax.legend(["Said in the video", "Worked out from what was said", "Not said"], loc="lower center",
              bbox_to_anchor=(0.45, -0.17), ncol=3, frameon=False, fontsize=9)
    fig.suptitle("How much of each field the founders actually said", x=0.02, ha="left", color=INK,
                 fontsize=12, fontweight="bold")
    ax.set_title(f"{len(d)} case studies. Every value has a quote that a script found in the video.",
                 loc="left", color=INK2, fontsize=9)
    fig.tight_layout()
    fig.savefig(DOCS / "coverage.png")
    plt.close(fig)


def _duration(months):
    if pd.isna(months):
        return ""
    if months < 0.25:
        days = max(1, round(months * 30))
        return f"{days} day" + ("s" if days > 1 else "")
    if months < 1:
        weeks = round(months * 4.3)
        return f"{weeks} week" + ("s" if weeks > 1 else "")
    return f"{months:g} month" + ("s" if months != 1 else "")


def small_software_table(d, top=12):
    """Software businesses run by one or two people, by stated monthly revenue."""
    t = d.assign(team=num(d, "team"), rev=num(d, "rev"), build=num(d, "build"))
    t = t[t.category.isin(SOFTWARE) & (t.team <= 2) & t.rev.notna()]
    t = t.sort_values("rev", ascending=False).head(top)
    lines = ["| Business | What it is | Revenue / month | Team | Build time | Main channel |",
             "|---|---|---|---|---|---|"]
    for _, r in t.iterrows():
        build = _duration(r.build)
        name = r.business_value if isinstance(r.business_value, str) else r.title
        lines.append(f"| [{name}]({r.url}) | {r.what} | ${r.rev:,.0f} | {r.team:g} | {build} | "
                     f"{r.channel_value if isinstance(r.channel_value, str) else ''} |")
    return "\n".join(lines)


if __name__ == "__main__":
    data = load()
    for k, v in facts(data).items():
        if isinstance(v, float):
            print(f"{k:55} {v:.2f}" if abs(v) < 10 else f"{k:55} {v:,.0f}")
        else:
            print(f"{k:55} {v}")
    if "--table" in sys.argv:
        print(small_software_table(data))
    if "--charts" in sys.argv:
        charts(data)
        more_charts(data)
        print("charts written to", DOCS)
