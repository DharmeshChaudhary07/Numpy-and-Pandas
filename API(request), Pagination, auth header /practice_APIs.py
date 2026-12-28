# ------------------------------------------------------------------------------------------------------------------------
# -------------------------------------------------- Practice problems --------------------------------------------------


# 1. Call a public API (e.g. `https://jsonplaceholder.typicode.com/posts`) and load the result into a Pandas DataFrame.

# Adding extra parameter 
# timeout - 0.5 or 3 seconds, timeout=(3, 15)) # (connect timeout, read timeout)
# params = {userid : 1}/ {'userId': 1, '_limit': 5} 


import pandas as pd
import requests
url = 'https://jsonplaceholder.typicode.com/posts'
params = {'userId' : 1, '_limit': 5}
response = requests.get(url,params=params, timeout=3)
response.raise_for_status()
data = response.json()
df = pd.DataFrame(data)
print(df)

# --------------------------------------------------

# 2. Use a paginated public API (e.g. GitHub `https://api.github.com/repos/pandas-dev/pandas/issues`, which uses `Link` headers) and 
# fetch 5 pages using `response.links`.

# Using page number 
import pandas as pd
import requests
page = 1
while page < 6:
    url = 'https://api.github.com/repos/pandas-dev/pandas/issues'
    response = requests.get(url, params={'page':page}, timeout=10)
    print(response.url)
    response.raise_for_status()
    data = response.json()
    df = pd.DataFrame(data)
    print(df)
    page += 1

# Using page number
# As i exhausted the rate limit by github which is 6000 per hour. i am using the first task api link.
import pandas as pd
import requests
page = 1
while page < 6:
    url = 'https://jsonplaceholder.typicode.com/posts'
    response = requests.get(url, params={'_page': page, '_limit' : 10}, timeout=30)
    print(response.url)
    response.raise_for_status()
    data = response.json()
    df = pd.DataFrame(data)
    print(df)
    page += 1


# Using response.links
import pandas as pd
import requests

url = 'https://api.github.com/repos/pandas-dev/pandas/issues'
record = []

for _ in range(5):
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    data = response.json()
    record.extend(data)

    next_link = response.links.get('next')
    if not next_link:
        break
    url = next_link['url']

df = pd.DataFrame(record)
print(len(df))
print(df)


# --------------------------------------------------

# 3. Call GitHub with a personal access token as a Bearer header and compare the rate limit headers with and without it.

import os
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.environ["GITHUB_TOKEN"]

url = 'https://api.github.com/repos/pandas-dev/pandas/issues'


def show_rate_limit(label, response):
    print(f"--- {label} ---")
    print("status:", response.status_code)
    print("limit:", response.headers.get('x-ratelimit-limit'))
    print("remaining:", response.headers.get('x-ratelimit-remaining'))
    reset = response.headers.get('x-ratelimit-reset')
    print("resets at:", datetime.fromtimestamp(int(reset)))


# Without token
r1 = requests.get(url, timeout=10)
show_rate_limit("without token", r1)

# With token
headers = {'Authorization': f'Bearer {token}'}
r2 = requests.get(url, headers=headers, timeout=10)
show_rate_limit("with token", r2)


# --------------------------------------------------

# 4. Write a `get_with_retry()` function and test it against `https://httpbin.org/status/503`.

# Define get_with_retry(url, max_retries=5). Put a for attempt in range(max_retries) loop inside it.
# Inside the loop, make the request with a timeout.
# Check the status code. If it's 429 or 500 or above, that's a failure worth retrying. If it's a success, return the response immediately.
# On a retryable failure, wait before trying again. The wait should double each attempt (1s, 2s, 4s, 8s), which is 2 ** attempt.
# Add a small random amount (random.uniform(0, 1)) so retries aren't perfectly regular. Print the attempt number and wait time so you can watch it happen.
# Wrap the request in try/except for Timeout and ConnectionError, since network failures should be retried too.
# If you use up all attempts, raise an error instead of returning silently. If you quietly return None, your pipeline will fail somewhere
#  else, and that is much harder to debug.
# For non-retryable 4xx errors (like 404), fail straight away without retrying. Retrying can't fix a bad request.

