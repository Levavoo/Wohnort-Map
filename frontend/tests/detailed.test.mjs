import test from 'node:test'
import assert from 'node:assert/strict'
import { fresh, assess, encode, decode, points, plan, groups, ids } from '../utils/detailed.ts'

function blank() {
  const p = fresh()
  for (const r of Object.values(p.rules)) r.weight = 0
  return p
}
test('every indicator belongs to exactly one group and profiles round-trip', () => {
  assert.deepEqual(groups.flatMap((g) => g.keys).sort(), [...ids].sort())
  const p = fresh()
  p.rules.primary.limit = 7
  p.rules.staff.ideal = 3.2
  p.groups[1] = 1
  assert.deepEqual(decode(encode(p)), p)
  assert.deepEqual(decode('broken'), fresh())
})
test('a mandatory limit still applies with zero weight, including equality and missing values', () => {
  const p = blank()
  p.rules.primary.limit = 8
  assert.equal(assess({ pop: 100, primary: 8 }, p, {}).status, 'matched')
  assert.equal(assess({ pop: 100, primary: 9 }, p, {}).status, 'failed')
  assert.equal(assess({ pop: 100 }, p, {}).status, 'unknown')
  assert.equal(assess({ pop: 100 }, p, { population_min: 100 }).required, 2)
})
test('uncertain prices stay open and a definite failure takes precedence', () => {
  const p = blank()
  p.rules.house.limit = 3000
  for (const [house, expected] of [
    [[2000, 3000], 'matched'],
    [[2000, 3500], 'unknown'],
    [[3000, null], 'unknown'],
    [[3100, null], 'failed'],
  ]) {
    assert.equal(assess({ pop: 100, house }, p, {}).status, expected)
  }
  assert.equal(
    assess({ pop: 100, house: [2000, null], pop: 900 }, p, { population_max: 800 }).status,
    'failed',
  )
})
test('a missing value changes coverage without being scored as zero', () => {
  const p = blank()
  p.rules.primary.weight = 5
  p.rules.kita.weight = 5
  const a = assess({ pop: 100, primary: 2, status: 'unknown' }, p, {})
  assert.equal(a.score, 100)
  assert.equal(a.coverage, 50)
  assert.equal(a.status, 'unknown')
  p.coverage = 50
  assert.equal(assess({ pop: 100, primary: 2 }, p, {}).status, 'matched')
  assert.equal(assess({ pop: 100 }, p, {}).score, null)
})
test('group weights are independent of indicator count', () => {
  const p = fresh(),
    list = plan(p)
  for (const [i, g] of groups.entries()) {
    const active = list.filter((x) => g.keys.includes(x.key))
    if (active.length) assert.ok(Math.abs(active.reduce((n, x) => n + x.weight, 0) - p.groups[i]) < 1e-8)
  }
})
test('ideals saturate in either direction and change ranking points', () => {
  assert.equal(points('primary', 1, 4), 100)
  assert.equal(points('forest', 80, 40), 100)
  assert.ok(points('primary', 7, 6) > points('primary', 7, 3))
  assert.equal(points('forest', 0, 40), 0)
})
test('unconfirmed residential population stays outside the ranking', () => {
  assert.equal(assess({ primary: 4 }, blank(), {}).status, 'unknown')
})
test('a group threshold requires all its weighted inputs even at zero group weight', () => {
  const p = blank()
  p.rules.primary.weight = 1
  p.rules.secondary.weight = 1
  p.minimums[0] = 75
  p.groups[0] = 0
  assert.equal(assess({ pop: 10, primary: 2 }, p, {}).status, 'unknown')
  assert.equal(assess({ pop: 10, primary: 2, secondary: 6 }, p, {}).status, 'matched')
  assert.equal(assess({ pop: 10, primary: 2, secondary: 45 }, p, {}).status, 'failed')
  assert.deepEqual(decode(encode(p)), p)
})
