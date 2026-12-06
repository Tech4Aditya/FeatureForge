# Implement `ProgressBar.update` in click

## Context
`/app` contains the Python CLI library **click** (upstream commit `08b803cf32`). One feature has been
removed: `ProgressBar.update` in `src/click/_termui_impl.py` now raises `NotImplementedError`. Everything else is untouched.

## Requirements
1. Implement `ProgressBar.update` so that it fulfils the documented contract below. Keep the signature unchanged.
2. Behaviour must be consistent with how the rest of the library calls it (see call sites).
3. Do not break any existing behaviour; a regression suite over the rest of the library is also run.
4. Only edit files under `src/click/`. Test files are not available and will be restored by the grader.

Signature (unchanged):
```python
    def update(self, n_steps: int, current_item: V | None = None) -> None:
```

Documented contract:

> Update the progress bar by advancing a specified number of
> steps, and optionally set the ``current_item`` for this new
> position.
>
> :param n_steps: Number of steps to advance.
> :param current_item: Optional item to set as ``current_item``
>     for the updated position.
>
> .. versionchanged:: 8.0
>     Added the ``current_item`` optional parameter.
>
> .. versionchanged:: 8.0
>     Only render when the number of steps meets the
>     ``update_min_steps`` threshold.

## Call sites
- `src/click/_termui_impl.py:377`  `self.update(1)`
- `src/click/_termui_impl.py:721`  `environ.update(self.env)`
- `src/click/core.py:929`  `ctx.params.update(kwargs)`
- `src/click/core.py:1420`  `ctx._opt_prefixes.update(parser._opt_prefixes)`
- `src/click/core.py:1823`  `info_dict.update(commands=commands, chain=self.chain)`

## Acceptance
Hidden verification runs 17 feature tests that must go from failing to passing, and the full
regression suite must keep passing. Reward is 1 only if both hold.
