// All the dashboard's own words, in both languages. The warnings and product names come
// from the backend and are shown as they are.

export type Lang = "ar" | "en";

const en = {
  title: "Product research",
  search: "Search",
  ask: "What are you looking for?",
  otherLang: "العربية",
  placeholder: "e.g. laptop for study, 16 GB RAM, under 1000 dollars",
  searching: "Searching…",
  searchingHint: "The agent is planning, searching both sources and comparing. Usually a few seconds.",
  examples: "Try one of these",
  history: "History",
  historyFilter: "Filter history",
  historyEmpty: "No searches yet.",
  historyNoMatch: "No search matches.",
  noResults: "No results",
  understood: "What the agent understood",
  anyCategory: "Category",
  budget: "Budget",
  noBudget: "not given",
  keywords: "Keywords",
  noCurrency: "currency not given",
  recommendation: "Recommendation",
  before: "Check before buying",
  byLlm: "Explanation written by AI and checked against the data",
  byTemplate: "Explanation written from a template, without AI",
  warnings: "Notes",
  comparison: "Comparison",
  allSources: "All sources",
  inStockOnly: "In stock only",
  freshOnly: "Hide old prices",
  maxPrice: "Max price",
  shown: (shown: number, total: number) => `${shown} of ${total} shown`,
  noneShown: "No result passes these filters.",
  clear: "Clear filters",
  product: "Product",
  price: "Price",
  stock: "Stock",
  source: "Source",
  score: "Score",
  details: "Details",
  close: "Close",
  unknown: "Unknown",
  in_stock: "In stock",
  out_of_stock: "Out of stock",
  stale: "Old price",
  conflict: "Prices differ",
  missing: "Missing data",
  whyRank: "Why this rank",
  specs: "Specs",
  notGiven: "The source did not give",
  otherOffers: "Other offers for the same product",
  retrieved: "Retrieved",
  priceUpdated: "Price updated",
  original: "Original price",
  openSource: "Open source page",
  excluded: "Outside the budget",
  rates: (date: string) => `Converted with fixed rates from ${date}.`,
  trace: "What the agent did",
  steps: "steps",
  usage: "Model usage",
  cost: "Estimated cost on the paid tier",
  seed: "Demo catalog",
  dummyjson: "DummyJSON (live API)",
  parts: { price: "Price", match: "Match", availability: "Availability", freshness: "Freshness" },
  status: { done: "Done", failed: "Failed", needs_clarification: "Needs more detail" },
  clarify: "The request is not clear enough. Name a product, and a budget if you have one.",
  failed: "The search could not finish. The notes below say why.",
  noMatch: "Nothing matched. Try a higher budget or fewer specs.",
  noKey: "The backend has no LLM key. Set LLM_API_KEY in .env and restart it.",
  accessKey: "Access key",
  accessKeySave: "Unlock",
};

