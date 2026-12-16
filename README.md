# Consult-to-orders checker (demo for Surgy Health)

**The problem.** Surgy's homepage asks: *"The doctor advised it. Did it happen at your hospital?"*
A doctor advises a test or a medicine in the OPD, but the patient never gets it done there.
Nobody notices, because what was *said* in the consult room and what was *billed* at the counter
live in two different systems. That gap is lost revenue for the hospital and, often, missed care
for the patient.

**What this does.** It reads a Hinglish doctor-patient consult transcript, pulls out every test and
medicine the doctor *advised*, checks that each one is really in the transcript, and matches them
against the visit's billing lines.

```
$ python -m consult_orders data/consult_02.txt --billing data/billing.csv --visit V002
Visit V002: 5 advised items, 0 rejected as ungrounded

   BILLED       MED-MET500  Metformin 500              Metformin 500 mg continue rakhiye, 1-0-1.
   BILLED       LAB-HBA1C   HbA1c                      HbA1c aur lipid profile karwa lena, teen mahine ho gaye.
   BILLED       LAB-LIPID   Lipid Profile              HbA1c aur lipid profile karwa lena, teen mahine ho gaye.
!! NOT BILLED   MED-AML5    Amlodipine 5               Amlodipine 5 mg shuru kar rahe hain, raat ko ek.
!! NOT BILLED   LAB-TSH     Thyroid (TSH)              Haan, TSH bhi karwa lijiye, ek saath ho jayega.
   NOT ADVISED  LAB-KFT     Kidney Function Test
   (skipped Fasting Blood Sugar: past)
   (skipped ECG: past)
```

`NOT BILLED` rows are what the front desk should chase. `NOT ADVISED` rows (billed, but never heard
in the consult) are worth an audit.

## How it works

```
transcript ──► 1. extract ──► 2. grounding check ──► 3. reconcile with billing ──► report
               (rules, or      (drop anything not      (advised vs billed,
                optional LLM)   said by the doctor)     per visit)
```

1. **Extract** (`consult_orders/extract.py`). Keep only the doctor's turns. Split each sentence into
   clauses ("CBC karwa lo, X-ray ki zarurat nahi" is two clauses). Find catalog items by the names
   doctors actually say ("Dolo 650", "pan 40", "teen mahine wali sugar"). Then label each clause:
   - *advised*: "karwa lijiye", "le lijiye", "shuru kar rahe", "continue rakhiye"...
   - *negated*: "zarurat nahi", "mat lo", "band kar do" (stopping a medicine is not an order)
   - *past*: "pehle karwaya tha", "pichhle mahine"
   Only advised items count. Doses ("500 mg") and Indian-style frequencies ("1-0-1", "raat ko") are
   kept for medicines.
2. **Grounding check** (`consult_orders/grounding.py`). Every item carries the exact sentence it came
   from. The item survives only if that sentence really appears in what the doctor said *and*
   mentions the item. This matters most with an LLM extractor, which can add a test that "usually
   goes with" a diagnosis but was never said.
3. **Reconcile** (`consult_orders/reconcile.py`). Match advised items to the visit's billing CSV by
   item code.

`consult_orders/llm.py` is an optional LLM extractor (Groq, Llama 3.3 70B) for phrasing the rules
miss. Its output goes through the same grounding check.

## Run it

Python 3.10+, no dependencies.

```bash
python -m consult_orders data/consult_01.txt --billing data/billing.csv --visit V001
python -m consult_orders data/consult_02.txt --billing data/billing.csv --visit V002 --json
python -m unittest discover -s tests -t .      # 9 tests
python evaluate.py                             # precision/recall vs hand labels
GROQ_API_KEY=... python -m consult_orders data/consult_03.txt --billing data/billing.csv --visit V003 --llm
```

## Results

On the 3 synthetic consults in `data/` (12 advised items, hand-labelled in `data/gold.json`):
precision 1.00, recall 1.00, and every negated or past mention (chest X-ray, ECG, cetirizine,
fasting sugar) is correctly left out.

Be honest about what that means: I wrote these consults, so they are easy for the rules. Real
consults will have phrasing the cue lists miss, which is what the LLM path and a larger labelled set
are for.

## Data

All transcripts and billing rows are **synthetic**, written for this demo. No real patient data.

## Limits and next steps

- A clause that only *mentions* an item with no cue of its own takes the label of the rest of the
  sentence, so "Dengue ka season hai, toh CBC karwa lo" would also count dengue as advised. A
  dependency parse or the LLM path fixes this.
- The catalog is a hand-made list of 22 items. A real hospital would load its item master.
- Next: feed audio through Whisper (Hindi/English code-switching), label 50 real-style consults,
  and track recall of advised items per doctor, since the cost of a miss is lost revenue.
