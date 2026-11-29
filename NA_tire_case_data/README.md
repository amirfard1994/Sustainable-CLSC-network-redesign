# North American tire CLSC case study (Problem R)

## Files
- `NA_tire_case_study.xlsx`: case data in the same sheet layout as instances T1..T28 (one sheet per parameter; existing facilities listed first). Extra `nodes_*` sheets give the name, coordinates, country, capacity and existing/candidate status of every node. `betta` = 70 (import landed cost, $/PTE), `delta` = status-quo emissions (t CO2), `mu` = status-quo jobs.
- `scenario_results.csv`: KPIs of all 43 solved scenarios. `scenario_results_raw.jsonl` and `status_quo.json` hold the full solutions, including flows.
- Units: flows in kPTE (1 PTE = 25 lb); costs in $k, so a unit cost in $k/kPTE equals $/PTE; distances in km; emissions in t CO2.

## Code (Python 3, numpy/scipy>=1.9 (HiGHS)/pandas/openpyxl/matplotlib)
- `build_case.py`: all nodes, public-data anchors and derived parameters. Run it to rebuild the data.
- `model.py`: Problem R as a sparse MILP solved with `scipy.optimize.milp`. `loader.py` reads the Excel files.
- `scenarios.py`: status-quo fixing and KPI extraction. `run_scen.py out.jsonl label1,label2,...` runs the scenarios.
- `figures.py`: draws the maps and charts. `basemap.py` holds the schematic outlines.
- `make_report.py` + `report_body.tex`: generate `case_study.tex` from the results.

Reproduce: `python3 run_scen.py res_a.jsonl` (about 40 s per scenario), then `python3 figures.py`, then `python3 make_report.py`.
