# breccia-design-agent

BOZZA, in attesa del parere di Breccia. Progetto non ufficiale: non e' affiliato a Breccia ne' approvato da Breccia.

Agente per Claude Code che rivede e progetta interfacce con il metodo raccontato da Breccia nel canale YouTube [@brecciadesign](https://www.youtube.com/@brecciadesign). Idee e citazioni sono di chi le ha dette nei video; le parti segnate "(traduzione)" sono nostre.

- `agent/breccia-design.md`: l'agente
- `MANUALE.md`: i principi (contiene ancora citazioni dirette: da riscrivere prima di rendere pubblico il repo)
- `tools/`: script per ricostruire trascrizioni e fotogrammi in locale

## Installazione

Servono [Claude Code](https://claude.com/claude-code) e git (il repo e' privato: occorre l'accesso su GitHub).

```bash
git clone https://github.com/jonni2712/breccia-design-agent.git ~/.claude/breccia-design-agent
mkdir -p ~/.claude/agents
cp ~/.claude/breccia-design-agent/agent/breccia-design.md ~/.claude/agents/
```

Riavvia Claude Code. L'agente legge il manuale da `~/.claude/breccia-design-agent/MANUALE.md`: se cloni altrove, correggi il percorso in `~/.claude/agents/breccia-design.md`.

### Uso

> Usa l'agente breccia-design per rivedere la home di questo sito

> Usa breccia-design per proporre un redesign di questa schermata, con prima e dopo

### Aggiornare

```bash
git -C ~/.claude/breccia-design-agent pull
cp ~/.claude/breccia-design-agent/agent/breccia-design.md ~/.claude/agents/
```

### Disinstallare

Cancella `~/.claude/agents/breccia-design.md` e `~/.claude/breccia-design-agent`.

## Strumenti (facoltativi)

Non servono per usare l'agente: solo per ricostruire la base da cui nasce il manuale. Non ancora provati dopo la generalizzazione.

Serve un Chrome con debug remoto (`CDP_URL`, predefinito `http://127.0.0.1:9222`). `pip install -r tools/requirements.txt`, poi `tools/coda.sh <cartella>`. Trascrizioni e fotogrammi restano sul tuo computer: sono dei loro autori e non vanno ripubblicati; l'uso e' soggetto ai termini di YouTube.

## Licenza

Da definire dopo il parere di Breccia: per ora tutti i diritti riservati.
