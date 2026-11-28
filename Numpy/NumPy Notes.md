# NumPy Notes: Beginner to Data-Engineering Level

> Every topic below follows the same pattern: **what it is**, **why you need it**, **how to write it**, **a real output you can compare against**, and **mistakes to avoid**. Run each example yourself. Typing the code is what makes it stick.

---

## 0. Setup

```python
# pip install numpy
import numpy as np      # np is the standard short name everyone uses
```

NumPy sits underneath Pandas, scikit-learn, PySpark's Python tools and most of the data ecosystem. Learning it first makes everything after it easier to understand.

---

## 1. What NumPy is and why it exists

**What is NumPy?** A Python library for fast work with **numbers arranged in grids**. Its main object is the **`ndarray`** ("n-dimensional array"), usually just called an *array*.

**What is an array?** A collection of values that all share **one data type** (all integers, or all decimals, and so on) and are stored **next to each other in one block of memory**.

**Why not just use a Python list?**

|  | Python list | NumPy array |
| --- | --- | --- |
| Types inside | can be mixed (`[1, "a", 2.5]`) | one type for every element |
| How stored | scattered Python objects, each with extra overhead | one compact, contiguous block |
| Maths on every item | needs a loop | one expression |
| Speed on big data | slow | fast (runs in compiled C) |
| Memory use | high | low |

**Why the one-type, one-block design makes it fast:** because every element takes exactly the same number of bytes and sits right after the previous one, NumPy can jump to any element by simple arithmetic (`start + index × bytes per element`). It never has to follow pointers or check types one element at a time.

---

## 2. Creating arrays

### 2.1 From a Python list

```python
a = np.array([1, 2, 3, 4, 5])             # 1D: one row of numbers
m = np.array([[1, 2, 3],
              [4, 5, 6]])                 # 2D: a table with 2 rows and 3 columns
```

```
a -> [1 2 3 4 5]
m -> [[1 2 3]
      [4 5 6]]
```

### 2.2 Built-in creators (very common in practice)

```python
np.zeros((2, 3))        # 2 rows x 3 columns, filled with 0.0
np.ones((2, 2))         # filled with 1.0
np.full((2, 2), 7)      # filled with whatever value you choose
np.eye(3)               # identity matrix: 1s on the diagonal, 0s elsewhere
np.arange(0, 10, 2)     # like range(): start, stop (excluded), step
np.linspace(0, 1, 5)    # 5 evenly spaced numbers from 0 to 1, stop INCLUDED
np.empty((2, 2))        # allocates memory without setting values (contains garbage)
```

```
zeros(2,3)  [[0. 0. 0.]
             [0. 0. 0.]]
eye(3)      [[1. 0. 0.]
             [0. 1. 0.]
             [0. 0. 1.]]
arange      [0 2 4 6 8]
linspace    [0.   0.25 0.5  0.75 1.  ]
```

Note the shape is given as a **tuple** `(rows, columns)`, so you write two sets of brackets: `np.zeros((2, 3))`.

**`arange` vs `linspace`:** `arange` takes a **step size** (and excludes the stop value). `linspace` takes **how many points you want** (and includes the stop value).

### 2.3 Random numbers (the modern way)

```python
rng = np.random.default_rng(42)     # 42 is a "seed": same seed, same numbers every run
rng.random((2, 3))                  # decimals between 0 and 1
rng.integers(0, 10, size=5)         # whole numbers from 0 to 9 (10 excluded)
rng.normal(0, 1, size=5)            # numbers from a bell curve (mean 0, spread 1)
```

Output of `rng.random((2, 3))` with seed 42:

```
[[0.77395605 0.43887844 0.85859792]
 [0.69736803 0.09417735 0.97562235]]
```

**Why a seed?** It makes "random" results reproducible, which matters when you debug or share results.

---

## 3. Array attributes

**What an attribute is:** a fact about the array that you read without calling it like a function (no brackets after the name).

```python
m = np.array([[1, 2, 3],
              [4, 5, 6]])

m.ndim        # 2          number of dimensions
m.shape       # (2, 3)     (rows, columns)
m.size        # 6          total number of elements
m.dtype       # int64      data type of each element
m.itemsize    # 8          bytes used by ONE element
m.nbytes      # 48         total bytes (size x itemsize)
```

