# Finder

**اكتب اللي محتاجه بالعربي، واعرف أنسب أداة مفتوحة المصدر ومجانية.**
Describe what you need in Arabic or English (or paste a code snippet) and get the most suitable open-source tool.

Live: https://the-king-313.github.io/finder/
Full catalogue on one page: https://the-king-313.github.io/finder/catalog.html (2,700+ tools)

<img width="600" height="900" alt="Finder search demo" src="https://github.com/user-attachments/assets/75f61877-c4e5-45a7-9d93-b391caddce47" />

Free, open source, no sign-up, no ads. Search runs in your browser. Optional "useful" votes are stored anonymously (a random browser id, no name or email) in Supabase.

---

## ليه Finder؟

المشكلة: بتدوّر على أداة تعمل حاجة معينة، تقعد ساعات بين فيديوهات ومواقع، وفي الآخر تلاقيها باشتراك شهري — والبديل المفتوح موجود بس مدفون.

Finder بياخد احتياجك بلغة عادية (عربي أو إنجليزي) أو جزء كود، ويرشحلك أدوات مفتوحة المصدر من قائمة مراجعة، كل أداة برابط الريبو بتاعها.

## How it works

- **Keyword matching in the browser.** No AI, no paid APIs, no server. Nothing you type is sent or stored.
- **Arabic normalisation:** alef, ya, ta marbuta, diacritics and the definite article «ال» are normalised before matching.
- **Weights:** a keyword that appears in fewer tools counts more; code hints such as `<?php` weigh heavily.
- **Data:** the whole catalogue is one file, [`tools.json`](tools.json), in 8 categories: motion, web, apps, design, dev, ai, sec, docs.

## Limits

- It is **not** an AI and **not** a code analyser. It can miss phrasing that is not in a tool's keywords; adding better keywords fixes that.
- The catalogue grows two ways: a daily GitHub Action adds popular GitHub repos that pass automatic checks (licence, stars, recent activity), and other entries are added by hand. A missing tool is a missing entry, not a judgement.
- Security tools are for your own sites, or ones you have written permission to test.

## Who Finder is for / لمين Finder؟

لو بتدوّر على أدوات مجانية، برامج مجانية، أو أدوات مفتوحة المصدر: بدائل مجانية وبرامج بديلة للبرامج المدفوعة، أدوات تصميم، أدوات مونتاج وأدوات فيديو، أدوات ذكاء اصطناعي، أدوات للمطورين وأدوات للمصممين، مواقع مفيدة وأدوات عربية بدون تسجيل. Finder بيرشحلك أنسب واحدة.

Looking for free tools or free open source tools? Finder lists open source alternatives and free alternatives to paid software: free design tools, free video editing tools, free AI tools, developer tools and more no-signup tools, in one Arabic tools directory.

## Add a tool / ضيف أداة

1. Edit [`tools.json`](tools.json) (or open an Issue with the details).
2. Add an object to `tools`:

```json
{
  "name": "Tool name",
  "repo": "owner/repo",
  "cat": "web",
  "desc": "وصف في سطر واحد بالعربي",
  "kw": ["keyword", "كلمة", "كلمة2"]
}
```

3. `cat` must be one of the ids in `categories` (motion, web, apps, design, dev, ai, sec, docs).
4. Send a Pull Request.

Rules: the tool must be open source with a clear license, the repo must exist on GitHub, and the description must be honest.

## Run it locally

No build step. Serve the folder and open `index.html`:

```bash
python3 -m http.server 8000
```

## Contributing

Issues and pull requests are welcome — new tools, better Arabic keywords, or a phrasing that gave a wrong result. If a result is off, say what you typed and what you expected.

## License
MIT
