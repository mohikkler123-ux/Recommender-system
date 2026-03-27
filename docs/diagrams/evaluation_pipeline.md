# Evaluation Pipeline Diagram

```mermaid
flowchart TD
    A[generate_eval_data.py\ngenerate_datasets.py] --> B[synthetic_cases.csv\n200 synthetic patient cases\nwith ground-truth tests]

    B --> C[evaluator.py\nrun_evaluation k=3]

    C --> D[For each case:\ngenerate_recommendations\nrank_recommendations]

    D --> E[Extract top-K recommended tests\nvs ground_truth_tests]

    E --> F1[precision_at_k\n= hits / K]
    E --> F2[recall_at_k\n= hits / relevant]
    E --> F3[f1_at_k\n= harmonic mean P · R]
    E --> F4[average_precision\n= position-weighted hits]

    F1 --> G[Aggregate across 200 cases\nmean of each metric]
    F2 --> G
    F3 --> G
    F4 --> G

    G --> H["📊 Final Results\nPrecision@3 : 0.5917\nRecall@3    : 0.3338\nF1@3        : 0.4261\nMAP         : 0.5235\nCases       : 200"]

    H --> I[evaluation_results.json\ndata/synthetic/]

    style A fill:#FFF3E0
    style B fill:#E8F5E9
    style H fill:#1565C0,color:#fff
    style I fill:#E8F5E9
```
