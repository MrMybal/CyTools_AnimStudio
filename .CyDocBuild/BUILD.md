# Build the AnimStudio manual

Node.js 22+ is required only for generation. The reader needs no Node.js or server.
From this directory, run `npm ci`, `npm run build`, then `npm run check`.
Both build and check write `../Documentation/`. Edit `manual/en` first, translate
all pages in `manual/fr`, and keep page IDs and explicit anchors identical.

The exact CyDoc 0.2.0 package is vendored in `vendor/cydoc-0.2.0.tgz` from the
official [CyDoc](https://github.com/MrMybal/CyDoc) source revision
`3d6b2f555d91b30439aafadb7a2377eb0481263e`. Do not substitute an npm namesake.
The package and lockfile pin the documentation toolchain. See its `ai/` guides.

Keep build notes in the ignored `internal/` directory. Ship the complete generated
`Documentation/` tree. Do not edit generated scripts or put source trees in assets.
Open `Documentation/Documentation.html` through a file URL to check navigation,
search, images, English/French, keyboard controls and a narrow window.
