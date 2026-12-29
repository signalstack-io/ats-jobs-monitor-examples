# ATS Jobs Scraper & Monitor examples

Use [SignalStack’s ATS Jobs Scraper & Monitor](https://apify.com/signalstack-io/ats-jobs-scraper) to track public jobs on **Greenhouse, Lever, and Ashby**. These examples group new matches into a daily Slack digest, export them to JSON or CSV, or let an AI agent query the Actor through Apify MCP.

The Actor reads HTTP/JSON feeds without a headless browser. It runs on Apify with Limited Permissions and 512 MB of memory by default.

| Use case | What to watch | Start with |
| --- | --- | --- |
| Sales hiring signals | A target account adds an account executive or engineering role | [Daily n8n alerts](n8n/README.md) |
| Recruiting agency pipeline | New roles by department and location, with application links | [Python export](examples/python/monitor_jobs.py) |
| Remote job feed | Remote engineering roles posted in the last 24 hours | [MCP search](mcp/README.md) or [Node.js](examples/node/monitor-jobs.mjs) |

**[Pricing](https://apify.com/signalstack-io/ats-jobs-scraper)** is $2.50 per 1,000 delivered jobs, down to $1.75 per 1,000 with eligible Apify Store discounts on paid plans. There is no start fee. A monitor run that delivers zero new matches costs **$0 in Actor events**. At the base rate, 100 delivered jobs cost $0.25.

## 1. n8n quickstart

[Workflow file](n8n/daily-ats-hiring-signals.json) · [Raw JSON on main](https://raw.githubusercontent.com/signalstack-io/ats-jobs-monitor-examples/main/n8n/daily-ats-hiring-signals.json) · [Setup and Discord instructions](n8n/README.md)

1. Download the workflow JSON, then choose **Import JSON** or **Import from File** in n8n. You can also paste the entire JSON onto a blank canvas.
2. In **Monitor ATS jobs**, create a **Header Auth** credential with **Name** `Authorization` and **Value** `Bearer YOUR_APIFY_TOKEN`. Replace `YOUR_APIFY_TOKEN` with your Apify token. Keep the space after `Bearer`.
3. In **Post to Slack**, replace `YOUR_SLACK_WEBHOOK_URL` with your channel’s incoming webhook URL. Run once to save a silent baseline for each new board, then publish or activate the workflow. It checks the three example boards daily at **09:00 UTC**. An empty result sends nothing. A run with matches sends **one Slack digest** grouped by company.

The digest shows up to 15 roles with title, location, salary when available, and an application link. A **+N more roles** line counts omitted matches, including any that do not fit the message limit. The same five built-in steps work on n8n Cloud and self-hosted n8n without access to environment variables. [Test with a separate state key](n8n/README.md) before activation.

## 2. Node.js and Python quickstart

For the API scripts, set `APIFY_TOKEN` in the environment of the process running the script. Get a token from [Apify Console](https://console.apify.com/settings/integrations). Run the commands below from the repository root. The scripts do not load `.env` automatically.

In Bash, read the token without putting it in shell history.

```bash
read -rsp 'Apify token: ' APIFY_TOKEN
export APIFY_TOKEN
echo
```

In PowerShell 7, use `$env:APIFY_TOKEN = Read-Host 'Apify token' -MaskInput`.

### Node.js 20+

```sh
node examples/node/monitor-jobs.mjs
```

Uses native `fetch` with no dependencies. Writes `jobs-output.json`.

### Python 3.10+

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r examples/python/requirements.txt
python examples/python/monitor_jobs.py
```

On Windows, create the environment with `py -3 -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`. Python writes `jobs_output.json` and `jobs_output.csv`. Array and object values are JSON-encoded in CSV cells.

Both clients overwrite their exports in the working directory after a successful response. A quiet run writes an empty JSON array and, for Python, a CSV header. The [synchronous endpoint](https://docs.apify.com/api/v2/actor-run-sync-get-dataset-items-post) waits up to 300 seconds. After a timeout, check the existing run in Apify Console before retrying. It may still finish and update the monitor.

## 3. AI agents via Apify MCP

Add this Apify MCP server to Claude Desktop, Cursor, or ChatGPT and authorize access with your Apify account.

```text
https://mcp.apify.com?tools=signalstack-io/ats-jobs-scraper
```

Try “Find up to 20 remote engineering roles posted in the last 24 hours and show the application links.” The [MCP guide](mcp/README.md) includes client setup and three copyable prompts with exact Actor inputs.

## Choose what to monitor

The API scripts and n8n workflow watch Stripe, Palantir, and Ashby for titles containing `engineer` or `account executive`, excluding `intern`. Each run delivers at most 100 jobs.

- **Watchlist** — Set `companyUrlsOrSlugs` to ATS-prefixed slugs or full board URLs. With `onlyNew: true` and `emitOnFirstRun: false`, each board’s first successful check saves a baseline without returning existing jobs.
- **State** — Keep the same Apify account, `stateStoreName`, and `stateKey` for repeat checks. Each example uses its own key in `ats-jobs-monitor-state`. Give independent monitors distinct keys and avoid concurrent runs on the same key.
- **Catalog** — For a one-time search of 200+ verified boards, set `companyUrlsOrSlugs: []` and `onlyNew: false`. Both scripts include a commented example. Limit results while testing because a search can return existing jobs.

[SignalStack Actor on Apify](https://apify.com/signalstack-io/ats-jobs-scraper) · [MIT license](LICENSE)
