# Diploma verification in Kosovo

A case can arrive in December and receive a decision in February. Counting both events under the same date would put one of them in the wrong year.

## My role

I worked with ECMI Kosovo and the Commission Secretariat to build an Excel register. Staff could use the protocol number and archive reference to locate the paper folder for an application. The register calculated counts and percentages for gender and qualifications and tracked document collection. A separate chart showed decisions by year.

I independently designed the [25-column MariaDB schema](https://github.com/ULIKSI/db-schema-repo/blob/main/schema.sql) and later extended the database to cover secondary-school diplomas. I worked alongside the eKosova team, who developed the PHP application and connected it to the database.

## How the register works

`Nr_Serik` identifies the case even if staff correct its archive or protocol reference. `Data_Aplikimit` records when someone applied. `Data_vendimit` records when the Commission decided the case. `Terheqja` tracks whether the document was collected.

## Excel demonstration

[Download the Excel dashboard](https://github.com/ULIKSI/db-schema-repo/raw/refs/heads/main/Diploma_Verification.xlsx)

This portfolio reconstruction uses 144 fictional cases. It adds automatic annual counts and treats a blank collection field as unknown or inapplicable. The original register and applicant records remain private.

In `LISTA`, find `DEMO-0013`. The application counts in 2021 and the decision counts in 2022. In `GRAFIKA`, compare the two years to see why the dates matter.

## SQL reports

[Read the five queries](reports/queries.sql) · [View the fictional cases](reports/demo.sql) · [Check the results against Excel](reports/test_reports.py)

In 2021 the register shows 14 applications and 12 decisions. How many of those 14 cases are still pending? **None.** Two received decisions in 2022. The first report counts events by year. The second looks at which cases still lack a decision.

| Report | Result for the 144 fictional cases |
| --- | --- |
| Applications and decisions by year | 130 decisions across 2021–2026, including 98 verified and 32 declined. |
| Pending cases by filing year | 14 remain open. The oldest was filed on 27 February 2023. |
| Time to decision | 42.02 calendar days on average, from filing to decision. The range was 7–84 days. |
| Collection of verified documents | 80 collected (81.63%), 12 awaiting collection and 6 with no recorded answer. |
| Applications by qualification | 59 BA, 31 MA, 28 secondary, 18 specialist and 8 doctoral. |

### Run the demo

Use the MariaDB command-line client from the repository root with an empty local database named `diploma_demo`. The account needs permission to create temporary tables. If the database does not exist, create it once with `CREATE DATABASE diploma_demo;`.

```sh
mariadb --abort-source-on-error --table diploma_demo < reports/demo.sql
```

The demo creates a temporary table for this connection and runs all five reports. Closing the connection removes the table. Leave `schema.sql` out of the setup. That historical dump drops and recreates the table.

The sample contains only six fields from `LISTA` rows 8–151. The number in `DEMO-0013` becomes `Nr_Serik = 13`. Filing and decision dates retain their original values. The demo uses short codes to fit the published column widths. `SEC` means secondary school, `V/D/P` mean verified, declined and pending, and `Y/N/NULL` mean yes, no and blank. The collection report only includes verified cases.

### Reproduce the checks

With Python 3.9+ and `openpyxl` installed, run the following from the same directory.

```sh
python3 reports/test_reports.py diploma_demo
```

The tests compare every imported field with the workbook, check every result row and isolate `DEMO-0013` across two calendar years. The example also checks that the collection percentage is undefined when there are no verified cases. Tested with MariaDB 11.4.5.
