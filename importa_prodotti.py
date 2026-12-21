"""Importa i prodotti veri dai feed dei negozi affiliati e scrive prodotti.json e occhiali.json.

Ogni prodotto ha la sua foto, prezzo, colore, donna/uomo e link affiliato. Lo script:
- legge feed CSV (anche compressi .gz o .zip) in formato Awin classico o Google/Awin "Enhanced";
- tiene solo capi disponibili, con foto, link e prezzo in euro, per adulti;
- tiene solo capi di cui si sa se sono da donna o da uomo (dal feed, dal capo tipo o dal brand):
  un capo senza questa informazione non viene segnato "unisex" a caso;
- unisce lo stesso capo in più taglie ("DOLCEVITA - 44", "DOLCEVITA - 46") in un solo prodotto;
- riconosce il tipo di capo (maglione, piumino, jeans, sneakers, orecchini...) dal nome
  e gli assegna stili, proporzioni e illustrazione del capo tipo corrispondente nel catalogo;
- converte il colore scritto ("verde oliva", "navy") in un colore misurabile;
- uniforma i nomi dei brand a quelli del catalogo (per esempio "Ralph Lauren" -> "Polo Ralph Lauren");
- mette gli occhiali (da sole e da vista) in occhiali.json, accanto a prodotti.json, con la forma della
  montatura (aviator, rotondi, cat-eye...) e la finitura (colore, metallo, tartaruga, cristallo). Un paio
  senza forma riconoscibile resta fuori; gli occhiali senza donna/uomo nel feed contano come unisex,
  perché le montature non hanno un taglio da donna o da uomo come i vestiti.

Uso:
    python3 importa_prodotti.py catalog.json prodotti.json feed1.csv https://.../feed2.csv.gz
Senza feed sulla riga di comando legge la variabile d'ambiente FEED_URLS (un indirizzo per riga),
che su GitHub è un segreto del repository: gli indirizzi dei feed contengono la chiave Awin.

Sicurezza: se un feed non risponde e i prodotti nuovi sono meno della metà di quelli già presenti,
il file non viene sostituito. Con --forza si sostituisce comunque.
"""
import collections
import csv
import datetime
import gzip
import hashlib
import io
import itertools
import json
import os
import pathlib
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
import zipfile

csv.field_size_limit(10_000_000)

HERE = pathlib.Path(__file__).resolve().parent
MAX_PER_GROUP = 15       # prodotti per tipo di capo, sezione e colore
MAX_TOTAL = 8000
MAX_EYEWEAR_PER_GROUP = 12   # occhiali per forma, tipo, sezione e colore
MAX_EYEWEAR = 3000           # occhiali.json resta leggero da scaricare all'avvio

COLUMNS = {
    "name": ["product_name", "title"],
    "affiliate": ["aw_deep_link"],
    "link": ["merchant_deep_link", "link"],
    "image": ["large_image", "merchant_image_url", "image_link", "aw_image_url"],
    "sale": ["sale_price"],
    "price": ["search_price", "price", "store_price", "display_price"],
    "currency": ["currency"],
    "brand": ["brand_name", "brand"],
    "store": ["merchant_name"],
    "color": ["colour", "color", "Fashion:colour", "Fashion:color"],
    "gender": ["Fashion:suitable_for", "suitable_for", "gender"],
    "category": ["merchant_category", "product_type", "category_name", "google_product_category", "Fashion:category"],
    "stock": ["in_stock", "availability", "stock_status"],
    "ean": ["ean", "product_GTIN", "gtin", "upc", "Fashion:ean"],
    "mpn": ["mpn", "model_number", "product_model"],
    "model": ["product_model", "model_number"],
    "description": ["description", "product_short_description"],
}

SKIP = re.compile(
    r"\b(borsa|borse|borsett\w*|bags?|zain\w*|backpacks?|pochette|cintur\w*|belts?|cappell\w*|hats?|caps?|"
    r"beanie|berrett\w*|calzini|calze|calzettoni|socks?|intimo|underwear|boxer|reggiseno|bra|lingerie|"
    r"costum\w*|bikini|swim\w*|profum\w*|fragrance|sciarp\w*|scarfs?|scarves|foulard|guant\w*|gloves?|"
    r"occhial\w*|sunglasses|portafogl\w*|wallets?|cover|custodi\w*|orolog\w*|watch(es)?|pigiam\w*|"
    r"pyjamas?|vestaglia|accappatoio|gift ?card|buono regalo|portachiavi|keyrings?|spill\w*|brooch|"
    r"shorts|bermuda|pantaloncin\w*|sandal\w*|ciabatt\w*|infradito|flip[- ]flops?|slides|pantofol\w*|"
    r"gilet|smanicat\w*|abito|abiti|vestit\w*|dress(es)?|jumpsuit|tuta intera|salopette|playsuit|tutina|"
    r"leggings|collant|set|completo|completi|tailleur|coordinato)\b")
SKIP_EXCEPTIONS = re.compile(r"dress shirt|dress shoes?")
KIDS = re.compile(r"\b(bambin[oaie]|bimb[oaie]|baby|kids?|junior|neonat\w*|boys?|girls?|ragazz[oaie]|infant|toddler|bebe)\b")

# Occhiali: vanno in occhiali.json. Custodie, catenelle e lenti a contatto no.
EYEWEAR = re.compile(r"\b(occhial\w*|sunglass\w*|eyeglass\w*|eyewear|spectacles?|montatur\w*|"
                     r"optical frames?|glasses)\b")
EYEWEAR_SKIP = re.compile(r"\b(smart glasses|custodi\w*|astucc\w*|cases?|catenell\w*|cordin\w*|chains?|straps?|panno|panni|"
                          r"cloth|lenti a contatto|contact lens\w*|clip on|clip-on|spray|kit|ricambi\w*)\b")
EYEWEAR_OPTICAL = re.compile(r"\b(da vista|vista|optical|eyeglass\w*|montatur\w*|frames?|graduat\w*|"
                             r"da lettura|reading)\b")
# Nei nomi di Vista Expert dopo il modello vengono tipo, materiale, colori e forma:
# "Ray - Ban Unisex Ray - Ban RX5154 CLUBMASTER 8294 Montature da vista Acetato Marrone ...".
EYEWEAR_NAME_CUT = re.compile(r"\b(occhiali da sole|montature da vista|montatura da vista|occhiali da vista|"
                              r"occhiali da lettura)\b", re.I)
