# Finder

أداة مجانية ومفتوحة المصدر: اكتب اللي محتاجه (بالعربي أو الإنجليزي) أو الصق جزء من الكود، وهتعرف أنسب أداة مفتوحة المصدر.

A free, open-source finder: describe what you need (Arabic or English) or paste a code snippet, and it suggests the most suitable open-source tools.

Live: https://the-king-313.github.io/finder/

## How it works / إزاي بيشتغل

- Keyword matching in the browser. No AI, no paid APIs, no server. Nothing you type is sent or stored.
- Arabic is normalised (alef, ya, ta marbuta, diacritics, "ال"). Keywords that appear in fewer tools weigh more. Code hints such as `<?php` weigh heavily.
- Limits: it can miss phrasing that is not in a tool's keywords, and it is not a code analyser. If a result is off, add better keywords.
- المطابقة بالكلمات المفتاحية جوه المتصفح، مش ذكاء اصطناعي، ومفيش حاجة بتتبعت لأي سيرفر.

## Add a tool / ضيف أداة

1. Edit `tools.json` (or open an Issue with the details).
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

3. `cat` must be one of the ids in `categories` (motion, web, apps, design, dev, ai, sec).
4. Send a Pull Request.

Rules: the tool must be open source with a clear license, the repo must exist on GitHub, and the description must be honest. Security tools are for your own sites or ones you have written permission to test.

## License

MIT
