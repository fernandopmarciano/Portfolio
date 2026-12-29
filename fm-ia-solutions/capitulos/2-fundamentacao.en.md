[Article](../README.en.md) · [3. System and data](../README.en.md#sec-3) →

# 2. Theoretical background

This chapter gathers the concepts used in the article: row-level security, privileged functions, the sliding window, the difference between injected code and injected instructions, and the comparison of texts.

## 2.1 Row-level security

In an ordinary database, permission applies to the whole table: whoever can read the table reads every row. With row-level security, each table has policies, which are conditions evaluated for each row [[13]](../README.en.md#ref-13). A typical policy compares the owner of the row with the identity of whoever is asking.

Two characteristics of the mechanism matter here.

The first is that a policy selects **rows**, not columns. Allowing a person to change their own row allows them to change all its fields, including one that stores their role in the system. Restricting columns requires another feature, column-level permission.

The second is that a policy can query tables, and these queries also obey policies. If a table's policy queries the table itself, a cycle is formed. PostgreSQL detects the cycle and refuses the command with an error.

When the browser talks directly to the database, as in Supabase [[3]](../README.en.md#ref-3), these policies are the only barrier. A check made only in the site's code can be bypassed by whoever sends the request without going through it.

## 2.2 Least privilege and database functions

The principle of least privilege asks that each part of the system have only the permissions it needs [[8]](../README.en.md#ref-8). The same work proposes refusal as the default: access is denied until a rule grants it.

Some legitimate operations need more than the person may have. Spending a credit changes the balance, but the person must not be able to choose the balance. The solution is a function that runs with the privilege of its creator and performs only that operation [[14]](../README.en.md#ref-14). It requires three precautions: taking the identity from the session, not from a parameter; fixing where names are looked up; and limiting who can call it. A function that accepts the owner's identifier as a parameter, without checking it, allows acting on behalf of another person.

## 2.3 Sliding window

To limit requests, the time of each accepted request from an address is stored. A new request at time *t* is accepted if

```math
\#\{\, i : t - t_i < W \,\} < L
```

where W is the length of the window and L is the limit. Here, W is 60 seconds and L is 50. The window follows the clock, so there is no moment at which the count returns to zero, as would happen if it were made by calendar minute.

With a constant rate above the limit, the accepted rate tends to L per window. The refused request receives code 429, which can state how long to wait [[10]](../README.en.md#ref-10).

## 2.4 Injected code and injected instructions

A text sent by a visitor can do harm in two ways.

In code injection, the text contains HTML or JavaScript and is executed by the browser of whoever views it. The main defence is to treat the text as text when displaying it; removing tags is an additional layer [[15]](../README.en.md#ref-15). The target has a known syntax, and a filter can recognise it.

In instruction injection, the text is in ordinary language and tries to change the model's behaviour. The model receives the system's rules and the visitor's message in the same stream of text, without a guaranteed separation between the two [[11]](../README.en.md#ref-11). There is no syntax to recognise. The recommendation is to reduce what the model can do, separate external content and require human approval for risky actions [[12]](../README.en.md#ref-12).

## 2.5 Similarity between texts

In the vector model, each text becomes a vector with one weight per word. The TF-IDF weight grows with the frequency of the word in the text and decreases when the word is common across the collection [[9]](../README.en.md#ref-9):

```math
w_{p,d} = (1 + \ln f_{p,d}) \left( \ln \frac{1 + N}{1 + n_p} + 1 \right)
```

where f is the number of times word p appears in text d, N is the number of texts and n is the number of texts containing the word. The similarity between two texts is the cosine between their vectors:

```math
\cos(a, b) = \frac{a \cdot b}{\lVert a \rVert \, \lVert b \rVert}
```

It ranges from 0, with no words in common, to 1. To look for repetitions, it is enough to look at each text's nearest neighbour: a copied text would have a similarity close to 1.

---

[Article](../README.en.md) · [3. System and data](../README.en.md#sec-3) →
