---
name: mineru-local
description: Convert a local PDF into an agent-ready Markdown and JSON bundle using the MinerU installation in /Users/apple/Documents/pdf_to_md. Use when the user wants PDF to Markdown, PDF to structured output, or PDF to agent-readable content on this Mac.
---

# MinerU Local

Use this skill when a user wants a local PDF converted into agent-ready artifacts on this machine.

## Preconditions

- The project root is `/Users/apple/Documents/pdf_to_md`.
- MinerU is installed into `/Users/apple/Documents/pdf_to_md/.venv`.
- The main conversion entrypoint is `/Users/apple/Documents/pdf_to_md/bin/convert_pdf.sh`.

## Default workflow

1. Verify the local install with `/Users/apple/Documents/pdf_to_md/bin/check_mineru.sh`.
2. Run `/Users/apple/Documents/pdf_to_md/bin/convert_pdf.sh <pdf-path>`.
3. Read the returned output directory path.
4. Use the generated `document.md` and `agent_bundle.json` as the primary artifacts.

## Output contract

The converter writes a sibling directory next to the source PDF:

```text
<project_dir>/<derived-title>_agent/
├── document.md
├── agent_bundle.json
├── content_list.json
├── figures/
└── tables/
```

`raw/` is omitted by default. Add `--keep-raw` only when the user wants MinerU original output preserved for debugging.

## Notes

- The default backend is `pipeline`.
- On this Mac, prefer the local CLI path over Docker, MCP, or web services.
- If image-only information is critical, tell the user that MinerU preserves the asset and structure, but dense visual description may need a second VLM pass.