GENDER_WORDS = re.compile(r"\b(uomo|donna|unisex|men|women|man|woman)\b", re.I)
# Forma della montatura, dalle parole più precise alle più generiche. "Wayfarer" e "Clubmaster" sono
# marchi di Luxottica: servono solo a riconoscere la forma, nell'app la forma ha un nome generico.
FRAME_SHAPES = [(re.compile(r"\b(" + p + r")\b"), shape) for p, shape in [
    ("aviator\\w*|aviatore|pilot\\w*|goccia|teardrop|navigator", "aviator"),
    ("cat ?eye|occhi di gatto|gatto|cateye", "catEye"),
    ("browline|clubmaster|club master|clubround|club round", "browline"),
    ("wayfarer|trapezio|trapez\\w*|d frame", "wayfarer"),
    ("esagonal\\w*|hexagon\\w*|ottagonal\\w*|octagon\\w*|geometric\\w*", "hexagon"),
    ("rotond\\w*|round|tond\\w*|panto\\w*|circolar\\w*|circle", "round"),
    ("oval\\w*", "oval"),
    ("oversize\\w*|maxi|mask|maschera|shield|butterfly|farfalla|avvolgent\\w*|wrap\\w*", "oversize"),
    ("rettangol\\w*|rectang\\w*|narrow|slim", "slimRectangle"),
    # "Pillow": rettangolare con gli angoli morbidi, la più vicina delle nostre forme è la squadrata.
    ("quadrat\\w*|squadrat\\w*|square\\w*|pillow", "square"),
]]
# Modelli famosi che nel nome non dicono la forma: il codice Ray-Ban (RB da sole, RX da vista) basta.
FRAME_MODELS = [(re.compile(r"\b0?r[bx] ?0?(" + codes + r")\b"), shape) for codes, shape in [
    ("2140|2132|4340|4105|5121", "wayfarer"),
    ("3025|3026|3689|3625", "aviator"),
    ("3016|5154|4246", "browline"),
    ("3447|3647", "round"),
    ("3548", "hexagon"),
    ("1971", "square"),
]]
# Nella descrizione la forma conta solo se è detta della montatura: "forma rotonda" sì,
# "ideale per visi tondi" no.
SHAPE_PHRASE = re.compile(r"\b(?:forma|montatura|frame|shape)\s+((?:\w+\s+){0,2}\w+)|\b(\w+(?:\s+\w+)?)\s+(?:shape|frame)\b")
FRAME_SPECIAL = [
    (re.compile(r"\b(tartarug\w*|havana|avana|tortoise|demi|turtle)\b"), "tortoise", "Tartaruga", "#6B4423"),
    (re.compile(r"\b(cristallo|trasparent\w*|clear|crystal|transparent)\b"), "crystal", "Cristallo", "#E8ECEF"),
    (re.compile(r"\b(canna di fucile|gunmetal|rutenio|ruthenium)\b"), "metal", "Canna di fucile", "#55585D"),
]

# Famiglia del capo, dal sostantivo. Se nel nome ce ne sono più di una, vale quella scritta prima
# ("Giacca camicia" è una giacca). I sostantivi deboli contano solo se manca un sostantivo forte.
FAMILIES = {
    "jewelry": r"orecchin\w*|collan\w*|braccial\w*|anell\w*|earrings?|necklaces?|bracelets?|bangles?|rings?|"
               r"pendants?|hoops?|ciondol\w*|cavigliera",
    "shoes": r"scarp\w*|sneakers?|trainers?|stival\w*|tronchett\w*|polacchin\w*|stringat\w*|boots?|mocassin\w*|"
             r"loafers?|ballerin\w*|d[eé]collet[eé]|"
             r"pumps?|derby|slingbacks?|mary jane|zepp\w*|wedges?|calzatur\w*|shoes?|anfibi|sabot|mules?",
    "jacket": r"giacc\w*|giubbott\w*|giubbin\w*|cappott\w*|piumin\w*|blazers?|trench|parka|bomber|jackets?|"
              r"coats?|overcoat|overshirt|anorak|impermeabil\w*|windbreaker|montgomery|peacoat|shacket|loden|"
              r"spolverino",
    "skirt": r"gonn\w*|skirts?|minigonn\w*",
    "pants": r"pantalon\w*|trousers|pants|sweatpants|trackpants|chinos?|joggers?|culottes?|jeans",
    "top": r"t-?shirts?|tees?|magliett\w*|maglion\w*|felp\w*|hoodies?|sweatshirts?|pullover|jumpers?|sweaters?|"
           r"cardigans?|dolcevita|camici\w*|shirts?|blus\w*|blouses?|top|canott\w*|tanks?|body|turtleneck|polo|"
           r"maglia|maglie|knit|pile|fleece|rugby|jersey",
}
WEAK = {"jeans", "maglia", "maglie", "knit", "pile", "fleece", "rugby", "jersey", "polo", "top", "body"}
FAMILY_WORDS = re.compile(r"\b(" + "|".join(f"(?P<{k}>{v})" for k, v in FAMILIES.items()) + r")\b")

