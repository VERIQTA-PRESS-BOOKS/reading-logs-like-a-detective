# VERIQTA RLD Chapter 29 · Final Engineering Assessment

**VQ-RLD-LAB-029.** Reader-facing three-phase decision practicum. No fifth case, no live production changes. Uses separately obtained canonical Chapter 26 or Chapter 27 learner ZIP; does not redistribute previous book chapter evidence, manuscript or instructor answers.

1. Independently review the original case and complete `decision-record.md` before examining a challenge.
2. Run `python3 validate_assessment.py --case26-zip ../VERIQTA-RLD-CH26-Learner-Resources.zip --case27-zip ../VERIQTA-RLD-CH27-Learner-Resources.zip` (source-backed challenge validation; Python 3.10+, standard library). Without both ZIP arguments, only the static card/template checks run.
3. Prepare a source-consistent disposable evidence variation; use `python3 prepare_challenge.py --case 26 --challenge C26-DB-PROBE --zip ../VERIQTA-RLD-CH26-Learner-Resources.zip --output ./working/challenge-26`.
4. Run canonical and modified case analyzer separately, with paths reported in `challenge-receipt.json`. Log analyzer output and whether the change is valid evidence or a source-contract contradiction.
5. Complete the revised decision, independent review and handoff. Do not edit the canonical ZIP. Use Chapter 28 citation audit if a full report is written.

The challenge data are **hypothetical alternate observations**. They are not records of a real VERIQTA incident and are never combined with the canonical case as though both happened. Some challenges deliberately create cross-source discrepancies; the expected outcome can be a contradiction finding rather than a new root cause. A provided tool test is no substitute for a human technical review.

There are no credentials or active cloud resources. Clean up by deleting the generated `working/` directory after capturing the assessment artifacts.
