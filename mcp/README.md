# Run ATS Jobs Scraper & Monitor through MCP

Connect an AI client to [SignalStack’s Actor](https://apify.com/signalstack-io/ats-jobs-scraper) through the [hosted Apify MCP server](https://docs.apify.com/mcp). This URL selects the Actor and includes the tools needed to check a run and read its results.

```text
https://mcp.apify.com?tools=signalstack-io/ats-jobs-scraper
```

## Connect one client

- **[Claude Desktop](https://docs.apify.com/integrations/claude-desktop)** — In Claude, open **Customize → Connectors → Add → Add custom connector**. Name it `ATS jobs`, paste the URL and connect. Enable the connector in a new chat.
- **[ChatGPT](https://docs.apify.com/integrations/chatgpt)** — If your workspace allows custom apps, enable developer mode. Open **Settings → Apps & Connectors → Create**, paste the URL, choose OAuth and create the app. Select it in the chat.
- **[Cursor](https://cursor.com/docs/context/mcp)** — Merge this entry into your project's `.cursor/mcp.json`. Open **Tools & MCPs** and connect the server.

```json
{
  "mcpServers": {
    "ats-jobs": {
      "url": "https://mcp.apify.com?tools=signalstack-io/ats-jobs-scraper"
    }
  }
}
```

Sign in to Apify in your browser and review the OAuth permissions. Keep tokens out of prompts and configuration files. Confirm that `signalstack-io--ats-jobs-scraper` appears in the tool list. Each approved run can incur [Actor charges](https://apify.com/signalstack-io/ats-jobs-scraper/pricing). At the $2.50 per 1,000 base rate, 20 delivered jobs cost $0.05 in Actor events.

## Copy a prompt

### Remote engineering jobs from the last 24 hours

```text
Run signalstack-io/ats-jobs-scraper once with this input.
{
  "companyUrlsOrSlugs": [],
  "atsPlatforms": ["greenhouse", "lever", "ashby"],
  "keywords": ["engineer", "developer"],
  "excludeKeywords": ["intern"],
  "remoteOnly": true,
  "postedWithinHours": 24,
  "maxResults": 20
}
Read the completed run's dataset. List the company, title, eligible locations,
posting date and application link. Mark missing dates as unknown.
```

### Search the built-in catalog by location and department

```text
Run signalstack-io/ats-jobs-scraper once with this input.
{
  "companyUrlsOrSlugs": [],
  "locations": ["London"],
  "departments": ["Engineering", "Product"],
  "includeDescription": true,
  "maxResults": 20
}
Read the completed run's dataset. Group the London roles by company.
Show each title, department and application link. Omit job descriptions.
```

### Track new openings at target accounts

```text
Run signalstack-io/ats-jobs-scraper once with this input.
{
  "companyUrlsOrSlugs": ["greenhouse:stripe", "lever:palantir", "ashby:ashby"],
  "keywords": ["engineer", "account executive"],
  "excludeKeywords": ["intern"],
  "onlyNew": true,
  "emitOnFirstRun": false,
  "stateStoreName": "ats-jobs-monitor-state",
  "stateKey": "mcp-target-accounts",
  "maxResults": 20
}
Read the completed run's dataset and SUMMARY record. Flag failed boards.
For each new match, show the company, title, locations and application link.
If no rows were delivered, report that and stop.
```

The first successful check of each board saves a silent baseline. Repeat the third prompt later with the same Apify account, store and key. Use a separate key for each watchlist and avoid overlapping runs. For automatic checks, use the [daily n8n workflow](../n8n/README.md).

If a run is still in progress, ask the client to poll `get-actor-run` with its run ID. After success, use `get-dataset-items` with the returned dataset ID. Reuse the existing run to avoid duplicate charges or advancing the monitor twice.
