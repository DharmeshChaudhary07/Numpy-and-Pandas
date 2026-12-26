# # ------------------------------------------------------------------------------------------------------------------------
# # -------------------------------------------------- Practice problems --------------------------------------------------


# # 1. Call a public API (e.g. `https://jsonplaceholder.typicode.com/posts`) and load the result into a Pandas DataFrame.

# # Adding extra parameter 
# # timeout - 0.5 or 3 seconds, timeout=(3, 15)) # (connect timeout, read timeout)
# # params = {userid : 1}/ {'userId': 1, '_limit': 5} 


# import pandas as pd
# import requests
# url = 'https://jsonplaceholder.typicode.com/posts'
# params = {'userId' : 1, '_limit': 5}
# response = requests.get(url,params=params, timeout=3)
# response.raise_for_status()
# data = response.json()
# df = pd.DataFrame(data)
# print(df)

# # --------------------------------------------------

# # 2. Use a paginated public API (e.g. GitHub `https://api.github.com/repos/pandas-dev/pandas/issues`, which uses `Link` headers) and 
# # fetch 5 pages using `response.links`.

# # Using page number 
# import pandas as pd
# import requests
# page = 1
# while page < 6:
#     url = 'https://api.github.com/repos/pandas-dev/pandas/issues'
#     response = requests.get(url, params={'page':page}, timeout=10)
#     print(response.url)
#     response.raise_for_status()
#     data = response.json()
#     df = pd.DataFrame(data)
#     print(df)
#     page += 1

# # Using page number
# # As i exhausted the rate limit by github which is 6000 per hour. i am using the first task api link.
# import pandas as pd
# import requests
# page = 1
# while page < 6:
#     url = 'https://jsonplaceholder.typicode.com/posts'
#     response = requests.get(url, params={'_page': page, '_limit' : 10}, timeout=30)
#     print(response.url)
#     response.raise_for_status()
#     data = response.json()
#     df = pd.DataFrame(data)
#     print(df)
#     page += 1


# # Using response.links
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


# # --------------------------------------------------

# # 3. Call GitHub with a personal access token as a Bearer header and compare the rate limit headers with and without it.

# # --------------------------------------------------

# # 4. Write a `get_with_retry()` function and test it against `https://httpbin.org/status/503`.

# # --------------------------------------------------

# # 5. Build the extractor in section 9 against a real API and save each page to `bronze/`.

# # --------------------------------------------------

# # 6. Add a watermark so a second run only fetches new records.


