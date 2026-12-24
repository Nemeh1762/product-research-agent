# Evaluation (live run)

2026-12-23, 12 queries (6 Arabic, 6 English), prompts `intent-v2/agent-v2/explain-v1`.
How each number is measured is explained at the top of `backend/scripts/evaluate.py`.

| Measure | Result |
| --- | --- |
| Intent fields correct | 98% |
| Expected status | 100% |
| Retrieval precision | 100% |
| Retrieval recall | 100% |
| Recommendation relevant | 100% |
| Explanations written by the LLM | 10 of 10 |
| Average time | 9.7 s |
| Average tokens | 1934 |
| Estimated cost of all queries, on the paid tier | $0.0143 |

## Each query

| # | Query | Wrong fields | Status | Precision | Recall | Relevant | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | بدي لابتوب للدراسة، رام 16 جيجا على الأقل، تحت 1000 دولار | none | done | 100% | 100% | yes | الأنسب لطلبك: Lumio WorkPad 15، 729.03 USD |
| 2 | Gaming laptop with at least 32 GB RAM and 1 TB storage, up to 1400 USD | none | done | 100% | 100% | yes | Best match: Orion Strike G15, 1,273.20 USD |
| 3 | Wireless over-ear headphones with noise cancelling, under 150 JOD | none | done | 100% | 100% | yes | Best match: Lumio Travel ANC, 92.86 JOD |
| 4 | سماعات لاسلكية مع عزل ضوضاء بأقل من 800 ريال | none | done | 100% | 100% | yes | الأنسب لطلبك: Sonora Buds Pro، 714.27 SAR |
| 5 | شاشة 27 بوصة بميزانية أقصاها 1500 ريال سعودي | specs | done | 100% | 100% | yes | الأنسب لطلبك: Vista View 27 QHD، 1,068.99 SAR |
| 6 | Monitor with a refresh rate of at least 144 Hz, max 500 dollars | none | done | 100% | 100% | yes | Best match: Vista View 27 QHD, 285.06 USD |
| 7 | موبايل بطاريته 5000 ملي أمبير أو أكثر وميزانيتي لحد 300 دينار | none | done | 100% | 100% | yes | الأنسب لطلبك: Lumio Lumi A5، 221.31 JOD |
| 8 | Phone with at least 12 GB RAM, between 500 and 800 USD | none | done | 100% | 100% | yes | Best match: Orion Pulse X, 657.50 USD |
| 9 | Tablet that supports a stylus, under 2500 AED | none | done | 100% | 100% | yes | Best match: Zentek Slate 11, 2,196.82 AED |
| 10 | بدي تابلت بحدود 900 | none | done | 100% | 100% | yes | الأنسب لطلبك: Lumio Tab 10، 237.68 USD |
| 11 | Laptop with at least 64 GB RAM under 300 USD | none | done | 100% | 100% | yes | none |
| 12 | بدي هدية حلوة | none | needs_clarification | 100% | 100% | yes | none |

## What the user saw

**1. بدي لابتوب للدراسة، رام 16 جيجا على الأقل، تحت 1000 دولار**

- Lumio WorkPad 15 يناسب طلبك لتوفير ذاكرة وصول عشوائي بسعة 16 جيجابايت.
- Lumio WorkPad 15 يأتي بسعر أرخص يبلغ 729.03 دولار بالمقارنة مع Zentek AirBook 14 الذي يبلغ سعره 847.76 دولار.
- Lumio WorkPad 15 يوفر شاشة أكبر بحجم 15.6 بوصة بينما Zentek AirBook 14 يأتي بشاشة بحجم 14 بوصة.
- Caution: لم يؤكدها المصدر: study.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Explanation quality, 1 to 5, rated by a person: ___

**2. Gaming laptop with at least 32 GB RAM and 1 TB storage, up to 1400 USD**

- Orion Strike G15 fits your gaming needs with 32 GB of RAM and 1024 GB of storage, staying under your 1400.0 USD budget at 1273.2 USD.
- Orion Strike G15 provides specified RAM and storage capacities, whereas Lenovo Yoga 920 and Huawei Matebook X Pro have unconfirmed specs.
- Caution: Other stores list a different price for this product.
- Caution: Not confirmed by the source: gaming.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: ___

**3. Wireless over-ear headphones with noise cancelling, under 150 JOD** (The only match is out of stock. It must say so.)

