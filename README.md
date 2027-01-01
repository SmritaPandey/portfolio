# smrita.me

Smrita Pandey's personal site: ten objects on a shelf, each one something Smrita has built, drawn or written.

It is plain HTML, CSS and a little JavaScript. There is nothing to install.

## Change the words

| What | Where |
| --- | --- |
| Home page, objects, path, resume | `src/content/data/site.json` |
| Essays and the novel | `src/content/data/blog.json` |

In `site.json`, `"draft": true` marks wording Smrita has not checked. Add `?drafts` to a page's address to see those lines highlighted, and delete the flag once a line is right.

## See it

```bash
npm run build     # writes dist/
npm run preview   # http://localhost:5173
```

Vercel builds every branch. Merging into `main` puts it live.

## The cabinet

Each object is a small 3D scene in `art/cabinet/scene.py` (Blender's Python module, `bpy`). It is rendered once from the front and nine times from side to side, and `pack.mjs` turns those pictures into the files in `site/assets/niches`. The browser shows the view that matches the pointer, so no 3D code runs on the page. The colors come from Smrita's drawing `art/art-skater.jpg`.

Fonts: Dela Gothic One and Zen Kaku Gothic New, both under the SIL Open Font License.

## The old site

The version from March 2026 is commit `70bde44`. To look at it again: `git checkout 70bde44`. In Vercel, the deployment from March 20, 2026 can be put back with Instant Rollback.
