# Optional BigQuery sandbox

This configuration defines the US datasets `raw`, `clean` and `marts`. New tables and partitions expire after 60 days. Empty datasets remain until removed. The local DuckDB run needs no Google account.

## Check locally

From this directory, run `terraform fmt -check`, `terraform init -backend=false` and `terraform validate`. Initialization downloads the Google provider. These checks use no Google credentials.

## Set up later

The project owner creates a dedicated [BigQuery sandbox](https://docs.cloud.google.com/bigquery/docs/sandbox) project without billing and signs in personally with `gcloud auth application-default login`. Keep credentials outside the repository. From this directory, use the same project ID throughout.

```powershell
$env:TF_VAR_project_id = 'your-project-id'
terraform init
terraform plan
terraform apply
```

Check the project and the three new datasets before approving. Terraform does not load data. Test locally first, then budget storage and load each table only once. Deleting data does not restore the sandbox's lifetime 10 GiB allowance.

## Tear down

Keep the local state until removal is complete. In the same directory with the same project ID, inspect `terraform plan -destroy`. For safety the [dataset resource](https://registry.terraform.io/providers/hashicorp/google/latest/docs/resources/bigquery_dataset) refuses to remove nonempty datasets. Wait for expiry or explicitly remove only project tables and views you intend to discard. Run `terraform destroy`, check the three dataset names and confirm. The Google Cloud project itself remains.
