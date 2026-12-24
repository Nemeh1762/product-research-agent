# Evaluation (live run)

2026-12-24, 12 queries (6 Arabic, 6 English), prompts `intent-v3/agent-v2/explain-v2`.
How each number is measured is explained at the top of `backend/scripts/evaluate.py`.

| Measure | Result |
| --- | --- |
| Intent fields correct | 100% |
| Expected status | 100% |
| Retrieval precision | 100% |
| Retrieval recall | 100% |
| Recommendation relevant | 100% |
| Explanations written by the LLM | 9 of 10 |
| Explanation quality, rated by a person | 4.7 of 5 (9 explanations) |
| Average time | 17.9 s |
| Average tokens | 1927 |
| Estimated cost of all queries, on the paid tier | $0.0138 |

## Each query

| # | Query | Wrong fields | Status | Precision | Recall | Relevant | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | بدي لابتوب للدراسة، رام 16 جيجا على الأقل، تحت 1000 دولار | none | done | 100% | 100% | yes | الأنسب لطلبك: Lumio WorkPad 15، 729.03 USD |
| 2 | Gaming laptop with at least 32 GB RAM and 1 TB storage, up to 1400 USD | none | done | 100% | 100% | yes | Best match: Orion Strike G15, 1,273.20 USD |
| 3 | Wireless over-ear headphones with noise cancelling, under 150 JOD | none | done | 100% | 100% | yes | Best match: Lumio Travel ANC, 92.86 JOD |
| 4 | سماعات لاسلكية مع عزل ضوضاء بأقل من 800 ريال | none | done | 100% | 100% | yes | الأنسب لطلبك: Sonora Buds Pro، 714.27 SAR |
| 5 | شاشة 27 بوصة بميزانية أقصاها 1500 ريال سعودي | none | done | 100% | 100% | yes | الأنسب لطلبك: Vista View 27 QHD، 1,068.99 SAR |
| 6 | Monitor with a refresh rate of at least 144 Hz, max 500 dollars | none | done | 100% | 100% | yes | Best match: Vista View 27 QHD, 285.06 USD |
| 7 | موبايل بطاريته 5000 ملي أمبير أو أكثر وميزانيتي لحد 300 دينار | none | done | 100% | 100% | yes | الأنسب لطلبك: Lumio Lumi A5، 221.31 JOD |
| 8 | Phone with at least 12 GB RAM, between 500 and 800 USD | none | done | 100% | 100% | yes | Best match: Orion Pulse X, 657.50 USD |
| 9 | Tablet that supports a stylus, under 2500 AED | none | done | 100% | 100% | yes | Best match: Zentek Slate 11, 2,196.82 AED |
| 10 | بدي تابلت بحدود 900 | none | done | 100% | 100% | yes | الأنسب لطلبك: Lumio Tab 10، 237.68 USD |
| 11 | Laptop with at least 64 GB RAM under 300 USD | none | done | 100% | 100% | yes | none |
| 12 | بدي هدية حلوة | none | needs_clarification | 100% | 100% | yes | none |

## What the user saw

**1. بدي لابتوب للدراسة، رام 16 جيجا على الأقل، تحت 1000 دولار**

- Lumio WorkPad 15 يناسب طلبك لأنه يوفر ذاكرة وصول عشوائي ram_gb بحجم 16 ومعالج L5 بسعر 729.03 دولار.
- Lumio WorkPad 15 أرخص من Zentek AirBook 14 الذي يبلغ سعره 847.76 دولار.
- Lumio WorkPad 15 يأتي بشاشة أكبر مقاس 15.6 بوصة مقارنة بـ Zentek AirBook 14 الذي يحتوي على شاشة مقاس 14 بوصة.
- Caution: لم يؤكدها المصدر: study.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Explanation quality, 1 to 5, rated by a person: 5

**2. Gaming laptop with at least 32 GB RAM and 1 TB storage, up to 1400 USD**

