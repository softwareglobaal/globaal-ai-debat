# ai-debat: instructies voor Claude

Dit bestand is voor de Claude Code-sessie die deze app installeert of onderhoudt. Wat de
app doet staat in [README.md](README.md). Lees dat eerst.

## Wie doet wat

- **Jij (Claude)** voert de installatie uit en controleert na elke stap zelf of hij
  gelukt is. Meld pas "klaar" als alle controles onderaan groen zijn.
- **De gebruiker** doet de twee logins zelf in de browser. Vraag nooit om een wachtwoord,
  token of code en typ er nooit een in. Geef het commando, wacht tot de gebruiker zegt dat
  het gelukt is, en controleer het dan zelf.

## Installatie

Werk van boven naar beneden. Gaat een controle mis, los dat eerst op; ga niet door.

### 1. Voorwaarden

```
python --version      # 3.10 of hoger (op macOS/Linux: python3)
node --version        # nodig voor npm
git --version
claude --version      # Claude Code zelf
```

Ontbreekt er iets, installeer het met de gebruikelijke weg voor het besturingssysteem en
vraag de gebruiker om toestemming voor je iets systeembreed installeert.

Claude Code ouder dan 2.1.251 kan het model `fable` niet gebruiken. Dat is geen blokkade,
de andere modellen werken wel; `controleer_modellen.py` sluit `fable` dan vanzelf uit.
Werk Claude Code niet bij vanuit de sessie die je zelf draagt.

### 2. Codex CLI

```
npm install -g @openai/codex
codex --version
```

### 3. Logins (de gebruiker doet dit)

Codex:

```
codex login
```

Dit opent de browser; de gebruiker logt in met zijn ChatGPT-account. Elk ChatGPT-plan
werkt, ook het gratis. Controle, die moet je zelf doen:

```
codex login status          # verwacht: "Logged in using ChatGPT"
```

Claude: de CLI die jij draait is meestal al ingelogd. Controleer het met de rooktest in
stap 5. Geeft die "OAuth session expired" of "Failed to authenticate", laat de gebruiker
dan in een eigen terminal `claude` starten en `/login` doen.

### 4. Python-omgeving

Windows:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

