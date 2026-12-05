# Model comparison

Same data and same train/test split for every row.

| Model | Features | Precision | Recall | False alarm rate |
|---|---|---|---|---|
| logreg | before (3) | 0.512 | 0.389 | 0.208 |
| forest | before (3) | 0.474 | 0.333 | 0.208 |
| logreg | after (5) | 0.591 | 0.481 | 0.188 |
| forest | after (5) | 0.543 | 0.463 | 0.219 |

I chose logreg with five features because it has the higher F1 score (0.531), which balances precision and recall.