- Orion Strike G15 has 32 GB of RAM and 1024 GB of storage, fitting your need for a gaming laptop under 1400 USD.
- Orion Strike G15 offers specified RAM and storage details, unlike Lenovo Yoga 920 and Huawei Matebook X Pro where these specifications are unconfirmed.
- Caution: Other stores list a different price for this product.
- Caution: Not confirmed by the source: gaming.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: 5

**3. Wireless over-ear headphones with noise cancelling, under 150 JOD** (The only match is out of stock. It must say so.)

- Lumio Travel ANC fits your request with a price of 92.86 JOD, which is under your 150 JOD budget, and has over-ear type, anc, and wireless features.
- Lumio Travel ANC provides a battery life of 40 h.
- Caution: The price is old. Check it before buying.
- Caution: It is out of stock.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: 5

**4. سماعات لاسلكية مع عزل ضوضاء بأقل من 800 ريال**

- تتميز Sonora Buds Pro بكونها سماعة لاسلكية مع ميزة إلغاء الضوضاء، وهي تناسب طلبك تماماً بسعر 714.27 ريال سعودي.
- تأتي Sonora Buds Pro بعمر بطارية يبلغ 8 ساعة، بينما تقدم Lumio Travel ANC بطارية تدوم 40 ساعة.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: المصدر لا يذكر إن كان المنتج متوفراً.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Explanation quality, 1 to 5, rated by a person: 4. It does not give the price of the product it compares with.

**5. شاشة 27 بوصة بميزانية أقصاها 1500 ريال سعودي** (Another 27 inch monitor is just over the budget.)

- Vista View 27 QHD يناسب طلبك لأنه يتمتع بشاشة حجمها 27 بوصة.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Explanation quality, 1 to 5, rated by a person: 4

**6. Monitor with a refresh rate of at least 144 Hz, max 500 dollars**

- Vista View 27 QHD fits your request with a refresh_hz of 144 Hz.
- Vista View 27 QHD costs 285.06 USD, while Orion Arena 27 is priced at 415.36 USD.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: 5

**7. موبايل بطاريته 5000 ملي أمبير أو أكثر وميزانيتي لحد 300 دينار**

- يحتوي Lumio Lumi A5 على بطارية سعة 5000 ملي أمبير التي طلبتها.
- يأتي Lumio Lumi A5 بذاكرة وصول عشوائي حجمها 6 جيجابايت وسعة تخزين 128 جيجابايت، بينما يقدم Lumio Lumi A7 ذاكرة وصول عشوائي حجمها 8 جيجابايت وسعة تخزين 256 جيجابايت.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Explanation quality, 1 to 5, rated by a person: 5

**8. Phone with at least 12 GB RAM, between 500 and 800 USD**

- Orion Pulse X fits your request with 12 GB of ram and a price of 657.50 USD.
- Compared to Orion Pulse X, Samsung Galaxy S10 has an unconfirmed ram gb.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: 5

**9. Tablet that supports a stylus, under 2500 AED**

- Zentek Slate 11 ranks best on price, match with your request, availability and freshness.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.

**10. بدي تابلت بحدود 900** (Ambiguous budget: no currency. It must warn that dollars were assumed.)

- Lumio Tab 10 يلبي ميزانيتك المحددة بـ 900 USD ويأتي بسعة تخزين 64 GB.
- Lumio Tab 10 يوفر شاشة بحجم 10.1 in بينما Kestrel Kids Tab 8 يأتي بشاشة 8 in.
- Zentek Slate 11 يحتوي على سعة تخزين 128 GB ومقارنة به فإن Lumio Tab 10 يقدم مساحة 64 GB.
- Caution: السعر قديم. تأكد منه قبل الشراء.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Warning: Currency is missing for the budget
- Warning: No currency was given, so the budget was assumed to be in USD.
- Explanation quality, 1 to 5, rated by a person: 4. It should not assume the currency by itself.

**11. Laptop with at least 64 GB RAM under 300 USD** (No match. It must not recommend anything.)

- Warning: No product fits the request. 5 possible matches were outside the budget.

**12. بدي هدية حلوة** (Ambiguous request. It must ask for more detail.)

- Warning: User is asking for a gift without specifying what kind of product.
