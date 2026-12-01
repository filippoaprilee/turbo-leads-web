# TURBO LEADS WEB — Streamlit Community Cloud

Versione online dello scraper TURBO V3 con accesso username/password, selezione multipla geografica e CSV. **Nessun Mac acceso, nessun Docker e nessuna API key di pagamento richiesta** per la configurazione. L'app gira sul server gratuito di Streamlit Community Cloud, che può imporre limiti, sospensioni e restrizioni sulle chiamate automatizzate.

## Funzioni

- Login con **username e password** decisi dal proprietario (più utenti configurabili).
- Scelta di **uno o più comuni, province, regioni, zone geografiche** (Nord-ovest, Nord-est, Centro, Sud, Isole) o **selezione mista** che unisce tutte le aree scelte.
- Selezione di qualsiasi categoria o più categorie personalizzate; 24 categorie fitness preimpostate.
- Filtraggio **rigoroso** o **ampio** della categoria effettiva; esportazione dei risultati scartati.
- Download CSV compatibile Excel: `Nome;Comune;Telefono;Email`.
- Possibilità di interrompere l'elaborazione, rivedere il risultato parziale e scaricarlo.
- **Nessuna opzione per il recupero email:** il crawler per le email è disabilitato. La colonna Email è conservata solo per compatibilità; normalmente è vuota.
- Lotti limitati (massimo 200 ricerche), un solo lotto in esecuzione alla volta; lo stesso utente può ripetere una ricerca identica per tentare di proseguire finché il server conserva i file.

## Pubblicazione online, solo da browser (senza Terminale)

**1. GitHub**

- Accedi a https://github.com e crea un nuovo repository, ad esempio `turbo-leads-web` (meglio **privato**, per mantenere il codice non pubblico).
- Carica nella **radice** del repository `app.py`, `web_backend.py`, `turbo_scraper.py`, `requirements.txt`, `README.md`, `secrets.example.toml`, `.gitignore`, la cartella `.streamlit` con `config.toml`, eventualmente `tests/`.
- **NON caricare password nel repository.** Il file `secrets.example.toml` contiene soltanto valori fittizi.

**2. Streamlit Community Cloud**

- Vai su https://share.streamlit.io, entra con il tuo account e collega GitHub.
- Premi **Create app** → **Yup, I have an app**.
- Seleziona il repository, branch `main`, file principale `app.py`.
- Apri **Advanced settings** → **Secrets** e incolla **modificando entrambe le password**:

```toml
[users]
amministratore = "PASSWORD-FORTE-PER-TE-DA-CAMBIARE"
amico = "PASSWORD-FORTE-PER-L-AMICO-DA-CAMBIARE"
```

- Imposta Python **3.12** (se ti viene chiesto) e pubblica l'app. Avrai un indirizzo simile a `https://turbo-leads-web.streamlit.app` (è un esempio, l'URL effettivo dipende dal nome disponibile e dall'assegnazione del servizio).
- Imposta la **visibilità pubblica dell'app**, altrimenti Streamlit potrebbe richiedere un proprio login anche al tuo amico. **L'applicazione presenta comunque il tuo login username/password.** Il repository GitHub può restare privato.
- Condividi l'URL con il tuo amico assieme alle sue credenziali, usando un canale separato e sicuro.

**3. Gestione utenti**

Per aggiungere o cambiare un accesso, apri Streamlit Cloud → menu dell'app → **Settings** → **Secrets**. Aggiorna la sezione `[users]`. Non modificare il codice. Scegli password uniche e lunghe, preferibilmente 16+ caratteri.

## Istruzioni per l'utente finale

1. Apri l'URL e accedi.
2. Scegli `Comuni`, `Province`, `Regioni`, `Zone`, `Selezione mista` o `Tutta Italia`.
3. Seleziona più località nell'elenco, oppure unisci località diverse tramite la selezione mista.
4. Seleziona una o più categorie (es. `palestra`, `fisioterapista`, `centro estetico`) o digita categorie libere.
5. Lascia il filtro `rigoroso`, scegli un lotto da 40 a 100 e 2 lavoratori per il primo test. Clicca **Avvia raccolta**.
6. Quando appaiono le aziende, scarica il **CSV attività**; puoi scaricare anche risultati parziali.
7. Se la pagina si blocca per limite del servizio, ripeti lo stesso piano dopo aver riaperto l'app. Non c'è garanzia di conservazione dei dati tra i riavvii.

## Limiti reali: leggere prima di usarlo

