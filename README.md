# Care Call Ranking

All members are made up. This project uses public synthetic Medicare claims from CMS.
It cannot tell us how many real hospital stays a call would prevent.

When nurses have limited time, should they prioritize members who cost the most, those most likely to have a hospital stay, or those a call could help most? The [list comparison](results/lists.md) explores this question with a randomized lottery and openly invented call effects.

## Run locally

Use a recent Python environment with the [documented dependencies and setup](docs/data.md). From the repository root, run the commands below. They download the public data and build a local DuckDB database.

```sh
python -m pip install -r requirements.txt
python pipeline/get_data.py
python pipeline/build.py
python -m unittest discover -s tests
python pipeline/risk.py
python pipeline/lists.py
```

The [risk comparison](results/risk.md) shows how many subsequent stays each list captured. The last command runs the [lottery](docs/lottery.md) and regenerates the list report and figure. See the [brief](BRIEF.md), [coverage counts](results/coverage.md), [decisions](DECISIONS.md), [prompt log](PROMPTS.md) and [optional Terraform setup](infra/README.md). The MIT license covers the project code. CMS data and third-party code sets are separate.