**Dimension (`ndim`):** how many "directions" the data has.

| Array | Example | `ndim` | `shape` |
| --- | --- | --- | --- |
| 1D (a list of numbers) | `[1, 2, 3]` | 1 | `(3,)` |
| 2D (a table) | `[[1, 2, 3], [4, 5, 6]]` | 2 | `(2, 3)` |
| 3D (a stack of tables) | `[[[...]]]` | 3 | `(2, 3, 4)` |

**Quick trick to find the dimension:** count the opening square brackets at the start. `[1, 2, 3]` has one, so it is 1D. `[[1, 2, 3], ...]` has two, so it is 2D.

**`shape` of a 1D array has a trailing comma:** `(5,)` is how Python writes a tuple with one item.

**`size` = the product of the shape.** A `(4, 3)` array has `4 × 3 = 12` elements.

---

## 4. Data types (dtype) and memory

### 4.1 What a dtype is

**dtype** ("data type") says what kind of value each slot holds and how many bits it uses. The number in the name is the **bits per element**.

| dtype | Bits | Bytes | What it holds |
| --- | --- | --- | --- |
| `int8` | 8 | 1 | whole numbers -128 to 127 |
| `int16` | 16 | 2 | whole numbers -32,768 to 32,767 |
| `int32` | 32 | 4 | whole numbers about ±2.1 billion |
| `int64` | 64 | 8 | whole numbers about ±9.2 quintillion |
| `uint8` | 8 | 1 | **unsigned** (no negatives): 0 to 255 |
| `uint32` | 32 | 4 | unsigned: 0 to about 4.29 billion |
| `float32` | 32 | 4 | decimals, about 7 digits of precision |
| `float64` | 64 | 8 | decimals, about 15-16 digits (the default float) |
| `bool` | 8 | 1 | True / False |

**Signed vs unsigned:** *signed* types (`int`) can be negative, *unsigned* (`uint`) cannot. Unsigned types use the freed-up bit to hold bigger positive numbers.

### 4.2 `itemsize`: why is it 8?

Your array `np.array([1, 2, 3, 4, 5])` has dtype `int64`, which means **64 bits** per number. A byte is 8 bits, so:

```
itemsize = bits ÷ 8 = 64 ÷ 8 = 8 bytes
```

You can see the pattern directly:

```python
np.array([1, 2], dtype=np.int8).itemsize     # 1   (8 bits)
np.array([1, 2], dtype=np.int16).itemsize    # 2   (16 bits)
np.array([1, 2], dtype=np.int32).itemsize    # 4   (32 bits)
np.array([1, 2], dtype=np.int64).itemsize    # 8   (64 bits)
```

### 4.3 `itemsize` depends only on the dtype, never on the number of items

A very common mix-up: *"if I have 12 items and int64, is itemsize 64 ÷ 12?"* **No.** Each element always gets its own full slot of the dtype's size. The array just gets longer.

| Quantity | Meaning | Set by |
| --- | --- | --- |
| `itemsize` | bytes in **one** slot | the dtype |
| `size` | **how many** slots | how many elements you create |
| total memory (`nbytes`) | `size × itemsize` | both |

```python
a = np.array([1, 2, 3, 4, 5])
a.size                       # 5
a.itemsize                   # 8
a.size * a.itemsize          # 40 bytes
a.nbytes                     # 40, the built-in shortcut

b = np.arange(12)            # 12 items, int64
b.itemsize                   # 8   (unchanged)
b.nbytes                     # 96  (12 x 8)
```

Notice that the numbers `1` and `5` both use the full 8 bytes. A small value does **not** use less memory in an `int64` array. Every slot is the same fixed size, which is exactly what makes jumping straight to any element possible.

### 4.4 The default dtype

If you do not choose a dtype, NumPy picks one:

- Whole numbers become `int64` on most 64-bit systems (older NumPy on Windows used `int32`).
- Numbers with decimals become `float64`.

