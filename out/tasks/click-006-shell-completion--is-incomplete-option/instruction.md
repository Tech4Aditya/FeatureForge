# Implement `_is_incomplete_option` in click

## Context
`/app` contains the Python CLI library **click** (upstream commit `08b803cf32`). One feature has been
removed: `_is_incomplete_option` in `src/click/shell_completion.py` now raises `NotImplementedError`. Everything else is untouched.

## Requirements
1. Implement `_is_incomplete_option` so that it fulfils the documented contract below. Keep the signature unchanged.
2. Behaviour must be consistent with how the rest of the library calls it (see call sites).
3. Do not break any existing behaviour; a regression suite over the rest of the library is also run.
4. Only edit files under `src/click/`. Test files are not available and will be restored by the grader.

Signature (unchanged):
```python
def _is_incomplete_option(ctx: Context, args: list[str], param: Parameter) -> bool:
```

Documented contract:

> Determine if the given parameter is an option that needs a value.
>
> :param args: List of complete args before the incomplete value.
> :param param: Option object being checked.

## Call sites
- `src/click/shell_completion.py:785`  `if _is_incomplete_option(ctx, args, param):`

## Acceptance
Hidden verification runs 43 feature tests that must go from failing to passing, and the full
regression suite must keep passing. Reward is 1 only if both hold.
