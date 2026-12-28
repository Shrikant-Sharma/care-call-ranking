terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

variable "project_id" {
  type        = string
  description = "Existing unbilled Google Cloud project with BigQuery sandbox enabled."
}

provider "google" {
  project = var.project_id
}

locals {
  expiration_ms = 60 * 24 * 60 * 60 * 1000
}

resource "google_bigquery_dataset" "claims" {
  for_each = toset(["raw", "clean", "marts"])

  dataset_id                      = each.key
  location                        = "US"
  default_table_expiration_ms     = local.expiration_ms
  default_partition_expiration_ms = local.expiration_ms
  # Refuse to remove tables as a side effect of removing a dataset.
  delete_contents_on_destroy = false
}