```python
np.array([1, 2, 3]).dtype        # int64
np.array([1.0, 2.5, 3]).dtype    # float64  (one decimal makes them all float)
```

**Upcasting:** when you mix types, NumPy converts everything to the type that can hold all of them:

```python
np.array([1, 2.5, 3])        # [1.  2.5 3. ]   -> float64
np.array([1, "a", 2.5])      # ['1' 'a' '2.5'] -> text, because "a" forces it
```

### 4.5 Choosing and changing a dtype

Set it when you create the array, or convert later with `astype` (which makes a **new copy**):

```python
b = np.array([1, 2, 3], dtype=np.int32)
b.itemsize                         # 4

c = np.array([1, 2, 3]).astype(np.float64)    # [1. 2. 3.]
```

**How to choose:** pick the smallest type that safely holds your biggest and smallest values.

*Worked example.* Suppose your values are `2,333,445` and `3,234,422`.

- `int16` tops out at 32,767, which is too small.
- `int32` goes to about 2.1 billion, which fits.
- So `int32` is the smallest signed type that works (4 bytes each instead of 8). If the values can never be negative, `uint32` also works and goes up to about 4.29 billion.

**Why bother?** For a handful of numbers it makes no difference (5 numbers: 40 bytes vs 20). With tens of millions of rows, halving the memory matters a lot, and this same idea applies to Pandas columns.

### 4.6 Overflow: the danger of too-small types

**Overflow** means a value is too big for the dtype's range.

```python
x = np.array([127], dtype=np.int8)
x + 1                                  # [-128]   it WRAPPED AROUND silently
np.array([200], dtype=np.int8)         # error in current NumPy: 200 out of bounds for int8
```

Creating an array with an impossible value raises an error in current NumPy (older versions could wrap silently). But **maths results can still wrap with no warning**, as the `127 + 1` example shows.

Two practical rules:

1. Only shrink a dtype when you **know** the range of your data.
2. Sums and products can exceed the range even when the inputs fit. Adding millions of `int32` values can pass 2.1 billion, so convert to `int64` before heavy calculations.

---

## 5. Indexing and slicing

**What indexing is:** picking out specific elements. **Slicing** means picking a range of them.

### 5.1 1D arrays

Positions start at **0**. Negative numbers count from the end.

```python
b = np.array([10, 20, 30, 40, 50])
#  position:    0   1   2   3   4
#  negative:   -5  -4  -3  -2  -1

b[0]        # 10
b[-1]       # 50          last element
b[1:4]      # [20 30 40]  positions 1,2,3 (the stop, 4, is EXCLUDED)
b[::2]      # [10 30 50]  every 2nd element
b[::-1]     # [50 40 30 20 10]   reversed
```

Slice pattern: `array[start : stop : step]`. Leave out any part to use its default.

### 5.2 2D arrays: `[row, column]`

```python
M = np.array([[1, 2, 3],
              [4, 5, 6],
              [7, 8, 9]])

M[1, 2]       # 6               row 1, column 2
M[0]          # [1 2 3]         the whole first row
M[:, 1]       # [2 5 8]         ALL rows, column 1 (the second column)
M[0:2, 1:]    # [[2 3]
              #  [5 6]]        rows 0-1, columns 1 to the end
```

The colon `:` on its own means "everything along this direction." So `M[:, 1]` reads as "every row, column 1."

### 5.3 Views vs copies (important)

A **slice is a view**: it looks at the **same memory** as the original, not a new array. Changing the slice changes the original.

```python
b = np.array([10, 20, 30, 40, 50])
s = b[1:3]
s[0] = 99
b                    # [10 99 30 40 50]   the original changed!
```

To get an independent copy, ask for one:

```python
c = b[1:3].copy()
c[0] = 99
b                    # unchanged
```

**Why views exist:** they are fast and use no extra memory, which matters for big arrays. You just need to remember they are linked.

### 5.4 Boolean indexing (filtering)

**What it is:** keeping only the elements that satisfy a condition. First you build a **mask** of True/False values, then use it to select.

```python
v = np.array([5, 12, 7, 20, 3])
mask = v > 6              # [False  True  True  True False]
v[mask]                   # [12  7 20]
v[(v > 5) & (v < 15)]     # [12  7]     two conditions combined
```

