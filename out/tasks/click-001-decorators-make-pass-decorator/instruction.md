# Implement `make_pass_decorator` in click

## Context
`/app` contains the Python CLI library **click** (upstream commit `08b803cf32`). One feature has been
removed: `make_pass_decorator` in `src/click/decorators.py` now raises `NotImplementedError`. Everything else is untouched.

## Requirements
1. Implement `make_pass_decorator` so that it fulfils the documented contract below. Keep the signature unchanged.
2. Behaviour must be consistent with how the rest of the library calls it (see call sites).
3. Do not break any existing behaviour; a regression suite over the rest of the library is also run.
4. Only edit files under `src/click/`. Test files are not available and will be restored by the grader.

Signature (unchanged):
```python
def make_pass_decorator(
    object_type: type[T], ensure: bool = False
) -> t.Callable[[t.Callable[t.Concatenate[T, P], R]], t.Callable[P, R]]:
```

Documented contract:

> Given an object type this creates a decorator that will work
> similar to :func:`pass_obj` but instead of passing the object of the
> current context, it will find the innermost context of type
> :func:`object_type`.
>
> This generates a decorator that works roughly like this::
>
>     from functools import update_wrapper
>
>     def decorator(f):
>         @pass_context
>         def new_func(ctx, *args, **kwargs):
>             obj = ctx.find_object(object_type)
>             return ctx.invoke(f, obj, *args, **kwargs)
>         return update_wrapper(new_func, f)
>     return decorator
>
> :param object_type: the type of the object to pass.
> :param ensure: if set to `True`, a new object will be created and
>                remembered on the context if it's not there yet.

## Call sites
- (no direct in-library callers; exercised through the public API)

## Acceptance
Hidden verification runs 5 feature tests that must go from failing to passing, and the full
regression suite must keep passing. Reward is 1 only if both hold.
