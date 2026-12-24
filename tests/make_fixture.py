"""Write the synthetic 'shopboard' project used to test the skill. Usage: make_fixture.py DEST"""
import json, os, sys
root = sys.argv[1]
def w(p, t):
    p = os.path.join(root, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: f.write(t)
w('package.json', json.dumps({"name":"shopboard","type":"module","scripts":{"dev":"vite","build":"vite build","test":"vitest run","db:migrate":"node scripts/migrate.js"},"dependencies":{"react":"19.0.0","express":"5.0.0","pg":"8.13.0"},"devDependencies":{"vite":"6.0.0","vitest":"3.0.0"}}, indent=2))
for p, t in {'src/api/orders.js':'export const orders = []\n','src/api/refunds.js':'export const refund = () => {}\n','src/ui/Board.jsx':'export default () => null\n','src/ui/Cart.jsx':'export default () => null\n','scripts/migrate.js':'// migrate\n','db/migrations/001_init.sql':'create table orders(id int);\n','docs/billing.md':'# Billing\n\nRounding follows CLAUDE.md section 7 ("Money").\n','docs/style.md':'# Style\n\n- Use 2-space indent.\n- Name React files in PascalCase.\n','README.md':'# shopboard\n\nOrder board for small shops.\n'}.items(): w(p, t)
ui = ["Use function components only.","Every button needs an accessible name.","Never put currency symbols in component text; use formatMoney().","Keep modal state in the URL.","Loading states use Skeleton, not spinners.","Do not import from src/api inside src/ui; go through src/client.","Tables virtualize above 200 rows.","Colours come from tokens.css.","Global state goes in Redux slices under src/store."]
api = ["Validate every request body with the schema next to the handler.","Return errors as {code, message}; never leak SQL text.","Refund handlers must be idempotent: check refund_key before calling the provider.","Paginate with cursors, not offsets.","Log order ids, never customer phone numbers.","Timeout for outbound calls is 8 seconds."]
db = ["Migrations are append-only; never edit a merged file.","Add indexes concurrently.","Every new column needs a default or a backfill script."]
special = {17:"- 2026-03-15: Production DB is shared with the accounting team. Never run db:migrate against prod without telling them first (they lost a day of closing on 03-14).",
 38:"- 2026-07-18: Dropped Redux. State lives in the URL and React context; do not reintroduce Redux.",
 49:"- 2026-09-07: Changed our mind on amounts: store integer KRW, not decimals. Section 7 is final."}
log = [special.get(i, f"- 2026-{(i-1)//6+1:02d}-{(i*4)%27+1:02d}: Compared option {i}A and {i}B for the order board; picked {i}B because the trial was simpler to operate and the team already knew it.") for i in range(1, 61)]
tree = ["src/","  api/","    orders.js","    payments.js   # main payment entry","    refunds.js","  store/          # Redux slices","    cart.js","  ui/","    Board.jsx","    Cart.jsx","scripts/","  migrate.js","db/","  migrations/"]
b = lambda xs: "\n".join("- " + x for x in xs)
w('CLAUDE.md', f"""# CLAUDE.md

This file guides Claude Code when working in this repository.

@docs/style.md

## 1. Overview

shopboard is an order board for small shops. React front end, Express API, Postgres.

## 2. Commands

```bash
npm run dev
npm run build
npm test
npm run lint      # run before every commit
npm run db:migrate
```

## 3. File tree

```
{chr(10).join(tree)}
```

## 4. UI rules

{b(ui)}

## 5. API rules

{b(api)}

## 6. Database rules

{b(db)}

## 7. Money

- Amounts are integer KRW everywhere.
- Round half up, once, at the order total. Never round per line.

## 8. General

- Write clean, readable code.
- Follow best practices.
- Think carefully before making changes.
- Use 2-space indent.
- Never commit .env or files under secrets/.
- Ask before adding a dependency.

## 9. Release procedure

1. Run npm test and npm run build.
2. Bump the version in package.json.
3. Tag vX.Y.Z and push the tag.
4. Wait for the staging smoke check, then approve production in the dashboard.
5. Post the version in the release channel.

## 10. Decision log

{chr(10).join(log)}
""")
