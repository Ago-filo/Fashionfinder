# Fashionfinder

Prototipo di ricerca visuale di abbigliamento, con AI locale e filtri rigorosi. Nessuna API a pagamento obbligatoria.

## Windows
1. Installa Python 3.11 e LM Studio. Carica un modello vision compatibile con Vulkan e avvia il server locale sulla porta 1234.
2. Esegui `installa.bat`. Per il confronto visivo opzionale esegui anche `installa_vision.bat` (download iniziale dei pesi del modello).
3. Configura SearXNG con un runtime Compose gratuito compatibile; vedi [guida](docs/SETUP.md). Avvia `avvia_ricerca.bat` se usi Docker.
4. Esegui `diagnostica.bat`, poi `avvia.bat`.
5. Carica una foto, inserisci le istruzioni, controlla le query prima di inviarle, cerca candidati, verifica le schede e conferma i vincoli. Avvia il confronto visivo se desiderato.

## Stato
Ricerca parallela, query per negozi, estrazione JSON-LD e testo HTML esplicitamente etichettato, filtri, confronto FashionCLIP CPU, ranking, preferiti, cronologia e cache SQLite sono implementati come prototipo. Non sono ancora collaudati end-to-end su Windows/AMD. Taglie e disponibilità sono dichiarazioni della pagina, non verifiche in tempo reale. Nessuna garanzia di copertura dei negozi.

## Privacy e limiti
La foto resta locale. Le query testuali vengono inviate ai motori di ricerca; controllale prima dell'invio. I database locali contengono cronologia e preferiti. Non esporre l'app o SearXNG su Internet. Rispettare le condizioni dei siti; non aggirare blocchi. Il controllo DNS preliminare non elimina tutti i rischi di rete. I costi di elettricità e connessione non sono inclusi nella gratuità del software.

[Roadmap](ROADMAP.md) · Licenza MIT.
