# China Logistics Intelligence

Build weekly and monthly freight briefings from dated, source-linked observations. The local Python tool groups observations by metric and unit, filters the requested period, and exports Markdown and JSON.

## Synthetic demo results

| Period | Median ocean index | Observations |
| --- | ---: | ---: |
| Week of 2026-01-05 | 105 points | 2 |
| January 2026 | 110 points | 3 |

Each output retains the source URL for every observation. [See the synthetic input](examples/observations.json).

## Generate a briefing

```sh
python -m unittest -v
python briefing.py weekly 2026-01-05 examples/observations.json weekly-out
python briefing.py monthly 2026-01 examples/observations.json monthly-out
```

Samples are synthetic. The tool compiles the facts you supply. It uses no feeds, scheduler, account credentials or live rate quotes. Python 3.10+, standard library only.

## License

MIT. See [LICENSE](LICENSE).
