# Care Call Ranking

All members are made up. This project uses public synthetic Medicare claims from CMS.
It cannot tell us how many real hospital stays a call would prevent.

When nurses have limited time, how does ranking members by spending compare with ranking them by their chance of a hospital stay? The [brief](BRIEF.md) also lays out a later experiment on who might benefit from a call.

## Run locally

Use a recent Python environment with the [documented dependencies and setup](docs/data.md). From the repository root, run the commands below. They download the public data and build a local DuckDB database.

```sh
python -m pip install -r requirements.txt
python pipeline/get_data.py
python pipeline/build.py
python -m unittest discover -s tests
python pipeline/risk.py
```

The [risk comparison](results/risk.md) shows how many subsequent stays each list captured. See the [coverage counts](results/coverage.md), [decisions](DECISIONS.md), [prompt log](PROMPTS.md) and [optional Terraform setup](infra/README.md). The MIT license covers the project code. CMS data and third-party code sets are separate.
