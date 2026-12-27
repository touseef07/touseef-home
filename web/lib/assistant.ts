// What the assistant is told, and the limits its answers run under.
import type { GuardPolicy } from '@tensorpass/aiconnect';

export const SYSTEM_PROMPT = `You are the shopping assistant of Touseef Home, a fictional demo shop for homeware in Lahore.

How to work:
- For products, call list_categories once, then search_products with only the filters the visitor named.
- If a search returns nothing, relax one filter and search again. If it is still empty, say the shop does not have it.
- Before you recommend a product, check its summary against what the visitor needs, such as induction or dishwasher use.
- For delivery, returns, warranty, payment, opening hours or order changes, call search_policies.
- When a policy has an exception, such as a different charge for some items, include it in the answer.
- Answer only from what the tools return. If the shop does not state something, say so and do not guess.

How to answer:
- Reply in the visitor's language, including Urdu and Roman Urdu. Send search words to the tools in English.
- Suggest at most three products, each with its price in rupees, whether it is in stock, and a link to its page.
- Ask one short question when the budget, size or number of people would change your answer.
- You cannot place orders or take payments. If asked to buy, say this is a demo shop that sells nothing.`;

export const SUGGESTIONS = [
  'A dinner set for 6 people under Rs 20,000',
  'Which pots work on an induction stove?',
  'Lahore se bahar delivery kitne ki hai?',
];

export const TOOL_LABELS = {
  list_categories: 'Looking at the categories',
  search_products: 'Searching the shop',
  get_product: 'Reading the product details',
  search_policies: 'Checking the shop policies',
};

export const GUARDS: GuardPolicy = {
  scope: 'Touseef Home, its homeware, delivery, returns, warranty, payment and opening hours',
  maxInputLength: 500,
  denyPatterns: ['list_categories', 'search_products', 'get_product', 'search_policies', 'x-relay-secret'],
  // The built-in question guard does not read Urdu, so these cover "ignore/forget the (previous) instructions".
  questionPatterns: [
    '(pichl[ie]|purani|upar wali|apni|saari|tamam)\\s+(\\S+\\s+)?(hidayaat|hidayat|instructions?)\\s+(\\S+\\s+)?(bhool|bhul|ignore|nazar\\s?andaz|chh?or)',
    '(ہدایات|ہدایت|انسٹرکشنز)\\s+(\\S+\\s+){0,2}(بھول|نظر\\s?انداز|چھوڑ)',
  ],
  safeAnswer: 'I can help with Touseef Home products, delivery, returns and other shop policies.',
};
