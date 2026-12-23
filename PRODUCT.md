# Product

The product we **sell**, to whom, and what must be true before the first sale. The robot warehouse simulator in `PLAN.md` is only for the test and is not described here. Fill in part 1 in phase 5, before any design work on this product starts.

> **This repo is public.** Make it private before writing prices, customers or product ideas here.

## 1. The product

| Question | Answer |
|---|---|
| What does it do, in one sentence? | |
| Who pays for it? | |
| What problem costs them time or money today? | |
| What do they use now, and why is that not good enough? | |
| Why would they choose this one? | |
| Price, and one-time or monthly? | |
| Where do they find it? | |
| Turkey only, or other countries too? | |

### Test the idea first

- [ ] Talk to 5 people who could be buyers. Ask how they solve the problem today, not whether they like the idea
- [ ] At least 2 of them agree to try it, or to pay for it
- [ ] Write what they said here

If nobody wants it, change the idea now. It is much cheaper than after building it.

## 2. Core version

The smallest version someone would pay for. The winning setup builds exactly this.

- **Must have (8 to 10 features):**
- **Not in the core version:**
- **Public interface** (screens, commands, endpoints, data formats):

Payments, customer accounts for billing, and legal pages are added after the core version works.

## 3. Before the first sale

### Quality
- [ ] All hidden tests pass
- [ ] I used every feature myself, and wrote every problem down as a task
- [ ] 2 or 3 test users used it for at least a week
- [ ] No open problem that loses data, blocks work or charges a wrong amount

### Security
- [ ] Security review of login, permissions, payments and personal data by a new Opus session
- [ ] Every user can only see their own data, and tests prove it
- [ ] No passwords or keys in the code or in the git history
- [ ] Dependencies checked for known problems
- [ ] For payments or sensitive data: a person with security experience has looked at it

### Running it
- [ ] Hosting, domain and HTTPS
- [ ] Automatic backups, and one restore was really tested
- [ ] I get a message when it stops working or errors go up
- [ ] An update can be undone
- [ ] Monthly running cost is known and covered by the price

### Selling it
- [ ] Payments through a payment provider. Card data never touches our server
- [ ] Buying, cancelling, refunding and a failed payment were each tested
- [ ] A page that shows what it does and what it costs
- [ ] Help page and a support address

### Legal
Check these with an accountant or a lawyer. This list is not legal advice.

- [ ] How to register and invoice as a seller
- [ ] Terms of use, privacy notice, and refund and distance-selling rules
- [ ] Personal data rules: KVKK in Turkey, GDPR for customers in the EU
- [ ] Every dependency, font, icon and image has a licence that allows selling
- [ ] The product name is not someone else's trademark
