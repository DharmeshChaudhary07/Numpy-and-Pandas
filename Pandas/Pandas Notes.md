# Pandas Notes: Beginner to Data-Engineering Level

> You are learning Pandas for the first time, so every topic below follows the same pattern: **what it is**, **why you need it**, **how to write it**, **a real output you can compare against**, and **mistakes to avoid**.
> 
> Tags: `[CORE]` = learn now. `[LATER]` = learn when a project or interview needs it.

---

## 0. Setup and how to read these notes

**Install and import (once per notebook or script):**

```python
# pip install pandas pyarrow
import pandas as pd      # pd is the standard short name everyone uses
import numpy as np       # Pandas is built on NumPy, you will use both
```

- `pyarrow` is only needed for Parquet files (section 9).
- Run every example yourself. Typing the code is what makes it stick. Reading alone will not.

**The sample table used throughout.** Almost every example uses this small table of shop orders, so you can see the result of each operation on data you can hold in your head:

```python
df = pd.DataFrame({
    "invoice":  ["A1", "A1", "A2", "A3", "A3", "A4"],
    "product":  ["Mug", "Plate", "Mug", "Bowl", "Mug", "Plate"],
    "quantity": [2, 1, 5, 3, 1, 4],
    "price":    [4.5, 6.0, 4.5, 5.0, 4.5, 6.0],
    "country":  ["UK", "UK", "France", "Germany", "UK", "France"],
    "date":     ["2024-01-05", "2024-01-05", "2024-01-20",
                 "2024-02-03", "2024-02-10", "2024-02-15"],
})
```

```
  invoice product  quantity  price  country        date
0      A1     Mug         2    4.5       UK  2024-01-05
1      A1   Plate         1    6.0       UK  2024-01-05
2      A2     Mug         5    4.5   France  2024-01-20
3      A3    Bowl         3    5.0  Germany  2024-02-03
4      A3     Mug         1    4.5       UK  2024-02-10
5      A4   Plate         4    6.0   France  2024-02-15
```

Each **row** is one line of an order. Each **column** is one property (product, price, ...).

**A note on versions.** Pandas 3.0 shows text columns with the dtype `str`. Older versions (2.x and below) show `object` for the same columns. The behaviour you care about is the same, so do not worry if your output says `object`.

---

## 1. What Pandas is and its core objects `[CORE]`

**What is Pandas?** A Python library for working with **tabular data**: data arranged in rows and columns, like an Excel sheet or a SQL table.

**Why not just use Python lists or NumPy?**

- Lists and NumPy arrays have no column names and force one data type per array.
- Pandas gives you named columns, a different type per column, missing-value handling, and built-in tools for filtering, grouping, joining and file reading. These are the jobs a data engineer does every day.

### The three building blocks

**1. Series** is a single column of data with labels. Think of one column of a spreadsheet.

```python
s = pd.Series([10, 20, 30], index=["a", "b", "c"])
```

```
a    10
b    20
c    30
dtype: int64
```

**2. DataFrame** is a whole table: several Series (columns) that share the same row labels. Your `df` above is a DataFrame. Each column has its **own dtype** (this is different from a NumPy array, which has one dtype overall).

**3. Index** is the set of row labels shown on the far left (0, 1, 2, ...). By default Pandas numbers rows from 0. The index lets you look rows up by label. You can set your own with `df.set_index("invoice")`, though for now the default is fine.

```python
df["price"]            # one column  -> a Series
df[["price", "country"]]   # several columns -> a DataFrame (note the double brackets)
```

**Mistake to avoid:** `df["price", "country"]` (single brackets with two names) is an error. Several columns need a **list**, so double brackets.

---

## 2. Loading and inspecting data `[CORE]`

### 2.1 Reading a CSV

**What is a CSV?** A plain text file where each line is a row and values are separated by commas.

```python
df = pd.read_csv("online_retail.csv")
```

`read_csv` has many options. These are the ones you will actually use:

| Option | What it does | Why you use it |
| --- | --- | --- |
| `usecols=["a","b"]` | Load only these columns | Saves memory and time on wide files |
| `dtype={"id": "string"}` | Force a column's type | Stops Pandas guessing wrong (e.g. IDs like `00123` losing the zeros) |
| `parse_dates=["date"]` | Read as real dates | You can then use date tools (section 5.4) |
| `nrows=1000` | Read only the first 1000 rows | Quick peek at a huge file |
| `encoding="latin-1"` | Set the text encoding | Fixes `UnicodeDecodeError` on some files |
| `sep=";"` | Change the separator | For files that do not use commas |
| `chunksize=100_000` | Read in pieces | For files too big for memory (section 13) |

```python
df = pd.read_csv(
    "online_retail.csv",
    usecols=["Invoice", "Quantity", "Price", "InvoiceDate", "Country"],
    dtype={"Invoice": "string"},
    parse_dates=["InvoiceDate"],
    encoding="latin-1",
)
```

