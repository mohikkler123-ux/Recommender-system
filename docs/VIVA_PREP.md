# Viva Preparation Sheet — Healthcare Recommender System

> Use this document to prepare for your project viva. Each question includes a concise, confident model answer tailored to your actual implementation.

---

## Section 1 — Project Overview

**Q1. What is your project about? Describe it in 2–3 sentences.**

> Our project is a web-based healthcare recommender system that accepts a patient's age, gender, and symptoms as input and recommends relevant diagnostic tests, a specialist category, and urgency guidance. Unlike disease-prediction systems, ours is a recommendation-centric system focused on actionable outputs. It includes an explainability layer and is evaluated using standard recommender-system metrics — Precision@K, Recall@K, F1, and MAP.

---

**Q2. Why did you call it a recommender system and not a disease-prediction system?**

> Because the core task is *recommendation*, not classification. We don't ask "what disease does the patient have?" — we ask "what tests, specialists, and next steps should we suggest?" This maps to the recommender-system paradigm: generating and ranking a personalised set of items for a given user context.

---

**Q3. What problem does this project solve?**

> Patients — especially in low-resource settings — often don't know which diagnostic tests to take or which specialist to consult. This system provides preliminary, guided decision support to help patients navigate early healthcare decisions faster and more effectively.

---

## Section 2 — Dataset Questions

**Q4. What datasets did you use? Why multiple?**

> We used three main datasets: a symptom–disease dataset (~4,800 rows), a patient profile dataset (~300 rows), and a doctor–disease dataset (~4,800 rows). We used multiple sources because no single public dataset maps symptoms directly to both diagnostic tests *and* specialist recommendations. Combining them gave us broader coverage and personalisation capability.

---

**Q5. Where did the diagnostic test recommendations come from? There's no dataset for that.**

> That's correct — no public dataset cleanly links symptoms to recommended diagnostic tests. So we created a **curated expert-inspired mapping layer** in `mappings.py`. This maps each of 10 condition clusters to a list of standard diagnostic tests, a specialist, and urgency guidance. In the viva we'd say: "We combined public datasets with a curated knowledge layer, which is a common approach when domain-specific ground-truth data is unavailable."

---

**Q6. How did you ensure quality of the data?**

> Through a systematic preprocessing pipeline in `preprocess.py`: we normalised column names, standardised symptom names (e.g. "shortness of breath" → "breathlessness") via a 24-entry alias dictionary, mapped 10+ specialist label variants to canonical names, handled missing values, and built a master symptom vocabulary of 132 unique terms.

---

## Section 3 — Methodology Questions

**Q7. How does the recommendation engine work?**

> For a given patient input, we iterate over 10 condition clusters defined in `mappings.py`. For each cluster, we compute a final score:
> ```
> final_score = symptom_match_score + severity_boost + profile_boost
> ```
> The `symptom_match_score` is the F1 overlap between the user's symptoms and the cluster's symptom list. We add a small `severity_boost` for high-risk conditions and a `profile_boost` for known age–condition demographic patterns. We then rank conditions by score, aggregate their recommended tests using inverse-rank weighting, and return the top-5 tests with explanations.

---

**Q8. Why did you use F1 for symptom matching instead of plain overlap count?**

> Plain overlap count can bias toward large clusters (those with many symptoms). F1 combines both sides: precision measures how many cluster symptoms the user has, and recall measures how many of the user's symptoms the cluster covers. This gives a balanced, symmetric match score regardless of cluster or input size.

---

**Q9. What is the severity boost and why did you include it?**

> The severity boost adds a small score bonus (0.10 for high severity, 0.05 for medium) to surface urgent conditions like CARDIAC or NEUROLOGICAL more prominently, even when symptom overlap is similar to lower-severity clusters. This is a domain-knowledge decision: for patient safety, we would rather over-recommend for a high-severity condition than under-recommend.

---

**Q10. How does the ranking work?**

> The `ranker.py` module takes the top-3 scored conditions and aggregates their test lists using inverse-rank weighting. The condition ranked 1st gets weight 1.0, rank 2nd gets 0.5, rank 3rd gets 0.33. Within each condition, the first test gets higher priority than the second, and so on. Tests are deduplicated and sorted by accumulated weight. This ensures the most consistently important tests rise to the top even when they appear across multiple conditions.

