# The BigQuery sandbox

This configuration defines the US datasets `raw`, `clean` and `marts`. New tables and partitions expire after 60 days. Empty datasets remain until removed. The project runs without any of this: DuckDB makes the same tables on a laptop.

## Check without an account

From this directory, run `terraform fmt -check`, `terraform init -backend=false` and `terraform validate`. Initialization downloads the Google provider. These checks use no Google credentials.

## Run it

You need Terraform, the Google Cloud CLI and a Google Cloud project without billing, which makes BigQuery a [sandbox](https://docs.cloud.google.com/bigquery/docs/sandbox). Sign in yourself. No key file is needed, and none belongs in the repository. In PowerShell, from the project root:

```powershell
$project = 'your-project-id'
gcloud auth application-default login
gcloud auth application-default set-quota-project $project
$env:TF_VAR_project_id = $project
terraform -chdir=infra init
terraform -chdir=infra apply
python -m pip install -r infra/requirements.txt
python pipeline/cloud.py $project
```

Check the project and the three new datasets before you say yes to `apply`. The script needs `data/care.duckdb` from `python run_all.py`. It loads the three raw tables as Parquet, runs the files in `sql/`, compares each table's row count and checksum with DuckDB and writes `results/bigquery.md` on success. To conserve the sandbox allowance, it keeps the tables that it already made. `data/cloud/made.json` records which project and which SQL each table came from. If a table came from anything else, the script stops and names it. Remove that table and start again.

## Take it down

Keep the local state until removal is complete. With the same project ID, inspect `terraform -chdir=infra plan -destroy`. For safety the [dataset resource](https://registry.terraform.io/providers/hashicorp/google/latest/docs/resources/bigquery_dataset) refuses to remove datasets that still hold tables. Wait for the 60 days or remove only tables you intend to discard. Then run `terraform -chdir=infra destroy`, check the three dataset names and confirm. The Google Cloud project itself remains.