- Il piano **Streamlit Community Cloud è gratuito** ma non è un server sempre acceso né offre lavoro continuativo garantito. Durante le sospensioni le ricerche si interrompono e il filesystem locale può essere perso. Se ti servono migliaia di lotti continuativi o conservazione sicura, serve un hosting adatto o un database esterno.
- Il motore di scraping usa l'endpoint non ufficiale di Google Maps del progetto MIT `sonagara-vashram/google-maps-scraper`, scaricato da GitHub al primo avvio dell'istanza. **Le richieste possono fallire**, essere limitate da Google o non funzionare dal server Streamlit. Non ci sono garanzie di numero di risultati né di velocità.
- **Termini Google Maps:** Google limita download massivi, copiatura e costruzione di elenchi di attività. Valuta i termini applicabili e usa fonti/licenze autorizzate per dataset da sfruttare commercialmente. I dati di contatto pubblici non autorizzano automaticamente invii promozionali: rispetta GDPR e normativa italiana su comunicazioni commerciali.
- Il filtro rigoroso scarta le schede senza categoria o con categoria non compatibile, quindi può produrre elenchi incompleti.
- `Zone` indica le **macrozone italiane**, non i quartieri: per quartieri o località specifiche scegli i relativi comuni.
- I CSV sono visibili soltanto attraverso la sessione loggata del rispettivo username, ma i file sono memorizzati **temporaneamente** sul filesystem del server. Per esigenze di riservatezza elevate serve un'infrastruttura privata.

## Struttura

- `app.py`: interfaccia web, login, selezioni, download.
- `web_backend.py`: selezione territoriale, controlli di sicurezza e gestione di lotti in thread.
- `turbo_scraper.py`: motore della V3, categorie, filtro e preparazione CSV.
- `requirements.txt`: dipendenze installate automaticamente da Streamlit.
- `.streamlit/config.toml`: tema.
- `secrets.example.toml`: **soltanto modello** per impostare gli account.
- `tests/test_web_backend.py`: test senza richieste a Google Maps.

## Test locali (facoltativi)

```bash
python3 -m unittest discover -s tests -v
```

Per avviare sul proprio computer **solo per un test facoltativo**, non richiesto in produzione:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Il collaudo in rete contro Google Maps va eseguito **dopo il deploy**: qui sono state verificate soltanto la logica, la correttezza locale e l'esportazione dei file.


## V8 - Conservare le ricerche gratuitamente

Il disco di Streamlit Community Cloud non e' permanente. Per proseguire
dopo un riavvio serve un backup precedente: scaricato come file, oppure
salvato automaticamente su un archivio esterno. Nessun metodo puo'
garantire un recupero senza almeno una delle due cose.

### Opzione 1: Backup ZIP manuale, senza configurazione

- Durante una ricerca seleziona Prepara backup ZIP completo e scaricalo.
- Dopo un riavvio vai su Backup delle ricerche, carica lo ZIP e premi Ripristina.
- Seleziona le stesse categorie, territorio e modalita' e premi Continua.
- Scarica nuovamente backup e CSV dopo ciascuna sessione.

La copia ZIP deve essere stata scaricata prima che il server perda i dati.

### Opzione 2: Backup automatico sul GitHub gia' collegato

Non richiede Cloudflare R2, Docker, un database o un servizio a pagamento.
GitHub e' comunque un servizio esterno a Streamlit, gia' in uso.

1. Crea su github.com/new un repository PRIVATO denominato turbo-leads-data
   e inizializzalo con README (branch main).
2. GitHub Settings > Developer settings > Personal access tokens >
   Fine-grained tokens: crea un token limitato a quel repository
   con permesso Contents: Read and write.
3. Streamlit Community Cloud > pipps-maben > Settings > Secrets:
   mantieni la sezione users esistente e aggiungi:

   [github_storage]
   repo = "filippoaprilee/turbo-leads-data"
   branch = "main"
   token = "IL_TUO_TOKEN_FINE_GRAINED"

4. Salva i Secrets e riavvia l'app.
5. Lo stato SQLite e i CSV vengono salvati automaticamente dopo ogni
   gruppo di ricerche. Alla ripresa basta reimpostare la stessa ricerca:
   il checkpoint privato viene caricato prima del lavoro.
6. Dalla sezione Backup puoi inoltre elencare e ripristinare le ricerche
   archiviate e scaricarne il CSV.

IMPORTANTE: il repository del codice turbo-leads-web e' PUBBLICO:
NON inserirvi token, numeri di telefono o backup. Il programma
rifiuta di caricare dati in un repository GitHub pubblico.
I backup sono separati per username e piano.

Limite operativo: max 15 MB di backup compresso per piano. Il servizio
gratuito puo' interrompere l'operazione prima del checkpoint seguente.
GitHub conserva la cronologia dei commit e applica limiti di spazio/API.
Non e' garantita la copertura completa delle schede Google Maps.