# Capo tipo del catalogo, dentro ogni famiglia. Vale la prima regola che corrisponde.
RULES = {
    "jewelry": [
        (r"perl\w*.*(orecchin|earring)|(orecchin|earring)\w*.*perl", "g_pearl_studs"),
        (r"perl|pearl", "g_pearl_necklace"),
        (r"fiocc|\bbow", "g_bow"),
        (r"orecchin|earring|hoop", "g_hoops"),
        (r"charm", "g_charm"),
        (r"pendent|ciondol|pendant|medaglion", "g_pendant"),
        (r"chunky|grossa", "g_chunky"),
        (r"collan|necklace|catenin|chain", "g_chain"),
        (r"tennis", "g_tennis"),
        (r"braccial|bracelet|bangle|cuff|rigido", "g_cuff"),
        (r"sigillo|chevalier|signet", "g_signet"),
        (r"anell|ring", "g_stack"),
    ],
    "shoes": [
        (r"texan|western|cowboy|camperos", "s_western"),
        (r"ginocch|knee|cuissard|tall boot", "s_knee_boots"),
        (r"anfibi|combat", "s_combat"),
        (r"lavoro|work boot|worker|scarponcin", "s_work_boots"),
        (r"(stival|boot|tronchett|polacchin)\w*.*(scamosciat|suede)|(scamosciat|suede)\w*.*(stival|boot|tronchett|polacchin)",
         "s_suede_boots"),
        # "Stivali" (non "stivaletti") da donna sono alti: per l'uomo restano stivaletti.
        (r"\bstival[ei]\b(?!.*\buomo\b)", "s_knee_boots"),
        (r"carrarmato|\blug\b|lug sole|track sole", "s_lug_boots"),
        # Tronchetti e polacchini sono stivaletti alla caviglia.
        (r"chelsea|stival|boot|tronchett|polacchin", "s_chelsea"),
        (r"mocassin|loafer", "s_loafers"),
        (r"mary jane", "s_mary_jane"),
        (r"ballerin|ballet", "s_ballet"),
        (r"zepp|wedge", "s_wedge"),
        (r"slingback", "s_slingback"),
        (r"d[eé]collet|pump|tacco|heel", "s_pumps"),
        (r"derby|stringat|brogue|oxford", "s_derby"),
        # Sneakers in suede sono sneakers, non mocassini in camoscio.
        (r"(sneaker|trainer)\w*.*(scamosciat|suede)|(scamosciat|suede)\w*.*(sneaker|trainer)", "s_leather_sneakers"),
        (r"scamosciat|suede", "s_suede_shoes"),
        (r"trail|trekking|hiking|outdoor", "s_trail"),
        (r"skate", "s_skate"),
        (r"chunky|platform", "s_chunky"),
        (r"slim|low profile|taekwondo|speedcat|freestyle", "s_slim_sneaker"),
        (r"running|runner|retro|corsa", "s_retro_runner"),
        (r"sneaker|trainer|ginnastica|sportiv|scarp|shoe", "s_leather_sneakers"),
    ],
    "jacket": [
        (r"track|tuta", "t_track"),
        (r"piumin|puffer|down|imbottit|padded", "j_puffer"),
        (r"trench\w*.*(pelle|leather)|(pelle|leather)\w*.*trench", "j_leather_trench"),
        (r"trench|spolverino", "j_trench"),
        (r"redingote|sciancrat", "j_redingote"),
        (r"leopard|animalier|maculat|pitonat", "j_leopard"),
        (r"broccat|jacquard", "j_brocade_coat"),
        (r"tweed|boucle", "j_tweed"),
        (r"aviator|aviatore|montone|shearling", "j_aviator"),
        (r"pelliccia|faux fur|teddy", "j_faux_fur"),
        (r"cappott|coat|montgomery|loden|peacoat", "j_maxi_coat"),
        (r"blazer.*(quadri|check|tartan|pied|principe di galles)|(quadri|check|tartan)\w*.*blazer", "j_check_blazer"),
        (r"blazer|sartorial|tailored|suit jacket|doppiopetto|monopetto", "j_blazer"),
        (r"pelle|leather|biker|chiodo", "j_leather"),
        (r"jeans|denim|trucker", "j_denim"),
        (r"frange|fringe", "j_suede"),
        (r"scamosciat|suede|camoscio", "j_suede_trucker"),
        (r"\bbarn\b", "j_barn"),
        (r"funnel|collo alto|collo a imbuto", "j_funnel"),
        (r"varsity|college|baseball", "j_varsity"),
        (r"bomber", "j_bomber"),
        (r"velluto|corduroy", "j_corduroy"),
        (r"trapuntat|quilted", "j_quilted"),
        (r"military|militar|field jacket|safari", "j_military"),
        (r"impermeabil|pioggia|rain|shell|vento|wind|anorak|parka|tecnic|gore", "j_shell"),
        # Giacca da lavoro solo con un indizio vero: una "giacca" qualsiasi non è streetwear.
        (r"lavoro|\bwork|worker|canvas|\btela\b|chore|carpenter|utility|overshirt|shacket", "j_work"),
        # Giacca in tessuto da sartoria (crêpe, lana, cady...): un blazer.
        (r"crep|cady|gabardin|lana|wool|viscos|doppio strato|tessut", "j_blazer"),
        # Una "giacca" senza altri indizi resta fuori: non si sa che stile abbia.
    ],
    "skirt": [
        (r"pieghe|plissettat|pleat", "b_pleated"),
        (r"raso|satin", "b_satin_skirt"),
        (r"portafoglio|wrap|foulard|sciarpa", "b_wrap_skirt"),
        (r"mini", "b_mini"),
        (r"lunga|maxi|ruches|balz|ruffle", "b_maxi_ruffle"),
        (r"gonn|skirt", "b_midi"),
    ],
    "pants": [
        (r"(jeans|denim)\w*.*palazzo|palazzo\w*.*(jeans|denim)", "b_palazzo_jeans"),
        (r"barrel|a botte|horseshoe", "b_barrel"),
        (r"(jeans|denim)\w*.*(baggy|wide|ampi|loose|relaxed)|"
         r"(baggy|wide|loose|relaxed)\w*.*(jeans|denim)", "b_baggy"),
        (r"(jeans|denim)\w*.*(vita bassa|low rise)|low rise", "b_lowrise"),
        (r"jeans|denim", "b_straight"),
        (r"utility", "b_utility"),
        (r"cargo", "b_cargo"),
        (r"carpenter|work pant|worker|workwear", "b_carpenter"),
        (r"jogger|tuta|sweat|track|sportiv|felpa", "b_sweatpants"),
        (r"trekking|hiking|outdoor", "b_trek"),
        (r"pelle|leather", "b_leather"),
        (r"chino", "b_chino"),
        (r"culotte", "b_culottes"),
        (r"velluto|corduroy", "b_corduroy"),
        (r"quadri|check|tartan|pied|principe di galles", "b_check"),
        (r"slim|sigaretta|cigarette", "b_slim_trousers"),
        (r"palazzo|ampi|wide|flare|zampa|larg", "b_wide"),
        (r"pantalon|trousers|pants", "b_tailored"),
    ],
    "top": [
        (r"polo\w*.*zip|zip\w*.*polo", "t_knit_polo_zip"),
        (r"(maglion|maglia|knit|sweater|pullover|lana)\w*.*zip|half zip|quarter zip", "t_zip_knit"),
        (r"track ?top|track jacket|felp\w*.*zip|zip up|full zip", "t_track"),
        (r"cappuccio|hoodie|hooded", "t_hoodie"),
        (r"\bpile\b|fleece", "t_fleece"),
        (r"felp|sweatshirt|crewneck", "t_sweat"),
        (r"(t ?shirt|\btee\b)\w*.*(heavyweight|heavy|pesante)", "t_heavy_tee"),
        (r"t ?shirt|\btee\b|magliett", "t_tee"),
        (r"dolcevita|collo alto|turtleneck|roll neck|mock neck|lupetto", "t_turtleneck"),
        (r"cardigan\w*.*(fiocc|bow)|(fiocc|bow)\w*.*cardigan", "t_bow_cardigan"),
        (r"cardigan", "t_cardigan"),
        (r"scollo a v|v neck", "t_vneck"),
        (r"polo", "t_knit_polo"),
        (r"rugby", "t_rugby"),
        (r"trecce|cable|aran|pescatore|fisherman", "t_cable"),
        (r"fair isle|norvegese", "t_fair_isle"),
        (r"cashmere|maglion|pullover|jumper|sweater|knit|lana|merino|a coste|maglieria", "t_cashmere"),
        (r"flanella|flannel|quadri|check|tartan", "t_flannel"),
        (r"oxford", "t_oxford"),
        (r"fiocc|\bbow", "t_bow_top"),
        (r"pizzo|lace", "t_lace"),
        (r"blus|blouse|ruches|ruffle|volant", "t_ruffle"),
        (r"work shirt|workwear", "t_work_shirt"),
        (r"(camici|shirt)\w*.*(righe|stripe)|(righe|stripe)\w*.*(camici|shirt)", "t_stripe_shirt"),
        (r"camici|shirt", "t_poplin"),
        (r"calcio|football|jersey", "t_football"),
        (r"tulle|trasparent|sheer|mesh", "t_sheer_layer"),
        (r"\btop\b|canott|tank|maglia|maglie|body", "t_layered"),
    ],
}
RULES = {family: [(re.compile(p), t) for p, t in rules] for family, rules in RULES.items()}

