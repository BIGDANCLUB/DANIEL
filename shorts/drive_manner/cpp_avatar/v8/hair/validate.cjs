// Inspect both delivery files and the total from the saved Blender reports.
const fs = require('node:fs')
const v = require('../../v3/.cache/node_modules/gltf-validator')
const path = require('node:path')
const read = name => fs.readFileSync(path.join(__dirname, name))
const counts = name => JSON.parse(read(name))

async function check() {
  const reports = {}
  for (const file of ['hair.glb', 'preview.glb']) {
    const report = await v.validateBytes(new Uint8Array(read(file)), {maxIssues: 1000})
    const {numErrors, numWarnings, messages} = report.issues
    const errors = messages.filter(m => m.severity <= 1)
    reports[file] = {numErrors, numWarnings, errors}
    console.log(file, numErrors, 'errors,', numWarnings, 'warnings', errors.slice(0,2))
    if (numErrors || numWarnings) process.exitCode = 1
  }
  const face = counts('../head/out/counts_b.json')
  const body = counts('../body/out/counts.json')
  const hair = counts('out/counts.json')
  const total = {}
  for (const key of ['parts','quads','triangles','triangulated']) {
    total[key] = face.total[key] - face.materials.Hair[key] - face.materials.HairInner[key]
                 + hair.total[key] + body.total[key]
  }
  console.log('B with current body and hair', total)
  reports.combined_blender_counts = total
  fs.writeFileSync(path.join(__dirname, 'out/validator.json'), JSON.stringify(reports,null,2)+'\n')
}
check().catch(e => { console.error(e); process.exitCode = 1 })