Combine conditions with `&` (and), `|` (or), `~` (not), and put **brackets around each condition**. Python's `and` / `or` do not work on whole arrays.

### 5.5 Fancy indexing (a list of positions)

```python
v[[0, 2, 4]]              # [5 7 3]   the elements at positions 0, 2 and 4
```

Boolean and fancy indexing return **copies**, not views.

---

## 6. Reshaping and combining arrays

### 6.1 `reshape`

**What it does:** changes the arrangement (shape) of the same data without changing the values. The total number of elements must stay the same.

```python
r = np.arange(12)          # [0 1 2 ... 11]
r.reshape(3, 4)
```

```
[[ 0  1  2  3]
 [ 4  5  6  7]
 [ 8  9 10 11]]
```

`3 × 4 = 12`, so it fits. `r.reshape(5, 3)` would fail because `15 ≠ 12`.

**`-1` means "work this one out for me":**

```python
r.reshape(3, -1).shape     # (3, 4)    NumPy computed 12 / 3 = 4
r.reshape(-1, 1).shape     # (12, 1)   a column vector
```

### 6.2 Transpose and flatten

```python
mm = r.reshape(3, 4)
mm.T.shape                 # (4, 3)    transpose: rows become columns
mm.flatten()               # [0 1 2 ... 11]   back to 1D, always a copy
mm.ravel()                 # 1D, a view when possible (faster)
```

### 6.3 Adding an axis with `np.newaxis`

Turns a flat array into a row or column, which is needed for broadcasting (section 8).

```python
t = np.array([1, 2, 3])            # shape (3,)
t[:, np.newaxis].shape             # (3, 1)   a column
t[np.newaxis, :].shape             # (1, 3)   a row
```

### 6.4 Joining and splitting

```python
p = np.array([1, 2]);  q = np.array([3, 4])

np.concatenate([p, q])      # [1 2 3 4]        join end to end
np.vstack([p, q])           # [[1 2]
                            #  [3 4]]          stack as rows (vertical)
np.hstack([p, q])           # [1 2 3 4]        stack side by side (horizontal)

np.split(np.arange(6), 3)   # [array([0, 1]), array([2, 3]), array([4, 5])]
```

For 2D arrays, `np.concatenate([m1, m2], axis=1)` joins them side by side. (What `axis` means is explained in section 7.3.)

---

## 7. Maths on arrays

### 7.1 Vectorized arithmetic

**Vectorized** means the operation is applied to **every element at once**, with no loop written by you.

```python
A = np.array([1, 2, 3, 4])
B = np.array([10, 20, 30, 40])

A + B        # [11 22 33 44]     element by element
A * 2        # [2 4 6 8]         a single number is applied to every element
A ** 2       # [ 1  4  9 16]
A * B        # [ 10  40  90 160] element-by-element product
np.sqrt(A)   # [1.  1.41421356 1.73205081 2.]
```

Other common functions: `np.exp`, `np.log`, `np.abs`, `np.round`.

**Important:** `A * B` multiplies **matching positions**. It is *not* matrix multiplication (that is `@`, section 11).

**Comparisons** also work on the whole array and give True/False:

```python
A > 2        # [False False  True  True]
```

### 7.2 Aggregations (turning many numbers into one)

```python
A.sum()      # 10
A.mean()     # 2.5
A.min()      # 1
A.max()      # 4
A.std()      # 1.118...   standard deviation (how spread out the values are)
A.var()      # 1.25       variance (the standard deviation squared)
np.median(A) # 2.5
np.argmax(A) # 3          the POSITION of the maximum, not the value
```

**Note:** NumPy's `std` divides by `n` by default, while Pandas' `std` divides by `n - 1`. So the same data can give slightly different standard deviations in the two libraries.

### 7.3 The `axis` argument in 2D

**What `axis` means:** which direction to collapse when aggregating a 2D array.

