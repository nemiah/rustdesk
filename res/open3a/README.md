# open3A branding for RustDesk

`rebrand.py` converts a plain RustDesk checkout into one of the open3A variants
directly before the build. It is called automatically by the CI
(`flutter-build.yml` step "Rebrand (open3A)").

| Variant | Release tag | Target |
|---|---|---|
| `desk` | `nightly` | Customers: "open3A Desk" — incoming-only, no settings, no permanent password, no address book/account, ID locked |
| `deskmin` | `nightly-deskmin` | Support: "open3A Deskmin" — full RustDesk UI, both directions |

Both variants use `rustdesk.open3a.de` as rendezvous/relay server (pinned via
the `nemiah/hbb_common` submodule).

Local test:

```bash
python3 res/open3a/rebrand.py --variant desk     # or deskmin
git diff   # review
git checkout -- .   # revert
```

`icons/` contains the assets generated from `open3ALogo.svg`
(inkscape) plus `open3a.ico` (ImageMagick) and `open3a.icns`.
The About-page wordmark is `open3AGmbHLogo.svg`.
