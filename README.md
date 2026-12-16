# China Logistics Intelligence

Local weekly and monthly freight briefing builder. Feed it dated observations with a metric, unit, numeric value and source URL. It filters the period, rejects duplicate observations and calculates a median per metric and unit. Markdown links to evidence and JSON retains the observations for review.

```sh
python -m unittest -v
python briefing.py weekly 2026-01-05 examples/observations.json weekly-out
python briefing.py monthly 2026-01 examples/observations.json monthly-out
```

Samples are synthetic. The tool compiles the facts you supply. It uses no feeds, scheduler, account credentials or live rate quotes. Python 3.10+, standard library only.
