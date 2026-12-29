# Daily ATS hiring signals in n8n

[Download the workflow JSON](daily-ats-hiring-signals.json) to monitor Stripe, Palantir, and Ashby with [SignalStack’s ATS Actor](https://apify.com/signalstack-io/ats-jobs-scraper). The workflow uses built-in n8n nodes and starts unpublished. It checks for “engineer” or “account executive”, excludes “intern”, and delivers up to 100 new matches per run.

## 1. Import the workflow

1. Open the JSON file on GitHub and select **Download raw file**.
2. In n8n, open a blank workflow and use **⋯ → Import JSON** (or **Import from File** on older versions). Select the downloaded file. You can also paste the copied JSON onto the canvas.
3. Keep the workflow unpublished until both HTTP nodes are configured.

## 2. Connect Apify

Open **Monitor ATS jobs**. Choose one authentication method.

- **n8n Cloud or restricted self-hosted instances** — Remove the supplied `Authorization` header and turn off **Send Headers**. Set **Authentication → Generic Credential Type → Header Auth**. Create a credential with name `Authorization` and value `Bearer <your Apify token>`. Replace the placeholder, including the angle brackets. n8n injects this credential separately.
- **Self-hosted with environment access enabled** — Set `APIFY_TOKEN` in the environment of the n8n process and any execution workers. Restart those processes. Keep the imported header expression `Bearer {{ $env.APIFY_TOKEN }}`.

Use a [personal API token](https://console.apify.com/settings/integrations). Never paste it into the JSON body or the request URL.

## 3. Connect Slack or Discord

**Slack** — Create an [incoming webhook](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks/) for the destination channel. In **Post to Slack**, replace `YOUR_SLACK_WEBHOOK_URL` with the webhook URL. The node sends one message per match, spaced 1.1 seconds apart.

**Discord** — Use a Discord channel webhook URL in the same node instead. Replace its **JSON** body with this expression in the n8n expression editor.

```js
{{ JSON.stringify({ content: $json.text, allowed_mentions: { parse: [] } }) }}
```

Webhook URLs are secrets. Limit access to the configured workflow and restore the placeholder before sharing any export.

## 4. Test, then schedule

1. Use a test channel. In **Monitor ATS jobs**, change `stateKey` to a fresh value such as `n8n-hiring-test-01`, set `emitOnFirstRun` to `true`, and reduce `maxResults` to `3`. Leave `onlyNew` enabled.
2. Select **Execute workflow**. Expect one alert per returned job. The first test can deliver existing matches and incur Actor event charges. A reused key already has history, so choose another fresh key to test first-run behavior again.
3. Restore `stateKey` to `n8n-daily-hiring-signals`, `emitOnFirstRun` to `false`, and `maxResults` to `100`. Keep `stateStoreName` at `ats-jobs-monitor-state`. Switch to the intended channel.
4. Execute once to create a silent baseline for each new board. **Any new jobs?** routes an empty response to its unconnected false output. Subsequent runs send only newly observed matches.
5. The schedule is daily at **09:00 UTC**. To change the timezone, update **Workflow settings → Timezone** and rename the trigger to match. Save and publish (or activate) the workflow.

## Recovery

Use a distinct state key for each independent monitor. Avoid overlapping runs with the same store and key. The Actor saves its state before webhook delivery. If a post fails, replay only the missing messages from the saved execution or Apify dataset. Rerunning the Actor may return no rows or advance the monitor again.

The [synchronous endpoint](https://docs.apify.com/api/v2/actor-run-sync-get-dataset-items-post) has a 300-second limit. On a timeout, check the run in Apify Console before starting another one.
