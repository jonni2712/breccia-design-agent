# breccia-design-agent

BOZZA, in attesa del parere di Breccia. Progetto non ufficiale: non e' affiliato a Breccia ne' approvato da Breccia.

Agente per Claude Code che rivede e progetta interfacce con il metodo raccontato da Breccia nel canale YouTube [@brecciadesign](https://www.youtube.com/@brecciadesign). Idee e citazioni sono di chi le ha dette nei video; le parti segnate "(traduzione)" sono nostre.

- `agent/breccia-design.md`: l'agente
- `MANUALE.md`: i principi (contiene ancora citazioni dirette: da riscrivere prima di rendere pubblico il repo)
- `tools/`: script per ricostruire trascrizioni e fotogrammi in locale

## Installazione

Copia `agent/breccia-design.md` in `~/.claude/agents/` e indica nel file il percorso di `MANUALE.md`.

## Strumenti

Serve un Chrome con debug remoto (`CDP_URL`, predefinito `http://127.0.0.1:9222`). `pip install -r tools/requirements.txt`, poi `tools/coda.sh <cartella>`. Trascrizioni e fotogrammi restano sul tuo computer: sono dei loro autori e non vanno ripubblicati; l'uso e' soggetto ai termini di YouTube.

## Licenza

Da definire dopo il parere di Breccia: per ora tutti i diritti riservati.
