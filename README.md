# Catalogo di StyleScan

Questo repository contiene il catalogo che l'app StyleScan scarica a ogni avvio:
stili di abbigliamento, brand, capi tipo e palette delle 12 stagioni dell'armocromia
(più le 4 stagioni usate dalle versioni precedenti dell'app, che restano per compatibilità).
Aggiornarlo qui cambia i consigli nell'app senza pubblicare una nuova versione.

## File
| File | Contenuto |
|---|---|
| `catalog.json` | Il catalogo letto dall'app. Non modificarlo a mano: si genera con lo script. |
| `crea_catalogo.py` | Stili, brand e capi tipo da modificare. Eseguilo per rigenerare `catalog.json`. |
| `verifica_catalogo.py` | Controlla il catalogo e simula i consigli per tutte le combinazioni. |
| `TENDENZE.md` | Registro degli aggiornamenti mensili, con le fonti. |
| `prodotti.json` | I prodotti veri dei negozi affiliati: foto, prezzo, colore e link. Si crea da solo ogni giorno. |
| `importa_prodotti.py` | Legge i feed dei negozi (Awin) e scrive `prodotti.json`. |
| `.github/workflows/prodotti.yml` | L'aggiornamento giornaliero dei prodotti. |

## Aggiornare a mano
```
python3 crea_catalogo.py catalog.json
python3 verifica_catalogo.py catalog.json
```
Pubblica solo se la verifica dice OK.

## Aggiornamento mensile
Ogni mese una ricerca automatica sulle tendenze (riviste di moda, Lyst Index, articoli sui trend di TikTok e Instagram)
propone le modifiche come pull request. Approvandola (Merge), l'app usa il nuovo catalogo dal prossimo avvio.

## Prodotti veri (foto, prezzi e link)
Ogni giorno GitHub Actions scarica i feed dei negozi affiliati e riscrive `prodotti.json`.
Gli indirizzi dei feed vanno nei segreti `FEED_URLS`, `FEED_URLS_2` e `FEED_URLS_3` (Settings > Secrets and
variables > Actions), uno per riga: contengono la chiave Awin e non devono mai finire nel codice.
Un segreto non si può rileggere, quindi per un feed nuovo si riempie il primo segreto libero.
Feed in formati diversi (Google e Awin classico) non stanno nello stesso link di Create-a-Feed: un link per formato.
Lo script tiene solo capi disponibili, con foto e prezzo in euro, e riconosce tipo di capo, colore e donna/uomo.
Un capo di cui il feed non dice se è da donna o da uomo resta fuori (salvo capi tipo solo da donna o brand
che vestono solo donna o solo uomo): niente "unisex" a caso. Lo stesso capo in più taglie diventa un solo prodotto.
Nel log di ogni giorno ci sono le colonne del feed e i valori più comuni di sesso e categoria, per capire
perché un capo resta fuori.
Se un feed non risponde e i prodotti risultano meno della metà del giorno prima, il file non viene sostituito.

Gli occhiali (da sole e da vista) finiscono in `occhiali.json`, con la forma della montatura (aviator, rotondi,
cat-eye…) e la finitura (colore, metallo, tartaruga, cristallo): li mostra la scheda Occhiali dell'app, dalla build 6.
La forma viene dal nome, dal modello (`product_model`), dal codice dei modelli Ray-Ban più noti (RB2140 è un
wayfarer, RB3025 un aviator…) o da frasi della descrizione come "montatura tonda" (non "per visi tondi").
Un paio senza forma riconoscibile resta fuori e il log ne mostra alcuni esempi; senza donna/uomo conta come unisex.
Le misure dello stesso modello con la stessa foto diventano un paio solo. Ogni paio ha anche il suo EAN (codice a barre), quando il feed lo dà: serve per abbinarlo al modello 3D vero in archivi come Fittingbox. Al massimo 12 paia per forma, tipo,
sezione e colore e 3000 in tutto, scelti a turno tra le forme.
Nell'app "Prova in 3D" usa il modello 3D generico di DressUp con la forma e il colore del paio, non il modello
3D del produttore: i feed non contengono modelli 3D.

Nell'app i prodotti dei negozi non hanno vantaggi per essere affiliati: entrano solo se rispettano sesso,
stile, budget e palette dell'utente, al massimo uno ogni tre consigli per negozio, alternati ai capi consigliati.

Per provarlo a mano con un feed scaricato:
```
python3 importa_prodotti.py catalog.json prodotti.json feed.csv
```
