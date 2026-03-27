# Recommendation Logic Flowchart

```mermaid
flowchart TD
    A([Start: User submits form]) --> B[Parse Input\nage · gender · symptoms · free_text]
    B --> C[clean_symptom_list\nLowercase · strip · deduplicate]
    C --> D[normalize_symptom\nMap aliases → canonical names\ne.g. 'shortness of breath' → 'breathlessness']
    D --> E[parse_age_group\npediatric / young_adult\nmiddle_aged / senior]
    E --> F{Any symptoms\nafter cleaning?}
    F -- No --> G([Return: Empty — please enter symptoms])
    F -- Yes --> H

    H[For each CONDITION_CLUSTER\nin mappings.py]
    H --> I[Compute symptom_match_score\nF1 of user ∩ cluster symptoms]
    I --> J{score == 0?}
    J -- Yes --> K[Skip cluster]
    J -- No --> L[Add severity_boost\nhigh=0.10 · medium=0.05 · low=0.0]
    L --> M[Add profile_boost\nAge group × condition micro-boost]
    M --> N[final_score = sym_score\n+ sev_boost + prof_boost]
    N --> O[Append to results list]

    O --> H
    K --> H

    H --> P[Sort results by score ↓]
    P --> Q[ranker.py: Take top-3 conditions]
    Q --> R[Aggregate tests\nInverse-rank weighted dedup]
    R --> S[Aggregate specialists\nDeduplication across conditions]
    S --> T[Build explanation string\nfrom matched_symptoms]
    T --> U([Return JSON:\ntests · specialists\nnext_step · explanation\ntop_condition])

    style A fill:#4CAF50,color:#fff
    style G fill:#f44336,color:#fff
    style U fill:#4CAF50,color:#fff
```
