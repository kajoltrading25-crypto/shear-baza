# শেয়ার বাজার — ধাপে ধাপে সেটআপ

এই ফোল্ডারে সাইটের সব ফাইল আছে:
- `index.html` — ওয়েবসাইট
- `data/market.json` — বাজারের ডেটা (স্বয়ংক্রিয়ভাবে আপডেট হবে)
- `scripts/fetch_dse.py` — DSE থেকে ডেটা আনার কোড
- `.github/workflows/update-data.yml` — প্রতি ৩০ মিনিটে ডেটা আপডেটের সময়সূচি

## ধাপ ১: GitHub-এ একটি রিপোজিটরি বানান
1. github.com-এ একাউন্ট খুলুন (ফ্রি)।
2. New repository-তে ক্লিক করুন, নাম দিন `bullr-site`, Public রাখুন।
3. এই ফোল্ডারের সব ফাইল আপলোড করুন (Add file → Upload files)। `.github` ফোল্ডারটিও সহ আপলোড করতে ভুলবেন না।
4. Actions ট্যাবে গিয়ে "I understand, enable" চাপুন।
5. Actions → Update DSE data → Run workflow চাপুন। সবুজ টিক এলে ডেটা আপডেট হয়েছে।

## ধাপ ২: ওয়েবসাইট অনলাইনে আনুন (Cloudflare Pages, ফ্রি)
1. dash.cloudflare.com-এ একাউন্ট খুলুন।
2. Workers & Pages → Create → Pages → Connect to Git, আপনার `bullr-site` রিপো বেছে নিন।
3. Build command খালি রাখুন। Build output directory-তে `/` লিখুন। Save and Deploy।
4. একটি `*.pages.dev` ঠিকানা পাবেন। সাইট ওখানে চলছে কিনা দেখুন।

## ধাপ ৩: bullr.si ডোমেইন যুক্ত করুন
1. Cloudflare Pages প্রজেক্টে Custom domains → bullr.si যোগ করুন।
2. যেখানে ডোমেইন কিনেছেন (registrar), সেখানে nameserver পরিবর্তনের নির্দেশ Cloudflare দেখাবে, সেটি অনুসরণ করুন। বা Cloudflare-এ ডোমেইন যোগ করে DNS সেটআপ করুন। কয়েক ঘণ্টা সময় লাগতে পারে।

## গুরুত্বপূর্ণ জিনিস
- এই ডেটা `bdshare` নামের অনানুষ্ঠানিক লাইব্রেরি থেকে আসে। DSE-র ওয়েবসাইট বদলালে এটি কাজ করা বন্ধ করতে পারে। তখন `scripts/fetch_dse.py` ঠিক করতে হবে।
- আমি এই কোডটি সরাসরি DSE-র লাইভ ডেটা দিয়ে পরীক্ষা করতে পারিনি। প্রথম রান করার পর Actions-এর লগ দেখে কোনো সমস্যা থাকলে আমাকে লগটি পাঠাবেন, আমি ঠিক করে দেব।
- `market.json`-এ `"status": "sample"` থাকলে বুঝবেন আসল ডেটা এখনও আসেনি।
- বাণিজ্যিকভাবে চালাতে চাইলে বিএসইসি-র নিয়ম ও ডেটা লাইসেন্স নিয়ে আইনজীবীর পরামর্শ নিন।
