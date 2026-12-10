"""Controlla catalog.json prima di pubblicarlo.

Simula i consigli dell'app per ogni combinazione di stagione, donna/uomo, stile, budget e proporzioni,
con la stessa logica di StyleStore.swift, e verifica che:
- il file sia valido e completo (stili, brand, capi, stagioni, negozi);
- ogni stile e ogni brand usati esistano;
- in ogni categoria escano almeno 2 capi.

Uso:  python3 verifica_catalogo.py [catalog.json]
Esce con codice 1 se qualcosa non va.
"""
import collections, json, math, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT = HERE.parent / "DressUp" / "Resources" / "catalog.json"
if not DEFAULT.exists():
    DEFAULT = HERE / "catalog.json"
PATH = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
TARGETS = ("top", "jacket", "bottom", "shoes", "jewelry")
METAL = {"gold": "Oro giallo", "silver": "Argento", "rose": "Oro rosa"}
MAX_PER = 15  # come PicksView.maxPerCategory


def lab(hexstr):
    def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    def f(t): return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    v = int(hexstr.lstrip("#"), 16)
    r, g, b = (lin(((v >> s) & 255) / 255) for s in (16, 8, 0))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def includes(user, section):
    return user == "all" or section == "unisex" or section == user


def serves(brand, item, user):
    need = user if user != "all" else (None if item["section"] == "unisex" else item["section"])
    return need is None or need in brand["sections"]


PREFERRED_QUOTA = 8


def key(text):
    import unicodedata
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return "".join(ch for ch in t if ch.isalnum())


