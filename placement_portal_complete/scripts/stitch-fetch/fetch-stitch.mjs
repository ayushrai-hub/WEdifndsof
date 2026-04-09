#!/usr/bin/env node
/**
 * Fetches Stitch screen HTML + screenshots for Placement Portal App.
 * Requires STITCH_API_KEY (or STITCH_ACCESS_TOKEN + GOOGLE_CLOUD_PROJECT per SDK).
 *
 * Usage: cd scripts/stitch-fetch && STITCH_API_KEY=... node fetch-stitch.mjs
 */

import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";
import { Stitch, StitchToolClient } from "@google/stitch-sdk";

const __dirname = dirname(fileURLToPath(import.meta.url));
const OUT_ROOT = join(__dirname, "..", "..", "docs", "stitch-placement-portal-app");

const PROJECT_ID = "5592283451470326370";

const TARGETS = [
  { folder: "01-design-system", label: "Design System", screenId: "asset-stub-assets-9a6e1530de01401fbce1e4012bcd2cab-1775773764516" },
  { folder: "02-login-view", label: "Login View", screenId: "01914b5de7d94e99bc8ee5a4e5166cfb" },
  { folder: "03-admin-dashboard", label: "Admin Dashboard", screenId: "b524d89c46e24a2c9cec77375bc33847" },
  { folder: "04-student-register", label: "Student Register View", screenId: "eba4ea3df5c2469587b47bf4d81a5cc1" },
  { folder: "05-company-register", label: "Company Register View", screenId: "90b367d361a94a32a3f19596ab51cc26" },
];

function curlDownload(url, dest) {
  if (!url) throw new Error("empty download URL");
  execFileSync("curl", ["-fSL", "-o", dest, url], { stdio: "inherit" });
}

function resolveSourceScreenId(screenInstances, instanceId) {
  if (!Array.isArray(screenInstances)) return null;
  const hit = screenInstances.find((s) => s.id === instanceId);
  const src = hit?.sourceScreen;
  if (!src || typeof src !== "string") return null;
  const m = src.match(/\/screens\/([^/]+)$/);
  return m ? m[1] : null;
}

async function main() {
  if (!process.env.STITCH_API_KEY && !(process.env.STITCH_ACCESS_TOKEN && process.env.GOOGLE_CLOUD_PROJECT)) {
    console.error(
      "Missing auth: set STITCH_API_KEY, or STITCH_ACCESS_TOKEN + GOOGLE_CLOUD_PROJECT (see @google/stitch-sdk README).",
    );
    process.exit(1);
  }

  const client = new StitchToolClient({
    apiKey: process.env.STITCH_API_KEY,
    accessToken: process.env.STITCH_ACCESS_TOKEN,
    projectId: process.env.GOOGLE_CLOUD_PROJECT,
  });
  const stitch = new Stitch(client);

  mkdirSync(OUT_ROOT, { recursive: true });

  const projectRaw = await client.callTool("get_project", { name: `projects/${PROJECT_ID}` });
  writeFileSync(join(OUT_ROOT, "project.json"), JSON.stringify(projectRaw, null, 2), "utf8");

  const designMd = projectRaw?.designTheme?.designMd;
  if (designMd) {
    writeFileSync(join(OUT_ROOT, "design-system-from-project.md"), designMd, "utf8");
  }

  const manifest = { projectId: PROJECT_ID, screens: [] };
  const project = stitch.project(PROJECT_ID);

  for (const t of TARGETS) {
    const dir = join(OUT_ROOT, t.folder);
    mkdirSync(dir, { recursive: true });

    let screenId = t.screenId;
    const resolved = resolveSourceScreenId(projectRaw?.screenInstances, t.screenId);
    if (resolved) {
      writeFileSync(
        join(dir, "resolved-screen-id.txt"),
        `instanceId=${t.screenId}\nsourceScreenId=${resolved}\n`,
        "utf8",
      );
      screenId = resolved;
    }

    let screen;
    try {
      screen = await project.getScreen(screenId);
    } catch (e) {
      manifest.screens.push({
        folder: t.folder,
        label: t.label,
        error: String(e?.message || e),
        requestedId: t.screenId,
        resolvedId: screenId,
      });
      console.error(`[skip] ${t.label}: ${e?.message || e}`);
      continue;
    }

    const htmlUrl = await screen.getHtml();
    const imageUrl = await screen.getImage();

    const htmlPath = join(dir, "screen.html");
    const imgPath = join(dir, "screenshot.png");
    console.log(`[fetch] ${t.label} html…`);
    curlDownload(htmlUrl, htmlPath);
    console.log(`[fetch] ${t.label} screenshot…`);
    curlDownload(imageUrl, imgPath);

    manifest.screens.push({
      folder: t.folder,
      label: t.label,
      requestedId: t.screenId,
      fetchedScreenId: screenId,
      htmlUrl,
      imageUrl,
      htmlPath: htmlPath.replace(OUT_ROOT + "/", ""),
      imagePath: imgPath.replace(OUT_ROOT + "/", ""),
    });
  }

  writeFileSync(join(OUT_ROOT, "manifest.json"), JSON.stringify(manifest, null, 2), "utf8");
  await client.close();
  console.log(`Done. Output: ${OUT_ROOT}`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
