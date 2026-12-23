# Evaluation (offline run)

2026-12-23, 12 queries (6 Arabic, 6 English), prompts `intent-v2/agent-v2/explain-v1`.
How each number is measured is explained at the top of `backend/scripts/evaluate.py`.

**No AI model was used in this run.** The labelled request was given to the agent directly, and only the seed catalog was searched. It tests filtering, budget, ranking and the choice of the winner. It does not test how well Gemini understands or explains.

| Measure | Result |
| --- | --- |
| Expected status | 100% |
| Retrieval precision | 100% |
| Retrieval recall | 100% |
| Recommendation relevant | 100% |

## Each query

| # | Query | Wrong fields | Status | Precision | Recall | Relevant | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | بدي لابتوب للدراسة، رام 16 جيجا على الأقل، تحت 1000 دولار | not tested | done | 100% | 100% | yes | الأنسب لطلبك: Lumio WorkPad 15، 729.03 USD |
| 2 | Gaming laptop with at least 32 GB RAM and 1 TB storage, up to 1400 USD | not tested | done | 100% | 100% | yes | Best match: Orion Strike G15, 1,273.20 USD |
| 3 | Wireless over-ear headphones with noise cancelling, under 150 JOD | not tested | done | 100% | 100% | yes | Best match: Lumio Travel ANC, 92.86 JOD |
| 4 | سماعات لاسلكية مع عزل ضوضاء بأقل من 800 ريال | not tested | done | 100% | 100% | yes | الأنسب لطلبك: Sonora Buds Pro، 714.27 SAR |
| 5 | شاشة 27 بوصة بميزانية أقصاها 1500 ريال سعودي | not tested | done | 100% | 100% | yes | الأنسب لطلبك: Vista View 27 QHD، 1,068.99 SAR |
| 6 | Monitor with a refresh rate of at least 144 Hz, max 500 dollars | not tested | done | 100% | 100% | yes | Best match: Vista View 27 QHD, 285.06 USD |
| 7 | موبايل بطاريته 5000 ملي أمبير أو أكثر وميزانيتي لحد 300 دينار | not tested | done | 100% | 100% | yes | الأنسب لطلبك: Lumio Lumi A5، 221.31 JOD |
| 8 | Phone with at least 12 GB RAM, between 500 and 800 USD | not tested | done | 100% | 100% | yes | Best match: Orion Pulse X, 657.50 USD |
| 9 | Tablet that supports a stylus, under 2500 AED | not tested | done | 100% | 100% | yes | Best match: Zentek Slate 11, 2,196.82 AED |
| 10 | بدي تابلت بحدود 900 | not tested | done | 100% | 100% | yes | الأنسب لطلبك: Lumio Tab 10، 237.68 USD |
| 11 | Laptop with at least 64 GB RAM under 300 USD | not tested | done | 100% | 100% | yes | none |
| 12 | بدي هدية حلوة | not tested | needs_clarification | 100% | 100% | yes | none |

## What the user saw

**1. بدي لابتوب للدراسة، رام 16 جيجا على الأقل، تحت 1000 دولار**

- Lumio WorkPad 15 هو الأعلى ترتيباً حسب السعر ومطابقة الطلب والتوفر وحداثة السعر.
- هو الأرخص بين النتائج، بسعر 729.03 USD.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Warning: search_live_api could not be used: Offline run

**2. Gaming laptop with at least 32 GB RAM and 1 TB storage, up to 1400 USD**

- Orion Strike G15 ranks best on price, match with your request, availability and freshness.
- It is the cheapest result, at 1,273.20 USD.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Warning: search_live_api could not be used: Offline run

**3. Wireless over-ear headphones with noise cancelling, under 150 JOD** (The only match is out of stock. It must say so.)

- Lumio Travel ANC ranks best on price, match with your request, availability and freshness.
- It is the cheapest result, at 92.86 JOD.
- Caution: The price is old. Check it before buying.
- Caution: It is out of stock.
- Caution: This is sample data, not a real shop offer.
- Warning: search_live_api could not be used: Offline run

**4. سماعات لاسلكية مع عزل ضوضاء بأقل من 800 ريال**

- Sonora Buds Pro هو الأعلى ترتيباً حسب السعر ومطابقة الطلب والتوفر وحداثة السعر.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: المصدر لا يذكر إن كان المنتج متوفراً.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Warning: search_live_api could not be used: Offline run

**5. شاشة 27 بوصة بميزانية أقصاها 1500 ريال سعودي** (Another 27 inch monitor is just over the budget.)

- Vista View 27 QHD هو الأعلى ترتيباً حسب السعر ومطابقة الطلب والتوفر وحداثة السعر.
- هو الأرخص بين النتائج، بسعر 1,068.99 SAR.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Warning: search_live_api could not be used: Offline run

**6. Monitor with a refresh rate of at least 144 Hz, max 500 dollars**

- Vista View 27 QHD ranks best on price, match with your request, availability and freshness.
- It is the cheapest result, at 285.06 USD.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Warning: search_live_api could not be used: Offline run

**7. موبايل بطاريته 5000 ملي أمبير أو أكثر وميزانيتي لحد 300 دينار**

- Lumio Lumi A5 هو الأعلى ترتيباً حسب السعر ومطابقة الطلب والتوفر وحداثة السعر.
- هو الأرخص بين النتائج، بسعر 221.31 JOD.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Warning: search_live_api could not be used: Offline run

**8. Phone with at least 12 GB RAM, between 500 and 800 USD**

- Orion Pulse X ranks best on price, match with your request, availability and freshness.
- It is the cheapest result, at 657.50 USD.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Warning: search_live_api could not be used: Offline run

**9. Tablet that supports a stylus, under 2500 AED**

- Zentek Slate 11 ranks best on price, match with your request, availability and freshness.
- It is the cheapest result, at 2,196.82 AED.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Warning: search_live_api could not be used: Offline run

**10. بدي تابلت بحدود 900** (Ambiguous budget: no currency. It must warn that dollars were assumed.)

- Lumio Tab 10 هو الأعلى ترتيباً بين المنتجات التي لها سعر ولم تنفد.
- Caution: السعر قديم. تأكد منه قبل الشراء.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Warning: search_live_api could not be used: Offline run
- Warning: No currency was given, so the budget was assumed to be in USD.

**11. Laptop with at least 64 GB RAM under 300 USD** (No match. It must not recommend anything.)

- Warning: No product fits the request.
- Warning: search_live_api could not be used: Offline run

**12. بدي هدية حلوة** (Ambiguous request. It must ask for more detail.)

- Warning: Please say which product you want.
