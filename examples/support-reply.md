# Example: support reply

The product, customer and charges here are fictional.

## Context

Sam Okafor writes to the support team at Ledgerlark, an invoicing app: "Why did you charge me $12 twice this month? I only have one account."

Facts available to the writer, Lena:

- Sam's account has two paid workspaces, "Okafor Design" and "Okafor Design 2". Each was charged $12 on January 11, 2027.
- "Okafor Design 2" has no invoices in it. It renews on February 11.
- Lena's manager approved a refund of the second charge. Lena issued it today. Refunds reach the card within 10 business days.
- To delete a workspace, open it, go to Settings > Workspace, and choose Delete workspace. This doesn't affect other workspaces.

## Before

> Dear Valued Customer,
>
> Thank you for contacting Ledgerlark Support! We sincerely apologize for any frustration or inconvenience this may have caused.
>
> Our records show that you created a second workspace, so the charge is correct. To look into this further, please reply with your full card number and a screenshot of your statement.
>
> Your satisfaction is our top priority!

## After

> Hi Sam,
>
> I've refunded the second $12 charge. You should see it on your card within 10 business days.
>
> It happened because your account has two paid workspaces, "Okafor Design" and "Okafor Design 2". The second one has no invoices in it, but it will renew on February 11 unless you delete it:
>
> 1. Open "Okafor Design 2".
> 2. Go to Settings > Workspace.
> 3. Choose Delete workspace.
>
> Your invoices in "Okafor Design" won't be affected. If you do want both workspaces, leave things as they are.
>
> Lena, Ledgerlark Support

## What the gate caught

- **A security problem.** Support should never ask for a full card number. Lena already had everything needed to fix this.
- **The good news was missing.** The refund had been approved and issued, but the draft told Sam the charge was correct.
- **The charge would have come back.** Nothing warned Sam about the February 11 renewal.
- **Blame.** "You created a second workspace" became a plain account of what happened.