```python
mx = np.array([[1, 2, 3],
               [4, 5, 6]])

mx.sum()          # 21           everything added together
mx.sum(axis=0)    # [5 7 9]      collapse the ROWS: one total per COLUMN
mx.sum(axis=1)    # [ 6 15]      collapse the COLUMNS: one total per ROW
mx.mean(axis=0)   # [2.5 3.5 4.5]
```

Picture it:

```
              col0 col1 col2
 row0           1    2    3   -> axis=1 gives  6
 row1           4    5    6   -> axis=1 gives 15
 axis=0 gives:  5    7    9
```

**Memory trick:** `axis=0` goes **down** the rows (result has one value per column). `axis=1` goes **across** the columns (result has one value per row). The axis you name is the one that **disappears**.

### 7.4 Conditional values with `np.where`

**What it does:** a column-wide if/else. Pattern: `np.where(condition, value_if_true, value_if_false)`.

```python
np.where(A > 2, "high", "low")     # ['low' 'low' 'high' 'high']
np.where(A > 2, A, 0)              # [0 0 3 4]   keep the value if > 2, else 0
```

---

## 8. Broadcasting

**What it is:** NumPy's way of doing maths between arrays of **different shapes**, by automatically "stretching" the smaller one to match, *without actually copying the data*.

**Why you need it:** it lets you do things like "add 10 to every element" or "subtract each column's mean" in one line.

### 8.1 The simple cases

```python
mx = np.array([[1, 2, 3],
               [4, 5, 6]])               # shape (2, 3)

mx + 10
# [[11 12 13]
#  [14 15 16]]            the single number 10 is stretched across every element

row = np.array([10, 20, 30])             # shape (3,)
mx + row
# [[11 22 33]
#  [14 25 36]]            the row is added to EACH row of mx

col = np.array([[100], [200]])           # shape (2, 1)
mx + col
# [[101 102 103]
#  [204 205 206]]         100 is added to the first row, 200 to the second
```

### 8.2 The rules

Compare the two shapes **starting from the right-hand side**. For each pair of dimensions:

1. They are compatible if they are **equal**, **or** one of them is **1**.
2. If one array has fewer dimensions, imagine extra 1s added on its **left**.
3. A dimension of size 1 is stretched to match the other.
4. If any pair breaks rule 1, NumPy raises a `ValueError`.

**Step-by-step example:** `(2, 3)` with `(3,)`

```
(2, 3)
   (3)   -> treated as (1, 3)
```

Right side: 3 and 3, equal, OK. Left side: 2 and 1, one is 1, OK. Result shape `(2, 3)`.

| Shape A | Shape B | Works? | Result |
| --- | --- | --- | --- |
| (2, 3) | (3,) | yes | (2, 3) |
| (2, 3) | (2, 1) | yes | (2, 3) |
| (3, 1) | (1, 4) | yes | (3, 4) |
| (2, 3) | (2,) | **no** | error (3 vs 2 on the right) |

The failing case gives:

```
ValueError: operands could not be broadcast together with shapes (2,3) (2,)
```

**Fix:** turn the `(2,)` array into a column with `np.newaxis` so it becomes `(2, 1)`:

```python
mx + np.array([1, 2])[:, np.newaxis]
# [[2 3 4]
#  [6 7 8]]       1 added to row 0, 2 added to row 1
```

The `(3, 1)` with `(1, 4)` case is a handy trick: it produces a full `(3, 4)` table, like a multiplication or addition table.

### 8.3 Real-world use: normalising columns

Subtract each column's mean and divide by its standard deviation, in one line (a standard step before machine learning):

```python
Z = np.array([[1., 2.],
              [3., 4.],
              [5., 6.]])

(Z - Z.mean(axis=0)) / Z.std(axis=0)
# [[-1.22474487 -1.22474487]
#  [ 0.          0.        ]
#  [ 1.22474487  1.22474487]]
```

`Z.mean(axis=0)` has shape `(2,)` (one mean per column) and broadcasts across all 3 rows.

---

## 9. NaN: handling missing values

### 9.1 What NaN is

**NaN** stands for "Not a Number." It is NumPy's marker for a missing or undefined numeric value, written `np.nan`.

Three facts to remember:

