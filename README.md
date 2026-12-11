# City of Ottawa Job Postings Data

A structured, machine-readable collection of employment opportunities published by the [City of Ottawa](https://jobs-emplois.ottawa.ca/city-jobs/search).

The dataset is intended for researchers, developers, data analysts, and anyone interested in municipal employment trends.

**Important**: This repository is an independently maintained representation of publicly available job postings. It is not an official City of Ottawa publication or API.

## Accessing the data

The dataset is provided as raw JSON so it can be consumed directly without downloading or processing the entire repository.

| File | Description |
|-------|-------------|
| data/data.json | Job posting dataset |
| datapackage.json | Frictionless Data Package metadata and resource definitions |


The dataset can be downloaded directly and used with Python, R, or other tools that support JSON.

<details>
<summary>Download with Python</summary>

### Python
```python

import json
from urllib.request import urlopen

DATA_URL = (
    "https://raw.githubusercontent.com/"
    "justinj-evans/city-of-ottawa-job-postings-data/"
    "main/data/processed/data.json"
)

with urlopen(DATA_URL) as response:
    data = json.load(response)

metadata = data["metadata"]
jobs = data["job_postings"]

print(f"Last updated: {metadata['scraped_at']}")
print(f"Total postings: {metadata['record_count']}")

```
</details>

<details>
<summary>Download with curl</summary>

### CURL
```bash
curl -L \
  https://raw.githubusercontent.com/justinj-evans/city-of-ottawa-job-postings-data/main/data/processed/data.json \
  -o data.json
```
</details>


## Updates

The repository is mainatained through an automated web-scraping workflow in the [city-of-ottawa-job-postings](https://github.com/justinj-evans/city-of-ottawa-job-postings) repository.

- **Usage**: respects City of Ottawa webscraping usage [guidelines](https://ottawa.ca/robots.txt)
- **Frequency**: weekly
- **Limitations**: Data reflects information available during extraction. Job postings may change or disappear from the source website.

## Contributions

Your contributions are always welcome!

If you have used the data and would like to link your repository, make a [pull request](https://docs.github.com/en/pull-requests/reference/pull-requests) with the information below:

- Add the link: * [project-name](http://example.com/) - A short description ends with a period.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

