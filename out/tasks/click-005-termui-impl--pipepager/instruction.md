# Implement `_pipepager` in click

## Context
`/app` contains the Python CLI library **click** (upstream commit `08b803cf32`). One feature has been
removed: `_pipepager` in `src/click/_termui_impl.py` now raises `NotImplementedError`. Everything else is untouched.

## Requirements
1. Implement `_pipepager` so that it fulfils the documented contract below. Keep the signature unchanged.
2. Behaviour must be consistent with how the rest of the library calls it (see call sites).
3. Do not break any existing behaviour; a regression suite over the rest of the library is also run.
4. Only edit files under `src/click/`. Test files are not available and will be restored by the grader.

Signature (unchanged):
```python
def _pipepager(
    cmd_path: Path, cmd_params: list[str], color: bool | None = None
) -> t.Iterator[tuple[t.TextIO, bool | None]]:
```

Documented contract:

> Page through text by feeding it to another program.
>
> Invokes the pager via :class:`subprocess.Popen` with an ``argv`` list.
>
> Invoking a pager through this might support colors: if piping to
> ``less`` and the user hasn't decided on colors, ``LESS=-R`` is set
> automatically.

## Call sites
- `src/click/_termui_impl.py:491`  `return _pipepager(cmd_path, cmd_params, color)`

## Acceptance
Hidden verification runs 49 feature tests that must go from failing to passing, and the full
regression suite must keep passing. Reward is 1 only if both hold.