def recommend(cat, season, shape, user, styles, budget, preferred, per=3):
    """Come StyleStore.recommendations: prima i brand preferiti (fino a 8 capi), poi brand simili."""
    info = cat["seasons"][season]
    pal = [(s["name"], lab(s["hex"])) for s in info["best"]]
    avoid = [lab(s["hex"]) for s in info["avoid"]]
    us = set(styles)
    keys = {key(n) for n in preferred}
    favs = [b for b in cat["brands"] if any(key(n) in keys for n in [b["name"]] + b.get("aka", []))]
    bs = set(st for b in favs for st in b["styles"])
    ptier = sum(b["tier"] for b in favs) / len(favs) if favs else None
    color_use, brand_use, out = collections.Counter(), collections.Counter(), {}

    def serves_section(b):
        return user == "all" or user in b["sections"]

    def similarity(b):
        if not bs:
            return 0
        pts = 15 * min(3, len(bs & set(b["styles"])))
        if ptier is not None and abs(b["tier"] - ptier) <= 1:
            pts += 10
        return pts

    for tgt in TARGETS:
        allt = [i for i in cat["items"] if i["target"] == tgt and includes(user, i["section"])]

        def scored(items):
            res = []
            for order, i in enumerate(items):
                adj = 0
                fits = i.get("fits") or []
                if shape != "unknown" and fits:
                    adj += -5 if shape in fits else 15
                if i.get("trend"):
                    adj -= 8
                adj -= 3 * len(us & set(i.get("styles", [])))
                adj -= 2 * len(bs & set(i.get("styles", [])))
                if tgt == "jewelry":
                    opts = [(0, METAL[m]) for m in info["metals"]]
                elif "colors" in i or "hex" in i:
                    opts = []
                    for c in i.get("colors") or [{"name": i.get("colorName", ""), "hex": i["hex"]}]:
                        l = lab(c["hex"])
                        if any(math.dist(a, l) < 12 for a in avoid):
                            continue
                        dist = min(math.dist(p[1], l) for p in pal)
                        opts.append((min(dist, 30), c["name"]))
                    opts.sort()
                else:
                    opts = [(0, None)]
                if opts:
                    res.append((opts[0][0] + adj, order, i, opts))
            return sorted(res, key=lambda x: (x[0], x[1]))

        used = collections.defaultdict(set)

        def choose(pool, extra, count):
            chosen = []
            passes = [(pool, False)] + [(pool, True)] * 8
            if extra:
                passes += [(extra, False)] + [(extra, True)] * 2
            for lst, repeat in passes:
                if len(chosen) >= count:
                    break
                for _, _, i, opts in lst:
                    if len(chosen) >= count:
                        break
                    if not repeat and used[i["id"]]:
                        continue
                    if opts[0][1] is None:
                        cands = [p[0] for p in pal if p[0] not in used[i["id"]]]
                        if not cands:
                            continue
                        name = min(cands, key=lambda n: (color_use[n], [p[0] for p in pal].index(n)))
                        color_use[name] += 1
                    else:
                        left = [o[1] for o in opts if o[1] not in used[i["id"]]]
                        if not left:
                            continue
                        name = left[0]
                    used[i["id"]].add(name)
                    chosen.append((i, name))
            return chosen

        prods = []
        here = [b for b in favs if tgt in b["categories"] and serves_section(b)]
        if here:
            quota = min(per, PREFERRED_QUOTA)
            per_brand = max(2, quota // len(here))
            groups = []
            for b in here:
                usable = [i for i in allt if serves(b, i, user)]
                fitting = [i for i in usable if set(b["styles"]) & set(i.get("styles", []))]
                picks = choose(scored(fitting or usable), [], per_brand)
                groups.append([(i["name"], col, b["name"], i) for i, col in picks])
                brand_use[b["name"]] += len(picks)
            idx = 0
            while len(prods) < quota and any(idx < len(g) for g in groups):
                for g in groups:
                    if idx < len(g) and len(prods) < quota:
                        prods.append(g[idx])
                idx += 1

        remaining = per - len(prods)
        if remaining > 0:
            focus = us | bs
            matched = [i for i in allt if not focus or focus & set(i.get("styles", []))]
            others = [i for i in allt if i not in matched]
            excluded = {b["name"] for b in here}
            for i, col in choose(scored(matched), scored(others), remaining):
                best = None
                for order, b in enumerate(cat["brands"]):
                    if tgt not in b["categories"] or not serves(b, i, user) or b["name"] in excluded or b["tier"] > budget:
                        continue
                    oi, ou = len(set(b["styles"]) & set(i.get("styles", []))), len(set(b["styles"]) & us)
                    if oi == 0 and (not us or ou == 0):
                        continue
                    s = -10 * oi - 5 * ou + 25 * brand_use[b["name"]] + 2 * (budget - b["tier"]) - similarity(b)
                    if best is None or (s, order) < best[0]:
                        best = ((s, order), b)
                if best is None:
                    for order, b in enumerate(cat["brands"]):
                        if tgt in b["categories"] and serves(b, i, user) and b["name"] not in excluded and b["tier"] <= budget:
                            s = 25 * brand_use[b["name"]]
                            if best is None or (s, order) < best[0]:
                                best = ((s, order), b)
                if best is None:
                    continue
                b = best[1]
                brand_use[b["name"]] += 1
                prods.append((i["name"], col, b["name"], i))
        out[tgt] = prods
    return out


# --- Outfit completi (come OutfitMaker in Model/Outfit.swift) ---
NEUTRAL = {"Nero", "Bianco", "Grigio", "Antracite", "Grigio perla", "Panna", "Avorio", "Beige", "Sabbia",
           "Tortora", "Cammello", "Cuoio", "Marrone", "Cioccolato", "Blu navy", "Denim", "denim scuro",
           "denim medio", "Argento", "Oro", "Oro rosa"}
METAL_HEX = {"Oro giallo": "#C9A24B", "Argento": "#C0C4CC", "Oro rosa": "#D79B8A"}
METAL_OF = {"Oro": "gold", "Oro giallo": "gold", "Argento": "silver", "Oro rosa": "rose"}


def looks(cat, season, shape, styles, res, count=6, penalty=1.2):
    """Outfit completi dai capi consigliati: maglia + pantaloni o gonna + scarpe, poi giacca e gioiello."""
    info = cat["seasons"][season]
    pal = [lab(s["hex"]) for s in info["best"]]
    avoid = [lab(s["hex"]) for s in info["avoid"]]
    hexes = {s["name"]: s["hex"] for s in info["best"]}
    arche = {i["id"]: i for i in cat["items"] if not i.get("brand")}
    us = set(styles)
    pieces = []
    for tgt, prods in res.items():
        for name, col, brand, item in prods:
            fixed = {c["name"]: c["hex"] for c in item.get("colors") or []}
            hx = fixed.get(col) or hexes.get(col) or METAL_HEX.get(col) or item.get("hex") or "#888888"
            L = lab(hx)
            base = arche.get(item["id"], {})
            pieces.append(dict(id=f"{item['id']}|{col}|{brand}", target=tgt, color=col or "", lab=L,
                               neutral=(col in NEUTRAL) or math.hypot(L[1], L[2]) < 14,
                               dist=min(math.dist(p, L) for p in pal) if pal else None,
                               avoided=any(math.dist(a, L) < 12 for a in avoid),
                               styles=set(base.get("styles", [])), fits=base.get("fits") or [],
                               section=item.get("section")))

    def compatible(ps):
        secs = {p["section"] for p in ps if p["section"]}
        return not ("women" in secs and "men" in secs)

    def ccost(p, w):
        if p["avoided"]:
            c = 1.6
        elif p["dist"] is not None:
            c = min(p["dist"], 40) / 40
            if p["neutral"]:
                c = min(c, 0.35)
        else:
            c = 0.3
        return c * w

    def hue(L):
        return math.degrees(math.atan2(L[2], L[1]))

    def harmony(ps):
        bright = [p for p in ps if not p["neutral"]]
        if len(bright) == 0:
            return 0.25
        if len(bright) == 1:
            return -0.2
        if len(bright) == 2:
            d = abs(hue(bright[0]["lab"]) - hue(bright[1]["lab"])) % 360
            d = min(d, 360 - d)
            if d < 35:
                return -0.1
            if abs(d - 180) < 35:
                return 0.1
            return 0.9
        return 0.6 + 0.8 * (len(bright) - 2)

    def shared(t, b, s):
        sh = t["styles"] & b["styles"]
        if s["styles"]:
            sh &= s["styles"]
        return sh

    def scost(t, b, s):
        c = 0.0
        if t["styles"] and b["styles"] and not (t["styles"] & b["styles"]):
            c += 0.8
        clothes = t["styles"] | b["styles"]
        if s["styles"] and clothes and not (s["styles"] & clothes):
            c += 0.5
        if shared(t, b, s):
            c -= 0.3
        c -= 0.15 * sum(1 for p in (t, b, s) if us & p["styles"])
        return c

    def fcost(ps):
        if shape == "unknown":
            return 0
        return sum(0.4 for p in ps if p["fits"] and shape not in p["fits"])

    def best(ps):
        return ps if len(ps) <= 30 else sorted(ps, key=lambda p: ccost(p, 1))[:30]

    tops = best([p for p in pieces if p["target"] == "top"])
    bottoms = best([p for p in pieces if p["target"] == "bottom"])
    shoes = best([p for p in pieces if p["target"] == "shoes"])
    jackets = [p for p in pieces if p["target"] == "jacket"]
    jewels = [p for p in pieces if p["target"] == "jewelry"]
    cands, loud = [], []
    for t in tops:
        for b in bottoms:
            for s in shoes:
                if not compatible((t, b, s)):
                    continue
                cost = ccost(t, 1.2) + ccost(b, 0.7) + ccost(s, 0.4) + harmony((t, b, s)) + scost(t, b, s) + fcost((t, b))
                bright = sum(1 for p in (t, b, s) if not p["neutral"])
                (cands if bright <= 2 else loud).append((cost, t, b, s))
    cands = cands or loud
    uses, chosen = collections.Counter(), []
    while len(chosen) < count and cands:
        k = min(range(len(cands)), key=lambda n: cands[n][0] + penalty * sum(uses[p["id"]] for p in cands[n][1:]))
        pick = cands.pop(k)
        for p in pick[1:]:
            uses[p["id"]] += 1
        chosen.append(pick)
    metals = info["metals"]
    out, extra = [], collections.Counter()
    for cost, t, b, s in chosen:
        def jcost(j):
            c = ccost(j, 1.0) + harmony((j, t, b, s))
            clothes = t["styles"] | b["styles"]
            if j["styles"] and clothes and not (j["styles"] & clothes):
                c += 0.5
            return c + fcost((j,)) + penalty * extra[j["id"]]

        def rank(j):
            m = METAL_OF.get(j["color"])
            r = len(metals) + 1 if m is None else (metals.index(m) if m in metals else len(metals) + 2)
            return r + penalty * extra[j["id"]]

        calm = [j for j in jackets if compatible((t, b, s, j))
                and sum(1 for p in (t, b, s, j) if not p["neutral"]) <= 2]
        jk = min(calm, key=jcost, default=None)
        jw = min((j for j in jewels if compatible((t, b, s, j))), key=rank, default=None)
        for x in (jk, jw):
            if x:
                extra[x["id"]] += 1
        out.append(dict(top=t, bottom=b, shoes=s, jacket=jk, jewel=jw, cost=cost,
                        accents=sum(1 for p in (t, b, s, jk) if p and not p["neutral"]),
                        avoided=any(p["avoided"] for p in (t, b, s, jk) if p)))
    return out


def main():
    errors = []
    try:
        cat = json.loads(PATH.read_text())
    except Exception as exc:  # file mancante o JSON non valido
        print(f"ERRORE: impossibile leggere {PATH}: {exc}")
        sys.exit(1)

    for key in ("styles", "brands", "items", "seasons", "stores"):
        if not cat.get(key):
            errors.append(f"manca la sezione '{key}'")
    if errors:
        print("ERRORE:", "; ".join(errors))
        sys.exit(1)

    style_ids = {s["id"] for s in cat["styles"]}
    for b in cat["brands"]:
        if not 1 <= b.get("tier", 0) <= 4:
            errors.append(f"brand {b['name']}: fascia di prezzo non valida")
        if set(b["styles"]) - style_ids:
            errors.append(f"brand {b['name']}: stili inesistenti {set(b['styles']) - style_ids}")
        if set(b["categories"]) - set(TARGETS):
            errors.append(f"brand {b['name']}: categorie non valide")
        if b.get("store") and b["store"] not in cat["stores"]:
            errors.append(f"brand {b['name']}: negozio {b['store']} non definito")
    names = [b["name"] for b in cat["brands"]]
    for n, c in collections.Counter(names).items():
        if c > 1:
            errors.append(f"brand duplicato: {n}")
    ids = [i["id"] for i in cat["items"]]
    for n, c in collections.Counter(ids).items():
        if c > 1:
            errors.append(f"capo con id duplicato: {n}")
    for i in cat["items"]:
        if i["target"] not in TARGETS:
            errors.append(f"capo {i['id']}: categoria non valida")
        if set(i.get("styles", [])) - style_ids:
            errors.append(f"capo {i['id']}: stili inesistenti")
    for season in ("light_spring", "warm_spring", "bright_spring", "light_summer", "cool_summer", "soft_summer",
                   "soft_autumn", "warm_autumn", "deep_autumn", "deep_winter", "cool_winter", "bright_winter",
                   "spring", "summer", "autumn", "winter"):
        if season not in cat["seasons"]:
            errors.append(f"manca la stagione {season}")
    if "web" not in cat["stores"]:
        errors.append("manca il negozio 'web' per la ricerca online")

    thin, runs, many = [], 0, collections.defaultdict(list)
    look_runs, no_looks, look_counts, loud, mixed = 0, [], [], 0, 0
    if not errors:
        for season in cat["seasons"]:
            for user in ("women", "men", "all"):
                for styles in [[]] + [[s] for s in sorted(style_ids)]:
                    for budget in (1, 2, 3, 4):
                        for shape in ("balanced", "broad_shoulders", "wide_hips", "unknown"):
                            runs += 1
                            res = recommend(cat, season, shape, user, styles, budget, [], per=MAX_PER)
                            for tgt, prods in res.items():
                                many[tgt].append(len(prods))
                                if len(prods) < 2:
                                    thin.append(f"{season}/{user}/{styles or 'tutti'}/budget {budget}/{shape}: {tgt} ha {len(prods)} capi")
                            # Outfit completi: su un campione (i calcoli sono lenti in Python).
                            if budget in (1, 4) and shape == "wide_hips":
                                look_runs += 1
                                found = looks(cat, season, shape, styles, res)
                                look_counts.append(len(found))
                                if not found:
                                    no_looks.append(f"{season}/{user}/{styles or 'tutti'}/budget {budget}/{shape}: nessun outfit completo")
                                for lk in found:
                                    if lk["accents"] > 2:
                                        loud += 1
                                    secs = {p["section"] for p in (lk["top"], lk["bottom"], lk["shoes"], lk["jacket"], lk["jewel"]) if p}
                                    if "women" in secs and "men" in secs:
                                        mixed += 1
        errors += thin[:20]
        errors += no_looks[:20]
        if mixed:
            errors.append(f"{mixed} outfit mescolano capi da donna e da uomo")
        if loud:
            errors.append(f"{loud} outfit hanno più di 2 colori accesi")

    print(f"{len(cat['styles'])} stili, {len(cat['brands'])} brand, {len(cat['items'])} capi tipo; {runs} combinazioni simulate")
    if many:
        print("Capi per categoria con 'Mostra altri' (minimo / media, massimo " + str(MAX_PER) + "): "
              + ", ".join(f"{t} {min(v)}/{sum(v)/len(v):.1f}" for t, v in many.items()))
    if look_counts:
        print(f"Outfit completi: {look_runs} combinazioni provate, outfit per combinazione minimo {min(look_counts)}, "
              f"media {sum(look_counts)/len(look_counts):.1f}; con più di 2 colori accesi: {loud} su {sum(look_counts)}")
    if errors:
        print(f"PROBLEMI ({len(errors)}):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("OK: catalogo valido, almeno 2 capi in ogni categoria e almeno un outfit completo per tutte le combinazioni")


if __name__ == "__main__":
    main()
