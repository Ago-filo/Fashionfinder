# Fashionfinder — Roadmap approvata

Obiettivo: ricerca visuale di abbigliamento online, con AI locale, istruzioni in italiano, prezzi e composizioni verificabili. Nessuna API a pagamento obbligatoria. Target Windows, AMD RX 6700 XT (Vulkan), Ryzen 3600, 16 GB RAM. Foto elaborate localmente; solo query testuali inviate ai motori.

| Versione | Deliverable | Stato |
|---|---|---|
| 0.1 | UI Streamlit, installazione Windows, LM Studio, link shopping | Implementata, da collaudare |
| 0.2 | Client vision robusto, schema richieste, diagnostica AMD | In sviluppo |
| 0.3 | Ricerca gratuita SearXNG, deduplicazione, timeout, fonti alternative | Pianificata |
| 0.4 | Estrazione prezzi, valuta, composizioni, taglie, evidenze e disponibilità | Pianificata |
| 0.5 | FashionCLIP, embedding e confronto immagini | Pianificata |
| 0.6 | Filtri rigorosi e ranking personalizzabile | Pianificata |
| 0.7 | UI moderna, ritaglio, incolla screenshot, risultati progressivi e annullamento | Pianificata |
| 0.8 | Adattatori negozi e seconda mano, ove consentito | Pianificata |
| 0.9 | SQLite, cronologia, preferiti, cache, profili e monitoraggio prezzi | Pianificata |
| 1.0 | Test, benchmark Windows/AMD, documentazione e release | Pianificata |

## Criteri di accettazione
- Vincoli obbligatori precedono il ranking. Dati mancanti non equivalgono a zero e non passano filtri rigorosi.
- Prezzo e composizione accompagnati da fonte; distinguere tessuto principale, fodera e altre parti.
- Pesi iniziali ranking: somiglianza 60%, preferenze materiali 25%, prezzo 15%; configurabili.
- Modalità rapida (20–40 candidati), bilanciata (50–100), approfondita (150–300), obiettivi non garantiti.
- Negozi candidati: Zalando, COS, Massimo Dutti, Uniqlo, Mango, H&M, ARKET, ASOS, About You, Yoox, Vinted, Vestiaire Collective. Nessun aggiramento dei blocchi; rispettare condizioni e limiti.
- Test automatici offline e CI; test reali GPU e servizi sul PC dell'utente.
- Licenza MIT; dipendenze e modelli conservano le proprie licenze.
- Dopo v1.0: outfit completi, ricerca modificata, alternative al lusso, stile, qualità-prezzo, assistente conversazionale, guardaroba, etichette, accesso LAN protetto.
