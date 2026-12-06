# FeatureForge validation report

Baseline: pallets/click @ `08b803cf32ceb2ae6a772c62d5da42757a897d44`

| Task | Tier | Feature tests | Regression tests | Mutants killed | No-op reward | Oracle reward | Pass |
|---|---|---|---|---|---|---|---|
| click-001-decorators-make-pass-decorator | medium | 5 | 2599 | 6/6 | 0.0 (0.0 feat) | 1.0 | PASS |
| click-002-termui-impl-progressbar-update | easy | 17 | 2587 | 5/5 | 0.0 (0.0 feat) | 1.0 | PASS |
| click-003-utils--lazyfile-open | medium | 5 | 2599 | 4/4 | 0.0 (0.0 feat) | 1.0 | PASS |
| click-004-core-command-get-short-help-str | easy | 30 | 2574 | 4/4 | 0.0 (0.0 feat) | 1.0 | PASS |
| click-005-termui-impl--pipepager | hard | 49 | 2555 | 11/12 | 0.0 (0.0 feat) | 1.0 | PASS |
| click-006-shell-completion--is-incomplete-option | medium | 43 | 2561 | 11/12 | 0.0 (0.0 feat) | 1.0 | PASS |

## Screening (all candidates, incl. rejected)

| Candidate | Tier | F2P | Status |
|---|---|---|---|
| utils._LazyFile.open | medium | 5 | accepted |
| utils.open_file | easy | 10 | accepted |
| _termui_impl._tempfilepager | medium | 7 | accepted |
| types.Choice.get_invalid_choice_message | easy | 17 | accepted |
| _termui_impl.get_pager_file | easy | 54 | rejected: weak feature tests (killed 0/0 mutants) |
| shell_completion._is_incomplete_argument | medium | 31 | accepted |
| decorators.custom_version_option | medium | 3 | accepted |
| _termui_impl._pipepager | hard | 49 | accepted |
| decorators.pass_context | easy | 73 | rejected: 73 feature tests outside [3,60] |
| utils.format_filename | medium | 14 | accepted |
| decorators.group | easy | 63 | rejected: 63 feature tests outside [3,60] |
| types.Choice.convert | medium | 19 | accepted |
| termui.echo_via_pager | medium | 35 | accepted |
| core.Command.get_short_help_str | easy | 30 | accepted |
| core.Option.prompt_for_value | hard | 99 | rejected: 99 feature tests outside [3,60] |
| _termui_impl.ProgressBar.update | easy | 17 | accepted |
| testing.CliRunner.isolated_filesystem | medium | 3 | accepted |
| types.Choice._normalized_mapping | easy | 48 | accepted |
| decorators.make_pass_decorator | medium | 5 | accepted |
| decorators.version_option | hard | 3 | rejected: weak feature tests (killed 5/12 mutants) |
| shell_completion._resolve_context | hard | 47 | accepted |
| shell_completion._is_incomplete_option | medium | 43 | accepted |
| core.Group.result_callback | medium | 5 | accepted |
| shell_completion.FishComplete.format_completion | easy | 4 | accepted |
