# Fashionfinder

Ricerca visuale di abbigliamento con AI locale, filtri per materiali e prezzo.

## Avvio Windows
1. Installa Python 3.11 e LM Studio.
2. In LM Studio scarica un modello vision compatibile (es. Qwen2.5-VL 7B quantizzato con supporto immagini), seleziona Vulkan e avvia il server locale sulla porta 1234.
3. Esegui `installa.bat`, poi `avvia.bat`.
4. Carica una foto e inserisci le preferenze.

## MVP
Analisi locale della foto, generazione di query, ricerca tramite link web o istanza SearXNG configurata dall'utente. I risultati SearXNG sono candidati non verificati: non garantiscono prezzo, composizione o disponibilità.

## Roadmap
- Estrazione verificabile di prezzo e composizione dalle schede prodotto.
- Filtri rigorosi (escludere valori sconosciuti).
- FashionCLIP per ordinamento visuale.
- Cache, preferiti, taglie e marketplace.

Nessuna chiave a pagamento necessaria. Non pubblicare immagini personali, credenziali o database. Rispettare le condizioni dei siti. La ricerca invia parole chiave al motore scelto, non la foto. Prototipo non ancora testato su Windows/AMD.
