import datetime
import requests
import pandas as pd
import time

org_slug = 'sentry'
url = f'https://us.sentry.io/api/0/organizations/{org_slug}/events/'

# If you need to update this, use the network tab and copy over the cURL of an /events/ request
headers = {
    'accept': 'application/json; charset=utf-8',
    'accept-language': 'en-US,en;q=0.9',
    'baggage': ('sentry-transaction=/explore/traces/,'
                'sentry-sampled=true,'
                'sentry-sample_rand=0.6666721046202579,'
                'sentry-sample_rate=1'),
    'content-type': 'application/json',
    'origin': f'https://{org_slug}.sentry.io',
    'priority': 'u=1, i',
    'referer': f'https://{org_slug}.sentry.io/',
    'sec-ch-ua': '"Chromium";v="136", "Google Chrome";v="136", "Not.A/Brand";v="99"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-site',
    'user-agent': ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
                '(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36')
}

# XXX: Update these as they expire
# Typically can be found in the network tab or with cookie sync extension
cookies = {
    'gsID': '',
    'sentry-sc': '',
    'AMP_MKTG_ba62b82db2': '',
    'session': '',
    'AMP_ba62b82db2': ''
}
current_date = datetime.datetime.now()
fields = [
    'timestamp', 'span.duration', 'transaction', 'span.op', 'release', 'sentry_region', 'request.url', 'span.description',
] # Including ID, the maximum number of fields is 20
queried_fields = ["id", *fields]

start_row = 0 # XXX: Update this to the last row you pulled if your cookies expire
start_date = '2025-06-24T05:40:00.000'
end_date = '2025-06-24T06:05:00.000'
project_id = ''
query = '' # Sentry query to filter the data if needed. If left blank, all data will be pulled

loop_start_time = time.time()

for i in range(start_row // 100, 100000):
    params = {
        'allowAggregateConditions': '0',
        'dataset': 'spans',
        'field': queried_fields,
        'per_page': '100', # Max is 100 spans per page
        'project': project_id,
        'query': query,
        'referrer': 'api.explore.spans-samples-table', # Update this as needed
        'sampling': 'NORMAL',
        'sort': '-timestamp',
        "cursor": f"0:{i*100}:0",
        'start': start_date,
        'end': end_date,
        'utc': 'true'
    }

    response = requests.get(url, params=params, headers=headers, cookies=cookies)

    if not response.ok:
        print(f"Error: {response.status_code}")
        print(response.text)
        break

    res = response.json()
    data = res['data']
    
    # Check if no data is returned
    if not data or len(data) == 0:
        print("No more rows to fetch - empty data returned")
        break

    # Check if there are more pages of data
    if 'next' not in response.links:
        print("No more data to fetch")
        break

    print(f'Pulled rows: {i*100}-{i*100+len(data)}')

    df = pd.DataFrame(data)
    if i == 0:
        df.to_csv(
            f'span_data_{current_date.strftime("%Y-%m-%d_%H-%M-%S")}.csv',
            index=False
        )
    else:
        df.to_csv(
            f'span_data_{current_date.strftime("%Y-%m-%d_%H-%M-%S")}.csv',
            mode='a',
            header=False,
            index=False
        )

    time.sleep(0.01)  # Sleep for 10 ms to avoid rate limiting

loop_end_time = time.time()
print(f"Total time taken to pull spans: {loop_end_time - loop_start_time:.2f} seconds")