# Colori scritti -> nome italiano e colore. Prima le espressioni più lunghe.
COLORS = [
    ("oro rosa|rose gold|rosegold", "Oro rosa", "#D79B8A"),
    ("blu navy|navy|blu scur\\w*|dark blue|blu notte|midnight", "Blu navy", "#1B2A5C"),
    ("blu elettric\\w*|blu cobalto|cobalt|royal blue|bluette|klein", "Blu elettrico", "#1F4FD8"),
    ("azzurr\\w*|light blue|sky blue|baby blue|carta da zucchero", "Azzurro", "#8FB4D6"),
    ("celest[ei]|pale blue|powder blue|ice blue", "Celeste", "#A7C7E7"),
    ("denim|indaco|indigo", "Denim", "#4A6FA5"),
    ("petrolio|teal|ottanio", "Petrolio", "#2F5560"),
    ("turchese|turquoise|aqua", "Turchese", "#3FB8AF"),
    ("verd[ei] oliva|oliva|olive|khaki|kaki|cachi|verd[ei] militare|military green", "Oliva", "#6B7A4B"),
    ("verd[ei] bosco|verd[ei] scur\\w*|dark green|forest green|bottle green|verd[ei] bottiglia|verd[ei] inglese", "Verde bosco", "#2F4A35"),
    ("smeraldo|emerald", "Smeraldo", "#0B7A57"),
    ("salvia|sage", "Salvia", "#8FA58F"),
    ("menta|mint", "Menta", "#A8D5A2"),
    ("lime|verd[ei] acid\\w*|verd[ei] lime", "Lime", "#9BC53D"),
    ("verd[ei]|green", "Verde", "#2E7D4F"),
    ("senape|mustard|ocra|ochre", "Senape", "#C9A227"),
    ("giall[oaie]|yellow", "Giallo", "#F2C53D"),
    ("ruggine|rust|rame|copper", "Ruggine", "#A4532F"),
    ("terracotta|cotto", "Terracotta", "#B9785E"),
    ("arancio|arancion[ei]|orange", "Arancio", "#E8772E"),
    ("corallo|coral", "Corallo", "#FF7F6B"),
    ("pesca|peach|albicocca|apricot", "Pesca", "#FFB88C"),
    ("rosa antic\\w*|dusty pink|dusty rose|old rose", "Rosa antico", "#C48793"),
    ("cipria|powder pink|blush|nude", "Cipria", "#E9C4C0"),
    ("fucsia|fuchsia|magenta", "Fucsia", "#D0126E"),
    ("bordeaux|bordo|burgundy|vinaccia|wine|oxblood|amaranto|granata", "Bordeaux", "#6D2E3B"),
    ("ross[oaie]|red|ciliegia|cherry", "Rosso", "#C8102E"),
    ("rosa|pink", "Rosa", "#E8A0B4"),
    ("lilla|lilac", "Lilla", "#C3B1E1"),
    ("lavanda|lavender", "Lavanda", "#A99BD1"),
    ("malva|mauve", "Malva", "#9E7B8F"),
    ("prugna|plum|melanzana|aubergine", "Prugna", "#5B2B5E"),
    ("viola|purple|violet", "Viola", "#6A3D9A"),
    ("blu|blue", "Blu", "#2D4F9E"),
    ("cammello|camel", "Cammello", "#C19A6B"),
    ("cuoio|cognac|tan|caramello|caramel", "Cuoio", "#A0703A"),
    ("cioccolato|chocolate|testa di moro|dark brown", "Cioccolato", "#4A2C21"),
    ("marron[ei]|brown|moka|mocha|tabacco|tobacco", "Marrone", "#6B4226"),
    ("tortora|taupe|fango", "Tortora", "#8B8580"),
    ("sabbia|sand|stone", "Sabbia", "#CDB891"),
    ("beige", "Beige", "#D9C3A0"),
    ("avorio|ivory", "Avorio", "#FFF4DE"),
    ("panna|crema|cream|ecru|off white|burro|latte", "Panna", "#EFE8DA"),
    ("antracite|charcoal|grigi\\w* scur\\w*|dark grey|dark gray", "Antracite", "#3A3F4A"),
    ("argent\\w*|silver|acciaio|steel|platino|platinum|oro bianco|white gold", "Argento", "#C0C4CC"),
    ("grigi\\w* chiar\\w*|light grey|light gray|perla|perle|pearl grey|pearls?", "Grigio perla", "#C9CED6"),
    ("grigi\\w*|grey|gray|melange", "Grigio", "#8A8D93"),
    ("oro|gold|dorat\\w*|golden|placcat\\w* oro|gold plated", "Oro", "#C9A24B"),
    ("bianc\\w*|white", "Bianco", "#F4F4F0"),
    ("ner[oaie]|black", "Nero", "#1C1C1C"),
]
COLORS = [(re.compile(r"\b(" + p + r")\b"), n, h) for p, n, h in COLORS]
METALS = {"Oro": "gold", "Argento": "silver", "Oro rosa": "rose"}