Other readers follow the same idea: `pd.read_excel`, `pd.read_json`, `pd.read_parquet`, `pd.read_sql`.

### 2.2 First look at any dataset

The first thing you do with any new data is **inspect** it. Run these, in roughly this order:

**`df.head()` and `df.tail()`** show the first or last 5 rows (give a number for more or fewer: `df.head(10)`). Use them to check the data loaded sensibly.

**`df.shape`** gives `(rows, columns)`:

```python
df.shape      # (6, 6)
```

**`df.info()`** gives a summary of columns, non-null counts and types:

```
<class 'pandas.DataFrame'>
RangeIndex: 6 entries, 0 to 5
Data columns (total 6 columns):
 #   Column    Non-Null Count  Dtype
---  ------    --------------  -----
 0   invoice   6 non-null      str
 1   product   6 non-null      str
 2   quantity  6 non-null      int64
 3   price     6 non-null      float64
 4   country   6 non-null      str
 5   date      6 non-null      str
```

How to read it: if "Non-Null Count" is lower than the number of entries, that column has missing values. If a column that should be a number or date shows `str`/`object`, the type needs fixing (section 4.3). Notice here that `date` is text, not a real date yet.

**`df.describe()`** gives statistics for the numeric columns:

```
       quantity     price
count  6.000000  6.000000
mean   2.666667  5.083333
std    1.632993  0.735980
min    1.000000  4.500000
25%    1.250000  4.500000
50%    2.500000  4.750000
75%    3.750000  5.750000
max    5.000000  6.000000
```

`count` = non-missing values, `std` = standard deviation (how spread out values are), `25% / 50% / 75%` = quartiles (`50%` is the median). Use it to spot impossible values, like a negative `min` price.

**`df.dtypes`** lists each column's type. **`df.columns`** lists the column names.

**`df["country"].value_counts()`** counts how often each value appears:

```
country
UK         3
France     2
Germany    1
```

**`df["country"].nunique()`** counts the number of distinct values (here `3`).

**`df.isna().sum()`** counts missing values per column (explained in section 4.1).

---

## 3. Selecting and filtering `[CORE]`

### 3.1 Selecting columns

```python
df["price"]                 # one column -> Series
df[["product", "price"]]    # list of names -> DataFrame
```

### 3.2 Selecting rows and columns: `loc` and `iloc`

**What they are:** two ways to pick specific rows and columns.

|  | `loc` | `iloc` |
| --- | --- | --- |
| Picks by | **labels** (index values, column names) | **integer positions** (0, 1, 2, ...) |
| `a:b` slice | includes `b` | excludes `b` |
| Memory trick | **l**abel | **i**nteger |

Both use the pattern `[rows, columns]`.

```python
df.loc[0:2, ["product", "price"]]
```

```
  product  price
0     Mug    4.5
1   Plate    6.0
2     Mug    4.5
```

Labels `0` to `2` are all included (three rows).

```python
df.iloc[0:2, 0:3]
```

```
  invoice product  quantity
0      A1     Mug         2
1      A1   Plate         1
```

Positions `0:2` means rows 0 and 1 only (the end is excluded), and `0:3` means the first three columns.

**Mistake to avoid:** mixing up the slice rule. `loc[0:2]` gives 3 rows but `iloc[0:2]` gives 2.

### 3.3 Filtering rows with conditions (boolean filtering)

**What it is:** keeping only the rows that satisfy a condition. This works in two steps. First you create a **mask**, a column of True/False values. Then you use it to keep the True rows.

```python
mask = df["quantity"] > 2
# 0 False, 1 False, 2 True, 3 True, 4 False, 5 True
df[mask]          # keeps rows 2, 3, 5
```

Normally you write it in one line: `df[df["quantity"] > 2]`.

**Combining conditions:** use `&` (and), `|` (or), `~` (not), and put **brackets around each condition**.

```python
df[(df["country"] == "UK") & (df["quantity"] > 1)]
```

```
  invoice product  quantity  price country        date
0      A1     Mug         2    4.5      UK  2024-01-05
```

**Useful helpers:**

```python
df[df["country"].isin(["France", "Germany"])]    # value is in this list
df[~df["country"].isin(["France"])]              # NOT in the list
df[df["price"].between(4, 5)]                    # 4 <= price <= 5
df.query("quantity > 2 and country == 'France'") # readable text version
```

`isin` output for `["France", "Germany"]`:

```
  invoice product  quantity  price  country        date
2      A2     Mug         5    4.5   France  2024-01-20
3      A3    Bowl         3    5.0  Germany  2024-02-03
5      A4   Plate         4    6.0   France  2024-02-15
```

**Mistakes to avoid:**

- Writing `and` / `or` instead of `&` / `|`. Python's `and` cannot compare whole columns and raises an error.
- Forgetting brackets: `df["a"] > 1 & df["b"] < 5` fails because `&` is evaluated first. Write `(df["a"] > 1) & (df["b"] < 5)`.

---

## 4. Cleaning data `[CORE]`

