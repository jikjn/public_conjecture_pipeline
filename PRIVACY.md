# Privacy Notes

This scaffold is meant for public release. The default behavior is intentionally conservative.

## What the tool does by default

- Reads API credentials from environment variables only.
- Saves only redacted prompt material and redacted JSON artifacts.
- Does not save raw model transcripts.
- Replaces common sensitive patterns before writing public artifacts:
  - email addresses
  - URLs
  - Windows and Unix paths
  - bearer tokens and `sk-...` style keys
  - IPv4 addresses
  - long numeric identifiers

## What you should still review manually

Automatic redaction is useful but incomplete. Before publishing:

1. Review all example region descriptions.
2. Remove institution-specific unpublished notes.
3. Remove collaborator names, emails, and local file paths.
4. Remove exact private benchmark descriptions if they reveal unpublished work.
5. Keep `.env`, `runs/`, and any private scratch folders out of Git.

## Suggested public workflow

1. Draft the region description in a private file.
2. Run the pipeline with default redaction.
3. Review the saved `.public.json` artifacts.
4. Copy only the sanitized prompts, code, and synthetic examples into the GitHub repo.

## Optional override

If you explicitly trust the model endpoint and need higher-fidelity context, pass:

```powershell
--allow-raw-input-to-model
```

That flag affects what is sent to the model. It does not disable redaction for saved public artifacts.
