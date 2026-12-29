# Quimera: Venezuelan Dreams

*What do people dream about Venezuela, and how do they tell those stories?*

I’m Mónica Correa, a history teacher and data journalist. I started Quimera as a personal, noncommercial project to explore the dreams people share in Spanish on X (formerly Twitter).

Reading Charlotte Beradt’s *Das Dritte Reich des Traums* made me wonder how traumatic experiences influence what we dream about. I began looking for Venezuela in the dreams people shared online. Alongside stories of loss and violence, I look for moments of hope and connection.

[Read Quimera on X](https://x.com/QuimeraVzla) · [Methodology](docs/methodology.md) · [Product decisions](docs/product-decisions.md) · [Roadmap](docs/roadmap.md)

## From a search to an illustration

1. **Collect.** I use Python and SocialData to search one of 11 categories at a time. By default, my script searches the past three calendar months, removes duplicate IDs within each page and saves the results to a CSV file.
2. **Review.** I check whether the person describes a dream during sleep and whether it connects to Venezuela. In research mode, I can also review posts that my filters would normally exclude.
3. **Illustrate.** I keep the date and link to the original post in Google Sheets for my own reference. When I design an image in Canva, I include only the text and the author’s name.

I manage Quimera from the first search to the final post. My script saves post IDs without usernames. I update the spreadsheet, verify attribution and publish to X myself.

## What I learned from reviewing 232 records

| Round | Search coverage | Records | Relevant | Not relevant | Unclear | Precision |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 0.1.0 | Four initial categories | 80 | 50 | 30 | 0 | 62.5% |
| 0.2.0 | Seven additional categories | 135 | 8 | 127 | 0 | 5.9% |
| 0.3.0 | New results from a three-month window | 17 | 2 | 14 | 1 | 12.5% |

Precision measures the share of relevant results among completed decisions. The last round had 16 such decisions. The samples differ in category mix, time window and treatment of repeats. The percentages describe each sample separately.

**I was finding the same stories again.** In the third round, I had already reviewed 69 of the 86 results. By comparing post IDs, I narrowed my reading list to 17 new posts. SocialData had already returned the repeats, so I still need to test whether changing my searches can reduce costs.

**I simplified Quimera.** What I needed most was a short list of recent stories I could trace back to their authors. I kept the CSV files and a private spreadsheet. A database, automated classification and a public dashboard can wait. [Read the scope](docs/project-scope.md) and [geography case study](docs/geography-evaluation.md).

## Try a search offline

Use Python 3.11 or later. These commands create an isolated environment on macOS or Linux, preview a query and run the tests. No API key is needed for these steps.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py --category geography
python -m pytest -q tests
```

Use `python main.py --help` for category names. The [search dictionary](config/search_keywords.json) includes the two active Spanish forms “soñé” and “soñe”, category terms and editorial exclusions. It contains explicit language used for filtering.

## Collect one page

Set `SOCIALDATA_API_KEY` in your environment or a local, ignored `.env` file. Only `--fetch` sends a request. Each live request may incur charges. The script requests one page without automatic retries.

```sh
python main.py --category geography --fetch
```

| Option | Effect |
| --- | --- |
| `--months 1` | Change the lookback to one calendar month. The default is three. |
| `--historical` | Remove the lower date limit for historical research. |
| `--research` | Keep flagged posts in a separate review CSV with a priority queue and publication status. |

Standard exports go to `data/`. Research exports go to `data/research/`. The latest institutions query returned HTTP 422. Its cause is still under investigation. [See the changelog](CHANGELOG.md).

## Privacy and contact

Keep raw data, notebooks and credentials private. A post can identify someone even without a username. The public examples use aggregate counts and synthetic test inputs. A research notebook was removed from the current tree. Earlier Git history may still contain saved output.

If you’d like me to remove your post, [contact me](mailto:monica@monicacorrea.com). The [MIT license](LICENSE) covers the project code. Authors retain rights to their posts.
