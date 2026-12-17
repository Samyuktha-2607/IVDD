# Target-by-target coordinate audit

Generated read-only from the acquired RCSB mmCIF files with Gemmi. "Observed" means atom/residue coordinates present in the mmCIF. "Metadata" means missing-residue or sequence-difference records supplied by the deposition.

## 4KIK

- **Observed polymer chains:** A (619 modeled polymer residues), B (650).
- **Deposited polymer entity sequences:** entity 1 and 2 both have 677 residues in entity_poly metadata.
- **Missing residue metadata:** 85 chain-specific records (A and B), including terminal/tag and internal loop regions. These records should be reconciled against the coordinate residue counts; they are metadata-derived, not coordinate observations.
- **Non-standard polymer residue:** SEP observed.
- **Ligand:** KSA/K-252A at chain A residue 800 and chain B residue 700.
- **Components:** KSA and HOH observed. No metal ion was observed.
- **Partners/interfaces:** asymmetric IKKβ dimer A/B; dimer interface and exact ligand-pocket chain comparison require an interface calculation or coordinate inspection beyond this inventory.
- **Alternate conformations/occupancy:** reported in machine-readable JSON; see "parsing limitations" before interpretation.

## 8C3U

- **Observed polymer chains:** A and B, 152 modeled polymer residues each.
- **Deposited entity sequence:** 153 residues.
- **Missing residue metadata:** 2 records.
- **Ligand:** T9C at A 201 and B 201.
- **Components:** T9C and HOH observed; no deposited metal observed.
- **Partners:** homodimeric A/B assembly. Exact antagonist pocket and interface relevance require residue-level map/coordinate review.

## 2OW9

- **Observed polymer chains:** A (167 modeled polymer residues) and B (166).
- **Deposited entity sequence:** 170 residues.
- **Missing residue metadata:** 7 records.
- **Ligands/nonpolymer:** SP6 in A/B 501, HAE in A/B 502, SO4 in A 701 and waters.
- **Metals observed:** Zn 601, 602, 606, 607 and Ca 603, 604, 605, 608, 609, 610, 611.
- **5 A coordinate neighborhood, not exact coordination:**
  - Zn 601/606 near His201, His205, His211 and Glu202 (candidate catalytic zinc).
  - Zn 602/607 near His151, Asp153, His166 and His179 (candidate structural zinc).
  - SP6 501 is within 5 A of residues including His201, His230, Met219 and hydrophobic pocket residues, but is not within the requested 5 A report of a zinc atom in the simple component-neighborhood inventory.
- **Coordinating residues:** the source PDB REMARK 620 is more specific. It assigns ZN 601 to His201, His205, His211 and HAE 502, and ZN 602 to His151, Asp153, His166 and His179. These assignments are deposition/header-derived corroboration, not a distance-threshold inference.
- **Scientific caution:** multiple Zn/Ca/SO4/HAE entities exist. Chain-specific roles and exact coordination should be reconciled before receptor use.

## 9IHN

- **Observed polymer chain:** A, 833 modeled polymer residues.
- **Deposited entity sequence:** 1036 residues.
- **Missing residue metadata:** 203 records.
- **Deposited components observed:** ADP 1101, MG 1102 and A1I4G 1103.
- **A1I4G location:** chain A, residue 1103.
- **ADP location:** chain A, residue 1101.
- **Mg location:** chain A, residue 1102.
- **Within 5 A (coordinate neighborhood, not an exact interaction or coordination list):**
  - ADP: residues including Arg167, Thr169, Tyr168, Leu171, Glu160, Gly229-231, Lys232 and Ile234.
  - Mg: Asp302, Glu306, Gly303 and Thr233.
  - A1I4G: residues including Tyr140/143/258, Phe148/257/299, Arg147, Val144/264/512, Ile259/276, Leu256/272/275/331/332, His260 and nearby Ser/Cys/Glu residues.
