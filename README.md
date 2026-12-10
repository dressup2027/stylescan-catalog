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
Gli indirizzi dei feed vanno nel segreto `FEED_URLS` (Settings > Secrets and variables > Actions),
uno per riga: contengono la chiave Awin e non devono mai finire nel codice.
Lo script tiene solo capi disponibili, con foto e prezzo in euro, e riconosce tipo di capo, colore e donna/uomo.
Se un giorno i prodotti risultano meno della metà del giorno prima (per esempio un feed non risponde),
il file non viene sostituito. Per provarlo a mano con un feed scaricato:
```
python3 importa_prodotti.py catalog.json prodotti.json feed.csv
```
