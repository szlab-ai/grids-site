# Grids for Mac and Windows

The [English](https://szlab-ai.github.io/grids-site/en/) and [简体中文](https://szlab-ai.github.io/grids-site/zh/) product pages include help, privacy information and screenshots of Grids. The [Cloudflare site](https://grids.kenpopeye.ccwu.cc/zh/) serves the same content and the notarized Mac installer and the Windows x64 installer. The Mac beta link goes to the public TestFlight group.

## Preview

Edit the static HTML, CSS and screenshots in `public/`. The site has no JavaScript or analytics. Run `python3 scripts/build.py` to check the links, download controls and screenshots. Pushes to main build and publish `dist/` through GitHub Pages. The build adds the project prefix and links to the public installers on Cloudflare.

For a root-level preview, run `python3 scripts/build.py --cloudflare` and then `python3 -m http.server 8080 --bind 127.0.0.1 --directory dist`. The build accepts a local installer via `--dmg PATH` or fetches the current public file, then verifies its SHA-256. Only a verified build may be deployed to the existing Cloudflare project with `cf deploy dist`.

## Releases

Keep the DMG out of Git. For a new direct release, update the download path, checksum, headers and bilingual pages together after notarization and Gatekeeper checks. The Mac App Store control stays disabled until the listing is available. This repository does not deploy Sparkle updates.

The screenshots show public pages on [Weibo](https://weibo.com/gugongweb), [Rednote](https://www.xiaohongshu.com/) and [Threads](https://www.threads.com/@nasa/post/DgqUeutEh_9). Third-party content and marks belong to their respective owners.


## Desktop downloads

For a new release, update the installer path and SHA-256 in `scripts/build.py`, the matching rules in `public/_headers` and the version, size and URL on all three home pages. Keep the English and root pages identical. Update both support pages when the Windows hash changes. Check that the public TestFlight group has an active external build before publishing its link.

The Cloudflare build mirrors the Windows x64 installer from the existing Windows update service and verifies its SHA-256. Pass `--windows /path/to/installer.exe` for a local release copy. The Mac DMG and ZIP checks still apply. GitHub Pages links directly to the mirrored files. Keep installers out of Git.
