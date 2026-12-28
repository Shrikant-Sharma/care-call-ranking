# The same SQL in BigQuery

All people are synthetic. These are totals of the CMS files only.

The files in [sql/](../sql) ran unchanged in a BigQuery sandbox, a Google Cloud project without billing (2026-12-28). [Terraform](../infra/main.tf) had made its datasets. The 6 statements read 709 MB and took 33 seconds in all. **Row counts and checksums matched DuckDB for every table.**

| Table | Rows in DuckDB | Rows in BigQuery | All columns |
| --- | ---: | ---: | --- |
| raw.enrollment | 925,916 | 925,916 | same checksum |
| raw.lines | 1,888,860 | 1,888,860 | same checksum |
| raw.fills | 515,520 | 515,520 | same checksum |
| clean.claims | 555,218 | 555,218 | same checksum |
| clean.months | 925,916 | 925,916 | same checksum |
| clean.episodes | 792,343 | 792,343 | same checksum |
| clean.stays | 19,844 | 19,844 | same checksum |
| marts.drug_days | 3,163,610 | 3,163,610 | same checksum |
| marts.monthly | 677,260 | 677,260 | same checksum |

For the checksum, every value becomes a whole number. The numbers of a row are weighed by column, added and squared, and all rows are added up. Different tables can have the same checksum, so this check cannot prove that every row matches.

The models, the lists and the page run on a laptop. Sandbox tables vanish after 60 days, so this page is the record of the run. [The script](../pipeline/cloud.py) stops without writing it if a row count or checksum differs.