---

## Section 4 — Evaluation Questions

**Q11. How did you evaluate your system?**

> We generated 200 synthetic patient cases, each with a known ground-truth set of relevant tests. We ran each case through the recommendation engine and compared the top-3 recommendations to ground truth using: Precision@3, Recall@3, F1@3, and MAP. Results: Precision@3 = 0.59, Recall@3 = 0.33, F1@3 = 0.43, MAP = 0.52.

---

**Q12. Why is Recall@3 lower than Precision@3?**

> This is expected and mathematically logical. A patient with a CARDIAC condition has 6 ground-truth relevant tests. If we only recommend 3, the maximum achievable recall is 3/6 = 0.50. Our recall of 0.33 means we're retrieving about 2 of 6 relevant tests in the top-3, which is reasonable. Increasing K to 5 would significantly improve recall.

---

**Q13. Why did you use synthetic data for evaluation?**

> Real patient interaction data with ground-truth test labels is not publicly available due to privacy constraints. Generating synthetic cases from known condition clusters allows us to build a controlled evaluation set where the correct answer is well-defined. This is a standard practice in healthcare AI research. We acknowledge this as a limitation — external validation on real clinical data would strengthen the results.

---

**Q14. What is MAP and why is it useful?**

> MAP stands for Mean Average Precision. Unlike Precision@K which only looks at the top-K, MAP rewards systems that position relevant items *earlier* in the ranking. Our MAP of 0.52 confirms that relevant tests are consistently placed near the top of the list, validating that the ranking logic is meaningful rather than arbitrary.

---

## Section 5 — Design & Architecture Questions

**Q15. Why did you use Flask and not a more powerful framework like Django?**

> Flask was chosen for its simplicity and suitability for this MVP scope. The application has only 4 API routes, no complex ORM requirements, and can be run with a single command. Flask keeps the codebase beginner-readable and viva-friendly. For a production system with user accounts and a database, Django or FastAPI would be more appropriate.

---

**Q16. Why did you separate recommender.py and ranker.py?**

> Following the single-responsibility principle and the master plan's guidance on clean modular structure. `recommender.py` is responsible for scoring — computing match scores for each condition cluster. `ranker.py` is responsible for aggregation — taking the top-K conditions and producing a final unified output. Separating them makes each module independently testable and makes the pipeline logic easier to explain and modify.

---

**Q17. How is explainability implemented?**

> Every recommendation response includes:
> - Which condition clusters matched
> - Which of the user's symptoms triggered each match (`matched_symptoms`)
> - A natural-language next-step message tailored to the condition and severity
> - An `explanation` string citing matched conditions and symptoms
> This makes the system transparent — a user can see *why* each test was recommended, not just *what* was recommended.

---

## Section 6 — Academic & Broader Questions

**Q18. What is the difference between a recommender system and a classification system?**

> A classification system maps an input to one of N fixed categories (e.g. "patient has disease X"). A recommender system generates a ranked list of items personalised to the user's context (e.g. "these are the most relevant tests for this patient"). Recommender systems focus on *retrieval and ranking*, classification on *labelling*. Our system is squarely in the recommender paradigm.

---

**Q19. Is this system safe for real medical use?**

> No, and we are clear about this. The system is a **preliminary decision-support tool**, not a diagnostic device. Every output is labelled as a "preliminary recommendation" or "guidance assistance", not a diagnosis. A patient must always consult a qualified healthcare professional. The system is designed to help users navigate *which* specialist to see and *which* tests to ask about — not to replace medical judgment.

---

**Q20. What would you improve if you had more time?**

> Three priorities:
> 1. **Replace synthetic evaluation with real clinical data** — stronger external validity
> 2. **Add NLP free-text parsing** — so users can describe symptoms in natural language
> 3. **Add ML-based scoring** — train a model on historical symptom-test patterns to improve recall and handle rare symptom combinations not covered by the 10 clusters

---

*End of Viva Prep Sheet — Healthcare Recommender System v1.0*