1. **NaN is a float.** So an **integer array cannot hold NaN**. Putting NaN into numbers forces them to become decimals (`float64`). Trying to force it into an int array gives `ValueError: cannot convert float NaN to integer`.
2. **NaN never equals anything, not even itself:** `np.nan == np.nan` is `False`. So you must test with `np.isnan()`, never with `==`.
3. **NaN spreads.** Any calculation that touches NaN produces NaN.

```python
n = np.array([1.0, 2.0, np.nan, 4.0])

np.isnan(n)        # [False False  True False]
n.sum()            # nan
n.mean()           # nan
np.nan == np.nan   # False
```

### 9.2 NaN-safe calculations

Functions with a `nan` prefix **ignore** the missing values:

```python
np.nansum(n)       # 7.0
np.nanmean(n)      # 2.3333...   (1 + 2 + 4) / 3, the NaN is skipped
np.nanmax(n)  np.nanmin(n)  np.nanstd(n)
```

### 9.3 Removing or replacing NaN

```python
n[~np.isnan(n)]                    # [1. 2. 4.]        keep only real values (~ means NOT)
np.nan_to_num(n, nan=0.0)          # [1. 2. 0. 4.]     replace NaN with 0

n2 = n.copy()
n2[np.isnan(n2)] = np.nanmean(n2)  # fill NaN with the mean of the others
n2                                  # [1.  2.  2.33333333  4.]

np.isnan(n).sum()                  # 1   how many values are missing
```

(`True` counts as 1, so summing the mask counts the missing values.)

**Choosing between removing and filling:** remove when a missing value makes the entry useless. Fill when you can make a reasonable estimate and want to keep the row. Pandas automates both with `dropna()` and `fillna()`.

---

## 10. Sorting, searching and unique values

```python
u = np.array([3, 1, 2, 3, 1])

np.sort(u)                          # [1 1 2 3 3]
np.argsort(u)                       # [1 4 2 0 3]   the POSITIONS that would sort it
np.unique(u)                        # [1 2 3]       distinct values, sorted
np.unique(u, return_counts=True)    # (array([1, 2, 3]), array([2, 1, 2]))
np.where(u == 3)                    # (array([0, 3]),)   positions where the condition is True
np.isin(u, [1, 2])                  # [False  True  True False  True]   is each item in the list?
np.any(u > 2)                       # True    is at least one item > 2?
np.all(u > 0)                       # True    are all items > 0?
```

Sorting a 2D array along an axis:

```python
np.sort(np.array([[3, 1, 2], [9, 8, 7]]), axis=1)
# [[1 2 3]
#  [7 8 9]]        each row sorted on its own
```

`np.unique(..., return_counts=True)` is the NumPy version of "count how many of each value", the same job as Pandas' `value_counts()`.

---

## 11. Linear algebra basics

**Matrix multiplication** combines rows of the first matrix with columns of the second. It is used heavily in machine learning, so you only need the basics now.

```python
P = np.array([[1, 2], [3, 4]])
Q = np.array([[5, 6], [7, 8]])

P @ Q        # [[19 22]
             #  [43 50]]     matrix multiplication (same as np.dot(P, Q))
P * Q        # [[ 5 12]
             #  [21 32]]     element-by-element: a DIFFERENT result
P.T          # transpose
np.linalg.inv(P)   # [[-2.   1. ]
                   #  [ 1.5 -0.5]]      inverse
np.linalg.det(P)   # -2.0000000000000004   determinant (tiny rounding error is normal)
```

Check where `19` comes from: first row of P times first column of Q = `1×5 + 2×7 = 19`.

**Shape rule for `@`:** the inner dimensions must match. `(m, n) @ (n, p)` gives `(m, p)`.

**Floating-point note:** decimals are stored approximately, so tiny errors like `-2.0000000000000004` are normal. Compare decimals with `np.isclose(a, b)` rather than `==`.

---

## 12. Vectorization vs loops

**The idea:** do the work on the whole array at once rather than one element at a time in Python.

```python
a = np.arange(1_000_000)

# slow: Python loop
result = [x * 2 for x in a]

# fast: vectorized
result = a * 2
```

**Time it yourself** (in Jupyter, using the `%timeit` magic):

