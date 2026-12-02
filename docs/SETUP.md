# Configurazione gratuita Windows

Python 3.11, Git, LM Studio (uso personale gratuito), modello vision compatibile con Vulkan. Per SearXNG usare Docker Desktop se si rientra nei termini gratuiti oppure un runtime gratuito compatibile con Compose, ad esempio Podman. Avviare avvia_ricerca.bat con Docker oppure eseguire il comando Compose equivalente. SearXNG risponde su http://127.0.0.1:8080. Non esporre il servizio in rete. I motori a monte possono limitare le richieste.

Il recupero automatico va utilizzato solo su siti che lo consentono; non aggirare CAPTCHA o blocchi. Nessuna garanzia di copertura. Il controllo DNS preliminare non protegge completamente da DNS rebinding: non esporre l'app come servizio pubblico.

Test: .venv\Scripts\python.exe -m unittest discover -s tests -v
