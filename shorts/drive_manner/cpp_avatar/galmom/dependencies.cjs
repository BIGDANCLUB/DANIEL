// Resolve v4's version-pinned dependency cache from any working directory.
const path = require('node:path')
const start = process.cwd()
try {
  process.chdir(path.resolve(__dirname, '..'))
  module.exports = path.resolve(require('../v4/deps.cjs'))
} finally {
  process.chdir(start)
}
