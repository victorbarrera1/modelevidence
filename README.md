# ModelEvidence

**A metadata-only auditor for declared evidence and model lineage.** ModelEvidence pins a public cohort to immutable Hugging Face revision SHAs, checks eight factual evidence fields, and displays exact declared base model and dataset references. It reports what the source says or omits; it does not score model quality, safety, or legal compliance.

## Quick start

Requires Python 3.10+; runtime and tests use only the Python standard library.

```bash
python app.py
# Open http://localhost:3000
```

The server binds to `127.0.0.1` by default, so it is reachable only from the local machine. To deliberately allow network access, use `python app.py --host 0.0.0.0`; the server prints a warning because the UI and imported snapshots will then be reachable from the network.

The browser UI filters 30 pinned models across three strata, shows each model's pinned Hub revision and declared lineage, and exports JSON or CSV. Use **Import snapshot** to load another compatible JSON snapshot into the current server process. The import is in-memory and lasts only until the process exits.

### CLI

```bash
python cli.py summary
python cli.py export-json --output audit.json
python cli.py export-csv --output audit.csv
python cli.py collect
```

`collect` uses the checked-in `preregistration.json`, verifies each pinned SHA, and retrieves only public API metadata and `README.md` at that revision. It never requests weight files and never executes remote code. The collection result replaces `data/snapshot.json`.

### Local API

- `GET /api/snapshot` — current JSON snapshot
- `GET /api/summary` — evidence-field coverage summary
- `GET /export.json` and `GET /export.csv` — downloads
- `POST /api/import` — load a compatible JSON snapshot into memory

## Method and interpretation

The cohort was preregistered on the timestamp in [`preregistration.json`](preregistration.json): 10 public models per `text-generation`, `image-text-to-text`, and `sentence-similarity` pipeline tag, selected in descending public API download order. Each selected current revision SHA was fixed before card evidence was collected. Read the manifest for the exact IDs, revisions, and selection rule.

The coverage percentage is the share of 240 model-field opportunities (30 models × 8 fields: license, language, intended use, limitations, training data, evaluation, base model, datasets) with an explicit value or recognized README section heading in the pinned source. It is descriptive of this cohort and these detection rules. “Not declared” means the checked source did not contain a detectable declaration; it does not mean a model is unsafe. “Not applicable” is used only for an explicit N/A value. An absent value is not inferred as not applicable.

Lineage edges are emitted only for exact `base_model` and `datasets` identifiers present in Hub `cardData`. A conflict is surfaced only when the card's explicit license field differs from a license value written in the README; it is a textual discrepancy, with no legal interpretation. Zero conflicts means none met this narrow detector, not that all claims are consistent.

The stored snapshot contains the pinned API fields and evidence status, source URLs, conflict records, and README byte counts. It does not include full README text, weights, or executable model content. See [`DATA-NOTICE.md`](DATA-NOTICE.md) for data attribution and source licensing notes.

## Development

```bash
python -m unittest -v
```

Tests are deterministic and offline. For the public-network collector, run `python cli.py collect` separately.

## License

Original ModelEvidence code is MIT licensed; see [`LICENSE`](LICENSE). The snapshot and upstream model card content are covered by their own source rights and notices; the code license does not relicense upstream data. See [`DATA-NOTICE.md`](DATA-NOTICE.md).

---

# ModelEvidence (ES)

**Auditor de metadatos para evidencia declarada y linaje de modelos.** ModelEvidence fija una cohorte pública mediante SHA inmutables de revisiones de Hugging Face, revisa ocho campos factuales y muestra referencias exactas a modelos base y datasets. Informa lo que la fuente declara u omite; no califica calidad, seguridad ni cumplimiento legal.

## Inicio rápido

Requiere Python 3.10 o posterior. La aplicación y las pruebas solo usan la biblioteca estándar.

```bash
python app.py
# Abrir http://localhost:3000
```

El servidor escucha en `127.0.0.1` por defecto y solo es accesible desde la máquina local. Para permitir acceso por red de forma deliberada, usa `python app.py --host 0.0.0.0`; el servidor mostrará una advertencia porque la interfaz y los snapshots importados quedarán accesibles por red.

La interfaz filtra 30 modelos fijados en tres estratos, muestra la revisión exacta y el linaje declarado, y exporta JSON o CSV. **Import snapshot** carga otro snapshot JSON compatible en la memoria del proceso actual; se conserva hasta que termine el proceso.

### CLI

```bash
python cli.py summary
python cli.py export-json --output auditoria.json
python cli.py export-csv --output auditoria.csv
python cli.py collect
```

`collect` usa `preregistration.json`, verifica cada SHA fijado y solo consulta metadatos de la API pública y `README.md` de esa revisión. No solicita pesos ni ejecuta código remoto. El resultado reemplaza `data/snapshot.json`.

### Método e interpretación

La cohorte quedó pre-registrada en la fecha indicada en [`preregistration.json`](preregistration.json): 10 modelos públicos por etiqueta `text-generation`, `image-text-to-text` y `sentence-similarity`, seleccionados por descargas públicas en orden descendente. Los SHA de las revisiones se fijaron antes de recoger evidencia. El manifiesto contiene los IDs y revisiones exactos.

La cobertura es la proporción de 240 oportunidades (30 modelos × 8 campos: licencia, idioma, uso previsto, limitaciones, datos de entrenamiento, evaluación, modelo base y datasets) que tiene un valor explícito o un encabezado de sección reconocible en la fuente fijada. “No declarado” significa que la fuente revisada no contiene una declaración detectable; no significa que el modelo sea inseguro. “No aplica” solo se registra cuando la fuente lo indica explícitamente.

Las aristas del grafo solo salen de identificadores exactos en `cardData`. Los conflictos se limitan a discrepancias textuales detectadas entre el campo explícito de licencia de la tarjeta y un valor de licencia escrito en el README; no hay interpretación legal. Consulta [`DATA-NOTICE.md`](DATA-NOTICE.md) para atribución y notas de licencia de los datos.

## Licencia

El código original ModelEvidence usa MIT (`LICENSE`). El snapshot y el contenido de tarjetas siguen sujetos a derechos y avisos de sus fuentes; MIT no relicencia esos datos.
