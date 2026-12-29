import { writeFile } from 'node:fs/promises';

const endpoint = 'https://api.apify.com/v2/acts/signalstack-io~ats-jobs-scraper/run-sync-get-dataset-items';
const output = 'jobs-output.json';

// Watchlist mode. The first run saves a baseline. Keep this key for subsequent runs.
const input = {
  companyUrlsOrSlugs: ['greenhouse:stripe', 'lever:palantir', 'ashby:ashby'],
  keywords: ['engineer', 'account executive'],
  excludeKeywords: ['intern'],
  onlyNew: true,
  emitOnFirstRun: false,
  stateStoreName: 'ats-jobs-monitor-state',
  stateKey: 'node-hiring-signals',
  maxResults: 100,
};

// For a one-off search across the built-in catalog, uncomment the next line.
// Object.assign(input, { companyUrlsOrSlugs: [], onlyNew: false, postedWithinHours: 24 });

async function main() {
  const token = process.env.APIFY_TOKEN?.trim();
  if (!token) throw new Error('Set APIFY_TOKEN before running this example.');

  let response;
  try {
    response = await fetch(endpoint, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
      body: JSON.stringify(input),
      redirect: 'error',
      signal: AbortSignal.timeout(310_000),
    });
  } catch {
    throw new Error('Apify request failed or timed out. Check the run in Apify Console before retrying.');
  }

  if (!response.ok) {
    throw new Error(`Apify returned HTTP ${response.status}. Check the run in Apify Console before retrying.`);
  }

  const jobs = await response.json().catch(() => null);
  if (!Array.isArray(jobs) || jobs.some(job => !job || typeof job !== 'object' || Array.isArray(job))) {
    throw new Error('Expected a JSON array of jobs from Apify. Check the run in Apify Console.');
  }

  await writeFile(output, JSON.stringify(jobs, null, 2) + '\n', 'utf8');
  console.log(`Matched jobs: ${jobs.length}. Saved ${output}.`);
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