## Ricerca continua (web e terminale)

La ricerca web passa automaticamente al gruppo successivo, senza il vecchio limite di sei gruppi o dieci minuti. Si arresta a piano terminato, su richiesta, se il motore segnala un blocco protettivo oppure se non avanza. Streamlit Community Cloud può comunque sospendere o riavviare il processo; nessuna garanzia di esecuzione 24/7.

Per eseguire sul Mac, clonare il branch main e installare requirements.txt in un virtualenv:

```bash
git clone --branch main https://github.com/filippoaprilee/turbo-leads-web.git
cd turbo-leads-web
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
caffeinate -i .venv/bin/python turbo_locale.py --categoria 'autonoleggio,agenzia di noleggio moto,agenzia di noleggio scooter' --escludi 'Avis,Hertz,Europcar,Locauto,Sixt'
```

Senza filtri geografici si seleziona tutta Italia. Si possono usare --province LE,BR oppure --regioni Lombardia,Veneto oppure --comuni 'Lecce (LE), Milano (MI)'. Il CSV viene aggiornato in risultati/ e SQLite si conserva in stato/. Non eliminare queste cartelle. Non avviare due processi per lo stesso piano.

Per usare un profilo JSON esportato dal sito:

```bash
caffeinate -i .venv/bin/python turbo_locale.py --profilo ~/Downloads/turbo_leads_preferenze.json
```

Per importare un backup ZIP del sito (usare lo stesso username):

```bash
caffeinate -i .venv/bin/python turbo_locale.py --utente pipps --ripristina ~/Downloads/backup.zip
```

Per proseguire una ricerca locale interrotta: ripetere lo stesso comando, oppure usare --riprendi (con --utente pipps se il piano appartiene a quell'utente). Ctrl+C richiede l'arresto e il salvataggio dei dati disponibili. Caffeinate impedisce lo stop automatico per inattività durante l'esecuzione, ma non lo spegnimento o la sospensione manuale. I risultati restano locali. La copertura delle fonti non è garantita, e occorre rispettare condizioni d'uso e limiti di accesso delle fonti.


## Avvio locale pronto all'uso (Mac)

Scarica il ZIP del branch main da GitHub, estrailo e apri Terminale. È sufficiente Python 3.11 o superiore (consigliato Python 3.12 da python.org). Non servono Git, Docker, Streamlit, token o account cloud per usare la modalità locale.

```bash
cd "$HOME/Downloads/turbo-leads-web-main"
bash avvia.command
```

Il launcher prepara automaticamente l'ambiente Python e installa le dipendenze gratuite alla prima esecuzione. Impedisce la sospensione automatica per inattività durante il lavoro con caffeinate su macOS. Il motore elabora tutte le ricerche pendenti in un'unica coda, senza limite di lotti; resta soggetto alle protezioni della fonte, allo stop manuale, alla rete e ai limiti del computer. Le richieste non vengono accelerate aggirando tali protezioni.

Profilo iniziale: tutta Italia, ricerca Approfondita, categorie autonoleggio, agenzia di noleggio auto, agenzia di noleggio moto e agenzia di noleggio scooter, esclusione delle catene e dei marchi Hertz, Europcar, Avis, Locauto, Maggiore, Sicilybycar, Guglielmirent, Galdierirent, Facilerent, Noleggiare, Sixt e National Car Rental. Filtro rigoroso; nessun recupero email. Sono le preferenze ricostruite dalla configurazione riportata in chat, non una lettura diretta del sito. Se esiste un profilo JSON esportato dal sito nella cartella Downloads o un file preferenze_locale.json nella cartella del programma, viene usato al posto del profilo iniziale per i nuovi piani.

Ripeti lo stesso comando per riprendere l'ultimo piano. Per visualizzare il piano senza richieste, usa `bash avvia.command --piano`. Per importare un backup portatile del sito, usa `bash avvia.command --utente pipps --ripristina /percorso/backup.zip` e riprendi con `bash avvia.command --utente pipps`. Per leggere un profilo differente, usa `bash avvia.command --profilo /percorso/profilo.json`.

Il CSV viene aggiornato periodicamente dalla fonte SQLite (intervallo adattivo 30-120 secondi), e integralmente al termine; risultati e stato rimangono nelle cartelle risultati/ e stato/. Ctrl+C chiede di interrompere e salvare. Non eliminare queste cartelle. Non spegnere il Mac durante la ricerca. Per cambiare le preferenze iniziali senza cancellare lo stato, usa --nuova oppure --profilo. L'eventuale completamento del piano non dimostra che tutte le aziende esistenti siano state trovate.