**What is data cleaning?** Fixing problems in raw data (missing values, duplicates, wrong types, messy text) so it can be trusted. In real data engineering this is **most of the job**, so spend time here.

We will use this deliberately messy table:

```python
m = pd.DataFrame({
    "name":   ["  Ann ", "bob", None, "Cy", "bob"],
    "age":    [25, None, 31, 28, None],
    "city":   ["Paris", "paris", "Rome", None, "paris"],
    "joined": ["2024-01-05", "2024/02/10", "bad", "2024-03-01", "2024-02-10"],
})
```

```
     name   age   city      joined
0    Ann   25.0  Paris  2024-01-05
1     bob   NaN  paris  2024/02/10
2     NaN  31.0   Rome         bad
3      Cy  28.0    NaN  2024-03-01
4     bob   NaN  paris  2024-02-10
```

### 4.1 Missing values

**What they are:** empty cells. Pandas shows them as `NaN` ("not a number"), or `None` / `NaT` (missing date). Note that `age` became `25.0, 28.0` (floats) because NaN is a float, so a column with missing numbers is stored as decimals.

**Count them:**

```python
m.isna().sum()
```

```
name      1
age       2
city      1
joined    0
```

(`isna()` gives True where a value is missing; `sum()` counts the Trues.)

**Option 1: drop them (`dropna`).** Removes rows that have missing values.

```python
m.dropna()                      # drops any row with at least one NaN -> only row 0 survives here
m.dropna(subset=["age"])        # drop a row only if "age" is missing
```

Be careful: `dropna()` on the whole table can delete most of your data, as you can see (4 of 5 rows lost). Use `subset=` to target the column that matters.

**Option 2: fill them (`fillna`).** Replace missing values with something sensible.

```python
m["age"] = m["age"].fillna(m["age"].mean())    # fill with the average (28.0 here)
m["city"] = m["city"].fillna("Unknown")        # fill text with a label
```

Filling `age` with the mean gives:

```
0    25.0
1    28.0
2    31.0
3    28.0
4    28.0
```

**Which to choose?** Drop when the row is useless without that value (e.g. a missing order ID). Fill when you can make a reasonable guess or want to keep the row. Either way, **decide on purpose and note why**.

### 4.2 Duplicates

**What they are:** rows that repeat. They cause double counting in totals.

```python
d = pd.DataFrame({"id": [1, 2, 2, 3], "v": ["a", "b", "b", "c"]})

d.duplicated()          # False, False, True, False  (True marks the repeat)
d.duplicated().sum()    # 1  -> how many duplicate rows
d.drop_duplicates()     # removes the repeated row
d.drop_duplicates(subset=["id"], keep="first")   # judge duplicates by "id" only, keep the first
```

`keep="first"` keeps the first copy, `keep="last"` keeps the last, `keep=False` removes all copies.

### 4.3 Fixing data types

**Why it matters:** if a date is stored as text, you cannot do date maths. If a number is stored as text, you cannot add it. Always check `df.dtypes` after loading.

```python
df["quantity"] = df["quantity"].astype("int32")                 # change type
m["joined"] = pd.to_datetime(m["joined"], errors="coerce", format="mixed")
df["price"] = pd.to_numeric(df["price"], errors="coerce")
```

`errors="coerce"` means: **if a value cannot be converted, make it missing instead of crashing.** That lets you find the bad values afterwards:

```
       joined    joined2
0  2024-01-05 2024-01-05
1  2024/02/10 2024-02-10
2         bad        NaT       <- "bad" became NaT (Not a Time = missing date)
3  2024-03-01 2024-03-01
4  2024-02-10 2024-02-10
```

(`format="mixed"` allows dates written in different styles, as here. If your dates all follow one format, you can omit it.)

### 4.4 Cleaning text with `.str`

**What `.str` is:** a set of text tools you apply to a whole column at once (no loop needed).

```python
m["name"].str.strip()      # remove leading/trailing spaces
m["name"].str.lower()      # lowercase
m["name"].str.title()      # Title Case
m["name"].str.strip().str.title()   # chain steps
```

Result of the chained version:

```
0    Ann
1    Bob
2    NaN
3     Cy
4    Bob
```

More text tools:

```python
df["product"].str.contains("ug", na=False)     # True where the text includes "ug"
df["product"].str.replace("-", " ", regex=False)
df["invoice"].str.startswith("C")              # e.g. cancelled invoices start with C
df["product"].str.len()
```

`na=False` treats missing values as "no match" instead of producing more NaN.

**Why standardise text?** `"Paris"` and `"paris"` are different to Pandas. Without cleaning, a groupby would treat them as two cities.

### 4.5 Renaming and tidying columns

```python
df = df.rename(columns={"Customer ID": "customer_id"})

# make all names lowercase with underscores
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

df = df.drop(columns=["date"])         # remove a column
df = df.reset_index(drop=True)         # renumber rows 0,1,2,... after dropping rows
```

Good column names (lowercase, no spaces) save you from typing `df["Customer ID"]` everywhere and break fewer things later.

