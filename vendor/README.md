# vendor

`three-tour.min.js` is three.js 0.170.0 (MIT licence, https://threejs.org) bundled with three of its example modules:
CSS3DRenderer, Line2 / LineGeometry / LineMaterial. It exposes them as `window.TOUR3` and is loaded only when the
360° studio page is opened.

To rebuild it: `npm i three@0.170.0 esbuild`, write an entry file that imports the names listed in `window.TOUR3`
and assigns them to `window.TOUR3`, then run
`npx esbuild entry.js --bundle --minify --format=iife --outfile=three-tour.min.js --legal-comments=none`.