import requests
import time
import random
url = 'https://httpbin.org/status/503'  

def get_with_retry(url, max_retries=5):
    for attempt in range(max_retries):
        try : 
            response = requests.get(url, timeout=10)
            if response.status_code == 429:
                wait = int(response.get("retry after", 2 ** attempt))
                time.sleep(wait)

            if response.status_code >= 500:
                raise requests.exceptions.HTTPError(response=response)

            response.raise_for_status()  
            return response
        except:
            if attempt == max_retries - 1:
                wait = (2 ** attempt) + random.uniform(0, 1)
                time.sleep(wait)
    raise RuntimeError("attempt exausted")


# --------------------------------------------------

# # 5A. load GitHub issues into Postgres (clean table) on not nested ones -> as we cannot put directly into postgres as dict key values are there.

from sqlalchemy import create_engine
import os
import pandas as pd
import requests
from dotenv import load_dotenv


page = 1
url = 'https://api.github.com/repos/pandas-dev/pandas/issues'
load_dotenv()

def pull_data():
    response = requests.get(url, params={"page" : page} , timeout=10)
    response.raise_for_status()
    data = response.json()
    df = pd.DataFrame(data)
    return df

def clean_notnest(df):
    df = df.copy()
    clean = df[[
        'id', 'number', 'title', 'state', 'comments',
        'created_at', 'updated_at', 'body', 'locked', 'author_association'
    ]]

    return clean


host = 'localhost'
port = 5432
user = 'postgres'
password = os.environ["password"]
db_name = 'github_data'

def load_to_postgres(df,table_name):
    engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{db_name}')
    
    df.to_sql(table_name,
              engine,
              if_exists = 'replace',
              index = False)

    print('Data loaded to postgres successfully')


def run_pipeline():
        print('Start pipeline')
        df = pull_data()
        data = clean_notnest(df)
        load_to_postgres(data,'page1')
        print('ETL pipeline completed')

if __name__ == '__main__':
    run_pipeline()



# -------------------------------------------------

# # 5B.load GitHub issues into Postgres nested ones too.

from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import JSONB
import os
import pandas as pd
import requests
from dotenv import load_dotenv


page = 1
url = 'https://api.github.com/repos/pandas-dev/pandas/issues'
load_dotenv()

def pull_data():
    response = requests.get(url, params={"page" : page} , timeout=10)
    response.raise_for_status()
    data = response.json()
    df = pd.DataFrame(data)
    return df


host = 'localhost'
port = 5432
user = 'postgres'
password = os.environ["password"]
db_name = 'github_data'

def load_to_postgres(df, table_name):
    engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{db_name}')

    # find columns where any value is a dict or a list
    nested_cols = [
        col for col in df.columns
        if df[col].apply(lambda v: isinstance(v, (dict, list))).any()
    ]
    print('nested columns:', nested_cols)

    # tell Postgres to store those columns as JSONB
    jsonb_types = {col: JSONB for col in nested_cols}

    df.to_sql(table_name,
              engine,
              if_exists = 'replace',
              index = False,
              dtype = jsonb_types)

    print('Data loaded to postgres successfully')


def run_pipeline():
    print('Start pipeline')
    df = pull_data()
    load_to_postgres(df, 'issues_raw')
    print('ETL pipeline completed')

if __name__ == '__main__':
    run_pipeline()

# --------------------------------------------------

# 5. Build the extractor in section 9 against a real API and save each page to `bronze/`.

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.environ["GITHUB_TOKEN"]
os.makedirs('bronze', exist_ok=True)
url = 'https://api.github.com/repos/pandas-dev/pandas/issues'

header = {'authorization': f'bearer {token}'}
page = 1

while page < 6:
    response = requests.get(url, params={'page': page, 'per_page': 30}, headers= header, timeout=10)
    response.raise_for_status()
    data = response.json()

    with open(f'bronze/page_{page}.json', 'w') as f:
        json.dump(data,f)

    print(page,len(data))
    page += 1