- **Deposited title/name is not used as identity evidence:** RCSB nonpolymer entity records verify A1I4G, ADP and MG independently. BAL-1516-to-A1I4G name mapping remains external publication/deposition information.
- **Partners:** one 1036-residue NLRP3 polymer plus deposited ADP, Mg and inhibitor. No solvent atoms are deposited.

## 4I5I

- **Observed polymer chains:** A and B, 272 modeled residues each.
- **Deposited entity sequence:** 287 residues.
- **Missing residue metadata:** 30 records.
- **Catalytic-pocket ligands/cofactor:** 4I5/EX527 analogue at A/B 601 and NAD at A/B 602.
- **Metals:** Zn A/B 603.
- **5 A neighborhoods:** 4I5 near catalytic-pocket residues including Phe273, Phe297, Ile270/279/316/347/411, Val412/His363 and NAD-adjacent residues. NAD near a broader cofactor pocket including Arg274/466, Asp272/298/481 and Gly/Ser residues. Zn is near Cys371/374/395/398 and adjacent residues.
- **Partners:** catalytic-domain homodimer A/B and deposited NAD/4I5/Zn in both chains. This is the catalytic co-complex context.

## 4ZZI

- **Observed polymer chain:** A, 335 modeled residues.
- **Deposited entity sequence:** 356 residues.
- **Missing residue metadata:** 21 records.
- **Observed activator/companion components:** 4TQ at 701 and 1NS at 702.
- **Metal:** Zn 703.
- **5 A neighborhoods:** 4TQ near Ile210/223/227, Leu202/206/215, Pro211/212, Thr209/219 and nearby polar residues. 1NS near catalytic-domain residues including Phe273/297/413/414, Ile270/347/411, Val412/445 and Asp/Gln/His residues.
- **Mechanism:** 4TQ provides coordinate evidence for an activator/allosteric context. 1NS is a separate deposited component; its exact role should not be inferred solely from proximity.

## 5BTR

- **Observed polymer chains:** A (370), B (366), C (322) SIRT1 chains and D/E/F (5 residues) peptide chains.
- **Deposited sequences:** SIRT1 entity 397; peptide entity 5.
- **Missing residue metadata:** 133 records overall.
- **Ligand:** STL/resveratrol at numerous SIRT1 and peptide-associated locations. The machine-readable JSON should be used to enumerate chain/residue instances.
- **Metal:** Zn in A/B/C 701.
- **Partners:** SIRT1 plus peptide chains D/E/F and resveratrol; peptide/chain disorder and low resolution require caution.
- **5 A neighborhoods:** STL instances fall near both an upper/allosteric-region residue cluster (for example Leu202, Ile210/223/227, Pro212 and Thr219) and broader catalytic/cofactor-adjacent residues. The exact mechanism/site assignment requires residue-level review and cannot be inferred from a 5 A list alone.

## SIRT1 pocket comparison

- **4I5I:** catalytic/NAD co-complex evidence (4I5 plus NAD); strongest coordinate context among these entries for catalytic-pocket/NAD work.
- **4ZZI:** 4TQ near an upper allosteric/activator region; 1NS is separate and mechanistically unresolved. It is the best supplied coordinate context for the specified small-molecule activator site.
- **5BTR:** STL/resveratrol-containing activation context, with peptide partners and Zn. STL instances occur in more than one local region and should not be collapsed into one undifferentiated pocket without instance-level validation.

## Parsing and reporting limitations

- Gemmi structure residue counts are coordinate observations and may not equal entity-polymer sequence lengths.
- Missing residue lists are deposition metadata, not observed coordinates.
- 5 A neighborhoods are proximity inventories, not hydrogen-bond, coordination or binding-pocket assignments.
- Sequence-difference records include expression-tag records as well as engineered-mutation records; the report does not infer a mutation count solely from the category row count.
- Full alternate-location and occupancy lists are in the JSON. Low-resolution 9IHN and 5BTR local model support should be interpreted with maps/validation in a subsequent step.