BRAND_ALIASES = {
    "ralph lauren": "Polo Ralph Lauren", "polo ralph lauren": "Polo Ralph Lauren", "lauren ralph lauren": "Polo Ralph Lauren",
    "carhartt": "Carhartt WIP", "carhartt wip": "Carhartt WIP", "mm6 maison margiela": "Maison Margiela",
    "adidas originals": "Adidas", "adidas performance": "Adidas", "adidas sportswear": "Adidas",
    "nike sportswear": "Nike", "jordan": "Nike", "essentials": "Fear of God Essentials",
    "stussy": "Stüssy", "cp company": "C.P. Company", "dr martens": "Dr. Martens", "tiffany": "Tiffany & Co.",
    "other stories": "& Other Stories", "apc": "A.P.C.", "ami": "AMI Paris", "arcteryx": "Arc'teryx",
    "levis": "Levi's", "tommy jeans": "Tommy Hilfiger",
}


def simplify(text):
    """Minuscole, senza accenti né punteggiatura: "T-Shirt Écru" diventa "t shirt ecru"."""
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9&]+", " ", text)).strip()


def read_rows(source):
    """Righe del feed una alla volta, senza caricarlo tutto in memoria."""
    if re.match(r"https?://", source):
        request = urllib.request.Request(source, headers={"User-Agent": "DressUp/1.0"})
        stream = io.BufferedReader(urllib.request.urlopen(request, timeout=300))
    else:
        stream = open(source, "rb")
    head = stream.peek(4)[:4]
    if head[:2] == b"\x1f\x8b":
        stream = gzip.GzipFile(fileobj=stream)
    elif head == b"PK\x03\x04":
        archive = zipfile.ZipFile(io.BytesIO(stream.read()))
        stream = archive.open(archive.namelist()[0])
    text = io.TextIOWrapper(stream, encoding="utf-8-sig", errors="replace", newline="")
    sample = []
    while sum(map(len, sample)) < 20000:
        line = text.readline()
        if not line:
            break
        sample.append(line)
    try:
        dialect = csv.Sniffer().sniff("".join(sample), delimiters=",;|\t")
    except csv.Error:
        dialect = csv.excel
    yield from csv.DictReader(itertools.chain(sample, text), dialect=dialect)


def pick(row, key):
    for column in COLUMNS[key]:
        value = row.get(column)
        if value and value.strip():
            return value.strip()
    return ""


def parse_price(text):
    if not text:
        return None, None
    found = re.search(r"\b([A-Z]{3})\b", text)
    currency = "EUR" if re.search(r"€|\beur\b", text, re.I) else (found.group(1) if found else None)
    number = re.sub(r"[^0-9,.]", "", text)
    if "," in number and "." in number:
        number = number.replace(".", "").replace(",", ".") if number.rfind(",") > number.rfind(".") else number.replace(",", "")
    elif "," in number:
        number = number.replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", number):
        number = number.replace(".", "")
    try:
        return float(number), currency
    except ValueError:
        return None, currency


def in_stock(value):
    if value == "":
        return True  # se il feed non lo indica, si considera disponibile
    v = simplify(value)
    return v not in ("0", "no", "false", "out of stock", "outofstock", "not available", "esaurito", "non disponibile")


WOMEN = re.compile(r"\b(female|women|womens|woman|donna|donne|ladies|lady|femmina|femminile)\b")
MEN = re.compile(r"\b(male|men|mens|man|uomo|uomini|maschio|maschile)\b")
GENDER_ONLY = re.compile(r"(female|women|womens|woman|donna|donne|ladies|male|men|mens|man|uomo|uomini|unisex)")
# Colonne che, in feed diversi, dicono per chi è il capo.
GENDER_COLUMNS = ("gender", "sesso", "genere", "suitable", "department", "reparto", "target_audience")


def gender_text(row):
    """Il testo delle colonne del feed che indicano donna/uomo; delle colonne custom_ solo una parola esatta."""
    values = []
    for column, value in row.items():
        if not isinstance(column, str) or not isinstance(value, str) or not value.strip():
            continue
        name = column.lower()
        if any(hint in name for hint in GENDER_COLUMNS):
            values.append(value)
        elif name.startswith("custom") and GENDER_ONLY.fullmatch(simplify(value)):
            values.append(value)
    return " ".join(values)


def section_of(gender, text):
    """"women", "men", "unisex" oppure "" se il feed non lo dice (né nelle colonne né nel nome,
    nella categoria o nell'indirizzo della pagina)."""
    g = simplify(gender)
    if g:
        women = WOMEN.search(g) or re.fullmatch(r"f", g)
        men = MEN.search(g) or re.fullmatch(r"m", g)
        if "unisex" in g or (women and men):
            return "unisex"
        if women:
            return "women"
        if men:
            return "men"
    women, men = WOMEN.search(text), MEN.search(text)
    if women and men:
        return ""  # per esempio "giacca uomo, vedi anche donna": meglio non indovinare
    if women:
        return "women"
    if men:
        return "men"
    return ""


# "DOLCEVITA PLATINUM - 44", "Felpa logo (XL)", "Jeans taglia 32": la taglia non fa parte del nome.
SIZE = r"(\d{1,3}([.,]5|½)?|xxs|xs|s|m|l|xl|xxl|xxxl|[2-5]xl|tu|unica|one size|taglia unica)"
SIZE_SUFFIX = re.compile(rf"(\s*[-–|/,]\s*{SIZE}|\s*\(\s*{SIZE}\s*\)|\s+(taglia|tg\.?|size)\s*{SIZE})\s*$", re.I)


def without_size(name):
    while True:
        shorter = SIZE_SUFFIX.sub("", name).strip()
        if shorter == name or not shorter:
            return name
        name = shorter


def color_of(*texts):
    """Il primo colore scritto nel testo ("nero/bianco" è nero); a parità, l'espressione più lunga."""
    for text in texts:
        found = []
        for order, (pattern, name, hexcode) in enumerate(COLORS):
            match = pattern.search(text or "")
            if match:
                found.append((match.start(), order, name, hexcode))
        if found:
            return min(found)[2:]
    return None, None


