# System Architecture Diagram

```mermaid
flowchart TD
    A([👤 Patient / User]) --> B[Web UI\nindex.html]
    B --> C{Input Form}
    C --> |Age, Gender,\nSymptoms, Free-text| D[Flask API\napp.py]

    D --> E[preprocess.py\nInput Cleaning]
    E --> F[utils.py\nnormalize_symptom]
    F --> G[recommender.py\nCondition Scoring]

    G --> H[(mappings.py\nCONDITION_CLUSTERS\nTEST_MAPPING\nSPECIALIST_MAPPING\nNEXT_STEP_MAPPING)]

    G --> I[Scoring Engine\nSymptom Match F1\n+ Severity Boost\n+ Profile Boost]
    I --> J[ranker.py\nRank Conditions\nAggregate Tests\nAggregate Specialists]

    J --> K[JSON Response\ntests · specialists\nnext_step · explanation\ntop_condition]
    K --> L[Web UI Output\nResults Page]
    L --> M([✅ Recommendations\nDisplayed to User])

    style A fill:#4CAF50,color:#fff
    style M fill:#4CAF50,color:#fff
    style H fill:#FF9800,color:#fff
    style D fill:#2196F3,color:#fff
    style G fill:#9C27B0,color:#fff
    style J fill:#9C27B0,color:#fff
```