### 4.6 Removing invalid rows

Use filtering (section 3.3) to drop values that make no business sense:

```python
df = df[df["quantity"] > 0]     # remove returns / negative quantities
df = df[df["price"] > 0]
```

---

## 5. Transforming columns `[CORE]`

### 5.1 New columns from maths (vectorized)

**What "vectorized" means:** the operation is applied to the **whole column at once**, with no loop. Pandas does it in fast compiled code.

```python
df["revenue"] = df["quantity"] * df["price"]
```

Each row's `quantity` is multiplied by that same row's `price`: row 0 gives 2 × 4.5 = 9.0.

### 5.2 Conditional columns: `np.where` and `np.select`

**`np.where(condition, value_if_true, value_if_false)`** is a column-wide if/else:

```python
df["size"] = np.where(df["quantity"] > 2, "bulk", "small")
```

**`np.select`** handles several conditions (like SQL `CASE WHEN`). Conditions are checked in order, and the first match wins:

```python
df["tier"] = np.select(
    [df["revenue"] < 10, df["revenue"] < 20],     # conditions
    ["low", "medium"],                            # matching results
    default="high",                               # if none match
)
```

Result for these three new columns:

```
  invoice  revenue   size    tier
0      A1      9.0  small     low
1      A1      6.0  small     low
2      A2     22.5   bulk    high
3      A3     15.0   bulk  medium
4      A3      4.5  small     low
5      A4     24.0   bulk    high
```

### 5.3 `map` and `apply`

**`map`** replaces each value using a lookup dictionary:

```python
df["code"] = df["country"].map({"UK": "GB", "France": "FR", "Germany": "DE"})
```

Values not in the dictionary become NaN.

**`apply`** runs a function on each value:

```python
df["name_len"] = df["product"].apply(len)
```

`apply` is flexible but runs a Python function per item, so it is **slower** than vectorized operations. Use it only when no built-in tool does the job.

### 5.4 Working with dates: the `.dt` accessor

First the column must be a real datetime (section 4.3):

```python
df["date"] = pd.to_datetime(df["date"])
```

Then `.dt` gives access to its parts:

```python
df["year"]    = df["date"].dt.year
df["month"]   = df["date"].dt.month
df["weekday"] = df["date"].dt.day_name()
df["days_ago"] = (pd.Timestamp("2024-03-01") - df["date"]).dt.days
```

```
        date  month    weekday
0 2024-01-05      1     Friday
1 2024-01-05      1     Friday
2 2024-01-20      1   Saturday
3 2024-02-03      2   Saturday
4 2024-02-10      2   Saturday
5 2024-02-15      2   Thursday
```

Subtracting two dates gives a **timedelta** (a duration); `.dt.days` turns it into a number of days.

---

## 6. GroupBy and aggregation `[CORE]`

**What it is:** splitting rows into groups and calculating something for each group. It is the Pandas version of SQL `GROUP BY`, and probably the single most important skill in this file.

**How it works (split, apply, combine):**

```
 Table                 1. SPLIT by country         2. APPLY sum        3. COMBINE
 UK      9.0           UK:      9.0, 6.0, 4.5      -> 19.5             France   46.5
 UK      6.0           France:  22.5, 24.0         -> 46.5             Germany  15.0
 France 22.5           Germany: 15.0               -> 15.0             UK       19.5
 Germany 15.0
 UK      4.5
 France 24.0
```

### 6.1 Basic groupby

```python
df.groupby("country")["revenue"].sum()
```

```
country
France     46.5
Germany    15.0
UK         19.5
```

Read it as: "group by country, take the revenue column, add it up." Other functions: `mean()`, `count()`, `min()`, `max()`, `nunique()`, `size()` (rows per group).

### 6.2 Several results at once with named aggregations

```python
df.groupby("country").agg(
    total=("revenue", "sum"),
    orders=("invoice", "nunique"),
    avg_price=("price", "mean"),
)
```

```
         total  orders  avg_price
country
France    46.5       2       5.25
Germany   15.0       1       5.00
UK        19.5       2       5.00
```

The pattern is `new_name=("column", "function")`. This gives readable column names automatically.

### 6.3 Grouping by more than one column

```python
df.groupby(["country", "month"])["revenue"].sum().reset_index()
```

```
   country  month  revenue
0   France      1     22.5
1   France      2     24.0
2  Germany      2     15.0
3       UK      1     15.0
4       UK      2      4.5
```

**Why `.reset_index()`?** After a groupby, the group columns become the **index**. `reset_index()` turns them back into normal columns, which is usually what you want before saving or joining.

### 6.4 `agg` vs `transform`

|  | Returns | Rows |
| --- | --- | --- |
| `agg` / `sum` | one value **per group** | fewer rows |
| `transform` | one value **per original row** (group value repeated) | same number of rows |

```python
df["country_total"] = df.groupby("country")["revenue"].transform("sum")
```

