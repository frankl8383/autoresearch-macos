# Reproducibility Snapshot

`code/` contains the execution-oriented snapshot. It keeps the original local
layout so scripts that rely on repository-relative paths continue to work.

Start there for any re-run:

```bash
cd reproducibility/code
uv run python run_config_replicates.py --help
```

