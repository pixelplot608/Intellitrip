export function simplifyDebts(balanceMap) {
  const entries = Object.entries(balanceMap).map(function (e) { return { id: e[0], net: Number(e[1]) } })
  const creditors = entries.filter(function (e) { return e.net > 0 }).sort(function (a, b) { return b.net - a.net })
  const debtors = entries.filter(function (e) { return e.net < 0 }).map(function (e) { return { id: e.id, net: -e.net } }).sort(function (a, b) { return b.net - a.net })
  const transactions = []
  let i = 0
  let j = 0
  while (i < creditors.length && j < debtors.length) {
    const cr = creditors[i]
    const dr = debtors[j]
    if (cr.net <= 0) { i++; continue }
    if (dr.net <= 0) { j++; continue }
    const amount = Math.min(cr.net, dr.net)
    if (amount < 0.01) break
    transactions.push({ from: dr.id, to: cr.id, amount: Math.round(amount * 100) / 100 })
    cr.net -= amount
    dr.net -= amount
    if (cr.net <= 0) i++
    if (dr.net <= 0) j++
  }
  return transactions
}