```
   country  revenue  country_total
0       UK      9.0           19.5
1       UK      6.0           19.5
2   France     22.5           46.5
3  Germany     15.0           15.0
4       UK      4.5           19.5
5   France     24.0           46.5
```

This lets you compute a row's share of its group: `df["revenue"] / df["country_total"]`. (This is the same as SQL `SUM(x) OVER (PARTITION BY g)`.)

### 6.5 Rows per group and filtering groups

```python
df.groupby("country").size()
# France 2, Germany 1, UK 3

df.groupby("country").filter(lambda g: len(g) >= 2)     # keep only groups with 2+ rows
```

**Mistakes to avoid:**

- Forgetting `.reset_index()` and then being surprised the group column is "missing".
- Using `agg` when you wanted to keep every row. That is a job for `transform`.

---

## 7. Merge, join and concat `[CORE]`

**What a merge is:** combining two tables side by side by matching a **key** column (like `country` or `customer_id`). It is the Pandas version of SQL `JOIN`. This is where most Pandas bugs happen, so go slowly.

Second table for the examples (a lookup of regions):

```python
regions = pd.DataFrame({
    "country": ["UK", "France", "Spain"],
    "region":  ["North", "West", "South"],
})
```

### 7.1 The four join types

```python
orders = df[["invoice", "country"]]
orders.merge(regions, on="country", how="left")
```

| `how` | Meaning | Rows kept |
| --- | --- | --- |
| `inner` | only keys that exist in **both** tables | the overlap |
| `left` | **all** left rows, matched values from right (NaN where no match) | every left row |
| `right` | all right rows, matched values from left | every right row |
| `outer` | everything from both | all rows from both |

**`left` result** (Germany has no region, so it gets NaN):

```
  invoice  country region
0      A1       UK  North
1      A1       UK  North
2      A2   France   West
3      A3  Germany    NaN
4      A3       UK  North
5      A4   France   West
```

**`inner` result** (Germany row disappears because it is not in `regions`):

```
  invoice country region
0      A1      UK  North
1      A1      UK  North
2      A2  France   West
3      A3      UK  North
4      A4  France   West
```

**`outer` with `indicator=True`** adds a `_merge` column that tells you where each row came from:

```
  invoice  country region      _merge
0      A2   France   West        both
1      A4   France   West        both
2      A3  Germany    NaN   left_only
3     NaN    Spain  South  right_only
4      A1       UK  North        both
...
```

`indicator=True` is a great debugging tool for finding rows that failed to match.

**Which join to use?** Most of the time, `left`: "keep all my main rows and add extra info where available."

### 7.2 Different key names and clashing columns

```python
a.merge(b, left_on="cust_id", right_on="id")        # keys have different names
a.merge(b, on="id", suffixes=("_a", "_b"))           # both tables have a "name" column
```

### 7.3 The big pitfall: row explosion

If the key is **duplicated in both tables**, every match multiplies:

```python
a = pd.DataFrame({"k": [1, 1, 2], "x": ["a", "b", "c"]})
b = pd.DataFrame({"k": [1, 1, 2], "y": ["p", "q", "r"]})
len(a.merge(b, on="k"))     # 5, not 3!
```

Key `1` appears twice on each side, giving 2 × 2 = 4 rows for it, plus 1 for key `2`. In real data this silently inflates your revenue totals.

**Protect yourself every time:**

```python
before = len(orders)
merged = orders.merge(regions, on="country", how="left")
print(before, len(merged))                       # must be equal for a clean left join

regions["country"].is_unique                      # is the key unique in the lookup table?
orders.merge(regions, on="country", validate="many_to_one")   # raises an error if the assumption is wrong
```

`validate` options: `"one_to_one"`, `"one_to_many"`, `"many_to_one"`, `"many_to_many"`.

### 7.4 `concat`: stacking tables

**Different from merge:** `concat` stacks tables on top of each other (same columns, more rows) or side by side.

```python
pd.concat([df_jan, df_feb], ignore_index=True)    # stack rows; renumber the index
pd.concat([a, b], axis=1)                         # place side by side (aligned by index)
```

Typical use: you have one file per month and want one combined table.

---

## 8. Sorting and ranking `[CORE]`

```python
df.sort_values("revenue", ascending=False)
```

```
  invoice product  revenue
5      A4   Plate     24.0
2      A2     Mug     22.5
3      A3    Bowl     15.0
0      A1     Mug      9.0
1      A1   Plate      6.0
4      A3     Mug      4.5
```

Notice the original index labels travel with the rows.

```python
df.sort_values(["country", "revenue"], ascending=[True, False])   # sort by two columns
df.nlargest(2, "revenue")        # top 2 rows by revenue (A4 24.0, A2 22.5)
df.nsmallest(2, "price")
```

**Ranking** assigns a position (1 = first):

```python
df["rank"] = df["revenue"].rank(method="dense", ascending=False)
# 4, 5, 2, 3, 6, 1
df["rank_in_country"] = df.groupby("country")["revenue"].rank(ascending=False)
```

