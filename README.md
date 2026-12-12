# City of Ottawa Job Postings Data

A structured, machine-readable collection of employment opportunities published by the [City of Ottawa](https://jobs-emplois.ottawa.ca/city-jobs/search).

The dataset is intended for researchers, developers, data analysts, and anyone interested in municipal employment trends.

**Important**: This repository is an independently maintained representation of publicly available job postings. It is not an official City of Ottawa publication or API.

## Accessing the data

The dataset is provided as raw JSON so it can be consumed directly without downloading or processing the entire repository.

| File | Description |
|-------|-------------|
| data/processed/data.json | Job posting dataset |
| data/html/ | Raw HTML snapshots of the scraped posting pages (gzip-compressed, one file per requisition) |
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

print(f"Last updated: {metadata['last_date_scraped']}")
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

## Schema

`data/processed/data.json` is a JSON object with two keys: `metadata` (source, scrape timestamps, record count, schema version) and `job_postings` (one record per posting). The full machine-readable schema, including field descriptions, is in [datapackage.json](datapackage.json).

Each posting record can carry the fields below. `requisition_id` is the primary key and is unique per posting. Not every field is present in every record; fields the source posting does not provide are omitted.

| Field | Description |
|-------|-------------|
| requisition_id | City of Ottawa requisition number, unique per posting |
| title | Job title |
| organization | Hiring organization |
| job_url | Link to the posting on the City jobs site |
| department | City department |
| service | Branch or service within the department |
| employment_type | Employment type as posted (e.g. full-time temporary) |
| affiliation | Union or employee group affiliation |
| salary_information | Salary range as posted |
| location | Work location |
| city | City |
| job_category | Job category |
| work_hours | Hours per week as posted |
| application_close | Application closing date (DD/MM/YYYY) |
| date_scraped | When this record was scraped (ISO 8601, UTC) |
| sections | Posting body split into named sections (e.g. JOB SUMMARY, EDUCATION AND EXPERIENCE, KNOWLEDGE, COMPETENCIES, SKILLS AND ABILITIES, WHAT YOU NEED TO KNOW); each section is a list of paragraphs |

## Updates

The repository is maintained through an automated web-scraping workflow in the [city-of-ottawa-job-postings](https://github.com/justinj-evans/city-of-ottawa-job-postings) repository.

- **Usage**: respects City of Ottawa webscraping usage [guidelines](https://ottawa.ca/robots.txt)
- **Frequency**: weekly
- **Limitations**: Data reflects information available during extraction. Job postings may change or disappear from the source website.

## Contributions

Your contributions are always welcome!

If you have used the data and would like to link your repository, make a [pull request](https://docs.github.com/en/pull-requests/reference/pull-requests) with the information below:

- Add the link: * [project-name](http://example.com/) - A short description ends with a period.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details. The MIT License covers this repository (its structure, metadata, and tooling); the job posting content itself originates from the City of Ottawa and remains subject to the City's terms.
