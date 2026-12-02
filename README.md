# NSW Road Safety Dashboard

An interactive dashboard for NSW crash hotspots, time patterns, school-zone exposure and intervention planning.

[Open the live dashboard](https://qimatxbase.github.io/nsw_road_safety_dashboard/)

**Technologies:** Python · Streamlit · pandas · Plotly

## Contents

- [Architecture and data flow](#architecture-and-data-flow)
- [Dataset and interpretation](#dataset-and-interpretation)
- [Data dictionary](docs/data-dictionary.md)
- [Academic context and contribution](#academic-context-and-contribution)
- [Recognition](#recognition)
- [What is included](#what-is-included)
- [Setup](#setup)
- [Run](#run)
- [Browser build](#browser-build)
- [Further documentation](#further-documentation)
- [Source and credits](#source-and-credits)

## Architecture and data flow

The dashboard uses one shared data preparation and filtering pipeline. Each view receives the same filtered records, so its charts, maps and summaries can be compared directly.

```mermaid
flowchart TD
    A["Bundled NSW crash CSV"] --> B["Normalise column names and keep year >= 2024"]
    B --> C["Derive season, ordered time labels and severity flags"]
    C --> D["Apply shared sidebar filters"]
    D --> E["Render five dashboard views"]
    E --> F["Charts, maps and narrative summaries"]
    D --> G["Illustrative intervention scenario"]
```

| Responsibility | Entry point |
| --- | --- |
| Load records, standardise fields, derive variables and apply filters | [utils.py](utils.py) |
| Cache prepared data, display KPIs and connect the views | [app.py](app.py) |
| Overall trends and crash outcomes | [tabs/overview.py](tabs/overview.py) |
| Hotspots, school zones and maps | [tabs/hotspots.py](tabs/hotspots.py) |
| Weekday and two-hour patterns | [tabs/time_risk.py](tabs/time_risk.py) |
| Weather, light and road conditions | [tabs/external_conditions.py](tabs/external_conditions.py) |
| Scenario summaries and the illustrative simulator | [tabs/decision_summary.py](tabs/decision_summary.py) |

The modules run in a Streamlit server and in the [browser build](#browser-build), which runs Python through Stlite. Both use the same data flow.

## Dataset and interpretation

The included CSVs come from the [NSW Government crash-data dataset](https://data.nsw.gov.au/data/dataset/2-nsw-crash-data), attributed to Transport for NSW / Centre for Road Safety. The application keeps `year_of_crash >= 2024`. With the checked-in data, this produces **18,939 crash records across 130 LGAs**, all from 2024.

The [data dictionary](docs/data-dictionary.md) documents all 50 source columns and the 10 fields derived in [utils.py](utils.py).

The decision view applies a **hypothetical 20% reduction** to the selected count. Establishing an intervention effect requires an evaluation with comparable traffic exposure. The simulator illustrates one road layout and a sample vehicle trajectory.

## Academic context and contribution

Created for **UTS 36104, Assessment Task 3, Group 22**. This is a team assessment project.

The technical documentation credits **Khanh Hoang Nguyen as Lead Developer**, responsible for the core Streamlit application, workflow integration, interactive controls, hotspot and time-pattern analysis, and maps. The dashboard and accompanying analysis are presented with the team's original source credits.

## Recognition

**Winner — The Persuasion Pitch Competition**, UTS 36104, Autumn 2026, selected from 27 entries. [View certificate](docs/certificates/Certificate_UTS_Persuasion_Pitch_Competition_2026.pdf).

## What is included

- Five views covering overview, hotspots, temporal risk, external conditions and decisions.
- Independent filters for month, location, crash outcome, school zones and speed limits. Leave a filter empty to include all values.
- Maps, visual summaries and explicitly hypothetical intervention scenarios.

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

The included CSVs support the local dashboard. See [Dataset and interpretation](#dataset-and-interpretation) for the source, filtering rule and analytical limits.

## Browser build

[web/index.html](web/index.html) mounts the Python application through Stlite. [scripts/build_pages.py](scripts/build_pages.py) stages the 2024-onward source records under the filename expected by the loader. The app derives fields and applies sidebar filters in the browser.

```bash
python3 scripts/build_pages.py _site
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open `http://127.0.0.1:8000` to preview the build. The output path must be new when the build runs.

The browser downloads its Python runtime and dependencies on the first visit, so initial loading can take longer than later interactions. Runtime assets and map tiles require network access.

## Further documentation

- [Data dictionary: source columns](docs/data-dictionary.md#source-columns)
- [Data dictionary: derived fields](docs/data-dictionary.md#derived-fields)
- [Data dictionary: interpretation limits](docs/data-dictionary.md#interpretation-limits)
- [Original project notes](docs/original_readme.md), including [dataset context](docs/original_readme.md#dataset), [features](docs/original_readme.md#dashboard-features) and [screenshots](docs/original_readme.md#dashboard-tabs-and-screenshots)
- [Source history and retained filenames](docs/source_history.md)

## Source and credits

This portfolio snapshot preserves work from the following repositories. Existing author credits, citations and license files are retained; team and upstream code are not presented as solely authored work.

- https://github.com/Qimatxbase/DVN
- https://github.com/lLuckil/36104_DVN_AT3_G22

[Back to top](#nsw-road-safety-dashboard)