macOS en Linux:

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
chmod +x start.sh
```

Gebruik daarna overal de python uit `.venv`. De startscripts doen dat vanzelf.

### 5. Rooktest per kant

```
python test_kant.py claude
python test_kant.py codex
```

Elk moet een korte Nederlandse tekst over koffie teruggeven. Een foutmelding over
authenticatie betekent: terug naar stap 3.

### 6. Modellen vaststellen

```
python controleer_modellen.py
```

Dit probeert per model een vraag van een paar woorden en schrijft `modellen.json` met
alleen de modellen die op deze machine werken. Het weigert te schrijven als een kant
helemaal niets heeft; dat is bijna altijd een verlopen login. Laat de uitvoer aan de
gebruiker zien: welke modellen werken en welke geweigerd zijn.

### 7. Starten

Windows: `start.cmd`. macOS en Linux: `./start.sh`.

De browser opent op http://127.0.0.1:8099. Controleer zelf:

```
curl -s http://127.0.0.1:8099/api/modellen      # "gecontroleerd_op" moet een datum zijn
curl -s http://127.0.0.1:8099/api/onderwerpen   # bevat voorbeeld-consolidatie.json
```

**Start de server nooit via een preview- of launch-functie van een IDE of van Claude
Code zelf.** Daar blijven de `claude`-subprocessen stil hangen op het lezen van hun
login: CPU vlak, geen fout, geen voortgang. Altijd via een gewone terminal of het
startscript.

### 8. Eerste debat

Kies in de interface `voorbeeld-consolidatie`, zet Beurten op 4 en start. Na ongeveer
twee minuten moeten er vier beurten staan, afwisselend Claude en ChatGPT. Pas dan is de
installatie klaar.

## Klaar betekent

- [ ] `codex login status` zegt ingelogd met ChatGPT
- [ ] beide rooktests geven tekst terug
- [ ] `modellen.json` bestaat en heeft minstens een model per kant
- [ ] de pagina laadt op http://127.0.0.1:8099
- [ ] een debat van 4 beurten is volledig doorgelopen

Meld aan de gebruiker welke modellen werken, en waar de app staat.

## Regels bij gebruik en onderhoud

- **Geen tools in debatmodus.** Beide kanten draaien zonder tools: Claude met
  `--safe-mode --tools ""`, Codex met `--sandbox read-only`. Een debatdeelnemer met tools
  is een prompt-injectiekanaal, want hij leest de tekst van de ander.
- **Bash blijft standaard uit in opdrachtmodus.** De uitvoerder krijgt testuitvoer binnen;
  met Bash aan kan een zin daarin een commando worden. Het vinkje in de interface is een
  bewuste keuze van de gebruiker per opdracht, niet iets om standaard aan te zetten.
- **Geen reviewer in opdrachtmodus.** Eruit gehaald op 16-10-2026 na een testset
  (`Claude\ai-debat-testset\uitslag.md`): ook met de volledige bestanden werd het resultaat
  nergens beter dan Claude alleen. Niet terugzetten zonder een nieuwe testset die aantoont
  dat het duo op elke opdracht minstens zo goed is.
- **Opdrachtmodus werkt alleen in een git-worktree.** Nooit in de werkende map van de
  gebruiker, nooit pushen, nooit deployen. De worktree blijft staan; de gebruiker beslist.
- **Het testcommando komt alleen van de gebruiker.** De app draait het zelf, nooit een
  model. Het voert wel code uit die de uitvoerder schreef; leeg betekent niet testen.
- **Elke run eindigt in velden.** Opdracht: `resultaat.json`. Debat: `vonnis.json`. Een
  nieuwe afsluitregel voor een model (zoals `STANDPUNT:`) wordt alleen op de laatste regel
  gelezen; ontbreekt hij, dan stopt er niets vroegtijdig.
- **Wat naar OpenAI gaat.** Alles in `context` en `briefing` gaat mee naar de
  ChatGPT-kant. Geen hostnamen, IP-adressen, e-mailadressen, sleutels of persoonsgegevens.
  De briefing-scan waarschuwt, maar haalt niets weg.
- **Loopback is geen afscherming.** Elke website in de browser kan naar 127.0.0.1
  posten. `web.alleen_eigen_pagina` weigert daarom elk schrijvend verzoek dat geen
  `application/json` is, van een andere `Origin` komt of een vreemde `Host` draagt.
  Nooit versoepelen; `test_grendels.py` bewaakt het.
- **De uitvoerder draait met `acceptEdits`, nooit met `bypassPermissions`.** Dan kan hij
  alleen in zijn worktree schrijven. Bash wordt apart toegestaan via het vinkje.
- **Na elke wijziging:** `python -m unittest test_grendels test_ronde test_codex_sh test_meting test_overleg test_brug -v`.
  Moet groen zijn voor je commit; de CI draait hetzelfde.
- **Codex-rondes lopen via `codex.sh`.** Claude roept Codex buiten de interface aan met
  `~/.claude/tools/codex.sh` (een symlink naar `codex.sh` hier). Elke ronde komt via `ronde.py`
  als run in `runs/` en dus in het dashboard. Werkafspraken: Prive met Claude, "Werkafspraken
  Claude en Codex", hoogste versie.
- **De overleg-brug start als sidecar van Antigravity.** Installeer eenmalig met
  `installeer_sidecar.sh` en zet `overleg-brug` zo nodig aan in Antigravity > Automations.
  De installateur wacht maximaal 60 s op een levende sidecar, als hoofd of reserve.
  Een reserve schrijft `reserve.<pid>.json`, probeert het slot elke 0,5 s en houdt de
  voorcontrole levend tijdens overname. Staat een oude terminal-luisteraar zonder
  lopende taak in de weg, dan pauzeert de installateur hem met `STOP`, controleert opnieuw
  dezelfde PID, opdrachtregel en lege `wachtrij/` en `bezig/`, en stuurt pas dan `INT` + `CONT`.
  Een onderbroken installateur hervat een gepauzeerde luisteraar altijd;
  `--laat-staan` slaat dit over en `--niet-wachten` toont direct de status. Een luisteraar
  stopt zelf bij verouderde toegang of een verdwenen ouder (exitcode 3). `SIGTERM`,
  `SIGHUP` en Ctrl+C stoppen na de lopende bestandswissel; een lopende taak krijgt met
  bewaarde log exitcode 130. Een opvolger bewaart een al geschreven eindstatus in `bezig/`;
  alleen onafgeronde taken krijgen exitcode 3. Wachtende indieners herstellen een geclaimde
  taak zelf als geen brug of reserve leeft en het luisterslot vrij is; ongeclaimde taken
  worden dan ingetrokken. Heartbeat en Gemini-RPC sturen het token alleen naar loopback
  met poort, zonder proxy of HTTP-omleiding.
  Pas Antigravity's `config.json` nooit aan om een sidecar aan te zetten. Antigravity 2.x
  voert `.vscode/tasks.json` niet uit.
- **Nu stoppen deelt het processlot met registratie en afmelding.** `stop_proces` stuurt
  alleen een groepssignaal zolang de procesleider nog niet is opgeruimd; een zombie houdt
  zijn groepsnummer nog bezet. Roep hiervoor geen `poll()` aan.
- **`innerHTML` krijgt alleen vaste tekst.** Alles uit een run (titels, sprekers,
  bestandsnamen uit een diff, antwoorden) gaat via `textContent`; `+=`, `outerHTML`,
  `insertAdjacentHTML` en `document.write` zijn verboden. `test_ronde.py` bewaakt het.
- **Een ronde heeft precies een uitkomst** (CONTROLE of FOUT) en een slot van het
  besturingssysteem per ronde (`flock`, op Windows `msvcrt`). Geen eigen verlooptijd terugzetten:
  dat liet een tweede schrijver het slot afpakken (Codex-controle 2, D08).
- **Draai dit lokaal.** De logins staan op deze machine. Niet op een server zetten
  zonder dat de gebruiker daar bewust voor kiest; dan moeten de logins daar opnieuw en
  deelt die server de abonnementen.

## Bekende valkuilen

Dit zijn dingen die al een keer tijd hebben gekost. Kijk hier eerst.

| verschijnsel | oorzaak | oplossing |
| --- | --- | --- |
| `FileNotFoundError` bij het starten van codex op Windows | `codex` is een `.CMD`-shim; Python 3.13 start die niet op naam alleen | `debat.vind()` zoekt het volledige pad op met `shutil.which`; altijd die gebruiken |
| beurt blijft eindeloos "aan het schrijven" | server gestart via een preview-launcher | stoppen en via `start.cmd` of `start.sh` starten |
| "OAuth session expired" | Claude-login verlopen | gebruiker doet `/login` in een eigen `claude`-sessie |
| "Invalid API key" bij elke Claude-beurt | `ANTHROPIC_API_KEY` staat in de omgeving en wint van de abonnementslogin | `debat.omgeving()` haalt hem weg voor elke `claude`-aanroep; niet terugdraaien |
| "'codex' staat niet op PATH" terwijl het in je Claude Code-sessie wel werkt | codex is vanuit de Claude-desktopapp geïnstalleerd en staat in diens afgeschermde npm-map | `npm install -g @openai/codex` in een gewone terminal, daarna `codex login status` |
| Codex meldt dat het lezen van bestanden geblokkeerd is | geblokkeerd toegangsbeleid in `--sandbox read-only` op Windows (gezien 15-10-2026) | wat Codex moet zien, geef je mee in de prompt; niet oplossen door de sandbox te verruimen |
| model staat in de lijst maar geeft een fout | lijst niet gecontroleerd op deze machine | `python controleer_modellen.py` |
| Bewaren in het onderwerpvenster doet niets | het `close`-event van `<dialog>` vuurt niet betrouwbaar | acties hangen aan de klik op de knop; niet terug naar het close-event |
| element met `hidden` blijft zichtbaar | een klasse met `display: flex` wint van `hidden` | `[hidden] { display: none !important; }` staat in de CSS; laten staan |
| een map uit `.gitignore` zit toch in de briefing | git antwoordt met `/`, er werd naar `\` omgezet; op Windows maakte tekstmodus van `\n` een `\r\n` | `verkenner.genegeerd_door_git` gebruikt `-z` met bytes en vertaalt via `Path`; test draait op drie OS'en |
| na Nu stoppen blijft codex doorlopen (macOS) | alleen de ouder werd gedood | kinderen starten met `start_new_session`, stoppen met `os.killpg` |
| `claude` of `codex` niet gevonden bij start vanuit Finder | `~/.local/bin` en `/opt/homebrew/bin` niet op PATH | `start.sh` zet ze erbij; op macOS starten via `start.command` |
| accenten worden vreemde tekens in de console | Windows-console is geen UTF-8 | `debat.py` zet stdout op UTF-8; bestanden altijd met `encoding="utf-8"` |
| Codex draait door na een signaal aan `codex.sh` | python startte via een shellwrapper (pyenv, asdf): `$!` is de wrapper, Codex zit in een andere groep | de starter schrijft na `setsid` zijn pid (= groep) naar een tijdelijk bestand; de val stopt die groep (Codex-controle 3, D14) |
| halve ronde of FOUT als eerste beurt na een onderbreking | de ronde was zichtbaar voor ze af was | `ronde.nieuw` reserveert de naam met `mkdir` en zet `board.jsonl` er als laatste in met `os.replace`; zonder `board.jsonl` is een ronde onzichtbaar. Resten van een harde stop: `python ronde.py resten [--weg]` (Codex-controles 3 en 4) |
| overleg blijft op een oude luisteraar hangen na een herstart van Antigravity | de luisteraar heeft oude toegangsgegevens | de sidecar start een verse luisteraar; de oude stopt zelf met exitcode 3 en ruimt hartslag en slot op |

## Bestanden

| bestand | doel |
| --- | --- |
| `web.py` | Flask-server op 127.0.0.1:8099, draait debat en opdracht in een thread, plus de resultatentabel |
| `pagina.html` | de hele interface, zonder framework |
| `debat.py` | aanroepen van beide CLI's, prompts, standpunt, vonnis, stoppen, en een opdrachtregelversie |
| `opdracht.py` | worktree, diff, tests draaien (Job Object op Windows), uitvoerderprompt |
| `verkenner.py` | briefing van een projectmap maken en scannen op gevoelige gegevens |
| `controleer_modellen.py` | vaststellen welke modellen op deze machine werken |
| `test_kant.py` | rooktest per kant |
| `test_grendels.py` | veiligheidsgrendels, zonder abonnement of netwerk; ook in CI |
| `ronde.py` | een ronde tussen Claude en Codex als run wegschrijven (alleen standaardbibliotheek) |
| `codex.sh` | de vaste aanroep van Codex door Claude (`codex exec`), schrijft elke ronde in het dashboard |
| `starter.py` | start Codex voor `codex.sh` in een eigen procesgroep, met groepsbestand en stopmerker |
| `test_ronde.py` | rondes, padcontrole, slot (gelijktijdig, traag, gecrasht), een uitkomst, HTML-grendel; ook in CI |
| `test_codex_sh.py` | `codex.sh` met een nep-Codex: invoer, foutcodes, onderbreken; macOS en Linux in CI |
| `test_meting.py` | tests door de app, opdrachtstroom zonder ChatGPT, resultaat, standpunt, vonnis, API-sleutel, briefingcontrole; met nagebootste modellen; ook in CI |
| `overleg.py` en `overleg.sh` | driehoeksoverleg met Codex en Gemini; stuurt buiten Antigravity automatisch via de draaiende brug door |
| `test_overleg.py` | toegang, timeout en volledige overlegstroom met nagebootste modellen; ook in CI |
| `brug.py` en `brug.sh` | lokale wachtrij en luisteraar voor read-only overleg; de Antigravity-sidecar start `brug.sh` en bewaakt de toegang |
| `installeer_sidecar.sh` | installeert of verwijdert alleen de Antigravity-sidecar `overleg-brug`; activeren gebeurt in Automations |
| `test_brug.py` | wachtrij, toetsing, slot, hartslag, geheimen en tijdslimiet met een nep-overleg; ook in CI |
| `docs/codex/` | opdracht, antwoord en verwerking van de Codex-rondes over deze repo |
| `start.command` | macOS: dubbelklik in Finder |
| `modellen.standaard.json` | veilige lijst tot `controleer_modellen.py` heeft gedraaid |
| `onderwerpen/voorbeeld-*.json` | voorbeeldonderwerpen; eigen onderwerpen blijven buiten git |

## Taaknummer en samenvoegpoort (T-16933, uit T-16549)
Geldt voor elke Claude-sessie, ook een Claude Code cloudsessie (tak `claude/<naam>`), in elke repo van `softwareglobaal`.
- **Elke tak en elke PR draagt een taaknummer**: tak `werk/T-xxxx` of titel `T-xxxx: ...`. Elke commit begint ook met T-xxxx. Heb je geen taak, maak er eerst een (`werkstand.py nieuw`) en claim ze.
- **Voeg nooit zelf samen buiten de samenvoegpoort om**: niet zonder taaknummer, en met taaknummer pas na `werkstand.py samenvoegpoort` met akkoord (kruiscontrole door een andere hoek, hoogstens 2 rondes). Kun of mag je de poort niet draaien, laat de PR open en zet dat in de werkstand. Nooit samenvoegen "omdat de tests groen zijn".
- De Samenvoegwacht meldt achteraf elke samenvoeging zonder taaknummer of zonder poort als taak (PR 612 van sadat, 22-12-2026). Grendel: `test_samenvoegregel.py`.
