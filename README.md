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

## Aggiornare a mano
```
python3 crea_catalogo.py catalog.json
python3 verifica_catalogo.py catalog.json
```
Pubblica solo se la verifica dice OK.

## Aggiornamento mensile
Ogni mese una ricerca automatica sulle tendenze (riviste di moda, Lyst Index, articoli sui trend di TikTok e Instagram)
propone le modifiche come pull request. Approvandola (Merge), l'app usa il nuovo catalogo dal prossimo avvio.
