[CONSENSUS_MODEL.md](https://github.com/user-attachments/files/35565291/CONSENSUS_MODEL.md)
# CONSENSUS_MODEL

What consensus gives: validators agree, under the contract's own equivalence rule, on (1) what each submitted URL returned and (2) which verdict the criteria imply for that evidence. It does not establish that the sources are true or that the verdict is objectively correct.

Rules used (current GenLayer docs): custom leader/validator functions via `gl.vm.run_nondet_unsafe`; the validator must re-run the work instead of only checking the output format; raw HTML equality is never required: only the normalized visible text is compared.

Round 1, pinning. Each validator fetches every URL itself and builds the canonical slice: the first 1200 characters of the normalized visible text (scripts, styles and tags removed, entities decoded, whitespace collapsed). It requires the leader's URL, reachability flag and excerpt to equal its own EXACTLY, including wording, order, whitespace and case, so a leader cannot reorder, truncate or cherry-pick the text that later drives settlement (reviewer finding, THREAT_MODEL F18). Not compared: raw bytes, headers, markup, and anything beyond the first 1200 characters. Fail-closed trade-off: a page whose first 1200 characters differ between fetches (rotating content, timestamps, geo or bot blocking) produces no agreement and cannot be pinned (L18).
Round 2, evaluation. Compared: the derived verdict. Not compared: the free-text note and the per-criterion list, which are leader-proposed and informational (the stored note is prefixed `[leader note, not consensus-verified]`; settlement depends only on the verdict). The leader's `passes` list must have the right length. An invalid leader result, a leader error or a verdict mismatch makes the validator return False.

Failure handling: malformed model output -> INCONCLUSIVE (never ACCEPT); model or web failure inside the block -> transaction fails, state unchanged; repeated non-agreement -> 7-day `force_inconclusive` fallback, so funds cannot stay locked.

Protocol finality: an accepted transaction can still be recomputed by a protocol appeal until finalization. Internal credits are recomputed with it. The actual outbound transfer (`withdraw`) is emitted from a state-changing call and relies on finalization semantics that were NOT exercised here (L2).

Direct Mode honesty: `run_validator` in the tests simulates one validator with mocked inputs. It checks the validator logic, not real multi-validator agreement.