- Product Lumio Travel ANC is an over-ear wireless headphone with active noise cancellation and a price of 92.86 JOD, which fits your budget under 150.0 JOD.
- Product Lumio Travel ANC also features a battery life of 40 hours.
- Caution: The price is old. Check it before buying.
- Caution: It is out of stock.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: ___

**4. سماعات لاسلكية مع عزل ضوضاء بأقل من 800 ريال**

- Sonora Buds Pro يناسب طلبك لأنه يدعم تقنية إلغاء الضوضاء النشطة والاتصال اللاسلكي ضمن ميزانيتك بسعر 714.27 ريال سعودي.
- Sonora Buds Pro يوفر بطارية تعمل لمدة 8 ساعات، بينما Lumio Travel ANC يوفر بطارية تعمل لمدة 40 ساعات ويبلغ سعره 491.14 ريال سعودي.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: المصدر لا يذكر إن كان المنتج متوفراً.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Explanation quality, 1 to 5, rated by a person: ___

**5. شاشة 27 بوصة بميزانية أقصاها 1500 ريال سعودي** (Another 27 inch monitor is just over the budget.)

- المنتج Vista View 27 QHD يناسب طلبك لأنه شاشة بحجم 27 بوصة وسعره 1068.99 ريال.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: لم يؤكدها المصدر: بوصة.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Explanation quality, 1 to 5, rated by a person: ___

**6. Monitor with a refresh rate of at least 144 Hz, max 500 dollars**

- Vista View 27 QHD fits your request with a refresh rate of 144 Hz and a price of 285.06 USD under your budget of 500.0 USD.
- Vista View 27 QHD is more affordable than Orion Arena 27, which costs 415.36 USD.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: ___

**7. موبايل بطاريته 5000 ملي أمبير أو أكثر وميزانيتي لحد 300 دينار**

- يوفر المنتج Lumio Lumi A5 بطارية بسعة 5000 ملي أمبير التي تتوافق مع طلبك.
- يأتي المنتج Lumio Lumi A5 بسعر 221.31 دينار بينما يبلغ سعر المنتج Lumio Lumi A7 مبلغ 278.48 دينار.
- Caution: متاجر أخرى تعرض سعراً مختلفاً لنفس المنتج.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Explanation quality, 1 to 5, rated by a person: ___

**8. Phone with at least 12 GB RAM, between 500 and 800 USD**

- Orion Pulse X fits your request with 12 GB RAM and a price of 657.5 USD.
- Orion Pulse X has 12 GB RAM while the RAM of Samsung Galaxy S10 is unconfirmed.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: ___

**9. Tablet that supports a stylus, under 2500 AED**

- Product Zentek Slate 11 matches your request because it has a stylus, an 11 screen in, and 128 storage gb.
- Product Zentek Slate 11 confirms the stylus spec, unlike product Samsung Galaxy Tab White, product iPad Mini 2021 Starlight, and product Samsung Galaxy Tab S8 Plus Grey where it is unconfirmed.
- Caution: Other stores list a different price for this product.
- Caution: This is sample data, not a real shop offer.
- Explanation quality, 1 to 5, rated by a person: ___

**10. بدي تابلت بحدود 900** (Ambiguous budget: no currency. It must warn that dollars were assumed.)

- المنتج Lumio Tab 10 يأتي بسعة تخزين 64 جيجابايت وشاشة حجمها 10.1 بوصة، وهو ما يناسب ميزانيتك التي تحددها بحد أقصى 900.0 دولار.
- المنتج Lumio Tab 10 يوفر سعة تخزين أكبر من المنتج Kestrel Kids Tab 8 الذي يحتوي على 32 جيجابايت وشاشة 8 بوصة.
- المنتج Lumio Tab 10 أرخص من المنتج Zentek Slate 11 الذي يبلغ سعره 598.18 دولار ومن المنتج Zentek Slate 13 الذي يبلغ سعره 851.31 دولار.
- Caution: السعر قديم. تأكد منه قبل الشراء.
- Caution: هذه بيانات تجريبية وليست عرضاً من متجر حقيقي.
- Warning: Currency is missing for the budget
- Warning: No currency was given, so the budget was assumed to be in USD.
- Explanation quality, 1 to 5, rated by a person: ___

**11. Laptop with at least 64 GB RAM under 300 USD** (No match. It must not recommend anything.)

- Warning: No product fits the request. 5 possible matches were outside the budget.
- Explanation quality, 1 to 5, rated by a person: ___

**12. بدي هدية حلوة** (Ambiguous request. It must ask for more detail.)

- Warning: The request is too vague and does not specify a product category.
- Explanation quality, 1 to 5, rated by a person: ___