def brand_of(raw, known):
    s = simplify(raw)
    if not s:
        return ""
    if s in BRAND_ALIASES:
        return BRAND_ALIASES[s]
    if s in known:
        return known[s]
    return raw.strip().title() if raw.isupper() else raw.strip()


def family_of(text):
    """Famiglia del capo dal sostantivo scritto per primo; i sostantivi deboli solo se non c'è altro."""
    strong, weak = [], []
    for match in FAMILY_WORDS.finditer(text):
        family = next(k for k, v in match.groupdict().items() if v)
        (weak if match.group(0) in WEAK else strong).append(family)
    return (strong or weak or [None])[0]


def archetype_of(name, category):
    for text in (name, category):
        family = family_of(text)
        if family:
            full = f"{name} {category}"
            return next((t for p, t in RULES[family] if p.search(full)), None)
    return None


def without_brand(text, brands):
    for words in brands:
        text = re.sub(rf"\b{re.escape(words)}\b", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def https(url):
    return "https://" + url[len("http://"):] if url.startswith("http://") else url


def price_label(value):
    whole, cents = f"{value:.2f}".split(".")
    return f"{int(whole):,}".replace(",", ".") + f",{cents} €"


def shape_of(*texts):
    for text in texts:
        for pattern, shape in FRAME_SHAPES:
            if pattern.search(text):
                return shape
    return None


def model_shape(*texts):
    """Forma dal codice di un modello famoso (per esempio RB2140 è un wayfarer)."""
    for text in texts:
        for pattern, shape in FRAME_MODELS:
            if pattern.search(text):
                return shape
    return None


def described_shape(description):
    """Forma detta nella descrizione, solo accanto a "forma", "montatura" o "shape"."""
    for match in SHAPE_PHRASE.finditer(simplify(description)[:3000]):
        shape = shape_of(match.group(1) or match.group(2) or "")
        if shape:
            return shape
    return None


# Esempi di occhiali senza forma riconosciuta, per aggiungere le parole che mancano.
UNKNOWN_SHAPES = []
UNKNOWN_ENDINGS = collections.Counter()


def eyewear_brand(brand):
    """"Ray - Ban" diventa "Ray-Ban"."""
    return re.sub(r"\s+-\s+", "-", brand or "").strip()


def eyewear_name(name, brands):
    """Il nome da mostrare: il modello, senza brand, sesso, tipo, materiale e colori ripetuti altrove.
    "Ray - Ban Unisex Ray - Ban RX5154 CLUBMASTER 8294 Montature da vista Acetato..." diventa
    "RX5154 Clubmaster 8294"."""
    text = EYEWEAR_NAME_CUT.split(name, maxsplit=1)[0]
    for brand in sorted({b for b in brands if b}, key=len, reverse=True):
        text = re.sub(r"(?<![\w])" + re.escape(brand) + r"(?![\w])", " ", text, flags=re.I)
    text = GENDER_WORDS.sub(" ", text)
    words = [w.capitalize() if w.isalpha() and w.isupper() and len(w) > 2 else w for w in text.split()]
    short = " ".join(words).strip(" -·|,")
    return short if len(short) >= 2 else name


def handle_eyewear(row, name, clean, category, brand, image, link, affiliate, stats, eyewear, photos):
    """Un paio di occhiali: forma, finitura, prezzo e link, per occhiali.json."""
    stats_key = "occhiali: "
    if EYEWEAR_SKIP.search(clean):
        stats[stats_key + "accessori, non montature"] += 1
        return
    extra = " ".join(simplify(v) for k, v in row.items()
                     if isinstance(k, str) and isinstance(v, str) and re.search(r"shape|forma|style|stile", k.lower()))
    model = simplify(pick(row, "model"))
    codes = f"{clean} {model} {simplify(pick(row, 'mpn'))}"
    # Il codice di un modello famoso vale più della forma generica scritta dal negozio.
    shape = (model_shape(codes) or shape_of(clean, model, extra, category, simplify(pick(row, "mpn")))
             or described_shape(pick(row, "description")))
    if not shape:
        stats[stats_key + "forma della montatura non riconosciuta"] += 1
        if len(UNKNOWN_SHAPES) < 15:
            UNKNOWN_SHAPES.append(name[:60] + (f" [{model[:30]}]" if model else ""))
        # Le ultime parole del nome: lì i negozi scrivono la forma, così si vede quale parola manca.
        UNKNOWN_ENDINGS[" ".join(clean.split()[-2:])] += 1
        return
    color_text = simplify(pick(row, "color"))
    finish, color_name, hexcode, metal = "color", None, None, None
    for text in (color_text, simplify(pick(row, "mpn")), clean):
        special = next(((f, n, h) for p, f, n, h in FRAME_SPECIAL if p.search(text)), None)
        if special:
            finish, color_name, hexcode = special
            metal = "gunmetal" if color_name == "Canna di fucile" else None
            break
        color_name, hexcode = color_of(text)
        if hexcode:
            metal = METALS.get(color_name)
            finish = "metal" if metal else "color"
            break
    if not hexcode:
        stats[stats_key + "colore non riconosciuto"] += 1
        return
    price, currency = parse_price(pick(row, "sale") or pick(row, "price"))
    currency = (pick(row, "currency") or currency or "EUR").upper()
    if not price or price <= 0 or currency != "EUR":
        stats[stats_key + "prezzo mancante o non in euro"] += 1
        return
    page = simplify(urllib.parse.urlparse(link or affiliate).path)
    section = section_of(gender_text(row), f"{clean} {category} {page}") or "unisex"
    url = link or affiliate
    store = pick(row, "store") or re.sub(r"^www\.", "", urllib.parse.urlparse(link).netloc) or brand
    item = {
        "id": "o_" + hashlib.sha1(f"{store}|{name}|{color_name}|{url}".encode()).hexdigest()[:12],
        "shape": shape,
        "kind": "vista" if EYEWEAR_OPTICAL.search(f"{clean} {category}") and not re.search(r"\bsole|sun", f"{clean} {category}") else "sole",
        "section": section,
        "name": eyewear_name(name, {brand, pick(row, "brand"), eyewear_brand(pick(row, "brand"))})[:90],
        "brand": eyewear_brand(brand) or store,
        "store": store,
        "finish": finish,
        "colorName": color_name,
        "hex": hexcode,
        "url": url,
        "image": image,
        "price": price_label(price),
        "priceValue": round(price, 2),
    }
    if metal:
        item["metal"] = metal
    if affiliate:
        item["affiliateUrl"] = affiliate
    # Il codice a barre del paio: serve per trovare il suo modello 3D vero in archivi come quello di
    # Fittingbox, che riconoscono le montature dei brand dall'EAN.
    ean = re.sub(r"\D", "", pick(row, "ean"))
    if len(ean) in (8, 12, 13, 14):
        item["ean"] = ean
    # Le misure dello stesso modello (50, 54...) hanno la stessa foto: è un paio solo.
    key = photos.setdefault(("occhiali", image), (simplify(item["brand"]), simplify(name), color_name))
    if key in eyewear:
        stats[stats_key + "doppioni"] += 1
        if item["priceValue"] >= eyewear[key]["priceValue"]:
            return
    eyewear[key] = item


# Tipi di capo non riconosciuti, per aggiungere le parole che mancano.
UNKNOWN_KINDS = collections.Counter()


def tidy_name(name, brands, colour):
    """Il nome da mostrare, senza il brand davanti e il colore in fondo (già mostrati a parte):
    "NeroGiardini Outlet - Stivali Donna in Pelle - Cuoio" diventa "Stivali Donna in Pelle"."""
    text = name.strip()
    for brand in sorted({b for b in brands if b}, key=len, reverse=True):
        text = re.sub(r"^" + re.escape(brand) + r"(\s+outlet)?\s*[-–|:]\s*", "", text, flags=re.I)
    if colour:
        text = re.sub(r"\s*[-–]\s*" + re.escape(colour.strip()) + r"\s*$", "", text, flags=re.I)
    return text.strip(" -–|") or name


def handle(row, archetypes, known, brand_sections, stats, best, photos, eyewear=None):
    name = without_size(re.sub(r"\s+", " ", pick(row, "name")))
    image = https(pick(row, "image"))
    link = pick(row, "link")
    affiliate = pick(row, "affiliate")
    if not name or not image.startswith("https://") or not (link or affiliate):
        stats["senza nome, foto o link"] += 1
        return
    if not in_stock(pick(row, "stock")):
        stats["non disponibili"] += 1
        return

    raw_brand = pick(row, "brand")
    brand = brand_of(raw_brand or pick(row, "store"), known)
    # Senza il brand: "Polo Ralph Lauren", "Nude Project" o "Stone Island" non sono un capo o un colore.
    brand_words = {simplify(raw_brand), simplify(brand)} - {""}
    clean = without_brand(simplify(name), brand_words)
    category = simplify(pick(row, "category"))

    if KIDS.search(f"{clean} {category} {simplify(pick(row, 'gender'))}"):
        stats["bambini"] += 1
        return
    if eyewear is not None and (EYEWEAR.search(clean) or (not family_of(clean) and EYEWEAR.search(category))):
        handle_eyewear(row, name, clean, category, brand, image, link, affiliate, stats, eyewear, photos)
        return
    if (SKIP.search(clean) and not SKIP_EXCEPTIONS.search(clean)) or (not family_of(clean) and SKIP.search(category)):
        stats["non abbigliamento"] += 1
        return
    kind = archetype_of(clean, category)
    if kind not in archetypes:
        stats["tipo di capo non riconosciuto"] += 1
        # Le prime parole del nome: lì c'è il tipo di capo, così si vede quale parola manca.
        UNKNOWN_KINDS[" ".join(clean.split()[:2])] += 1
        return
    base = archetypes[kind]

    # Prima la colonna del colore, poi il codice articolo (alcuni negozi ci scrivono il colore,
    # per esempio "MAD216F0215146 BLU NOTTE"), per ultimo il nome: "Dolcevita Platinum" è una linea,
    # non un colore.
    color_name, hexcode = color_of(without_brand(simplify(pick(row, "color")), brand_words),
                                   simplify(pick(row, "mpn")), clean)
    if not hexcode:
        stats["colore non riconosciuto"] += 1
        return
    metal = METALS.get(color_name)
    if base["target"] == "jewelry" and not metal and not kind.startswith("g_pearl"):
        stats["gioiello senza metallo riconosciuto"] += 1
        return

    price, currency = parse_price(pick(row, "sale") or pick(row, "price"))
    currency = (pick(row, "currency") or currency or "EUR").upper()
    if not price or price <= 0 or currency != "EUR":
        stats["prezzo mancante o non in euro"] += 1
        return

    page = simplify(urllib.parse.urlparse(link or affiliate).path)
    section = section_of(gender_text(row), f"{clean} {category} {page}")
    if base["section"] != "unisex":
        # Capo tipo solo da donna (gonne, décolleté...): basta il capo tipo.
        if section not in ("", "unisex", base["section"]):
            stats["capo da donna nella sezione uomo"] += 1
            return
        section = base["section"]
    elif not section:
        # Il feed non lo dice: vale il brand se veste solo donna o solo uomo, altrimenti il capo resta fuori.
        section = brand_sections.get(simplify(brand), "")
        if not section:
            stats["donna o uomo non indicato"] += 1
            return

    url = link or affiliate
    store = pick(row, "store") or re.sub(r"^www\.", "", urllib.parse.urlparse(link).netloc) or brand
    item = {
        "id": "p_" + hashlib.sha1(f"{store}|{name}|{color_name}|{url}".encode()).hexdigest()[:12],
        "kind": kind,
        "target": base["target"],
        "section": section,
        "name": tidy_name(name, {raw_brand, brand}, pick(row, "color"))[:90],
        "styles": base.get("styles", []),
        "art": base.get("art"),
        "brand": brand or store,
        "store": store,
        "colorName": color_name,
        "hex": hexcode,
        "url": url,
        "image": image,
        "price": price_label(price),
        "priceValue": round(price, 2),
    }
    if affiliate:
        item["affiliateUrl"] = affiliate
    ean = re.sub(r"\D", "", pick(row, "ean"))
    if len(ean) >= 8:
        item["ean"] = ean
    mpn = pick(row, "mpn")
    if mpn:
        item["mpn"] = mpn[:40]
    if base.get("fits"):
        item["fits"] = base["fits"]
    if base.get("trend"):
        item["trend"] = True
    if metal:
        item["metal"] = metal

    # Stesso capo in più taglie o negozi: resta il prezzo più basso. La stessa foto è lo stesso capo.
    key = (simplify(item["brand"]), simplify(name), color_name, section)
    key = photos.setdefault(image, key)
    if key in best:
        stats["doppioni (taglie o altri negozi)"] += 1
        if item["priceValue"] >= best[key]["priceValue"]:
            return
    best[key] = item


def main():
    args = [a for a in sys.argv[1:] if a != "--forza"]
    force = "--forza" in sys.argv
    catalog_path = pathlib.Path(args[0]) if args else HERE / "catalog.json"
    out_path = pathlib.Path(args[1]) if len(args) > 1 else catalog_path.with_name("prodotti.json")
    sources = args[2:] or [s for s in re.split(r"\s+", os.environ.get("FEED_URLS", "")) if s]
    if not sources:
        sys.exit("Nessun feed: indica file o indirizzi, oppure la variabile FEED_URLS.")

    catalog = json.loads(catalog_path.read_text())
    archetypes = {i["id"]: i for i in catalog["items"] if "brand" not in i}
    known = {}
    brand_sections = {}  # brand che vestono solo donna o solo uomo
    for b in catalog.get("brands", []):
        for alias in [b["name"]] + b.get("aka", []):
            known.setdefault(simplify(alias), b["name"])
        if len(b.get("sections", [])) == 1:
            brand_sections[simplify(b["name"])] = b["sections"][0]

    stats = collections.Counter()
    best = {}
    photos = {}
    eyewear = {}
    for number, source in enumerate(sources, 1):
        rows = 0
        columns = []
        genders = collections.Counter()
        categories = collections.Counter()
        try:
            for row in read_rows(source):
                rows += 1
                if rows == 1:
                    columns = [c for c in row.keys() if isinstance(c, str)]
                genders[simplify(gender_text(row))[:40] or "(vuoto)"] += 1
                categories[simplify(pick(row, "category"))[:60] or "(vuoto)"] += 1
                handle(row, archetypes, known, brand_sections, stats, best, photos, eyewear)
            print(f"Feed {number}: {rows} righe")
            # Diagnosi: nomi delle colonne e valori più comuni di sesso e categoria (niente chiavi né link).
            print(f"  colonne: {', '.join(columns)}")
            print(f"  donna/uomo: {dict(genders.most_common(8))}")
            print(f"  categorie: {dict(categories.most_common(12))}")
        except Exception as error:  # un feed non raggiungibile non blocca gli altri
            print(f"Feed {number} non letto del tutto ({error.__class__.__name__}: {str(error)[:80]})")
            stats["feed non letti"] += 1
        stats["righe lette"] += rows

    # Al massimo MAX_PER_GROUP prodotti per tipo di capo, sezione e colore: scelta varia e stabile.
    per_group = collections.Counter()
    items = []
    for item in sorted(best.values(), key=lambda i: i["id"]):
        group = (item["kind"], item["section"], item["colorName"])
        if per_group[group] >= MAX_PER_GROUP or len(items) >= MAX_TOTAL:
            stats["oltre il limite per tipo e colore"] += 1
            continue
        per_group[group] += 1
        items.append(item)
    items.sort(key=lambda i: (i["target"], i["kind"], i["id"]))

    print(f"\n{len(items)} prodotti pronti. Per categoria: {dict(collections.Counter(i['target'] for i in items))}")
    for reason, count in stats.most_common():
        print(f"  {reason}: {count}")
    if UNKNOWN_KINDS:
        print(f"  inizi dei nomi con tipo di capo non riconosciuto: {dict(UNKNOWN_KINDS.most_common(30))}")

    glasses = pick_eyewear(eyewear.values(), stats)
    print(f"{len(glasses)} occhiali pronti. Per forma: {dict(collections.Counter(i['shape'] for i in glasses))}")
    print(f"  per brand: {dict(collections.Counter(i['brand'] for i in glasses).most_common(12))}")
    if UNKNOWN_SHAPES:
        print("  esempi senza forma riconosciuta: " + " | ".join(UNKNOWN_SHAPES))
        print(f"  finali dei nomi senza forma: {dict(UNKNOWN_ENDINGS.most_common(25))}")

    write_if_changed(out_path, items, stats, force)
    # Gli occhiali in un file a parte: le versioni dell'app senza la vetrina degli occhiali non li leggono.
    write_if_changed(out_path.with_name("occhiali.json"), glasses, stats, force)


def pick_eyewear(all_glasses, stats):
    """Al massimo MAX_EYEWEAR_PER_GROUP per forma, tipo, sezione e colore, poi a turno tra forme,
    tipi e sezioni fino a MAX_EYEWEAR: nessuna forma resta fuori perché viene dopo in ordine alfabetico."""
    per_group = collections.Counter()
    buckets = collections.defaultdict(list)
    for item in sorted(all_glasses, key=lambda i: i["id"]):
        group = (item["shape"], item["kind"], item["section"], item["colorName"])
        if per_group[group] >= MAX_EYEWEAR_PER_GROUP:
            stats["occhiali: oltre il limite per forma e colore"] += 1
            continue
        per_group[group] += 1
        buckets[(item["shape"], item["kind"], item["section"])].append(item)
    chosen = []
    queues = [collections.deque(b) for _, b in sorted(buckets.items())]
    while queues and len(chosen) < MAX_EYEWEAR:
        for queue in list(queues):
            if len(chosen) >= MAX_EYEWEAR:
                break
            chosen.append(queue.popleft())
            if not queue:
                queues.remove(queue)
    stats["occhiali: oltre il limite totale"] += sum(len(q) for q in queues)
    return sorted(chosen, key=lambda i: (i["shape"], i["id"]))


def write_if_changed(path, items, stats, force):
    previous = []
    if path.exists():
        try:
            previous = json.loads(path.read_text()).get("items", [])
        except (ValueError, AttributeError):
            previous = []
    if previous and len(items) < len(previous) / 2 and stats["feed non letti"] and not force:
        sys.exit(f"\nATTENZIONE: {path.name}: {len(items)} prodotti contro {len(previous)} di prima e un feed "
                 "non ha risposto: file non sostituito (usa --forza per sostituirlo).")
    if items == previous and path.exists():
        print(f"\n{path.name}: nessun cambiamento.")
        return
    data = {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "items": items,
    }
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"\nScritto {path.name} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
