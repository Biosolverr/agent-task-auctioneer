[EVIDENCE_MODEL.md](https://github.com/user-attachments/files/35565327/EVIDENCE_MODEL.md)

# EVIDENCE_MODEL

| Attack | Handling | Residual |
|---|---|---|
| Fabricated or dead URL | pinned as `ok=false`; fewer than `min_sources` reachable -> submission reverts | none |
| Fake, reordered, truncated or cherry-picked excerpt in leader output | every validator rebuilds the canonical slice and requires exact equality (`test_pinning_binding.py`) | leader and validators fetching the same lie |
| Page content that differs between fetches inside the first 1200 characters | no agreement, nothing is pinned (fail closed) | such pages cannot be used as evidence (L18) |
| Page edited after submission | judgment uses the pinned excerpt, not the live page | pinned text is at most 1200 chars per URL |
| Non-HTTPS, IP literal in any form (dotted, hex, octal, short), localhost and `.localhost`, userinfo, port, private-use suffixes, bare, trailing-dot and malformed names | rejected in `submit_deliverable` (`test_evidence.py`, `test_review_hardening.py`); the host must be a strict ASCII or punycode DNS name with an alphabetic top-level label | DNS names that resolve to private addresses: only the validator network can stop these (L3) |
| Domain tricks (`evil-site1.org`) | allow-list matches the host or a true subdomain | none found |
| Duplicate sources | distinct URLs are required and the number of distinct canonical excerpts must reach `min_sources` (`insufficient distinct evidence`) | different pages that copy each other's first 1200 characters with small edits |
| URL used to inject instructions (closing the untrusted block, markup, control characters) | such URLs are refused; the URL is also bracket-cleaned in the prompt | plain words in a query string stay inside the untrusted block as data |
| Hostile markup designed to make text extraction slow | single-pass `find` loops, no backtracking regular expressions on markup; body cut at 200000 bytes | none found |
| An agent-written page cited as a source | not detectable by the contract | restrict `domains` on the task whenever source authority matters (L20) |
| Oversized pages | body cut at 200,000 bytes, excerpt at 1,200 chars, URL at 300 chars, max 3 URLs | none |
| Script/style/markup | removed before slicing; after consensus `<` and `>` are replaced by parentheses in the stored text (deterministic, so a tag cannot be closed in the prompt) | none |
| Prompt injection in pages or deliverable | content sits inside `<untrusted>` blocks; model output is reduced to per-criterion flags; verdict derived by code; model cannot change settlement | a model may still be swayed on individual flags; protected by validator re-run and one appeal |
| Stale/fake publication dates | not verified; judged only if the page text states them | L4 |
