# Showrunner

https://theshowrunner.dev/ introduces the Rust narrative engine. The catalog
at /shows/ links to four fictional productions. The local scene swap illustrates
a knowledge prerequisite without invoking the compiler. Testing in Production
has the office photograph and the public landing-page cut of The Party.
Keep editorial sources in the production repository.

## Site structure

Edit shows.json for show order, stage, studio, description and forge project.
Add a corresponding templates/covers/SLUG.svg for each new show. Only include
public projects. The default template is templates/show.html. The optional
feature field selects a custom detail template such as pilot.html. The old
/series/ address redirects to /shows/testing-in-production/.

Run make render after changing the templates or collection. Python generates
public/index.html and public/shows/ for preview. Do not edit those outputs.
Pages renders a fresh catalog into its staging directory on every build.

## Local preview

Use Python 3, Make and Caddy 2, or enter nix develop. tools/caddy finds Caddy on PATH or builds
the pinned package with Nix. No JavaScript build step is required.

    make font CARTRIDGE=../fonts/Cartridge.zip
    make preview

Open http://localhost:8080/ or try /?theme=light and /?theme=dark.
The catalog is at http://localhost:8080/shows/.
A query parameter overrides the saved selection for this visit. The button
saves the preference and removes that override. Dark is the initial theme.
Override PORT or FLOOR_UPSTREAM in make if necessary.

The optional font step needs Python 3 and the owner's licensed SimpleBits
Cartridge.zip or Cartridge-Bold.woff2. It installs just Bold into
public/fonts/Cartridge-Bold.woff2. That directory and font files are ignored.
Never force-add them to Git or include them in a public source distribution.
See Hosting below for production provisioning. Without the file, local previews
use selectable text in a bold system font.

## The Cutting Floor

The homepage and series page work directly at localhost, 127.0.0.1 and [::1].
Only forge links on numeric hosts redirect to localhost for a consistent sign-in origin.
The loopback preview proxies /cutting-floor and /cutting-floor/* intact to
127.0.0.1:3070. The server must have base_path set to /cutting-floor and
public_url set to http://localhost:8080/cutting-floor for this preview.
Keep the proxy and app on different ports. When the upstream is stopped
only the forge routes return a gateway error. No bundled browser demo is served.

To start a fresh isolated instance in a second terminal, use the sibling
application checkout. Run these commands from this site directory. Skip
initialization if a configured server is already running.

    make -C ../the-cutting-floor build
    mkdir -p .local
    sed -e 's@^public_url = .*@public_url = "http://localhost:8080/cutting-floor"@' \
        -e 's@^bind = .*@bind = "127.0.0.1:3070"@' \
        -e 's@^storage = .*@storage = ".local/forge"@' \
        -e 's@^execution = .*@execution = false@' \
        ../the-cutting-floor/demo.toml > .local/forge.toml
    ../the-cutting-floor/target/debug/cutting-floor -c .local/forge.toml demo
    ../the-cutting-floor/target/debug/cutting-floor -c .local/forge.toml serve

On later runs only the last command is needed. The local database, fixture
Git histories and production archives are outside the static document root.

## Checks

Install Python Playwright in a virtual environment. Use an existing Chromium
on PATH, set CHROMIUM to its executable or run playwright install chromium.
The tests run a temporary Caddy listener, independent of make preview.

    python3 -m venv .venv
    .venv/bin/pip install playwright
    make check PYTHON=.venv/bin/python

For the integration check, start the isolated Moist instance above first.

    CHECK_FLOOR=1 make check PYTHON=.venv/bin/python

Screenshots are saved to .local/screenshots. Test widths are 360, 768 and
1440 pixels. The integration check uses the real issue discussion, stylesheet
and scoped sign-in cookie.

## Hosting

GitHub Pages serves https://theshowrunner.dev/ from the artifact built on
pushes to main. Configure Pages to use GitHub Actions, set the custom domain
to theshowrunner.dev and enable HTTPS after certificate issuance. The Caddyfile
is only for local previews. Pond serves https://cutting-floor.theshowrunner.dev/
separately. The workflow sets FORGE_URL for the production links. Testing in Production uses
moist/showrunner on the forge and links directly to its founding issue.

Provision the licensed webfont from a trusted machine with GitHub CLI.

    base64 -w0 public/fonts/Cartridge-Bold.woff2 | gh secret set CARTRIDGE_BOLD_BASE64

Only the webfont served to visitors is included in the deployment artifact.
Keep font sources, local fixtures, editorial drafts and databases out of Git.