`method="dense"` gives no gaps after ties (1, 2, 2, 3), like SQL `DENSE_RANK`. Plain `rank()` averages ties by default.

---

## 9. File I/O: CSV, JSON and Parquet `[CORE]`

**What file I/O means:** reading data **in** from files and writing results **out** to files.

### 9.1 Writing

```python
df.to_csv("clean.csv", index=False)
df.to_json("clean.json", orient="records", indent=2)
df.to_parquet("clean.parquet", index=False)      # needs pyarrow
df.to_sql("orders", con=engine, if_exists="append", index=False)   # to a database
```

`index=False` stops Pandas writing the 0, 1, 2... row numbers as an extra column, which you almost never want.

### 9.2 Reading JSON

**What JSON is:** a text format of key-value pairs, often nested. APIs usually return it.

Flat JSON is easy: `pd.read_json("data.json")`.

**Nested JSON** needs flattening with `json_normalize`:

```python
raw = {"results": [
    {"id": 1, "user": {"name": "Ann", "city": "Paris"}},
    {"id": 2, "user": {"name": "Bob", "city": "Rome"}},
]}
pd.json_normalize(raw["results"])
```

```
   id user.name user.city
0   1       Ann     Paris
1   2       Bob      Rome
```

Nested keys become `parent.child` column names. For a list inside each record, use `record_path="items"` and `meta=["id"]` to explode it into rows.

To read JSON from a file yourself:

```python
import json
with open("api_response.json") as f:
    raw = json.load(f)
```

### 9.3 What Parquet is, and why "columnar" matters

**Parquet** is a file format designed for analytics. Its key idea is **columnar storage**.

**Row-based (CSV)** stores data row after row:

```
1,Mug,4.5 | 2,Plate,6.0 | 3,Bowl,5.0
```

**Column-based (Parquet)** stores all values of one column together:

```
ids: 1,2,3 | products: Mug,Plate,Bowl | prices: 4.5,6.0,5.0
```

**Why that is better for analytics:**

1. **Column pruning.** If your question only needs two columns of fifty, Parquet reads just those two. A CSV must read every row in full, because the columns are mixed together.

   ```python
   pd.read_parquet("t.parquet", columns=["invoice", "revenue"])
   ```
2. **Better compression.** Values in one column are the same type and often similar (many repeated country names), so they compress very well. Parquet files are usually much smaller than the CSV.
3. **Types are kept.** Dates stay dates and ints stay ints. A CSV stores everything as text, so each read re-guesses types. Here is the same table read back from each format:

   ```
   Parquet:  date  datetime64[us]   month  int32
   CSV:      date  str              month  int64
   ```

   The CSV lost the date type.
4. **Predicate pushdown.** Parquet stores min/max statistics for chunks of data. Engines like Spark and AWS Athena can skip chunks that cannot match your filter without reading them.

**Why a data engineer cares:** tools like Athena charge by data scanned, and Spark speed depends on bytes read. Columnar files mean less data scanned, so it is faster **and** cheaper. Parquet is the standard format inside data lakes.

**Trade-offs:** you cannot open it in a text editor, and it is a poor fit for frequent single-row updates.

|  | CSV | JSON | Parquet |
| --- | --- | --- | --- |
| Layout | rows | nested records | columns |
| Human-readable | yes | yes | no |
| Types kept | no | partly | yes |
| Size | large | largest | small |
| Analytics speed | slow | slow | fast |
| Handles nested data | no | yes | yes |

**Try it yourself (works on any DataFrame):**

```python
import os
df.to_csv("t.csv", index=False)
df.to_parquet("t.parquet", index=False)
print(os.path.getsize("t.csv"), os.path.getsize("t.parquet"))
```

On a tiny table like ours the Parquet file may not be smaller, because Parquet has fixed overhead. The advantage shows up with **thousands to millions of rows**, so test with a real dataset like Online Retail II.

---

## 10. Vectorization vs loops `[CORE]`

**What it means:** vectorized code does the work on a whole column in one go. A loop visits one row at a time in slow Python.

Here are three ways to do the same job:

```python
# 1. Slowest: iterrows, one row at a time
for i, row in df.iterrows():
    df.loc[i, "total"] = row["price"] * row["quantity"]

# 2. Slow: apply with axis=1 (a Python function per row)
df["total"] = df.apply(lambda r: r["price"] * r["quantity"], axis=1)

# 3. Fast: vectorized (whole columns at once)
df["total"] = df["price"] * df["quantity"]
```

**Why is #3 faster?** Pandas columns are NumPy arrays underneath, and NumPy runs the multiplication in compiled C code across the whole array. Methods 1 and 2 run Python code for every single row.

**See it yourself.** On a 6-row table all three feel instant, so create a big one and time it (in Jupyter):

```python
big = pd.DataFrame({"price": np.random.rand(1_000_000), "quantity": np.random.randint(1, 10, 1_000_000)})
%timeit big["price"] * big["quantity"]
%timeit big.apply(lambda r: r["price"] * r["quantity"], axis=1)
```

