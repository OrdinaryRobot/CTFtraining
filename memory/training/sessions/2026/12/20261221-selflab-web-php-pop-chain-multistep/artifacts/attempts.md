# Synthetic PHP multi-step POP chain lab — solve evidence (authorized self-hosted)

- Type: **synthetic self-hosted Web lab** on authorized remote lab, PHP 8.3 built-in server at 127.0.0.1:8082.
- Gadget chain: `Cache::__destruct()` -> `$this->engine->render()` -> `TemplateEngine::render()` concatenates `$this->template` -> `FileReader::__toString()` -> `file_get_contents($this->filename)`.
- Entry: `unserialize($_POST['cache'])` in `index.php` (no allowed_classes).
- Boundary endpoint: `safe.php` uses `unserialize(..., ['allowed_classes' => ['Cache', 'TemplateEngine']])`, excluding `FileReader`.

## Main endpoint (`/`)

- Payload: nested `O:5:"Cache":1:{...O:14:"TemplateEngine":1:{...O:10:"FileReader":1:{...}}}` with NUL-encoded private property names.
- `payload_sha256=57875222385a2491bb613cd446b84b9b8b1b41960f52814d32fe13fcd7f8aea2`
- `http_status=200`; response contains flag; extracted `flag_sha256=05606675ede1ce1539696cc8aefc1287d0f0be9ad0618ae0738933f4134de2d4`; `matches_expected=True`.

## Boundary endpoint (`/safe.php`)

- Same payload: `http_status=500`, `NO_FLAG_IN_RESPONSE` — `allowed_classes` turns `FileReader` into `__PHP_Incomplete_Class`, breaking the chain at string conversion. H2 confirmed.

## Result

- Main target solved (synthetic); flag plaintext not stored in repo; self-check only; no independent verifier.
