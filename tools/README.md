Edit only the pages in the root folder and data/articles.json, then run `python3 tools/build.py`.
The build writes index.html, archive.html, sitemap.xml and every page under el/, fr/, da/ and sv/.
New article: add slug.html in the root, with one `lang-section` and one language button per language (en, el, fr), add its entry at the top of data/articles.json, run the build, commit everything.