Expect the vectorized version to be dramatically faster (often 100x or more).

**Rule:** avoid `iterrows` and `apply(axis=1)` when a column operation can do the job. The vectorized toolbox is: arithmetic on columns, `np.where`, `np.select`, `.str`, `.dt`, `map`, `groupby`.

---

## 11. Reshaping: pivot, melt, crosstab `[LATER]`

**What reshaping is:** changing the layout of a table without changing the data.

### `pivot_table`: long to wide (and it aggregates)

```python
pd.pivot_table(df, index="country", columns="month",
               values="revenue", aggfunc="sum", fill_value=0)
```

```
month       1     2
country
France   22.5  24.0
Germany   0.0  15.0
UK       15.0   4.5
```

Rows = country, columns = month, cells = total revenue. `fill_value=0` fills combinations that had no data (Germany in month 1). This is like an Excel pivot table.

### `pivot` vs `pivot_table`

|  | `pivot` | `pivot_table` |
| --- | --- | --- |
| Aggregates | no | yes (`aggfunc`) |
| Duplicate index/column pairs | **error** | handled by `aggfunc` |

Use `pivot_table` almost always.

### `melt`: wide to long (the reverse)

```python
wide = pd.DataFrame({"country": ["UK", "FR"], "Jan": [10, 20], "Feb": [30, 40]})
wide.melt(id_vars="country", var_name="month", value_name="revenue")
```

```
  country month  revenue
0      UK   Jan       10
1      FR   Jan       20
2      UK   Feb       30
3      FR   Feb       40
```

Long format (one row per observation) is usually what databases and analysis tools prefer.

### `crosstab`: count combinations

```python
pd.crosstab(df["country"], df["tier"])
```

```
tier     high  low  medium
country
France      2    0       0
Germany     0    0       1
UK          0    3       0
```

---

## 12. Window-style operations `[LATER]`

**What they are:** calculations that look at neighbouring rows (the previous row, a running total, a moving average). The SQL equivalent is window functions like `LAG` and `SUM() OVER`. **Sort first**, because "previous" depends on order.

```python
s = df.sort_values("date")
s["prev"]    = s["revenue"].shift(1)         # value from the previous row (SQL LAG)
s["diff"]    = s["revenue"].diff()           # this row minus the previous row
s["cum"]     = s["revenue"].cumsum()         # running total
s["roll2"]   = s["revenue"].rolling(2).mean()   # moving average of the last 2 rows
```

```
        date  revenue  prev  diff   cum  roll2
0 2024-01-05      9.0   NaN   NaN   9.0    NaN
1 2024-01-05      6.0   9.0  -3.0  15.0   7.50
2 2024-01-20     22.5   6.0  16.5  37.5  14.25
3 2024-02-03     15.0  22.5  -7.5  52.5  18.75
4 2024-02-10      4.5  15.0 -10.5  57.0   9.75
5 2024-02-15     24.0   4.5  19.5  81.0  14.25
```

The first row has NaN for `prev` and `diff` because nothing comes before it. `shift(-1)` looks at the **next** row (SQL `LEAD`).

**Per group** (e.g. per customer), combine with groupby:

```python
df["prev_in_customer"] = df.groupby("customer_id")["revenue"].shift(1)
df["cum_in_customer"]  = df.groupby("customer_id")["revenue"].cumsum()
```

---

## 13. Performance and memory `[LATER]`

**Why it matters:** Pandas loads the entire table into RAM. Large files can crash your machine, so you reduce memory use.

**Check memory:**

```python
df.memory_usage(deep=True)       # bytes used by each column
df.info(memory_usage="deep")
```

**Downcast numbers** (same idea as NumPy `int64` to `int32`): use the smallest type that safely fits.

```python
df["quantity"] = pd.to_numeric(df["quantity"], downcast="integer")
df["price"]    = pd.to_numeric(df["price"], downcast="float")
```

**Use `category` for repeated text.** If a text column has few distinct values repeated many times (like country), store each distinct value once and use small codes for the rows:

```python
df["country"] = df["country"].astype("category")
```

On our 6-row table this took the `country` column from 205 bytes to 178. On a million rows with 30 countries the saving is far bigger.

**Process huge files in chunks:**

```python
totals = {}
for chunk in pd.read_csv("big.csv", chunksize=100_000):
    part = chunk.groupby("country")["price"].sum()
    for country, value in part.items():
        totals[country] = totals.get(country, 0) + value
```

Each chunk is aggregated and then discarded, so memory stays small.

**Other tips:** load only the columns you need (`usecols`), prefer Parquet over CSV, and avoid row-by-row loops.

---

## 14. Data validation checks `[LATER]`

**What it is:** automatic checks that stop your pipeline when data is wrong, instead of letting bad data flow downstream silently. Pipelines that fail loudly are easier to trust.

