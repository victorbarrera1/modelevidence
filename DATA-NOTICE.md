# Data notice / Aviso sobre datos

## Sources / Fuentes

- Hugging Face Hub model-card documentation: https://huggingface.co/docs/hub/en/model-cards
- Public model API: https://huggingface.co/docs/hub/en/api
- Individual model pages and pinned revisions are linked in `data/snapshot.json` and `preregistration.json`.

ModelEvidence retrieves factual metadata from the public Hub API and the README/model card at each preregistered revision. The included cohort snapshot was collected at the timestamp recorded in `data/snapshot.json`. The manifest timestamp predates evidence collection and pins the model revision SHA values.

Model names, metadata values, model card text references, and dataset/base-model identifiers originate with Hugging Face and the respective upstream model owners. Those upstream items may have separate copyrights, terms, and licenses. ModelEvidence preserves attribution URLs and does not claim ownership or grant a data license. A model's `license` value is copied as a factual string only; it is not legal advice or a conclusion about permission. Check the relevant upstream page and terms before reuse.

The bundled snapshot stores Hub metadata and audit results, not model weights or executable files. README text is inspected during collection but not redistributed in the snapshot. Changes in upstream metadata after the pinned revisions do not update the snapshot unless collection is rerun against a new, separately preregistered manifest.

## Código

Only original project code is MIT licensed under `LICENSE`. The code license does not apply to upstream model metadata, identifiers, or other third-party content bundled in the snapshot.
