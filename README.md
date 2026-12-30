# joshuaboladuro.com

My personal website, with my CV and blog. See it live at **[joshuaboladuro.com](https://joshuaboladuro.com)**.

[![Home page of joshuaboladuro.com](screenshot.webp)](https://joshuaboladuro.com)

## How it works

The site is plain HTML and CSS with no framework. A short Python script builds the blog, the job lists, the sitemap, the RSS feed and `llms.txt` from a few source files, so each fact is only written once. Vercel publishes it from `main`.

| What | Where |
| --- | --- |
| Home page and CV design | `index.html` |
| The project tour video and its thumbnail | `video/semantic-prompt-analyser-tour.mp4` and `img/tour.webp`, copied from the project's `frontend/public/video` |
| Jobs and certifications on the home page | `data/cv.json` |
| The CV and the Education section | `index.html`, edited by hand. New jobs and certifications can be added to the CV, but nothing already there is changed or removed |
| Facts for search engines and AI assistants | `data/about.md`, published as `llms.txt` |
| Blog posts | `posts/`, one file each, named after its address |
| Open-weight model list | `data/models.json`, shown in the open-weight language models post |
| The swipe-through guide | `site/guide.js`, made from the model list on the page, so it updates with it |
| Blog styles | `blog/blog.css` |
| Font, cookie banner | `site/`. The words on the cookies page are in `data/cookies.html` |
| Photos and covers | `img/`, WebP, 700 to 1500 pixels wide |
| Build script | `build.py` |

## Run it

```bash
python3 build.py
python3 -m http.server
```

Then open `http://localhost:8000`. The script uses only the standard library.

## Making changes

Edit the source files, run `build.py` and commit everything it writes. The build fills the sections between markers such as `<!--jobs-->` in `index.html`, and everything in `blog/` except `blog.css`, so those parts aren't edited by hand.

To update the model list, check each publisher on Hugging Face for new language models, add them to `data/models.json` with an `added` date, take the size and licence from the model card, and change the dates in `posts/open-weight-language-models.html`. Leave out anything that can't be confirmed.

To add a blog post, copy a file in `posts/` and change the lines at the top. `date` is when it first went on LinkedIn, `updated` is when it went on this site and `linkedin` links to the original. `said` is the start of the LinkedIn post in its own words, with ` | ` between paragraphs. It fills the preview at the bottom of the page, which opens the post. Add `shared: no` to leave the picture out of the preview, and `caption` for a line under the cover. Covers are real photos or official logos, with a credit in `caption` if someone else took the photo. Don't use the same event's photo on two posts. `linkedin`, `said` and `caption` are optional. The machine learning books post stays without them.

On the site, say "open-weight models" rather than Hugging Face, because readers kept asking what Hugging Face is. The only exception is its name as a publisher in the model list.

School and college entries have no dates, on purpose. On the home page, Exeter shows First Class Honours with 2023 to 2027. Certifications on the CV have no dates either. The CV wording is Joshua's own. Jobs keep their dates.