```python
assert df["invoice"].notna().all(), "found null invoice ids"
assert (df["price"] >= 0).all(), "found negative prices"
assert df["order_id"].is_unique, "duplicate order ids"
assert len(merged) == len(orders), "join changed the row count"
```

`assert condition, "message"` does nothing if the condition is True and raises an error with your message if it is False. Put checks after loading, after cleaning and after every join.

---

## 15. SQL to Pandas map

You already know SQL, so use it as a translation guide.

| SQL | Pandas |
| --- | --- |
| `SELECT a, b` | `df[["a", "b"]]` |
| `WHERE x > 5` | `df[df["x"] > 5]` |
| `ORDER BY x DESC` | `df.sort_values("x", ascending=False)` |
| `GROUP BY g` with `SUM(x)` | `df.groupby("g")["x"].sum()` |
| `COUNT(DISTINCT x)` | `df["x"].nunique()` |
| `LEFT JOIN` | `a.merge(b, on="k", how="left")` |
| `UNION ALL` | `pd.concat([a, b])` |
| `CASE WHEN` | `np.where` / `np.select` |
| `LAG(x)` | `df["x"].shift(1)` |
| `SUM(x) OVER (PARTITION BY g)` | `df.groupby("g")["x"].transform("sum")` |
| `RANK()` / `DENSE_RANK()` | `.rank(method="min")` / `.rank(method="dense")` |
| `LIMIT 10` | `df.head(10)` |
| `DISTINCT` | `df.drop_duplicates()` |
| `IS NULL` | `df["x"].isna()` |

Practise writing 5-6 queries **both ways** and check the results match. This is a common interview pattern.

---

## 16. Common pitfalls

| Pitfall | What goes wrong | Fix |
| --- | --- | --- |
| Chained assignment: `df[df["a"] > 1]["b"] = 0` | Changes a temporary copy, so `df` is not updated (you may see a warning) | `df.loc[df["a"] > 1, "b"] = 0` |
| Modifying a filtered table | Unclear whether the original changes | Use `.copy()` when you want an independent table |
| `inplace=True` | Rarely faster, makes code harder to follow | Assign back: `df = df.dropna()` |
| `and` / `or` in filters | Error | Use `&` / \` |
| Missing group column after groupby | It became the index | `.reset_index()` |
| Merge row explosion | Duplicate keys multiply rows, inflating totals | Check `len()` before/after and use `validate=` |
| NaN turns integers into floats | `25` becomes `25.0` | Use the nullable type `"Int64"` if you need ints with gaps |
| Dates stay as text | Date maths and `.dt` fail | `parse_dates=` or `pd.to_datetime` |
| Wrong guessed types on big files | Inconsistent columns | Set `dtype=` explicitly |
| `df["a", "b"]` | Error | `df[["a", "b"]]` |

---

## 17. Quick reference

| Task | Code |
| --- | --- |
| Size / types / missing | `df.shape`, `df.dtypes`, `df.isna().sum()` |
| Filter rows | `df[df["x"] > 5]` |
| New column | `df["c"] = df["a"] * df["b"]` |
| If/else column | `np.where(cond, x, y)` |
| Fill missing | `df["x"].fillna(0)` |
| Drop duplicates | `df.drop_duplicates(subset=[...])` |
| Fix dates | `pd.to_datetime(df["d"], errors="coerce")` |
| Group and aggregate | `df.groupby("g").agg(total=("x", "sum"))` |
| Join | `a.merge(b, on="k", how="left")` |
| Stack tables | `pd.concat([a, b], ignore_index=True)` |
| Save fast format | `df.to_parquet("f.parquet", index=False)` |
| Read some columns | `pd.read_parquet("f.parquet", columns=[...])` |

---

## 18. Self-test: how you know you are done

- [ ] Explain what a Series, DataFrame and index are, in your own words
- [ ] Load a messy CSV, then clean nulls, duplicates, types and text
- [ ] Explain the difference between `loc` and `iloc`
- [ ] Create columns with vectorized maths and `np.where`
- [ ] Group, aggregate with named aggregations, and explain `agg` vs `transform`
- [ ] Join 3+ tables and verify row counts before and after
- [ ] Explain why a merge can multiply rows
- [ ] Write CSV and Parquet, compare sizes, and read only 2 columns back
- [ ] Explain columnar storage in 3-4 sentences
- [ ] Flatten nested JSON with `json_normalize`
- [ ] Show the loop vs vectorized timing gap on a big table
- [ ] Build a monthly revenue-by-country table with `pivot_table`

## 19. Mini project: raw file to clean Parquet

Use the Online Retail II dataset.

1. Read the raw file with explicit `dtype` and `parse_dates`
2. Standardise column names (lowercase, underscores)
3. Drop duplicates, rows with no customer ID, and rows with non-positive quantity or price
4. Add `revenue`, `year` and `month` columns
5. Run `assert` checks (no nulls in key columns, no negative prices)
6. Aggregate revenue by country and month
7. Save both the cleaned data and the aggregate as Parquet

This doubles as raw-layer prep for the cloud data lake project.