```python
%timeit [x * 2 for x in a]
%timeit a * 2
```

Expect the vectorized version to be tens to hundreds of times faster.

**Why:** the loop makes Python process a million separate objects. The vectorized version runs one tight loop in compiled C over a single block of memory.

**Rule:** if you catch yourself writing `for` over an array's elements, look for a built-in operation first. Almost always one exists.

---

## 13. How this connects to Pandas

- A Pandas **column is a NumPy array underneath**, so everything about dtypes, NaN, vectorization and boolean masks carries over directly.
- `df["price"] > 5` is the same mask idea as `v > 6`.
- `np.where` and `np.select` are used on Pandas columns all the time.
- Pandas turns NumPy's `nan` functions into methods that skip missing values automatically (`df["x"].mean()` ignores NaN).

If NumPy feels solid, Pandas will feel like "NumPy with labels."

---

## 14. Common pitfalls

| Pitfall | What goes wrong | Fix |
| --- | --- | --- |
| Slices are views | Editing a slice changes the original | `.copy()` when you need independence |
| `*` on arrays | It is element-wise, not matrix multiplication | Use `@` for matrix multiplication |
| `and` / `or` on arrays | Error | Use `&` / \` |
| `x == np.nan` | Always False | `np.isnan(x)` |
| Integer overflow | Wraps around silently in maths | Use a bigger dtype before calculations |
| `reshape` with wrong sizes | `ValueError` | Total elements must stay equal |
| Mixed types in a list | Everything upcasts (even to text) | Keep one type per array |
| Shapes `(n,)` vs `(n, 1)` | Unexpected broadcast results | Use `np.newaxis` or `reshape` to be explicit |
| Comparing decimals with `==` | Tiny rounding errors | `np.isclose(a, b)` |
| Assuming small values use less memory | `int64` always uses 8 bytes per item | Choose a smaller dtype on purpose |

---

## 15. Quick reference

| Task | Code |
| --- | --- |
| Shape / size / dtype | `a.shape`, `a.size`, `a.dtype` |
| Bytes per item / total | `a.itemsize`, `a.nbytes` |
| Change type | `a.astype(np.int32)` |
| Reshape | `a.reshape(r, c)` |
| Filter | `a[a > 5]` |
| Column totals | `m.sum(axis=0)` |
| Row totals | `m.sum(axis=1)` |
| If/else per element | `np.where(cond, x, y)` |
| NaN check | `np.isnan(a)` |
| NaN-safe mean | `np.nanmean(a)` |
| Unique + counts | `np.unique(a, return_counts=True)` |
| Matrix multiply | `P @ Q` |

---

## 16. Self-test and practice

**Can you do these without looking anything up?**

- [ ] Explain why `itemsize` is 8 for `int64`, and why it does not change with array length
- [ ] Calculate the total bytes of a `(4, 3)` array of `int32` (answer: 12 × 4 = 48)
- [ ] Pick the smallest safe dtype for a given range of values
- [ ] Explain overflow and give one way to avoid it
- [ ] Slice a column and a sub-block out of a 2D array
- [ ] Explain why changing a slice can change the original array
- [ ] Filter an array with two conditions
- [ ] Predict the result shape of a broadcast, and fix a failing one with `np.newaxis`
- [ ] Compute column-wise and row-wise means with `axis`
- [ ] Explain why `np.nan == np.nan` is False
- [ ] Replace NaN values with the column mean
- [ ] Show a loop vs vectorized timing difference

**Practice exercises** (answers are easy to check by running the code):

1. Create `np.arange(1, 13).reshape(3, 4)`. Print its shape, size, itemsize and nbytes. Then convert it to `int8` and check that `nbytes` drops to 12.
2. From that array, select the second column, the last row, and all values greater than 6.
3. Add `[100, 200, 300, 400]` to every row, then add `[[1], [2], [3]]` to every column. Predict each output shape before running.
4. Build `x = np.array([4.0, np.nan, 7.0, np.nan, 1.0])`. Count the NaNs, compute the mean ignoring them, and fill the NaNs with that mean.
5. Make a 1,000,000-element array and time `a * 2` against a list comprehension that does the same.