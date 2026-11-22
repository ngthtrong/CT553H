"""Fixed numbers of the 28-residue tile model. Every one is mirrored in system/db-design.md §3."""
import math

CODE_VERSION = '0.1.0'

AAS = 'ACDEFGHIKLMNPQRSTVWY'
AA_INDEX = {a: i for i, a in enumerate(AAS)}

TILE_LEN = 28
TILE_STEP = 23
N_SUBSTITUTIONS = TILE_LEN * (len(AAS) - 1)      # 532
CONTEXT_WINDOW = 3
CONTEXT_OFFSETS = tuple(o for o in range(-CONTEXT_WINDOW, CONTEXT_WINDOW + 1) if o != 0)
N_FEATURES = 20 + 20 + 20 + 20 * len(CONTEXT_OFFSETS)      # 180

TOP_FRACTION = 0.10
TOP_K = math.ceil(TOP_FRACTION * N_SUBSTITUTIONS)           # 54

# Domain gate, from research/residue-task-derisk-2026-10-15/residue_data.py and the P0 configuration
DOMAIN_PSI_MAX = 4.0
READ_MIN = 10.0

# plan-system 1.6, decision of 22 Nov 2026 (option A + B): the R3 gate stays the same for every model. These models
# carry one extra warning whenever the gate did *not* place the tile in the training domain, because their post-hoc
# transfer evaluation found no advantage over predicting "no change" on the most stable tiles
# (research/lora-refit-transfer-2026-11-16/results.json, stratum PSI(WT) > 5: MAE 0.3622 against 0.3470 for the zero
# baseline, adjusted CI entirely above 0, Spearman 0.201). The warning changes no score and no gate decision.
# A new model inherits nothing from this list: it is added only with its own evaluation and a serving decision (R-8).
HIGH_PSI_TRANSFER_CAVEAT_MODELS = ('esm2-35m-lora-d-aa4fc2b7',)

EVENT_DEFINITION = 'P(DeltaPSI >= 1.0)'
EVIDENCE_LABEL = 'development OOF benchmark, not external validation'
DISCLAIMER_SCOPE = ('Scores are for the assay and domain on which the model was evaluated. '
                    'They are not probabilities of disease.')
DISCLAIMER_EXPORT = 'Not a probability of disease; not for diagnostic use.'
