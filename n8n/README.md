# Daily ATS hiring digest in n8n

[Import the workflow](daily-ats-hiring-signals.json) to check Stripe, Palantir, and Ashby daily at **09:00 UTC**. [SignalStack’s Actor](https://apify.com/signalstack-io/ats-jobs-scraper) matches titles containing “engineer” or “account executive”, excludes “intern”, and returns up to 100 new jobs per run. The workflow uses only built-in nodes and starts inactive.

| Jobs returned | Webhook behavior |
| --- | --- |
| 0 | No request. The IF node routes `[]` to its unconnected false output. |
| 1–15 | One digest, grouped by company. Long entries can reduce the number shown. |
| 16–100 | One digest with up to 15 roles. The final line counts the rest, for example `+85 more roles` when 15 of 100 fit. |

The digest takes the first roles in dataset order and groups them by company. It shows each title, location, salary when available, and application link. Missing locations and unusable links get a placeholder. The formatter shortens long fields and drops whole entries to fit the channel limit. It never cuts a link in half. The count includes every omitted job in the returned dataset. Open the run’s dataset in Apify Console for the full list.

This sample shows two matches at one company. Only the first role lists a salary.

```text
Hiring digest · 2 new roles

Example Co
• Platform Engineer · London · GBP 90,000–110,000
  https://example.com/jobs/101
• Account Executive · Remote
  https://example.com/jobs/102
```

## 1. Import the workflow

1. Open the JSON file on GitHub and select **Download raw file**.
2. Open a blank workflow in n8n and choose **⋯ → Import JSON** or **Import from File**. You can also paste the entire JSON onto the canvas.
3. Leave the workflow inactive until both HTTP nodes are configured.

## 2. Connect Apify

Open **Monitor ATS jobs**. Choose one method for your [Apify token](https://console.apify.com/settings/integrations).

- **n8n Cloud or restricted self-hosted instances** — Remove the supplied `Authorization` header and turn off **Send Headers**. Set **Authentication → Generic Credential Type → Header Auth**. Create a credential with name `Authorization` and value `Bearer <your Apify token>`. Replace the placeholder, including the angle brackets.
- **Self-hosted with environment access enabled** — Set `APIFY_TOKEN` in the environment of the n8n process and any execution workers. Restart those processes. Keep the imported header expression `Bearer {{ $env.APIFY_TOKEN }}`.

Keep the HTTP response format set to **JSON** with **Include Response Headers and Status** enabled. This keeps the returned array in `body`, so **Any new jobs?** can check its length. **Build hiring digest** runs once for all items and passes at most one item to the webhook.

## 3. Choose Slack or Discord

**Slack** — Create an [incoming webhook](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks/) for the destination channel. In **Post to Slack**, replace `YOUR_SLACK_WEBHOOK_URL` with that URL. Keep the supplied JSON body. It uses `$json.text`, capped at 3,600 characters after Slack escaping, with link and media previews disabled.

**Discord** — In the same node, use a Discord channel webhook URL. Replace the **JSON** body with this expression in the n8n expression editor. It uses a separate 1,900-character digest, disables mentions, and suppresses link embeds.

```js
{{ JSON.stringify({ content: $json.discordText, allowed_mentions: { parse: [] }, flags: 4 }) }}
```

Keep the webhook response format set to **Text**. Store the webhook URL privately and restore the placeholder before sharing an export. Keep the Apify token out of the request URL and body.

## 4. Test, then schedule

1. Use a test channel. In **Monitor ATS jobs**, choose a fresh `stateKey` such as `n8n-hiring-test-01`, set `emitOnFirstRun` to `true`, and reduce `maxResults` to `3`. Keep `onlyNew` enabled. This test can incur Actor event charges.
2. Select **Execute workflow**. If any jobs match, expect **one** digest containing up to three roles. With no matches, expect zero webhook calls. Use a fresh key to repeat a first-run test.
3. Restore `stateKey` to `n8n-daily-hiring-signals`, `emitOnFirstRun` to `false`, and `maxResults` to `100`. Keep `stateStoreName` at `ats-jobs-monitor-state`. Switch to the intended channel.
4. Execute once. The first successful check of each new board creates a silent baseline. Keep the same key for subsequent daily checks. Reusing an existing production key resumes its history.
5. Save and publish or activate the workflow. To change the **09:00 UTC** schedule, edit the trigger or the workflow timezone and update the canvas labels to match.

## Recovery

Avoid overlapping runs on the same store and key. If the [synchronous request](https://docs.apify.com/api/v2/actor-run-sync-get-dataset-items-post) times out after 300 seconds, check the run in Apify Console before retrying. The Actor may still finish and update its monitor state.

If webhook delivery fails, check the channel first. If the digest is missing, replay only the webhook step with the saved **Build hiring digest** output. Running the Actor again may advance the monitor or return an empty result.
