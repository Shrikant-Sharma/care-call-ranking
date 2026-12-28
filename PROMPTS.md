# Prompt log

Shrikant Sharma developed the plan. Claude helped draft [BRIEF.md](BRIEF.md) on December 27, 2026. Shrikant then read and edited it.

## 2026-12-27 19:57 UTC−05:00 (logged locally)

> Read BRIEF.md in this folder and do steps 1 to 4. Skip the Google sign-in for now: write the Terraform files but don't apply them, and run the SQL in DuckDB on all the data. Wait at every other STOP. Use my name and the address from my global git settings for the commits.

Started the repository for the local claims analysis and risk comparison, with Terraform kept offline.

## 2026-12-27 20:07 UTC−05:00 (replies on the first three decisions)

> The nurses can make 100 calls a month, so the real question is who gets one of those places. One fixed day means everyone is compared on the same information, and the nurses get one clear list to work through. It also keeps the test fair, because every way of ranking fills the same 100 places on the same day. The number 100 is an example of what a team can handle.

Recorded the reason for fixing the monthly list size and date.

> On the ranking day, a health plan sees only the claims that have reached it. A visit has to be billed and processed first, and that takes weeks. If my ranking used last week's visit, it would look better in the test than it could ever be in real use. The 45 days are my assumption: Medicare allows 30 days to process a complete claim, and I add about two weeks for billing.

Recorded the reason for delaying claims before including them in the ranking.

> There are only 100 places. Without a wait, the same sickest people would fill the list every month and others would never get a call. A call also needs time to work, and I count hospital stays in the 90 days after it. A second call in that time would blur which call made the difference. It also spares people from being called too often.

Recorded the reason for the waiting period between calls.
