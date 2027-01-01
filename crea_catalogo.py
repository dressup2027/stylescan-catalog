"""Genera catalog.json: stili, brand, capi tipo e palette delle stagioni.

Per aggiornare il catalogo (nuove tendenze, nuovi brand) modifica le liste qui sotto ed esegui:
    python3 crea_catalogo.py                 # scrive accanto al progetto o nella cartella corrente
    python3 crea_catalogo.py percorso.json   # scrive dove indicato
Poi controlla il risultato con:  python3 verifica_catalogo.py percorso.json
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
APP_CATALOG = HERE.parent / "DressUp" / "Resources" / "catalog.json"
if len(sys.argv) > 1:
    OUT = pathlib.Path(sys.argv[1]).resolve()
elif APP_CATALOG.parent.exists():
    OUT = APP_CATALOG          # dentro il progetto Xcode
else:
    OUT = HERE / "catalog.json"  # nel repository del catalogo

UPDATED = "Gennaio 2027"

# ---------------------------------------------------------------- Stili
# hot = in tendenza ora (fonti: riviste di moda, Lyst Index, articoli sui trend di TikTok e Instagram)
STYLES = [
    ("casual", "Casual", "Basici comodi: jeans, t-shirt, felpe e sneakers.", None),
    ("streetwear", "Streetwear", "Felpe oversize, cargo, sneakers e brand che escono a drop.", "Spinto dai brand giovani come Corteiz e Nude Project"),
    ("old_money", "Old money", "Lusso discreto: cashmere, polo in maglia, camicie oxford, mocassini, niente loghi.", "Maglioni con zip, trecce e quadri: il classico torna con più carattere"),
    ("minimal", "Minimal", "Linee pulite, colori neutri, pochi capi essenziali ben fatti.", "Su TikTok l'effetto Carolyn Bessette Kennedy: anni '90 puliti, jeans dritti e pochi capi ben fatti"),
    ("athleisure", "Sportivo", "Tute, felpe tecniche e sneakers da running anche fuori dalla palestra.", None),
    ("gorpcore", "Gorpcore", "Capi da montagna in città: pile tecnici, giacche impermeabili, scarpe da trail.", "Il trekking vecchia scuola: su Pinterest le giacche gorpcore crescono del 175%"),
    ("preppy", "Preppy", "Stile college: cardigan, camicie oxford, giacche varsity, gonne a pieghe.", "Preppy da trekking per il 2027: polo rugby a righe +185% e gilet Fair Isle +225% su Pinterest"),
    ("indie", "Indie e Y2K", "Anni 2000 e 2010: vita bassa, giacche in pelle, strati, occhiali vistosi.", "Su TikTok spopola la nostalgia del 2016 e su Lyst le ricerche Y2K sono salite del 41% nel 2026"),
    ("boho", "Boho", "Frange, suede, ruches, gonne lunghe e toni caldi.", "Suede, frange e marrone al posto del nero: i trend dell'inverno 2026-27"),
    ("elegante", "Elegante", "Blazer strutturati, cappotti lunghi, gonne longuette, décolleté.", "Torna il punto vita: blazer sagomati, gonne a tubino e décolleté in vernice"),
    ("workwear", "Workwear", "Giacche da lavoro, pantaloni in tela, stivali robusti.", None),
    ("maximal", "Maximal", "Colori intensi, animalier, broccati, eco-pelliccia: più è meglio.", "Il 'più è meglio' degli anni 2010: stampe mescolate, animalier su animalier, collane vistose (+130% su Pinterest)"),
    ("coquette", "Romantico", "Fiocchi, pizzo, raso, ballerine e Mary Jane: femminile e delicato.", "Pizzo, trasparenze e gonne slip lunghe (+130% su Pinterest): il romantico entra nel 2027"),
    ("avantgarde", "Designer", "Volumi scultorei e forme sperimentali, da passerella.", None),
]

# ---------------------------------------------------------------- Brand
# tier: 1 fino a 50 €, 2 fino a 150 €, 3 fino a 500 €, 4 oltre (prezzo tipico di un capo, indicativo)
# cat: t maglie, j giacche, b pantaloni/gonne, s scarpe, g gioielli
# sez: w donna, m uomo, wm entrambi
CAT = {"t": "top", "j": "jacket", "b": "bottom", "s": "shoes", "g": "jewelry"}
SEZ = {"w": ["women"], "m": ["men"], "wm": ["women", "men"]}
BRANDS = [
    # nome, tier, stili, categorie, sezioni, negozio con ricerca propria, nicchia
    ("Zara", 1, "casual minimal elegante old_money boho maximal", "tjbsg", "wm", "Zara", False),
    ("H&M", 1, "casual minimal streetwear athleisure", "tjbsg", "wm", "H&M", False),
    ("Mango", 1, "minimal elegante old_money boho", "tjbsg", "wm", "Mango", False),
    ("Pull&Bear", 1, "streetwear casual indie", "tjbs", "wm", None, False),
    ("Bershka", 1, "indie streetwear casual", "tjbs", "wm", None, False),
    ("Stradivarius", 1, "casual boho", "tjbs", "w", None, False),
    ("Uniqlo", 1, "minimal casual athleisure", "tjb", "wm", None, False),
    ("Massimo Dutti", 2, "old_money elegante minimal", "tjbs", "wm", None, False),
    ("COS", 2, "minimal avantgarde", "tjbs", "wm", None, False),
    ("Arket", 2, "minimal casual", "tjbs", "wm", None, False),
    ("& Other Stories", 2, "boho elegante minimal", "tjbsg", "w", None, False),
    ("Levi's", 2, "casual workwear indie", "tjb", "wm", None, False),
    ("Dickies", 2, "workwear streetwear", "tjb", "wm", None, False),
    ("Nike", 2, "athleisure streetwear casual", "tjbs", "wm", None, False),
    ("Adidas", 2, "athleisure streetwear casual indie", "tjbs", "wm", None, False),
    ("New Balance", 2, "athleisure casual streetwear", "ts", "wm", None, False),
    ("Puma", 2, "athleisure streetwear indie", "tbs", "wm", None, False),
    ("Asics", 2, "athleisure gorpcore", "s", "wm", None, False),
    ("Onitsuka Tiger", 2, "indie casual", "s", "wm", None, False),
    ("Vans", 2, "streetwear casual indie", "ts", "wm", None, False),
    ("Converse", 2, "casual indie streetwear", "s", "wm", None, False),
    ("Veja", 2, "minimal casual", "s", "wm", None, False),
    ("Salomon", 2, "gorpcore athleisure", "js", "wm", None, False),
    ("The North Face", 2, "gorpcore streetwear", "tjb", "wm", None, False),
    ("Patagonia", 2, "gorpcore casual", "tjb", "wm", None, False),
    ("Columbia", 2, "gorpcore", "jb", "wm", None, False),
    ("Dr. Martens", 2, "indie workwear avantgarde", "s", "wm", None, False),
    ("Birkenstock", 2, "boho casual minimal", "s", "wm", None, False),
    ("Timberland", 2, "workwear streetwear", "js", "wm", None, False),
    ("UGG", 2, "casual boho", "s", "wm", None, False),
    ("Free People", 2, "boho", "tjb", "w", None, False),
    ("Sézane", 2, "old_money elegante boho", "tjbs", "w", None, False),
    ("Lacoste", 2, "preppy old_money athleisure", "tjbs", "wm", None, False),
    ("Tommy Hilfiger", 2, "preppy casual", "tjbs", "wm", None, False),
    ("Gant", 2, "preppy old_money", "tjb", "wm", None, False),
    ("Carhartt WIP", 2, "workwear streetwear", "tjb", "wm", None, False),
    ("Stüssy", 2, "streetwear", "tjb", "wm", None, False),
    ("Corteiz", 2, "streetwear", "tjb", "wm", None, True),
    ("Nude Project", 2, "streetwear preppy", "tjb", "wm", None, True),
    ("Rare Humans", 2, "streetwear", "tjb", "wm", None, True),
    ("Daily Paper", 2, "streetwear", "tjb", "wm", None, True),
    ("Fear of God Essentials", 2, "streetwear minimal", "tjb", "wm", None, False),
    ("Palace", 2, "streetwear", "tjb", "wm", None, False),
    ("Supreme", 2, "streetwear", "tjb", "wm", None, False),
    ("Pandora", 2, "casual boho", "g", "w", None, False),
    ("Swarovski", 2, "elegante maximal", "g", "w", None, False),
    ("Mejuri", 2, "minimal old_money", "g", "wm", None, False),
    ("PDPAOLA", 2, "minimal boho", "g", "w", None, True),
    ("Missoma", 2, "boho minimal", "g", "w", None, True),
    ("Vitaly", 2, "streetwear minimal", "g", "wm", None, True),
    ("Hatton Labs", 3, "streetwear", "g", "wm", None, True),
    ("Polo Ralph Lauren", 3, "old_money preppy casual", "tjbs", "wm", None, False),
    ("Brooks Brothers", 3, "old_money preppy elegante", "tjb", "wm", None, False),
    ("Diesel", 3, "indie streetwear", "tjbsg", "wm", None, False),
    ("Represent", 3, "streetwear", "tjb", "wm", None, True),
    ("Aimé Leon Dore", 3, "preppy streetwear old_money", "tjb", "m", None, True),
    ("Kith", 3, "streetwear preppy", "tjb", "wm", None, False),
    ("Sp5der", 3, "streetwear indie", "tb", "wm", None, True),
    ("Acne Studios", 3, "minimal avantgarde indie", "tjbsg", "wm", None, False),
    ("Ganni", 3, "boho maximal indie", "tjbs", "w", None, False),
    ("Sandro", 3, "elegante old_money", "tjbs", "wm", None, False),
    ("Maje", 3, "elegante boho", "tjbs", "w", None, False),
    ("A.P.C.", 3, "minimal preppy", "tjb", "wm", None, False),
    ("AMI Paris", 3, "minimal casual preppy", "tjb", "wm", None, False),
    ("Axel Arigato", 3, "minimal streetwear", "ts", "wm", None, False),
    ("Isabel Marant", 3, "boho", "tjbs", "wm", None, False),
    ("Our Legacy", 3, "minimal avantgarde", "tjb", "m", None, True),
    ("Stone Island", 3, "streetwear gorpcore", "tjb", "m", None, False),
    ("C.P. Company", 3, "gorpcore streetwear", "tjb", "m", None, False),
    ("Arc'teryx", 3, "gorpcore", "tjbs", "wm", None, False),
    ("Toteme", 3, "minimal old_money", "tjb", "w", None, False),
    ("Jacquemus", 3, "minimal boho", "tjbs", "wm", None, False),
    ("Golden Goose", 3, "casual streetwear", "s", "wm", None, False),
    ("Common Projects", 3, "minimal", "s", "wm", None, False),
    ("Church's", 3, "old_money elegante", "s", "wm", None, False),
    ("Tod's", 3, "old_money", "s", "wm", None, False),
    ("Repetto", 3, "elegante preppy", "s", "w", None, False),
    ("Vivienne Westwood", 3, "indie maximal", "g", "wm", None, False),
    ("Maria Black", 3, "minimal", "g", "wm", None, True),
    ("Panconesi", 3, "avantgarde maximal", "g", "wm", None, True),
    ("Moncler", 4, "gorpcore old_money", "tjbs", "wm", None, False),
    ("Canada Goose", 4, "gorpcore", "j", "wm", None, False),
    ("Max Mara", 4, "elegante old_money minimal", "tjb", "w", None, False),
    ("Brunello Cucinelli", 4, "old_money", "tjbs", "wm", None, False),
    ("Loro Piana", 4, "old_money minimal", "tjbs", "wm", None, False),
    ("The Row", 4, "minimal old_money", "tjbs", "wm", None, False),
    ("Khaite", 4, "minimal elegante", "tjbs", "w", None, False),
    ("Prada", 4, "elegante minimal avantgarde", "tjbs", "wm", None, False),
    ("Miu Miu", 4, "indie preppy", "tjbs", "w", None, False),
    ("Celine", 4, "old_money minimal indie", "tjbsg", "wm", None, False),
    ("Bottega Veneta", 4, "old_money minimal", "tjbsg", "wm", None, False),
    ("Saint Laurent", 4, "indie elegante", "tjbsg", "wm", None, False),
    ("Gucci", 4, "maximal elegante", "tjbsg", "wm", None, False),
    ("Balenciaga", 4, "avantgarde streetwear", "tjbs", "wm", None, False),
    ("Maison Margiela", 4, "avantgarde minimal", "tjbsg", "wm", None, False),
    ("Rick Owens", 4, "avantgarde", "tjbs", "wm", None, False),
    ("Jil Sander", 4, "minimal", "tjbs", "wm", None, False),
    ("Dries Van Noten", 4, "maximal avantgarde", "tjbs", "wm", None, False),
    ("Loewe", 4, "avantgarde maximal", "tjbs", "wm", None, False),
    ("Burberry", 4, "old_money elegante", "tjbs", "wm", None, False),
    ("Cartier", 4, "old_money elegante", "g", "wm", None, False),
    ("Tiffany & Co.", 4, "old_money elegante minimal", "g", "wm", None, False),
    ("Bulgari", 4, "elegante maximal", "g", "wm", None, False),
]

# Altri brand (dicembre 2026): lusso, scarpe da sera, streetwear, outdoor, contemporanei, gioielli.
BRANDS += [
    # Lusso e designer
    ("Palm Angels", 4, "streetwear indie", "tjbs", "wm", None, False),
    ("Off-White", 4, "streetwear avantgarde", "tjbs", "wm", None, False),
    ("Amiri", 4, "streetwear indie", "tjbs", "wm", None, False),
    ("Valentino", 4, "elegante maximal", "tjbsg", "wm", None, False),
    ("Versace", 4, "maximal elegante", "tjbsg", "wm", None, False),
    ("Dolce & Gabbana", 4, "maximal elegante", "tjbsg", "wm", None, False),
    ("Fendi", 4, "elegante maximal", "tjbsg", "wm", None, False),
    ("Dior", 4, "elegante old_money", "tjbsg", "wm", None, False),
    ("Louis Vuitton", 4, "elegante maximal", "tjbsg", "wm", None, False),
    ("Chanel", 4, "elegante old_money", "tjbsg", "w", None, False),
    ("Hermès", 4, "old_money elegante", "tjbsg", "wm", None, False),
    ("Givenchy", 4, "avantgarde streetwear", "tjbsg", "wm", None, False),
    ("Alexander McQueen", 4, "avantgarde elegante", "tjbs", "wm", None, False),
    ("Balmain", 4, "maximal elegante", "tjbs", "wm", None, False),
    ("Chloé", 4, "boho elegante", "tjbs", "w", None, False),
    ("Ferragamo", 4, "old_money elegante", "tjbs", "wm", None, False),
    ("Zegna", 4, "old_money elegante", "tjbs", "m", None, False),
    ("Tom Ford", 4, "elegante", "tjbsg", "wm", None, False),
    ("Giorgio Armani", 4, "elegante minimal", "tjbs", "wm", None, False),
    ("Stella McCartney", 4, "minimal elegante", "tjbs", "w", None, False),
    ("Marni", 4, "avantgarde maximal", "tjbs", "wm", None, False),
    ("Etro", 4, "boho maximal", "tjbs", "wm", None, False),
    ("Missoni", 4, "maximal boho", "tjb", "wm", None, False),
    ("Thom Browne", 4, "preppy avantgarde", "tjbs", "wm", None, False),
    ("Comme des Garçons", 4, "avantgarde", "tjbs", "wm", None, False),
    ("Yohji Yamamoto", 4, "avantgarde", "tjbs", "wm", None, True),
    ("Issey Miyake", 4, "avantgarde minimal", "tjb", "wm", None, False),
    ("Lemaire", 4, "minimal", "tjbs", "wm", None, True),
    ("Wales Bonner", 4, "preppy avantgarde", "tjb", "wm", None, True),
    ("Casablanca", 4, "maximal preppy", "tjbs", "wm", None, False),
    ("Rhude", 4, "streetwear", "tjb", "wm", None, False),
    ("Gallery Dept.", 4, "streetwear indie", "tjb", "wm", None, True),
    ("Chrome Hearts", 4, "streetwear indie", "tjg", "wm", None, True),
    ("Mugler", 4, "maximal elegante", "tjb", "w", None, False),
    ("Alaïa", 4, "elegante minimal", "tjbs", "w", None, False),
    ("Courrèges", 4, "avantgarde indie", "tjb", "w", None, False),
    ("Coperni", 4, "avantgarde", "tjb", "w", None, True),
    ("Kiton", 4, "old_money elegante", "tjb", "m", None, True),
    ("Lardini", 4, "elegante old_money", "tj", "m", None, False),
    ("Canali", 4, "elegante", "tjb", "m", None, False),
    ("Herno", 4, "old_money elegante", "j", "wm", None, False),
    ("Mackage", 4, "gorpcore elegante", "j", "wm", None, False),
    ("Martine Rose", 4, "avantgarde streetwear", "tjb", "m", None, True),
    ("Moschino", 3, "maximal indie", "tjbs", "wm", None, False),
    ("Emporio Armani", 3, "elegante minimal", "tjbs", "wm", None, False),
    ("BOSS", 3, "elegante minimal", "tjbs", "wm", None, False),
    ("Paul Smith", 3, "preppy maximal", "tjbs", "wm", None, False),
    ("Weekend Max Mara", 3, "elegante casual", "tjb", "w", None, False),
    ("Nanushka", 3, "boho minimal", "tjb", "w", None, False),
    ("Simone Rocha", 4, "coquette avantgarde", "tjbs", "w", None, False),
    ("Sandy Liang", 3, "coquette preppy", "tjbs", "w", None, True),
    # Scarpe da sera e di lusso
    ("Christian Louboutin", 4, "elegante maximal", "s", "wm", None, False),
    ("Jimmy Choo", 4, "elegante", "s", "w", None, False),
    ("Manolo Blahnik", 4, "elegante old_money", "s", "w", None, False),
    ("Roger Vivier", 4, "elegante old_money", "s", "w", None, False),
    ("Aquazzura", 4, "elegante boho", "s", "w", None, False),
    ("Gianvito Rossi", 4, "elegante minimal", "s", "w", None, False),
    ("René Caovilla", 4, "elegante maximal", "s", "w", None, False),
    ("Santoni", 4, "old_money elegante", "s", "wm", None, False),
    ("Hogan", 3, "casual elegante", "s", "wm", None, False),
    ("Autry", 3, "casual", "s", "wm", None, False),
    ("Premiata", 3, "casual", "s", "wm", None, False),
    ("P448", 3, "streetwear casual", "s", "wm", None, True),
    ("Philippe Model", 3, "casual", "s", "wm", None, False),
    ("Paraboot", 3, "workwear old_money", "s", "wm", None, True),
    ("Red Wing", 3, "workwear", "s", "wm", None, True),
    ("Coach", 3, "casual preppy", "s", "wm", None, False),
    # Moda italiana e contemporanea
    ("Michael Kors", 3, "elegante casual", "tjbsg", "wm", None, False),
    ("Pinko", 3, "elegante maximal", "tjbs", "w", None, False),
    ("Twinset", 3, "boho elegante", "tjbs", "w", None, False),
    ("Patrizia Pepe", 3, "elegante minimal", "tjbs", "w", None, False),
    ("Elisabetta Franchi", 3, "elegante maximal", "tjbs", "w", None, False),
    ("Falconeri", 3, "old_money minimal", "tjb", "wm", None, False),
    ("Luca Faloni", 3, "old_money minimal", "tjb", "wm", None, True),
    ("Suitsupply", 3, "elegante old_money", "tjbs", "wm", None, False),
    ("Fay", 3, "old_money preppy", "tj", "wm", None, False),
    ("Paul & Shark", 3, "old_money preppy", "tj", "m", None, False),
    ("Hackett", 3, "preppy old_money", "tjb", "m", None, False),
    ("Barbour", 3, "old_money workwear", "tj", "wm", None, False),
    ("Woolrich", 3, "gorpcore old_money", "tj", "wm", None, False),
    ("Peuterey", 3, "elegante gorpcore", "j", "wm", None, False),
    ("Colmar", 3, "gorpcore athleisure", "tj", "wm", None, False),
    ("Save The Duck", 3, "gorpcore minimal", "j", "wm", None, False),
    ("Ciesse Piumini", 3, "gorpcore", "j", "wm", None, False),
    ("Refrigiwear", 3, "gorpcore workwear", "j", "wm", None, False),
    ("The Kooples", 3, "indie elegante", "tjbs", "wm", None, False),
    ("Zadig & Voltaire", 3, "indie boho", "tjbs", "wm", None, False),
    ("Ba&sh", 3, "boho", "tjbs", "w", None, False),
    ("Self-Portrait", 3, "elegante maximal", "tjb", "w", None, False),
    ("Rotate", 3, "maximal elegante", "tjb", "w", None, False),
    ("Staud", 3, "minimal boho", "tjbs", "w", None, False),
    ("Anine Bing", 3, "minimal indie", "tjbs", "w", None, False),
    ("Reformation", 3, "boho elegante", "tjbs", "w", None, False),
    ("Frame", 3, "minimal casual", "tjb", "wm", None, False),
    ("Agolde", 3, "casual indie", "b", "wm", None, False),
    ("Rag & Bone", 3, "minimal casual", "tjbs", "wm", None, False),
    ("Theory", 3, "minimal elegante", "tjb", "wm", None, False),
    ("Norse Projects", 3, "minimal gorpcore", "tjb", "wm", None, True),
    ("Ader Error", 3, "streetwear avantgarde", "tjb", "wm", None, True),
    ("Sunspel", 3, "minimal old_money", "t", "wm", None, True),
    ("Drake's", 3, "old_money preppy", "tj", "m", None, True),
    ("Y-3", 3, "athleisure avantgarde", "tjbs", "wm", None, False),
    ("GCDS", 3, "streetwear maximal", "tjbs", "wm", None, False),
    ("MSGM", 3, "maximal streetwear", "tjbs", "wm", None, False),
    ("Marcelo Burlon County of Milan", 3, "streetwear", "tb", "wm", None, False),
    ("Heron Preston", 3, "streetwear", "tjb", "wm", None, False),
    ("A Bathing Ape", 3, "streetwear", "tjbs", "wm", None, False),
    ("Hellstar", 3, "streetwear", "tb", "wm", None, True),
    ("Cole Buxton", 3, "streetwear minimal", "tb", "m", None, True),
    ("Vision of Super", 3, "streetwear", "tjb", "wm", None, True),
    ("Satisfy", 3, "athleisure gorpcore", "tb", "wm", None, True),
    ("And Wander", 3, "gorpcore", "tjb", "wm", None, True),
    ("Snow Peak", 3, "gorpcore", "j", "wm", None, True),
    ("Mammut", 3, "gorpcore", "j", "wm", None, False),
    ("Rab", 3, "gorpcore", "j", "wm", None, True),
    # Accessibili e premium
    ("Calvin Klein", 2, "minimal casual", "tjbs", "wm", None, False),
    ("Guess", 2, "casual indie", "tjbsg", "wm", None, False),
    ("Liu Jo", 2, "elegante casual", "tjbsg", "w", None, False),
    ("Armani Exchange", 2, "casual", "tjbs", "wm", None, False),
    ("Boggi Milano", 2, "old_money elegante", "tjbs", "m", None, False),
    ("Antony Morato", 2, "casual elegante", "tjbs", "m", None, False),
    ("Replay", 2, "casual indie", "tjb", "wm", None, False),
    ("GAS", 2, "casual", "tjb", "wm", None, False),
    ("Pepe Jeans", 2, "casual", "tjb", "wm", None, False),
    ("Wrangler", 2, "workwear casual", "tjb", "wm", None, False),
    ("Lee", 2, "casual workwear", "tjb", "wm", None, False),
    ("Sisley", 2, "casual", "tjb", "wm", None, False),
    ("Scotch & Soda", 2, "casual preppy", "tjb", "wm", None, False),
    ("Superdry", 2, "casual athleisure", "tjb", "wm", None, False),
    ("Abercrombie & Fitch", 2, "casual preppy old_money", "tjb", "wm", None, False),
    ("J.Crew", 2, "preppy old_money", "tjb", "wm", None, False),
    ("Harmont & Blaine", 2, "preppy old_money", "tjb", "m", None, False),
    ("North Sails", 2, "preppy casual", "tj", "wm", None, False),
    ("La Martina", 2, "preppy", "tj", "wm", None, False),
    ("Fred Perry", 2, "preppy indie", "tjs", "wm", None, False),
    ("Ted Baker", 2, "elegante", "tjb", "wm", None, False),
    ("Urban Outfitters", 2, "indie boho", "tjb", "wm", None, False),
    ("Weekday", 2, "indie minimal streetwear", "tjb", "wm", None, False),
    ("Aritzia", 2, "minimal casual", "tjb", "w", None, False),
    ("Rouje", 2, "elegante boho", "tjbs", "w", None, True),
    ("Skims", 2, "minimal athleisure", "tb", "w", None, False),
    ("Alo Yoga", 2, "athleisure minimal", "tb", "wm", None, False),
    ("Lululemon", 2, "athleisure", "tb", "wm", None, False),
    ("Under Armour", 2, "athleisure", "tbs", "wm", None, False),
    ("Reebok", 2, "athleisure indie", "tbs", "wm", None, False),
    ("On", 2, "athleisure gorpcore", "ts", "wm", None, False),
    ("Hoka", 2, "athleisure gorpcore", "s", "wm", None, False),
    ("Saucony", 2, "athleisure indie", "s", "wm", None, False),
    ("Mizuno", 2, "athleisure", "s", "wm", None, False),
    ("Diadora", 2, "athleisure casual", "s", "wm", None, False),
    ("Karhu", 2, "athleisure", "s", "wm", None, True),
    ("Clarks", 2, "casual preppy", "s", "wm", None, False),
    ("Camper", 2, "casual avantgarde", "s", "wm", None, False),
    ("Sebago", 2, "preppy", "s", "wm", None, False),
    ("Steve Madden", 2, "indie casual", "s", "w", None, False),
    ("Buffalo", 2, "indie streetwear", "s", "w", None, False),
    ("NeroGiardini", 2, "casual elegante", "s", "wm", None, False),
    ("Geox", 2, "casual", "s", "wm", None, False),
    ("Jeffrey Campbell", 2, "indie", "s", "w", None, True),
    ("Chiara Ferragni", 2, "maximal indie", "tsg", "w", None, False),
    ("K-Way", 2, "gorpcore casual", "tj", "wm", None, False),
    ("Napapijri", 2, "gorpcore casual", "tj", "wm", None, False),
    ("Helly Hansen", 2, "gorpcore", "j", "wm", None, False),
    ("Fjällräven", 2, "gorpcore", "tjb", "wm", None, False),
    ("Obey", 2, "streetwear", "t", "wm", None, False),
    ("HUF", 2, "streetwear", "t", "wm", None, True),
    ("Trapstar", 2, "streetwear", "tjb", "wm", None, True),
    ("Broken Planet", 2, "streetwear", "tb", "wm", None, True),
    ("Jaded London", 2, "indie streetwear", "tb", "wm", None, False),
    ("Wasted Paris", 2, "streetwear indie", "tb", "wm", None, True),
    ("Dolly Noire", 2, "streetwear", "tjb", "wm", None, True),
    ("Iuter", 2, "streetwear", "tjb", "wm", None, True),
    ("Propaganda", 2, "streetwear", "tb", "wm", None, True),
    ("Octopus", 2, "streetwear", "tb", "wm", None, True),
    ("Disclaimer", 2, "streetwear", "tb", "wm", None, True),
    ("Phobia Archive", 2, "streetwear", "tb", "wm", None, True),
    # Fast fashion e basici
    ("OVS", 1, "casual", "tjbs", "wm", None, False),
    ("United Colors of Benetton", 1, "casual preppy", "tjb", "wm", None, False),
    ("Motivi", 1, "casual elegante", "tjb", "w", None, False),
    ("Jack & Jones", 1, "casual streetwear", "tjb", "m", None, False),
    ("Only", 1, "casual", "tjb", "w", None, False),
    ("Vero Moda", 1, "casual elegante", "tjb", "w", None, False),
    ("Reserved", 1, "casual", "tjbs", "wm", None, False),
    ("Shein", 1, "casual indie streetwear", "tjbsg", "wm", None, False),
    ("ASOS DESIGN", 1, "streetwear casual", "tjbs", "wm", None, False),
    ("Boohoo", 1, "casual indie", "tjbs", "w", None, False),
    ("PrettyLittleThing", 1, "indie maximal", "tjbs", "w", None, False),
    ("Monki", 1, "indie", "tjb", "w", None, False),
    ("Hollister", 1, "casual", "tjb", "wm", None, False),
    ("U.S. Polo Assn.", 1, "preppy casual", "tjbs", "wm", None, False),
    ("Champion", 1, "athleisure streetwear", "tb", "wm", None, False),
    ("Fila", 1, "athleisure indie", "tbs", "wm", None, False),
    ("Kappa", 1, "athleisure streetwear", "tb", "wm", None, False),
    ("Ellesse", 1, "athleisure", "tb", "wm", None, False),
    ("Gymshark", 1, "athleisure", "tb", "wm", None, False),
    ("CMP", 1, "gorpcore athleisure", "j", "wm", None, False),
    ("Superga", 1, "casual", "s", "wm", None, False),
    ("Crocs", 1, "casual", "s", "wm", None, False),
    # Gioielli
    ("Van Cleef & Arpels", 4, "old_money elegante", "g", "w", None, False),
    ("Pomellato", 4, "elegante", "g", "w", None, False),
    ("Messika", 4, "elegante", "g", "w", None, False),
    ("Chopard", 4, "elegante", "g", "wm", None, False),
    ("Damiani", 4, "elegante", "g", "wm", None, False),
    ("Crivelli", 4, "elegante", "g", "w", None, False),
    ("Sophie Buhai", 4, "minimal", "g", "w", None, True),
    ("DoDo", 3, "casual boho", "g", "wm", None, False),
    ("Laura Lombardi", 3, "minimal", "g", "w", None, True),
    ("Alighieri", 3, "boho avantgarde", "g", "w", None, True),
    ("APM Monaco", 2, "elegante maximal", "g", "w", None, False),
    ("Thomas Sabo", 2, "indie boho", "g", "wm", None, False),
    ("Monica Vinader", 2, "minimal", "g", "w", None, False),
    ("Ana Luisa", 2, "minimal", "g", "w", None, True),
    ("Vanessa Baroni", 2, "maximal", "g", "w", None, True),
    ("Bluespirit", 2, "casual elegante", "g", "wm", None, False),
    ("Bronzallure", 2, "elegante", "g", "w", None, False),
    ("Rebecca", 2, "boho", "g", "w", None, False),
    ("Valentina Ferragni Studio", 2, "minimal", "g", "w", None, True),
    ("Stroili", 1, "casual", "g", "wm", None, False),
    ("Brosway", 1, "casual", "g", "wm", None, False),
    ("Morellato", 1, "casual", "g", "wm", None, False),
    ("Ottaviani", 1, "boho", "g", "w", None, False),
    ("Marlù", 1, "boho", "g", "w", None, False),
    ("Kidult", 1, "casual", "g", "wm", None, False),
]

# Altri nomi con cui gli utenti cercano un brand.
ALIASES = {
    "Saint Laurent": ["YSL", "Yves Saint Laurent"],
    "Christian Louboutin": ["Louboutin"],
    "Dolce & Gabbana": ["D&G", "Dolce e Gabbana"],
    "Louis Vuitton": ["LV"],
    "Calvin Klein": ["CK"],
    "The North Face": ["TNF", "North Face"],
    "Polo Ralph Lauren": ["Ralph Lauren", "RL"],
    "A Bathing Ape": ["BAPE"],
    "Comme des Garçons": ["CDG"],
    "Fear of God Essentials": ["Essentials", "Fear of God"],
    "BOSS": ["Hugo Boss", "Hugo"],
    "Maison Margiela": ["Margiela", "MM6"],
    "Abercrombie & Fitch": ["Abercrombie", "A&F"],
    "Marcelo Burlon County of Milan": ["Marcelo Burlon"],
    "United Colors of Benetton": ["Benetton"],
    "Carhartt WIP": ["Carhartt"],
    "Valentino": ["Valentino Garavani"],
    "ASOS DESIGN": ["ASOS"],
    "PrettyLittleThing": ["PLT"],
    "Tiffany & Co.": ["Tiffany"],
    "Van Cleef & Arpels": ["Van Cleef", "VCA"],
    "Boggi Milano": ["Boggi"],
    "Ferragamo": ["Salvatore Ferragamo"],
    "Alexander McQueen": ["McQueen"],
    "Emporio Armani": ["EA7"],
    "Giorgio Armani": ["Armani"],
    "Dr. Martens": ["Doc Martens", "Dr Martens"],
    "Onitsuka Tiger": ["Onitsuka"],
    "Off-White": ["Off White"],
    "Stüssy": ["Stussy"],
    "Golden Goose": ["GGDB"],
}

# ---------------------------------------------------------------- Capi tipo
# colors: None = nei colori della palette dell'utente; altrimenti colori fissi (nome, hex)
DENIM = [("denim scuro", "#1F2A44"), ("denim medio", "#4A6FA5")]
NEUTRI_SCARPE = [("bianco", "#F4F4F0"), ("panna", "#EFE8DA"), ("nero", "#1C1C1C")]
PELLE = [("nero", "#1C1C1C"), ("marrone", "#6B4226"), ("bordeaux", "#5E1F2D")]
STIVALI = [("nero", "#1C1C1C"), ("marrone", "#6B4226"), ("camoscio", "#A67B5B")]
ALL = ["balanced", "broad_shoulders", "wide_hips"]
BAL_WH = ["balanced", "wide_hips"]
BAL_BS = ["balanced", "broad_shoulders"]
# id, target, sezione, nome, stili, fits, colori, in tendenza
ITEMS = [
    # Maglie
    ("t_tee", "top", "unisex", "T-shirt in cotone", "casual minimal streetwear", ALL, None, False),
    ("t_tee_boxy", "top", "unisex", "T-shirt boxy con grafica", "streetwear indie", BAL_WH, None, False),
    ("t_hoodie", "top", "unisex", "Felpa oversize con cappuccio", "streetwear casual athleisure", BAL_WH, None, False),
    ("t_sweat", "top", "unisex", "Felpa girocollo", "casual preppy athleisure", ALL, None, False),
    ("t_cashmere", "top", "unisex", "Maglione girocollo in cashmere", "old_money minimal elegante", ALL, None, False),
    ("t_vneck", "top", "unisex", "Maglione con scollo a V", "old_money preppy minimal", BAL_BS, None, False),
    ("t_knit_polo", "top", "unisex", "Polo in maglia", "old_money preppy", BAL_WH, None, False),
    ("t_oxford", "top", "unisex", "Camicia oxford", "preppy old_money casual", ALL, None, False),
    ("t_poplin", "top", "unisex", "Camicia in popeline", "elegante minimal old_money", BAL_WH, None, False),
    ("t_turtleneck", "top", "unisex", "Dolcevita in lana", "minimal elegante old_money", BAL_WH, None, True),
    ("t_cardigan", "top", "unisex", "Cardigan in maglia", "preppy boho old_money coquette", BAL_WH, None, False),
    ("t_fleece", "top", "unisex", "Pile tecnico con zip", "gorpcore athleisure", ALL, None, False),
    ("t_track", "top", "unisex", "Track top con zip", "athleisure streetwear indie", BAL_WH, None, False),
    ("t_rugby", "top", "unisex", "Polo rugby a maniche lunghe", "preppy streetwear", BAL_WH, None, True),
    ("t_football", "top", "unisex", "Maglia da calcio vintage", "streetwear indie", ALL, None, False),
    ("t_flannel", "top", "unisex", "Camicia in flanella a quadri", "workwear indie casual", ALL, None, True),
    ("t_work_shirt", "top", "unisex", "Camicia in tela da lavoro", "workwear casual", ALL, None, False),
    ("t_avant_knit", "top", "unisex", "Maglione oversize destrutturato", "avantgarde minimal", BAL_WH, None, False),
    ("t_layered", "top", "women", "Top a strati in jersey", "indie casual", BAL_WH, None, True),
    ("t_ruffle", "top", "women", "Blusa con ruches", "boho elegante coquette", BAL_WH, None, True),
    ("t_lace", "top", "women", "Blusa in pizzo", "boho elegante maximal coquette", BAL_WH, None, True),
    ("t_brocade", "top", "unisex", "Top in jacquard o broccato", "maximal elegante", BAL_WH, None, True),
    ("t_animal", "top", "unisex", "Maglia con stampa animalier", "maximal indie", BAL_WH, [("maculato", "#8B5A2B"), ("stampa cerbiatto", "#9C6B43")], True),
    # Giacche
    ("j_maxi_coat", "jacket", "unisex", "Cappotto lungo in lana", "elegante old_money minimal", ALL, None, True),
    ("j_trench", "jacket", "unisex", "Trench oversize con cintura", "old_money minimal elegante", ALL, None, True),
    ("j_blazer", "jacket", "unisex", "Blazer strutturato", "elegante old_money minimal", BAL_WH, None, False),
    ("j_check_blazer", "jacket", "unisex", "Blazer oversize a quadri", "preppy old_money maximal", BAL_WH, None, True),
    ("j_puffer", "jacket", "unisex", "Piumino", "gorpcore casual streetwear", ALL, None, False),
    ("j_shell", "jacket", "unisex", "Giacca impermeabile tecnica", "gorpcore athleisure", ALL, None, True),
    ("j_leather", "jacket", "unisex", "Chiodo in pelle spazzolata", "indie casual avantgarde", BAL_WH, PELLE, True),
    ("j_suede", "jacket", "unisex", "Giacca in suede con frange", "boho", ALL, [("caramello", "#B5713A"), ("cioccolato", "#4A2C21")], True),
    ("j_work", "jacket", "unisex", "Giacca da lavoro in tela", "workwear streetwear", ALL, None, False),
    ("j_denim", "jacket", "unisex", "Giacca di jeans", "casual indie workwear", BAL_WH, DENIM, False),
    ("j_varsity", "jacket", "unisex", "Giacca varsity", "preppy streetwear", BAL_WH, None, True),
    ("j_bomber", "jacket", "unisex", "Bomber", "streetwear casual", BAL_WH, None, False),
    ("j_quilted", "jacket", "unisex", "Giacca trapuntata", "old_money casual", ALL, None, False),
    ("j_faux_fur", "jacket", "women", "Cappotto in eco-pelliccia", "maximal indie", BAL_WH, None, True),
    ("j_military", "jacket", "unisex", "Giacca militare con alamari", "maximal indie", BAL_WH, None, True),
    ("j_corduroy", "jacket", "unisex", "Giacca in velluto a coste", "boho preppy workwear casual", ALL, None, True),
    ("j_knit_coat", "jacket", "unisex", "Cappotto in maglia", "boho minimal coquette", ALL, None, False),
    ("j_sculpt", "jacket", "unisex", "Cappotto dalle forme scultoree", "avantgarde", ALL, None, False),
    # Pantaloni e gonne
    ("b_straight", "bottom", "unisex", "Jeans dritti", "casual minimal old_money", ALL, DENIM, True),
    ("b_baggy", "bottom", "unisex", "Jeans baggy", "streetwear indie", BAL_BS, DENIM, False),
    ("b_lowrise", "bottom", "women", "Jeans a vita bassa", "indie", BAL_BS, DENIM, True),
    ("b_tailored", "bottom", "unisex", "Pantaloni sartoriali", "elegante old_money minimal", ALL, None, False),
    ("b_wide", "bottom", "unisex", "Pantaloni ampi a vita alta", "elegante minimal boho", ALL, None, True),
    ("b_chino", "bottom", "unisex", "Chino", "preppy old_money casual", ALL, None, False),
    ("b_cargo", "bottom", "unisex", "Pantaloni cargo", "streetwear gorpcore workwear", BAL_BS, None, False),
    ("b_carpenter", "bottom", "unisex", "Pantaloni carpenter in tela", "workwear streetwear", BAL_BS, None, False),
    ("b_sweatpants", "bottom", "unisex", "Pantaloni della tuta", "athleisure streetwear casual", BAL_BS, None, False),
    ("b_trek", "bottom", "unisex", "Pantaloni tecnici da trekking", "gorpcore athleisure", ALL, None, False),
    ("b_leather", "bottom", "unisex", "Pantaloni in pelle", "indie maximal avantgarde", BAL_BS, PELLE, True),
    ("b_avant", "bottom", "unisex", "Pantaloni ampi destrutturati", "avantgarde", ALL, None, False),
    ("b_corduroy", "bottom", "unisex", "Pantaloni in velluto a coste", "maximal boho preppy", BAL_BS, None, True),
    ("b_check", "bottom", "unisex", "Pantaloni Principe di Galles", "preppy maximal indie", BAL_BS, None, True),
    ("b_midi", "bottom", "women", "Gonna longuette", "elegante minimal old_money", BAL_BS, None, True),
    ("b_pleated", "bottom", "women", "Gonna a pieghe", "preppy coquette", BAL_BS, None, False),
    ("b_maxi_ruffle", "bottom", "women", "Gonna lunga con ruches", "boho coquette", ALL, None, True),
    ("b_mini", "bottom", "women", "Minigonna", "indie maximal coquette", BAL_BS, None, False),
    ("b_culottes", "bottom", "women", "Culottes", "minimal elegante", BAL_BS, None, True),
    ("b_bloomers", "bottom", "women", "Pantaloni bloomer in cotone", "boho", ALL, None, True),
    # Scarpe
    ("s_leather_sneakers", "shoes", "unisex", "Sneakers basse in pelle", "minimal casual old_money preppy", [], NEUTRI_SCARPE, False),
    ("s_retro_runner", "shoes", "unisex", "Sneakers retro da running", "athleisure streetwear casual indie", [], None, True),
    ("s_skate", "shoes", "unisex", "Sneakers da skate in tela", "streetwear casual indie", [], None, True),
    ("s_chunky", "shoes", "unisex", "Sneakers chunky", "streetwear indie avantgarde", [], NEUTRI_SCARPE, False),
    ("s_trail", "shoes", "unisex", "Scarpe da trail running", "gorpcore athleisure", [], None, False),
    ("s_loafers", "shoes", "unisex", "Mocassini in pelle", "old_money preppy elegante", [], PELLE, True),
    ("s_chelsea", "shoes", "unisex", "Stivaletti chelsea", "minimal old_money casual indie workwear", [], STIVALI, False),
    ("s_combat", "shoes", "unisex", "Anfibi", "indie workwear avantgarde", [], [("nero", "#1C1C1C")], False),
    ("s_work_boots", "shoes", "unisex", "Stivali da lavoro", "workwear streetwear", [], [("grano", "#C68E3F"), ("marrone", "#6B4226")], False),
    ("s_derby", "shoes", "unisex", "Scarpe derby", "elegante old_money", [], PELLE, True),
    ("s_suede_boots", "shoes", "unisex", "Stivaletti in suede", "boho", [], [("caramello", "#B5713A"), ("cioccolato", "#4A2C21")], True),
    ("s_avant", "shoes", "unisex", "Scarpe dal design sperimentale", "avantgarde", [], [("nero", "#1C1C1C"), ("panna", "#EFE8DA")], False),
    ("s_suede_shoes", "shoes", "unisex", "Mocassini in camoscio", "boho casual preppy old_money", [], None, True),
    ("s_knee_boots", "shoes", "women", "Stivali al ginocchio", "elegante boho maximal", [], PELLE, True),
    ("s_ballet", "shoes", "women", "Ballerine", "old_money preppy minimal coquette", [], None, True),
    ("s_pumps", "shoes", "women", "Décolleté", "elegante", [], None, True),
    ("s_wedge", "shoes", "women", "Scarpe con zeppa", "indie maximal", [], None, True),
    # Gioielli (colore = metallo adatto al sottotono)
    ("g_hoops", "jewelry", "women", "Orecchini a cerchio", "casual boho minimal elegante indie maximal", [], None, False),
    ("g_chain", "jewelry", "unisex", "Collana a catena", "streetwear minimal indie casual", [], None, False),
    ("g_pendant", "jewelry", "unisex", "Collana con pendente", "minimal old_money boho", [], None, False),
    ("g_cuff", "jewelry", "unisex", "Bracciale rigido", "minimal elegante avantgarde casual", [], None, False),
    ("g_signet", "jewelry", "unisex", "Anello con sigillo", "old_money preppy streetwear workwear", [], None, False),
    ("g_pearl_studs", "jewelry", "women", "Orecchini con perla", "old_money elegante preppy coquette", [], None, False),
    ("g_pearl_necklace", "jewelry", "unisex", "Collana di perle", "preppy indie elegante coquette", [], None, True),
    ("g_tennis", "jewelry", "women", "Bracciale tennis", "elegante maximal old_money", [], None, False),
    ("g_stack", "jewelry", "unisex", "Anelli da sovrapporre", "boho minimal maximal casual", [], None, False),
    ("g_chunky", "jewelry", "unisex", "Collana a catena grossa", "streetwear maximal avantgarde", [], None, True),
]

# ---------------------------------------------------------------- Stagioni (palette)
# 12 stagioni (le chiavi spring/summer/autumn/winter restano per le versioni precedenti dell'app)
SEASONS = {
    "light_spring": {
        "name": "Primavera chiara",
        "summary": "Toni caldi, chiari e luminosi: delicati ma vivi.",
        "best": [
            {
                "name": "Pesca",
                "hex": "#FFB88C"
            },
            {
                "name": "Corallo chiaro",
                "hex": "#FF9A8A"
            },
            {
                "name": "Giallo burro",
                "hex": "#F6E3A1"
            },
            {
                "name": "Verde menta",
                "hex": "#A8D5A2"
            },
            {
                "name": "Turchese chiaro",
                "hex": "#7FD1C7"
            },
            {
                "name": "Avorio",
                "hex": "#FFF4DE"
            },
            {
                "name": "Cammello chiaro",
                "hex": "#D9B68C"
            },
            {
                "name": "Azzurro acqua",
                "hex": "#9FD3E6"
            }
        ],
        "avoid": [
            {
                "name": "Nero pieno",
                "hex": "#000000"
            },
            {
                "name": "Bordeaux scuro",
                "hex": "#4A1626"
            },
            {
                "name": "Antracite",
                "hex": "#3A3F4A"
            }
        ],
        "metals": [
            "gold",
            "rose"
        ]
    },
    "warm_spring": {
        "name": "Primavera calda",
        "summary": "Toni caldi e solari, dorati e freschi.",
        "best": [
            {
                "name": "Corallo",
                "hex": "#FF7F50"
            },
            {
                "name": "Arancio pesca",
                "hex": "#FF9966"
            },
            {
                "name": "Giallo dorato",
                "hex": "#F2B33D"
            },
            {
                "name": "Verde mela",
                "hex": "#8DB255"
            },
            {
                "name": "Turchese",
                "hex": "#3FB8AF"
            },
            {
                "name": "Cammello",
                "hex": "#C19A6B"
            },
            {
                "name": "Crema",
                "hex": "#F3E9D2"
            },
            {
                "name": "Marrone dorato",
                "hex": "#A0703A"
            }
        ],
        "avoid": [
            {
                "name": "Nero pieno",
                "hex": "#000000"
            },
            {
                "name": "Grigio freddo",
                "hex": "#8A93A0"
            },
            {
                "name": "Fucsia",
                "hex": "#D0126E"
            }
        ],
        "metals": [
            "gold"
        ]
    },
    "bright_spring": {
        "name": "Primavera brillante",
        "summary": "Colori caldi e accesi, con contrasti netti.",
        "best": [
            {
                "name": "Rosso papavero",
                "hex": "#E8412C"
            },
            {
                "name": "Corallo acceso",
                "hex": "#FF5A5F"
            },
            {
                "name": "Turchese brillante",
                "hex": "#00B3A6"
            },
            {
                "name": "Verde prato",
                "hex": "#1FA35C"
            },
            {
                "name": "Blu reale",
                "hex": "#2D5DD7"
            },
            {
                "name": "Giallo limone",
                "hex": "#F7D417"
            },
            {
                "name": "Bianco avorio",
                "hex": "#FFF8E7"
            },
            {
                "name": "Blu notte",
                "hex": "#1F2E5A"
            }
        ],
        "avoid": [
            {
                "name": "Beige spento",
                "hex": "#C9BBA6"
            },
            {
                "name": "Grigio polvere",
                "hex": "#A7A29A"
            },
            {
                "name": "Marrone opaco",
                "hex": "#6B5B4B"
            }
        ],
        "metals": [
            "gold",
            "rose"
        ]
    },
    "light_summer": {
        "name": "Estate chiara",
        "summary": "Toni freddi, chiari e delicati, come i pastelli.",
        "best": [
            {
                "name": "Azzurro polvere",
                "hex": "#A7C7E7"
            },
            {
                "name": "Lavanda",
                "hex": "#C3B1E1"
            },
            {
                "name": "Rosa confetto",
                "hex": "#F4C2C2"
            },
            {
                "name": "Salvia chiaro",
                "hex": "#B7CDB5"
            },
            {
                "name": "Grigio perla",
                "hex": "#C9CED6"
            },
            {
                "name": "Pervinca",
                "hex": "#8FA3D9"
            },
            {
                "name": "Bianco morbido",
                "hex": "#F6F4F0"
            },
            {
                "name": "Malva chiaro",
                "hex": "#C9A7B9"
            }
        ],
        "avoid": [
            {
                "name": "Arancio",
                "hex": "#FF7A00"
            },
            {
                "name": "Nero pieno",
                "hex": "#000000"
            },
            {
                "name": "Cioccolato",
                "hex": "#4A2C21"
            }
        ],
        "metals": [
            "silver",
            "rose"
        ]
    },
    "cool_summer": {
        "name": "Estate fredda",
        "summary": "Toni freddi e rinfrescanti, di media intensità.",
        "best": [
            {
                "name": "Fiordaliso",
                "hex": "#6F8FD6"
            },
            {
                "name": "Rosa fragola",
                "hex": "#D36B8C"
            },
            {
                "name": "Blu acciaio",
                "hex": "#4F6D8F"
            },
            {
                "name": "Grigio ardesia",
                "hex": "#6E7B8B"
            },
            {
                "name": "Prugna",
                "hex": "#7A4E7E"
            },
            {
                "name": "Verde acqua",
                "hex": "#5FA8A0"
            },
            {
                "name": "Lavanda",
                "hex": "#A99BD1"
            },
            {
                "name": "Blu navy morbido",
                "hex": "#2E3F5E"
            }
        ],
        "avoid": [
            {
                "name": "Arancio",
                "hex": "#FF7A00"
            },
            {
                "name": "Senape",
                "hex": "#C9A227"
            },
            {
                "name": "Cammello",
                "hex": "#C19A6B"
            }
        ],
        "metals": [
            "silver"
        ]
    },
    "soft_summer": {
        "name": "Estate morbida",
        "summary": "Toni freddi e polverosi, sfumati e armoniosi.",
        "best": [
            {
                "name": "Rosa antico",
                "hex": "#C48793"
            },
            {
                "name": "Lavanda polvere",
                "hex": "#ADA3C6"
            },
            {
                "name": "Azzurro polvere",
                "hex": "#8FB4D6"
            },
            {
                "name": "Grigio perla",
                "hex": "#B9BFC9"
            },
            {
                "name": "Salvia",
                "hex": "#8FA58F"
            },
            {
                "name": "Blu morbido",
                "hex": "#3E5577"
            },
            {
                "name": "Malva",
                "hex": "#9E7B8F"
            },
            {
                "name": "Taupe freddo",
                "hex": "#8B8580"
            }
        ],
        "avoid": [
            {
                "name": "Arancio",
                "hex": "#FF7A00"
            },
            {
                "name": "Senape",
                "hex": "#C9A227"
            },
            {
                "name": "Ruggine",
                "hex": "#A4532F"
            }
        ],
        "metals": [
            "silver",
            "rose"
        ]
    },
    "soft_autumn": {
        "name": "Autunno morbido",
        "summary": "Toni caldi e attenuati, naturali e sfumati.",
        "best": [
            {
                "name": "Cammello",
                "hex": "#C19A6B"
            },
            {
                "name": "Oliva",
                "hex": "#6B7A4B"
            },
            {
                "name": "Salvia calda",
                "hex": "#9CA77E"
            },
            {
                "name": "Crema",
                "hex": "#EFE6D6"
            },
            {
                "name": "Petrolio morbido",
                "hex": "#4E6E70"
            },
            {
                "name": "Terracotta tenue",
                "hex": "#B9785E"
            },
            {
                "name": "Rosa cipria",
                "hex": "#C99A8C"
            },
            {
                "name": "Caffellatte",
                "hex": "#8B6B4E"
            }
        ],
        "avoid": [
            {
                "name": "Fucsia",
                "hex": "#E0187E"
            },
            {
                "name": "Azzurro ghiaccio",
                "hex": "#BFE3F2"
            },
            {
                "name": "Nero pieno",
                "hex": "#000000"
            }
        ],
        "metals": [
            "gold"
        ]
    },
    "warm_autumn": {
        "name": "Autunno caldo",
        "summary": "Toni caldi e ricchi, speziati e terrosi.",
        "best": [
            {
                "name": "Ruggine",
                "hex": "#A4532F"
            },
            {
                "name": "Senape",
                "hex": "#C9A227"
            },
            {
                "name": "Oliva",
                "hex": "#6B7A4B"
            },
            {
                "name": "Cammello",
                "hex": "#C19A6B"
            },
            {
                "name": "Zucca",
                "hex": "#D9772B"
            },
            {
                "name": "Verde muschio",
                "hex": "#5B6B2F"
            },
            {
                "name": "Cioccolato",
                "hex": "#5A3A22"
            },
            {
                "name": "Crema calda",
                "hex": "#F0E2C4"
            }
        ],
        "avoid": [
            {
                "name": "Fucsia",
                "hex": "#E0187E"
            },
            {
                "name": "Azzurro ghiaccio",
                "hex": "#BFE3F2"
            },
            {
                "name": "Grigio freddo",
                "hex": "#8A93A0"
            }
        ],
        "metals": [
            "gold"
        ]
    },
    "deep_autumn": {
        "name": "Autunno profondo",
        "summary": "Toni caldi e scuri, intensi e avvolgenti.",
        "best": [
            {
                "name": "Bordeaux",
                "hex": "#6D2E3B"
            },
            {
                "name": "Verde bosco",
                "hex": "#2F4A35"
            },
            {
                "name": "Cioccolato",
                "hex": "#4A2C21"
            },
            {
                "name": "Petrolio",
                "hex": "#2F5560"
            },
            {
                "name": "Ruggine",
                "hex": "#A4532F"
            },
            {
                "name": "Senape scuro",
                "hex": "#B08A2E"
            },
            {
                "name": "Melanzana",
                "hex": "#5A2E4A"
            },
            {
                "name": "Crema",
                "hex": "#EFE6D6"
            }
        ],
        "avoid": [
            {
                "name": "Rosa confetto",
                "hex": "#F4C2C2"
            },
            {
                "name": "Azzurro polvere",
                "hex": "#A7C7E7"
            },
            {
                "name": "Grigio chiaro",
                "hex": "#C9CED6"
            }
        ],
        "metals": [
            "gold"
        ]
    },
    "deep_winter": {
        "name": "Inverno profondo",
        "summary": "Toni freddi e scuri, con contrasti decisi.",
        "best": [
            {
                "name": "Nero",
                "hex": "#0A0A0A"
            },
            {
                "name": "Bianco ottico",
                "hex": "#FFFFFF"
            },
            {
                "name": "Bordeaux freddo",
                "hex": "#6A1B3A"
            },
            {
                "name": "Verde smeraldo",
                "hex": "#0B7A57"
            },
            {
                "name": "Blu notte",
                "hex": "#1B2A5C"
            },
            {
                "name": "Prugna",
                "hex": "#5B2B5E"
            },
            {
                "name": "Rosso rubino",
                "hex": "#9B1B30"
            },
            {
                "name": "Antracite",
                "hex": "#3A3F4A"
            }
        ],
        "avoid": [
            {
                "name": "Beige",
                "hex": "#D9C3A0"
            },
            {
                "name": "Arancio spento",
                "hex": "#E08A3C"
            },
            {
                "name": "Pesca",
                "hex": "#FFB88C"
            }
        ],
        "metals": [
            "silver"
        ]
    },
    "cool_winter": {
        "name": "Inverno freddo",
        "summary": "Toni freddi e netti, gelidi e puliti.",
        "best": [
            {
                "name": "Blu elettrico",
                "hex": "#1F4FD8"
            },
            {
                "name": "Fucsia",
                "hex": "#D0126E"
            },
            {
                "name": "Bianco ottico",
                "hex": "#FFFFFF"
            },
            {
                "name": "Nero",
                "hex": "#0A0A0A"
            },
            {
                "name": "Grigio ghiaccio",
                "hex": "#DDE3EA"
            },
            {
                "name": "Viola freddo",
                "hex": "#5B3A8C"
            },
            {
                "name": "Verde smeraldo",
                "hex": "#0B7A57"
            },
            {
                "name": "Blu navy",
                "hex": "#1B2A5C"
            }
        ],
        "avoid": [
            {
                "name": "Beige",
                "hex": "#D9C3A0"
            },
            {
                "name": "Arancio spento",
                "hex": "#E08A3C"
            },
            {
                "name": "Cammello",
                "hex": "#C19A6B"
            }
        ],
        "metals": [
            "silver"
        ]
    },
    "bright_winter": {
        "name": "Inverno brillante",
        "summary": "Colori freddi e accesi, puri e luminosi.",
        "best": [
            {
                "name": "Fucsia",
                "hex": "#E0187E"
            },
            {
                "name": "Blu cobalto",
                "hex": "#0047AB"
            },
            {
                "name": "Verde smeraldo",
                "hex": "#009B77"
            },
            {
                "name": "Rosso ciliegia",
                "hex": "#D2042D"
            },
            {
                "name": "Bianco ottico",
                "hex": "#FFFFFF"
            },
            {
                "name": "Nero",
                "hex": "#0A0A0A"
            },
            {
                "name": "Giallo ghiaccio",
                "hex": "#F4F27A"
            },
            {
                "name": "Viola acceso",
                "hex": "#7A2BD1"
            }
        ],
        "avoid": [
            {
                "name": "Beige",
                "hex": "#D9C3A0"
            },
            {
                "name": "Marrone tenue",
                "hex": "#8B6B4E"
            },
            {
                "name": "Grigio polvere",
                "hex": "#A7A29A"
            }
        ],
        "metals": [
            "silver"
        ]
    },
    "spring": {
        "name": "Primavera chiara",
        "summary": "Toni caldi e luminosi che accendono l'incarnato.",
        "best": [
            {
                "name": "Corallo",
                "hex": "#FF7F6B"
            },
            {
                "name": "Pesca",
                "hex": "#FFB88C"
            },
            {
                "name": "Verde mela",
                "hex": "#8DB255"
            },
            {
                "name": "Turchese",
                "hex": "#3FB8AF"
            },
            {
                "name": "Crema",
                "hex": "#F3E9D2"
            },
            {
                "name": "Cammello chiaro",
                "hex": "#D2A679"
            }
        ],
        "avoid": [
            {
                "name": "Nero pieno",
                "hex": "#000000"
            },
            {
                "name": "Grigio freddo",
                "hex": "#8A93A0"
            },
            {
                "name": "Bordeaux scuro",
                "hex": "#4A1626"
            }
        ],
        "metals": [
            "gold",
            "rose"
        ]
    },
    "summer": {
        "name": "Estate morbida",
        "summary": "Toni freddi e polverosi, delicati e armoniosi.",
        "best": [
            {
                "name": "Rosa antico",
                "hex": "#C48793"
            },
            {
                "name": "Lavanda",
                "hex": "#A99BD1"
            },
            {
                "name": "Azzurro polvere",
                "hex": "#8FB4D6"
            },
            {
                "name": "Grigio perla",
                "hex": "#B9BFC9"
            },
            {
                "name": "Salvia",
                "hex": "#8FA58F"
            },
            {
                "name": "Blu morbido",
                "hex": "#3E5577"
            }
        ],
        "avoid": [
            {
                "name": "Arancio",
                "hex": "#FF7A00"
            },
            {
                "name": "Senape",
                "hex": "#C9A227"
            },
            {
                "name": "Ruggine",
                "hex": "#A4532F"
            }
        ],
        "metals": [
            "silver",
            "rose"
        ]
    },
    "autumn": {
        "name": "Autunno morbido",
        "summary": "Toni caldi e profondi che esaltano incarnato e occhi.",
        "best": [
            {
                "name": "Cammello",
                "hex": "#C19A6B"
            },
            {
                "name": "Oliva",
                "hex": "#6B7A4B"
            },
            {
                "name": "Bordeaux",
                "hex": "#6D2E3B"
            },
            {
                "name": "Crema",
                "hex": "#EFE6D6"
            },
            {
                "name": "Petrolio",
                "hex": "#2F5560"
            },
            {
                "name": "Ruggine",
                "hex": "#A4532F"
            }
        ],
        "avoid": [
            {
                "name": "Fucsia",
                "hex": "#E0187E"
            },
            {
                "name": "Azzurro ghiaccio",
                "hex": "#BFE3F2"
            },
            {
                "name": "Nero pieno",
                "hex": "#000000"
            }
        ],
        "metals": [
            "gold"
        ]
    },
    "winter": {
        "name": "Inverno intenso",
        "summary": "Toni freddi e netti, con contrasti decisi.",
        "best": [
            {
                "name": "Blu elettrico",
                "hex": "#1F4FD8"
            },
            {
                "name": "Bianco ottico",
                "hex": "#FFFFFF"
            },
            {
                "name": "Nero",
                "hex": "#0A0A0A"
            },
            {
                "name": "Fucsia",
                "hex": "#D0126E"
            },
            {
                "name": "Verde smeraldo",
                "hex": "#0B7A57"
            },
            {
                "name": "Antracite",
                "hex": "#3A3F4A"
            }
        ],
        "avoid": [
            {
                "name": "Beige",
                "hex": "#D9C3A0"
            },
            {
                "name": "Arancio spento",
                "hex": "#E08A3C"
            },
            {
                "name": "Cammello",
                "hex": "#C19A6B"
            }
        ],
        "metals": [
            "silver"
        ]
    }
}

# Illustrazione usata nell'app quando manca la foto del prodotto
ART = {
    "t_tee": "tshirt",
    "t_tee_boxy": "tshirt",
    "t_hoodie": "hoodie",
    "t_sweat": "sweater",
    "t_cashmere": "sweater",
    "t_vneck": "vneck",
    "t_knit_polo": "polo",
    "t_oxford": "shirt",
    "t_poplin": "shirt",
    "t_turtleneck": "turtleneck",
    "t_cardigan": "cardigan",
    "t_fleece": "zip",
    "t_track": "zip",
    "t_rugby": "polo",
    "t_football": "tshirt",
    "t_flannel": "shirt",
    "t_work_shirt": "shirt",
    "t_avant_knit": "sweater",
    "t_layered": "tshirt",
    "t_ruffle": "blouse",
    "t_lace": "blouse",
    "t_brocade": "blouse",
    "t_animal": "tshirt",
    "j_maxi_coat": "coat",
    "j_trench": "coat",
    "j_blazer": "blazer",
    "j_check_blazer": "blazer",
    "j_puffer": "puffer",
    "j_shell": "jacket",
    "j_leather": "jacket",
    "j_suede": "jacket",
    "j_work": "jacket",
    "j_denim": "jacket",
    "j_varsity": "jacket",
    "j_bomber": "jacket",
    "j_quilted": "puffer",
    "j_faux_fur": "coat",
    "j_military": "blazer",
    "j_corduroy": "jacket",
    "j_knit_coat": "coat",
    "j_sculpt": "coat",
    "b_straight": "trousers",
    "b_baggy": "wide",
    "b_lowrise": "trousers",
    "b_tailored": "trousers",
    "b_wide": "wide",
    "b_chino": "trousers",
    "b_cargo": "cargo",
    "b_carpenter": "cargo",
    "b_sweatpants": "joggers",
    "b_trek": "cargo",
    "b_leather": "trousers",
    "b_avant": "wide",
    "b_corduroy": "trousers",
    "b_check": "trousers",
    "b_midi": "skirt",
    "b_pleated": "skirt_pleated",
    "b_maxi_ruffle": "skirt",
    "b_mini": "skirt_mini",
    "b_culottes": "wide",
    "b_bloomers": "wide",
    "s_leather_sneakers": "sneaker",
    "s_retro_runner": "sneaker",
    "s_skate": "sneaker",
    "s_chunky": "sneaker",
    "s_trail": "sneaker",
    "s_loafers": "loafer",
    "s_chelsea": "boot",
    "s_combat": "boot",
    "s_work_boots": "boot",
    "s_derby": "loafer",
    "s_suede_boots": "boot",
    "s_avant": "boot",
    "s_knee_boots": "tallboot",
    "s_ballet": "flat",
    "s_pumps": "pump",
    "s_wedge": "pump",
    "s_suede_shoes": "loafer",
    "g_hoops": "hoops",
    "g_chain": "necklace",
    "g_pendant": "pendant",
    "g_cuff": "bracelet",
    "g_signet": "ring",
    "g_pearl_studs": "pearls",
    "g_pearl_necklace": "pearls",
    "g_tennis": "bracelet",
    "g_stack": "ring",
    "g_chunky": "necklace"
}

STORES = {
    "Zara": {"home": "https://www.zara.com/it/it/", "search": "https://www.zara.com/it/it/search?searchTerm={q}"},
    "H&M": {"home": "https://www2.hm.com/it_it/index.html", "search": "https://www2.hm.com/it_it/search-results.html?q={q}"},
    "Mango": {"home": "https://shop.mango.com/it/it", "search": "https://shop.mango.com/it/it/search?q={q}"},
    # Ricerca generale dei prodotti in vendita, per i brand senza negozio configurato
    "web": {"home": "https://www.google.com/shopping", "search": "https://www.google.com/search?tbm=shop&hl=it&gl=it&q={q}"},
}


# Capi con più carattere dalle tendenze dell'inverno 2026-27 (sfilate, street style di Milano, Lyst, TikTok).
SHEARLING = [("marrone", "#6B4226"), ("cuoio", "#A0703A"), ("nero", "#1C1C1C")]
SUEDE = [("marrone", "#6B4226"), ("cuoio", "#A0703A"), ("sabbia", "#C2A27C")]
ITEMS += [
    ("t_zip_knit", "top", "unisex", "Maglione con zip in lana", "old_money preppy minimal streetwear", ALL, None, True),
    ("t_cable", "top", "unisex", "Maglione da pescatore a trecce", "old_money preppy casual workwear boho", BAL_WH, None, True),
    ("t_fair_isle", "top", "unisex", "Maglione jacquard Fair Isle", "preppy indie old_money", BAL_WH, None, True),
    ("t_stripe_shirt", "top", "unisex", "Camicia oversize a righe larghe", "minimal elegante old_money casual", ALL, None, True),
    ("t_knit_polo_zip", "top", "unisex", "Polo in maglia con zip", "old_money preppy elegante", ALL, None, True),
    ("t_heavy_tee", "top", "unisex", "T-shirt heavyweight boxy", "streetwear minimal casual", BAL_WH, None, False),
    ("t_bow_top", "top", "women", "Top in pizzo con fiocchi", "coquette boho elegante", BAL_WH, None, True),
    ("t_bow_cardigan", "top", "women", "Cardigan corto con fiocchi", "coquette preppy", BAL_WH, None, True),
    ("t_sheer_layer", "top", "women", "Maglia in tulle trasparente da sovrapporre", "indie maximal coquette", BAL_WH, None, True),
    ("j_aviator", "jacket", "unisex", "Giacca da aviatore in montone", "streetwear indie workwear old_money", BAL_WH, SHEARLING, True),
    ("j_leather_trench", "jacket", "unisex", "Trench in pelle effetto vissuto", "indie elegante avantgarde", ALL, PELLE, True),
    ("j_redingote", "jacket", "unisex", "Cappotto redingote sciancrato", "elegante maximal old_money coquette", ALL, None, True),
    ("j_leopard", "jacket", "unisex", "Cappotto leopardato", "maximal indie", ALL, [("leopardato", "#A57C4F")], True),
    ("j_suede_trucker", "jacket", "unisex", "Giacca trucker in suede", "casual workwear boho streetwear", ALL, SUEDE, True),
    ("j_funnel", "jacket", "unisex", "Giacca con collo a imbuto", "minimal avantgarde gorpcore elegante", ALL, None, True),
    ("j_barn", "jacket", "unisex", "Barn jacket con collo in velluto", "old_money workwear preppy", ALL, None, False),
    ("j_brocade_coat", "jacket", "unisex", "Cappotto in jacquard broccato", "maximal elegante", ALL, None, True),
    ("j_tweed", "jacket", "women", "Giacca corta in tweed", "coquette elegante old_money preppy", BAL_WH, None, True),
    ("j_bonton", "jacket", "women", "Cappotto bon ton con colletto a contrasto", "coquette elegante preppy", ALL, None, True),
    ("b_utility", "bottom", "unisex", "Pantaloni utility a vita bassa", "streetwear indie workwear", BAL_BS, None, True),
    ("b_palazzo_jeans", "bottom", "women", "Jeans a palazzo", "elegante boho indie", BAL_BS, DENIM, True),
    ("b_barrel", "bottom", "unisex", "Jeans barrel a botte", "indie streetwear minimal", BAL_BS, DENIM, True),
    ("b_slim_trousers", "bottom", "unisex", "Pantaloni slim sartoriali", "elegante minimal", BAL_BS, None, True),
    ("b_satin_skirt", "bottom", "women", "Gonna midi in raso", "coquette elegante minimal", ALL, None, True),
    ("b_wrap_skirt", "bottom", "women", "Gonna a portafoglio stile foulard", "boho maximal avantgarde", ALL, None, True),
    ("s_slim_sneaker", "shoes", "unisex", "Sneakers retrò slim anni '70", "indie casual minimal streetwear", [], None, True),
    ("s_slingback", "shoes", "women", "Slingback a punta", "elegante old_money", [], None, True),
    ("s_mary_jane", "shoes", "women", "Mary Jane in pelle", "coquette preppy indie", [], PELLE, True),
    ("s_western", "shoes", "unisex", "Stivali western", "boho indie maximal", [], STIVALI, True),
    ("s_lug_boots", "shoes", "unisex", "Stivali con suola carrarmato", "streetwear workwear minimal indie", [], [("nero", "#1C1C1C"), ("marrone", "#6B4226")], True),
    ("g_bow", "jewelry", "women", "Orecchini con fiocco", "coquette elegante", [], None, True),
    ("g_charm", "jewelry", "unisex", "Collana con charm", "indie boho maximal", [], None, True),
]
ART.update({
    "t_zip_knit": "zip", "t_cable": "sweater", "t_fair_isle": "sweater", "t_stripe_shirt": "shirt",
    "t_knit_polo_zip": "polo", "t_heavy_tee": "tshirt", "t_bow_top": "blouse", "t_bow_cardigan": "cardigan",
    "t_sheer_layer": "tshirt", "j_aviator": "jacket", "j_leather_trench": "coat", "j_redingote": "coat",
    "j_leopard": "coat", "j_suede_trucker": "jacket", "j_funnel": "jacket", "j_barn": "jacket",
    "j_brocade_coat": "coat", "j_tweed": "blazer", "j_bonton": "coat", "b_utility": "cargo", "b_palazzo_jeans": "wide",
    "b_barrel": "wide", "b_slim_trousers": "trousers", "b_satin_skirt": "skirt", "b_wrap_skirt": "skirt",
    "s_slim_sneaker": "sneaker", "s_slingback": "pump", "s_mary_jane": "flat", "s_western": "boot",
    "s_lug_boots": "boot", "g_bow": "hoops", "g_charm": "pendant",
})

# Aggiornamento del 21 dicembre 2026 (Lyst Year in Fashion 2026, Pinterest Predicts 2027, Highsnobiety).
BRANDS += [
    ("Kallmeyer", 4, "elegante minimal", "tjb", "w", None, True),
    ("Conner Ives", 4, "maximal indie", "tb", "w", None, True),
    ("mfpen", 3, "minimal workwear", "tjb", "wm", None, True),
    ("Phoebe Philo", 4, "minimal elegante", "tjbs", "w", None, False),
]
ITEMS += [
    ("b_elastic", "bottom", "unisex", "Pantaloni sartoriali con elastico in vita", "minimal elegante casual", ALL, None, True),
    ("b_sequin", "bottom", "women", "Gonna con paillettes", "maximal indie elegante", BAL_BS, None, True),
    ("j_m65", "jacket", "unisex", "Giacca militare M-65", "workwear indie streetwear casual", ALL, None, True),
]
ART.update({"b_elastic": "trousers", "b_sequin": "skirt", "j_m65": "jacket"})

# Aggiornamento di gennaio 2027 (Pinterest Predicts 2027, nss magazine, Donna Moderna, Balarm, Who What Wear, Highsnobiety).
BRANDS += [
    ("Auralee", 4, "minimal old_money", "tjb", "wm", None, True),
    ("LII", 3, "minimal avantgarde streetwear", "tjb", "m", None, True),
]
ITEMS += [
    ("j_waist_blazer", "jacket", "women", "Blazer sagomato in vita", "elegante old_money minimal coquette", BAL_WH, None, True),
    ("b_pencil", "bottom", "women", "Gonna a tubino", "elegante minimal old_money", BAL_BS, None, True),
    ("b_deco_jeans", "bottom", "women", "Jeans decorati con ricami o cristalli", "maximal indie", BAL_BS, DENIM, True),
    ("b_slip_maxi", "bottom", "women", "Gonna slip lunga", "coquette boho maximal indie elegante", ALL, None, True),
    ("s_kitten", "shoes", "women", "Kitten heels", "elegante coquette preppy indie", [], None, True),
]
ART.update({"j_waist_blazer": "blazer", "b_pencil": "skirt", "b_deco_jeans": "trousers",
            "b_slip_maxi": "skirt", "s_kitten": "pump"})

# Brand che vestono lo stile Romantico (coquette).
COQUETTE = {"Miu Miu", "Ganni", "Rouje", "Self-Portrait", "Reformation", "& Other Stories", "Chloé", "Repetto",
            "Sézane", "Twinset", "Zara", "Mango", "H&M", "Stradivarius", "Pinko", "Valentino", "Bershka",
            "Free People", "Maje", "Sandro"}


# Formalità di ogni capo tipo, da 1 (sportivo) a 5 (cerimonia): [min, max]. Serve agli outfit e alle occasioni.
FORMALITY = {
    "t_tee": [1, 2], "t_tee_boxy": [1, 2], "t_hoodie": [1, 2], "t_sweat": [1, 2], "t_cashmere": [2, 4], "t_vneck": [2, 4],
    "t_knit_polo": [2, 4], "t_oxford": [2, 4], "t_poplin": [3, 5], "t_turtleneck": [3, 5], "t_cardigan": [2, 3], "t_fleece": [1, 1],
    "t_track": [1, 2], "t_rugby": [2, 2], "t_football": [1, 2], "t_flannel": [2, 2], "t_work_shirt": [2, 2], "t_avant_knit": [2, 4],
    "t_layered": [2, 3], "t_ruffle": [3, 4], "t_lace": [3, 5], "t_brocade": [4, 5], "t_animal": [2, 4], "j_maxi_coat": [3, 5],
    "j_trench": [2, 4], "j_blazer": [3, 5], "j_check_blazer": [3, 4], "j_puffer": [1, 2], "j_shell": [1, 2], "j_leather": [2, 3],
    "j_suede": [2, 3], "j_work": [2, 2], "j_denim": [2, 2], "j_varsity": [1, 2], "j_bomber": [2, 3], "j_quilted": [2, 3],
    "j_faux_fur": [3, 5], "j_military": [3, 4], "j_corduroy": [2, 3], "j_knit_coat": [2, 3], "j_sculpt": [3, 5], "b_straight": [2, 3],
    "b_baggy": [1, 2], "b_lowrise": [2, 2], "b_tailored": [3, 5], "b_wide": [3, 4], "b_chino": [2, 4], "b_cargo": [1, 2],
    "b_carpenter": [2, 2], "b_sweatpants": [1, 1], "b_trek": [1, 1], "b_leather": [3, 4], "b_avant": [3, 4], "b_corduroy": [2, 3],
    "b_check": [3, 4], "b_midi": [3, 5], "b_pleated": [2, 4], "b_maxi_ruffle": [2, 4], "b_mini": [2, 4], "b_culottes": [3, 4],
    "b_bloomers": [2, 2], "s_leather_sneakers": [2, 3], "s_retro_runner": [1, 2], "s_skate": [1, 2], "s_chunky": [1, 2], "s_trail": [1, 1],
    "s_loafers": [3, 4], "s_chelsea": [2, 4], "s_combat": [2, 3], "s_work_boots": [2, 2], "s_derby": [3, 5], "s_suede_boots": [2, 3],
    "s_avant": [3, 4], "s_suede_shoes": [2, 3], "s_knee_boots": [3, 4], "s_ballet": [2, 4], "s_pumps": [4, 5], "s_wedge": [2, 3],
    "g_hoops": [2, 5], "g_chain": [1, 3], "g_pendant": [2, 4], "g_cuff": [2, 5], "g_signet": [2, 5], "g_pearl_studs": [3, 5],
    "g_pearl_necklace": [3, 5], "g_tennis": [4, 5], "g_stack": [2, 4], "g_chunky": [2, 4], "t_zip_knit": [2, 3], "t_cable": [2, 3],
    "t_fair_isle": [2, 3], "t_stripe_shirt": [2, 4], "t_knit_polo_zip": [3, 4], "t_heavy_tee": [1, 2], "t_bow_top": [3, 4], "t_bow_cardigan": [2, 3],
    "t_sheer_layer": [3, 4], "j_aviator": [2, 3], "j_leather_trench": [3, 4], "j_redingote": [4, 5], "j_leopard": [3, 4], "j_suede_trucker": [2, 3],
    "j_funnel": [2, 4], "j_barn": [2, 3], "j_brocade_coat": [4, 5], "j_tweed": [3, 5], "j_bonton": [3, 5], "b_utility": [2, 2],
    "b_palazzo_jeans": [2, 3], "b_barrel": [2, 3], "b_slim_trousers": [3, 5], "b_satin_skirt": [3, 5], "b_wrap_skirt": [2, 4], "s_slim_sneaker": [2, 3],
    "s_slingback": [3, 5], "s_mary_jane": [2, 4], "s_western": [2, 3], "s_lug_boots": [2, 3], "g_bow": [3, 5], "g_charm": [2, 3],
    "b_elastic": [2, 4], "b_sequin": [4, 5], "j_m65": [2, 2], "j_waist_blazer": [3, 5], "b_pencil": [3, 5], "b_deco_jeans": [2, 4],
    "b_slip_maxi": [2, 4], "s_kitten": [3, 5],
}
# Volume del capo, per abbinare pezzi ampi e aderenti (solo per i capi che non sono di linea normale).
VOLUME = {
    "t_tee_boxy": "oversize", "t_hoodie": "oversize", "t_avant_knit": "oversize", "b_baggy": "wide", "b_wide": "wide", "b_cargo": "wide",
    "b_carpenter": "wide", "b_leather": "slim", "b_avant": "wide", "b_maxi_ruffle": "wide", "b_culottes": "wide", "b_bloomers": "wide",
    "t_stripe_shirt": "oversize", "t_heavy_tee": "oversize", "b_palazzo_jeans": "wide", "b_barrel": "wide", "b_slim_trousers": "slim", "b_pencil": "slim",
}


def build():
    style_ids = {s[0] for s in STYLES}
    styles = [{"id": i, "name": n, "description": d, **({"trend": t, "hot": True} if t else {})} for i, n, d, t in STYLES]
    brands = []
    for name, tier, st, cats, sez, store, niche in BRANDS:
        sl = st.split()
        if name in COQUETTE and "coquette" not in sl:
            sl.append("coquette")
        assert set(sl) <= style_ids, (name, set(sl) - style_ids)
        b = {"name": name, "tier": tier, "styles": sl, "categories": [CAT[c] for c in cats], "sections": SEZ[sez]}
        if store: b["store"] = store
        if niche: b["niche"] = True
        if name in ALIASES: b["aka"] = ALIASES[name]
        brands.append(b)
    names = [b["name"].lower() for b in brands]
    assert len(names) == len(set(names)), "brand duplicati: " + str({n for n in names if names.count(n) > 1})
    assert set(ALIASES) <= {b["name"] for b in brands}, set(ALIASES) - {b["name"] for b in brands}
    items = []
    for iid, target, section, name, st, fits, colors, trend in ITEMS:
        sl = st.split()
        assert set(sl) <= style_ids, (iid, set(sl) - style_ids)
        it = {"id": iid, "target": target, "section": section, "name": name, "styles": sl}
        if fits: it["fits"] = fits
        if colors: it["colors"] = [{"name": n, "hex": h} for n, h in colors]
        if trend: it["trend"] = True
        it["art"] = ART[iid]
        f = FORMALITY[iid]
        assert len(f) == 2 and 1 <= f[0] <= f[1] <= 5, (iid, f)
        it["formality"] = f
        if iid in VOLUME: it["volume"] = VOLUME[iid]
        items.append(it)
    ids = [i["id"] for i in items]
    assert len(ids) == len(set(ids)), "id duplicati"
    data = {"updated": UPDATED, "stores": STORES, "styles": styles, "brands": brands,
            "seasons": SEASONS, "items": items}
    head = json.dumps({k: data[k] for k in ("updated", "stores", "styles", "seasons")}, ensure_ascii=False, indent=2)[:-2]
    def lines(key):
        return f',\n  "{key}": [\n' + ',\n'.join('    ' + json.dumps(x, ensure_ascii=False) for x in data[key]) + '\n  ]'
    text = head + lines("brands") + lines("items") + '\n}\n'
    json.loads(text)
    OUT.write_text(text)
    print(f"{len(styles)} stili, {len(brands)} brand, {len(items)} capi tipo -> {OUT}")


if __name__ == "__main__":
    build()
