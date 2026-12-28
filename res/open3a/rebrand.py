#!/usr/bin/env python3
"""open3A rebrand for RustDesk.

Run on a fresh checkout BEFORE building. Applies the open3A branding and,
for the customer variant, the locked-down hard settings.

Usage: python3 res/open3a/rebrand.py --variant desk|deskmin

Variants:
  desk    "open3A Desk"    - customers: incoming-only, no settings, no
                             permanent password, no address book/account,
                             locked ID (see hbb_common hard settings below)
  deskmin "open3A Deskmin" - support: full RustDesk UI, both directions
"""
import argparse
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[2]

VARIANTS = {
    "desk": {
        "name": "open3A Desk",
        "bundle": "de.open3a.desk",
        # conn-type hard setting: upstream "incoming only" custom client mode
        "hard_settings": [
            ("conn-type", "incoming"),
            ("disable-settings", "Y"),
            ("disable-ab", "Y"),
            ("disable-account", "Y"),
            ("disable-change-id", "Y"),
            ("disable-change-permanent-password", "Y"),
        ],
    },
    "deskmin": {
        "name": "open3A Deskmin",
        "bundle": "de.open3a.deskmin",
        "hard_settings": [],
    },
}


def sub_once(rel_path, old, new, count=1, required=True):
    p = ROOT / rel_path
    s = p.read_text(encoding="utf-8")
    if old not in s:
        if required:
            raise SystemExit(f"rebrand: pattern not found in {rel_path}: {old[:90]!r}")
        return
    p.write_text(s.replace(old, new, count), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=sorted(VARIANTS))
    args = ap.parse_args()
    v = VARIANTS[args.variant]
    name, bundle = v["name"], v["bundle"]

    # ---- 1) rust: app name + hard settings (loaded in every process) ----
    p = ROOT / "src" / "common.rs"
    s = p.read_text(encoding="utf-8")
    if "open3a-branding" not in s:
        anchor = "pub fn load_custom_client() {\n"
        if anchor not in s:
            raise SystemExit("rebrand: load_custom_client anchor not found")
        block = (
            "pub fn load_custom_client() {\n"
            "    // open3a-branding: begin (applied by res/open3a/rebrand.py)\n"
            f'    *config::APP_NAME.write().unwrap() = "{name}".to_owned();\n'
            "    let mut open3a_hard = config::HARD_SETTINGS.write().unwrap();\n"
        )
        for k, val in v["hard_settings"]:
            block += f'    open3a_hard.insert("{k}".to_owned(), "{val}".to_owned());\n'
        block += (
            "    drop(open3a_hard);\n"
            "    // open3a-branding: end\n"
        )
        p.write_text(s.replace(anchor, block, 1), encoding="utf-8")

    # ---- 2) dart: visible name ----
    sub_once(
        "flutter/lib/desktop/widgets/tabbar_widget.dart",
        '"RustDesk",',
        f'"{name}",',
    )
    sub_once(
        "flutter/lib/desktop/pages/desktop_setting_page.dart",
        "translate('About RustDesk')",
        f"translate('About {name}')",
    )

    # ---- 3) macOS (bundle dir stays RustDesk.app so build paths are stable) ----
    sub_once(
        "flutter/macos/Runner/Info.plist",
        "<string>$(PRODUCT_NAME)</string>",
        f"<string>{name}</string>",
    )
    sub_once(
        "flutter/macos/Runner/Configs/AppInfo.xcconfig",
        "PRODUCT_BUNDLE_IDENTIFIER = com.carriez.flutterHbb",
        f"PRODUCT_BUNDLE_IDENTIFIER = {bundle}",
    )
    # the pbxproj build settings override the xcconfig -> patch them too
    sub_once(
        "flutter/macos/Runner.xcodeproj/project.pbxproj",
        "PRODUCT_BUNDLE_IDENTIFIER = com.carriez.rustdesk;",
        f"PRODUCT_BUNDLE_IDENTIFIER = {bundle};",
        count=3,
    )
    sub_once(
        "flutter/macos/Runner/Configs/AppInfo.xcconfig",
        "PRODUCT_COPYRIGHT = Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved.",
        "PRODUCT_COPYRIGHT = Copyright © open3A GmbH. All rights reserved.",
    )

    # ---- 4) windows exe metadata (binary/service stay rustdesk internally) ----
    sub_once(
        "flutter/windows/runner/Runner.rc",
        r'VALUE "CompanyName", "Purslane Tech Pte. Ltd." "\0"',
        r'VALUE "CompanyName", "open3A GmbH" "\0"',
    )
    sub_once(
        "flutter/windows/runner/Runner.rc",
        r'VALUE "FileDescription", "RustDesk Remote Desktop" "\0"',
        rf'VALUE "FileDescription", "{name}" "\0"',
    )
    sub_once(
        "flutter/windows/runner/Runner.rc",
        r'VALUE "LegalCopyright", "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved." "\0"',
        r'VALUE "LegalCopyright", "Copyright (c) open3A GmbH. All rights reserved." "\0"',
    )
    sub_once(
        "flutter/windows/runner/Runner.rc",
        r'VALUE "ProductName", "RustDesk" "\0"',
        rf'VALUE "ProductName", "{name}" "\0"',
    )

    # ---- 5) linux desktop entries ----
    sub_once("res/rustdesk.desktop", "Name=RustDesk", f"Name={name}")
    sub_once("res/rustdesk-link.desktop", "Name=RustDesk", f"Name={name}", required=False)

    # ---- 6) icons (generated once from open3ALogo.svg, committed here) ----
    icons = ROOT / "res" / "open3a" / "icons"
    copies = [
        ("open3a.icns", "flutter/macos/Runner/AppIcon.icns"),
        # Windows + Linux-Icons mit weißem Hintergrund (Wunsch: AppImage/Windows)
        ("open3a-white.ico", "flutter/windows/runner/resources/app_icon.ico"),
        ("open3a-white.ico", "res/icon.ico"),
        ("open3a-32-white.png", "res/32x32.png"),
        ("open3a-64-white.png", "res/64x64.png"),
        ("open3a-128-white.png", "res/128x128.png"),
        ("open3a-256-white.png", "res/128x128@2x.png"),
        ("open3a-1024-white.png", "res/icon.png"),
        # horizontal wordmark for the in-app logo (home page, max 300x60)
        ("open3a-h.png", "flutter/assets/logo.png"),
        ("open3a-h.png", "flutter/assets/logo_light.png"),
        ("open3a-h-light.png", "flutter/assets/logo_dark.png"),
        # square logo for loadIcon() (assets/icon.png is gitignored upstream)
        ("open3a-512.png", "flutter/assets/icon.png"),
        ("../open3ALogo-white.svg", "res/scalable.svg"),
    ]
    for src, dst in copies:
        shutil.copyfile(icons / src, ROOT / dst)

    print(f"rebrand: applied variant '{args.variant}' ({name}, bundle {bundle})")


if __name__ == "__main__":
    main()
