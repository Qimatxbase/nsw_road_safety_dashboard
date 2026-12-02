# Data dictionary

[Project README](../README.md) · [Architecture and data flow](../README.md#architecture-and-data-flow)

## Contents

- [File scope and processing](#file-scope-and-processing)
- [Source columns](#source-columns)
- [Derived fields](#derived-fields)
- [Interpretation limits](#interpretation-limits)
- [Source and credits](#source-and-credits)

## File scope and processing

The source is the bundled [data/nsw_crash_data_clean.csv](../data/nsw_crash_data_clean.csv), based on the [NSW Government crash-data dataset](https://data.nsw.gov.au/data/dataset/2-nsw-crash-data). One row represents a recorded crash. The dashboard adds 10 derived fields to the 50 source columns.

[utils.py](../utils.py) strips and lowercases column names and replaces spaces with underscores. It converts `year_of_crash` to numeric, keeps years from 2024 onward, then regenerates the derived fields. It also converts coordinates and casualty counts to numbers, assigning a missing value to any invalid input. Sidebar controls compare categorical labels as strings.

The checked-in filtered view contains 18,939 crashes across 130 LGAs, all from 2024. The optional `data/nsw_crash_data_2024_onward.csv` export includes derived fields. Regenerate the ordered categorical fields after reading the CSV. The browser build stages the selected source records and applies the same preparation functions at runtime.

## Source columns

These names follow the normalised CSV header and use the source classification labels and codes. See the source dataset documentation for formal definitions and changes in the reporting scheme.

| Field | Value / treatment | Meaning |
| --- | --- | --- |
| `crash_id` | Identifier | Source identifier for a crash record. |
| `degree_of_crash` | Categorical label | Overall crash outcome, used to derive fatal, injury and casualty flags. |
| `degree_of_crash_-_detailed` | Categorical label | Detailed outcome classification supplied by the source. |
| `reporting_year` | Source year value | Reporting year recorded in the source, distinct from the crash-year filter. |
| `year_of_crash` | Numeric, filtered to `>= 2024` | Calendar year of the crash. |
| `month_of_crash` | Month-name label | Month used for filtering, ordered trends and Australian seasons. |
| `day_of_week_of_crash` | Weekday label | Weekday used for ordered comparisons and time-pattern charts. |
| `two-hour_intervals` | Time-interval label | Source two-hour interval. Its starting hour supplies the broader time band. |
| `street_of_crash` | Source location text | Street name recorded for the crash location. |
| `street_type` | Source location label | Street-type abbreviation or classification. |
| `distance` | Source location value | Distance attribute from the source location reference. |
| `direction` | Source location label | Direction attribute retained with the source location reference. |
| `identifying_feature` | Source location text | Named feature used in the source location description. |
| `identifying_feature_type` | Source location label | Classification of that identifying feature. |
| `town` | Locality label | Town or locality recorded by the source. |
| `route_no.` | Source route identifier | Route number or identifier retained from the source. |
| `school_zone_location` | Categorical label | School-zone location classification. Recognised Yes values count toward the school-zone KPI. |
| `school_zone_active` | Categorical label | Source classification of school-zone activity at the crash time. |
| `type_of_location` | Categorical label | Road or intersection location type used in crash-location comparisons. |
| `latitude` | Numeric coordinate | Source latitude, used with longitude for maps. |
| `longitude` | Numeric coordinate | Source longitude, used with latitude for maps. |
| `lga` | Area label | Local Government Area used for filters, rankings and geographic summaries. |
| `urbanisation` | Source area label | Source urbanisation classification. |
| `conurbation_1` | Source area label | Source conurbation or broader settlement-area classification. |
| `alignment` | Categorical label | Recorded road alignment, such as straight or curved. |
| `primary_permanent_feature` | Source feature label | Primary permanent road/location feature classification. |
| `primary_temporary_feature` | Source feature label | Primary temporary road/location feature classification. |
| `primary_hazardous_feature` | Source feature label | Primary hazardous-feature classification recorded by the source. |
| `street_lighting` | Categorical label | Artificial street-lighting condition. |
| `road_surface` | Categorical label | Road surface material or type. |
| `surface_condition` | Categorical label | Surface condition, such as dry or wet. |
| `weather` | Categorical label | Weather recorded for the crash. |
| `natural_lighting` | Categorical label | Natural-light condition, such as daylight or darkness. |
| `signals_operation` | Categorical label | Recorded operation of traffic signals. |
| `other_traffic_control` | Categorical label | Other recorded traffic-control arrangements. |
| `speed_limit` | Source label compared as text | Posted speed-limit category used for filtering. |
| `road_classification_(admin)` | Source classification | Administrative classification of the road. |
| `rum_-_code` | Source code | RUM crash-movement classification code. |
| `rum_-_description` | Source label | Description paired with the RUM code. |
| `dca_-_code` | Source code | DCA crash-configuration classification code. |
| `dca_-_description` | Source label | Description paired with the DCA code. |
| `dca_supplement` | Source classification | Additional DCA classification information. |
| `first_impact_type` | Categorical label | Type of first impact recorded for the crash. |
| `key_tu_type` | Categorical label | Source classification of the key traffic unit involved. |
| `other_tu_type` | Categorical label | Source classification of the other traffic unit involved, where supplied. |
| `no._of_traffic_units_involved` | Source count | Number of traffic units involved in the crash. |
| `no._killed` | Numeric count | People killed in the recorded crash. |
| `no._seriously_injured` | Numeric count | People classified as seriously injured. |
| `no._moderately_injured` | Numeric count | People classified as moderately injured. |
| `no._minor-other_injured` | Numeric count | People classified as having minor or other injuries. |

## Derived fields

These fields are generated by `add_engineered_fields()` in [utils.py](../utils.py). They are absent from the 50-column source CSV and may appear in the optional filtered export.

| Field | Runtime type | Definition and use |
| --- | --- | --- |
| `month_num` | Numeric or missing | Month name mapped to 1–12 to derive the season. |
| `month_label` | Ordered categorical | Month ordered January–December for chronological charts. |
| `season` | String | Summer (Dec–Feb), Autumn (Mar–May), Winter (Jun–Aug), Spring (Sep–Nov) or Unknown for a missing month. |
| `day_label` | Ordered categorical | Weekdays ordered Monday–Sunday. |
| `time_label` | Ordered categorical | Two-hour intervals ordered using `TIME_ORDER`, including the Unknown label. |
| `time_band` | String | Broader time group derived from the interval’s starting hour. |
| `is_peak_commute` | Boolean | True for AM peak / school commute or PM peak / evening commute time bands. |
| `is_fatal` | Boolean | Case-insensitive `fatal` match in `degree_of_crash` for counting fatal crash records. |
| `is_injury` | Boolean | Case-insensitive `injury` match in `degree_of_crash` for counting injury crash records. |
| `is_casualty` | Boolean | `is_fatal OR is_injury` for casualty-crash counts and proportions. |

Time-band mapping uses the source interval’s start hour:

| Start hour | Derived label |
| --- | --- |
| 06 or 08 | AM peak / school commute |
| 16 or 18 | PM peak / evening commute |
| 10, 12 or 14 | Midday / afternoon |
| 20 or 22 | Evening / night |
| 00, 02 or 04 | Late night / early morning |
| Missing or unparseable | Unknown |
| Another parsed hour | Other |

## Interpretation limits

- **Crashes and people are different units.** Fatal/injury KPIs count flagged crash records. The `no._killed` and injury-count fields count people.
- **Counts describe context.** Traffic volume, time spent in each weather condition and other exposure denominators are absent. Counts and casualty proportions alone do not establish relative crash probability or causation.
- **School-zone counts follow source labels.** `is_yes_series()` recognises Yes, Y, True and 1 without case sensitivity. A location flag is distinct from the active-school-zone classification.
- **Source classifications stay intact.** Missing/Unknown labels and original category definitions should be reviewed before combining or comparing groups.
- **The 20% scenario is hypothetical.** The app applies it to the selected crash count. The animation illustrates one road layout and vehicle trajectory.

## Source and credits

Data is attributed to **Transport for NSW / Centre for Road Safety**, published through the [NSW Government Open Data Portal](https://data.nsw.gov.au/data/dataset/2-nsw-crash-data). Field selection and derived-variable logic are part of the **UTS 36104, AT3, Group 22** team project. This dictionary describes the bundled files and application code.

See the [project contribution statement](../README.md#academic-context-and-contribution), [original project notes](original_readme.md#dataset) and [source history](source_history.md) for provenance.

[Back to contents](#contents)