// \u2066 and \u2069 around a date keep it left to right inside Arabic text.
const ar: typeof en = {
  title: "باحث المنتجات",
  search: "بحث",
  ask: "عن ماذا تبحث؟",
  otherLang: "English",
  placeholder: "مثال: لابتوب للدراسة، رام 16 جيجا، تحت 1000 دولار",
  searching: "جارٍ البحث…",
  searchingHint: "الوكيل يخطط ويبحث في المصدرين ويقارن. عادةً بضع ثوانٍ.",
  examples: "جرّب أحد هذه الطلبات",
  history: "السجل",
  historyFilter: "تصفية السجل",
  historyEmpty: "لا توجد عمليات بحث بعد.",
  historyNoMatch: "لا يوجد بحث مطابق.",
  noResults: "لا توجد نتائج",
  understood: "ما فهمه الوكيل",
  anyCategory: "الفئة",
  budget: "الميزانية",
  noBudget: "غير محددة",
  keywords: "كلمات البحث",
  noCurrency: "العملة غير محددة",
  recommendation: "التوصية",
  before: "تأكد قبل الشراء",
  byLlm: "الشرح كتبه الذكاء الاصطناعي وتم فحصه مقابل البيانات",
  byTemplate: "الشرح من قالب جاهز، بدون ذكاء اصطناعي",
  warnings: "ملاحظات",
  comparison: "المقارنة",
  allSources: "كل المصادر",
  inStockOnly: "المتوفر فقط",
  freshOnly: "إخفاء الأسعار القديمة",
  maxPrice: "أعلى سعر",
  shown: (shown: number, total: number) => `المعروض ${shown} من ${total}`,
  noneShown: "لا توجد نتيجة تطابق هذه الفلاتر.",
  clear: "مسح الفلاتر",
  product: "المنتج",
  price: "السعر",
  stock: "التوفر",
  source: "المصدر",
  score: "الدرجة",
  details: "التفاصيل",
  close: "إغلاق",
  unknown: "غير معروف",
  in_stock: "متوفر",
  out_of_stock: "غير متوفر",
  stale: "سعر قديم",
  conflict: "أسعار مختلفة",
  missing: "بيانات ناقصة",
  whyRank: "سبب هذا الترتيب",
  specs: "المواصفات",
  notGiven: "لم يذكره المصدر",
  otherOffers: "عروض أخرى لنفس المنتج",
  retrieved: "وقت الجلب",
  priceUpdated: "تحديث السعر",
  original: "السعر الأصلي",
  openSource: "افتح صفحة المصدر",
  excluded: "خارج الميزانية",
  rates: (date: string) => `تم التحويل بأسعار صرف ثابتة بتاريخ \u2066${date}\u2069.`,
  trace: "ماذا فعل الوكيل",
  steps: "خطوات",
  usage: "استخدام النموذج",
  cost: "التكلفة التقديرية على الخطة المدفوعة",
  seed: "كتالوج تجريبي",
  dummyjson: "DummyJSON (API حي)",
  parts: { price: "السعر", match: "المطابقة", availability: "التوفر", freshness: "حداثة السعر" },
  status: { done: "اكتمل", failed: "فشل", needs_clarification: "يحتاج توضيحاً" },
  clarify: "الطلب غير واضح. اذكر المنتج، والميزانية إن وُجدت.",
  failed: "لم يكتمل البحث. السبب في الملاحظات أدناه.",
  noMatch: "لا توجد نتائج مطابقة. جرّب ميزانية أعلى أو مواصفات أقل.",
  noKey: "لا يوجد مفتاح LLM في الـ backend. ضع LLM_API_KEY في ملف .env ثم أعد تشغيله.",
  accessKey: "مفتاح الدخول",
  accessKeySave: "دخول",
};

export type Strings = typeof en;
export const STRINGS: Record<Lang, Strings> = { en, ar };

export const EXAMPLES = [
  "بدي لابتوب للدراسة، رام 16 جيجا، تحت 1000 دولار",
  "Noise cancelling headphones under 150 JOD",
  "شاشة 27 بوصة بميزانية 1500 ريال",
];

/** 1199.5 -> "1,199.50". Always Latin digits, so they match the text of the recommendation. */
export function money(amount: number | null, currency: string | null, unknown: string) {
  if (amount === null) return unknown;
  const number = amount.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return `${number} ${currency ?? ""}`.trim();
}

export function day(iso: string | null, unknown: string) {
  return iso ? new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : unknown;
}

export function moment(iso: string) {
  return new Date(iso).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

const UNITS: Record<string, string> = {
  gb: "GB", in: "inch", kg: "kg", h: "hours", hz: "Hz", mah: "mAh", mp: "MP",
};

/** "screen_in" -> ["screen", "inch"]. A name without a known unit gives an empty unit. */
function splitUnit(name: string) {
  const words = name.split("_");
  const unit = UNITS[words[words.length - 1]] ?? "";
  if (unit) words.pop();
  const label = words.map((w) => (["ram", "anc", "cpu", "gpu"].includes(w) ? w.toUpperCase() : w)).join(" ");
  return [label, unit];
}

/** "ram_gb" -> "RAM" */
export function specName(name: string) {
  return splitUnit(name)[0];
}

/** "ram_gb_min": 16 -> "RAM ≥ 16 GB" */
export function specLabel(name: string, value: string | number | boolean) {
  const [label, unit] = splitUnit(name.replace(/_(min|max)$/, ""));
  if (value === true) return label;
  if (value === false) return `no ${label}`;
  const sign = name.endsWith("_min") ? " ≥" : name.endsWith("_max") ? " ≤" : ":";
  return `${label}${sign} ${value} ${unit}`.trim();
}
