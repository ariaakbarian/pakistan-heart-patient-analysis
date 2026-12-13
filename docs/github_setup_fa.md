# راهنمای انتشار در گیت‌هاب

نام پیشنهادی مخزن: `pakistan-heart-patient-analysis`

توضیح کوتاه پیشنهادی:

> Reproducible data quality audit, preprocessing, and exploratory analysis of a Pakistan cardiac dataset using Python and scikit-learn.

موضوع‌های پیشنهادی:

`python`، `data-analysis`، `exploratory-data-analysis`، `data-quality`،
`healthcare`، `clustering`، `scikit-learn`

## انتشار با Git

در گیت‌هاب یک مخزن خالی با نام بالا بساز. گزینه‌های ساخت خودکار README،
gitignore و License را فعال نکن؛ این فایل‌ها در پروژه آماده‌اند.

در ترمینال همین پوشه اجرا کن:

```bash
git init
git branch -M main
git add .
git status --short
git diff --cached --stat
```

فهرست فایل‌ها را بررسی کن. باید کد، مستندات، تصاویر منتخب و خلاصه‌های تجمیعی
را ببینی. فایل CSV خام، پوشه outputs، محیط مجازی و فایل‌های joblib با
gitignore کنار گذاشته می‌شوند. سپس:

```bash
git commit -m "Organize reproducible cardiac dataset exploration"
git remote add origin https://github.com/YOUR_USERNAME/pakistan-heart-patient-analysis.git
git push -u origin main
```

در دستور remote، عبارت YOUR_USERNAME را با نام کاربری خودت جایگزین کن.

## انتشار از طریق سایت گیت‌هاب

بسته آماده انتشار را از حالت فشرده خارج کن و فایل‌ها و پوشه‌های داخل آن را
در ریشه مخزن بارگذاری کن. خود ZIP را به‌عنوان سورس پروژه بارگذاری نکن.
مطمئن شو فایل‌های `.gitignore`، `.gitattributes` و `.python-version` هم انتخاب
شده‌اند. این بسته فقط فایل‌های مناسب انتشار را دارد؛ فایل‌های محلی داده و
خروجی‌های کامل در آن قرار نگرفته‌اند.

## پس از انتشار

توضیح کوتاه و Topicها را در بخش About مخزن وارد کن. صفحه اصلی باید README،
جدول یافته‌ها و نمودارها را نمایش دهد. مرحله مدل‌سازی در README به‌عنوان کار
آینده مشخص شده و فعلاً نتیجه‌ای برای عملکرد مدل‌ها ادعا نشده است.
