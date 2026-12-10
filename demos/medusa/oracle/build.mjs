// bundles the ORIGINAL Medusa sources (pinned commit, MEDUSA_SRC) into one CJS file; only module wiring is aliased (shim-utils.ts, stub-*.ts)
import esbuild from "esbuild"
import path from "path"
import { fileURLToPath } from "url"
const here = path.dirname(fileURLToPath(import.meta.url))
const wiring = {
  name: "wiring",
  setup(b) {
    b.onResolve({ filter: /^@medusajs\/framework\/utils$/ }, () => ({ path: path.join(here, "shim-utils.ts") }))
    b.onResolve({ filter: /^@models$/ }, () => ({ path: path.join(here, "stub-models.ts") }))
    b.onResolve({ filter: /^\.\.\/validations$/ }, () => ({ path: path.join(here, "stub-validations.ts") }))
    b.onResolve({ filter: /^(\.\.\/)+common$/ }, () => ({ path: path.join(here, "shim-common.ts") }))
    b.onResolve({ filter: /^@medusajs\/(framework\/)?types$/ }, () => ({ path: "x", external: true }))
  },
}
await esbuild.build({ entryPoints: [path.join(here, "entry.ts")], bundle: true, platform: "node", format: "cjs", outfile: path.join(here, "medusa-bundle.cjs"), plugins: [wiring], nodePaths: [path.join(here, "node_modules")], logLevel: "error" })
