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
