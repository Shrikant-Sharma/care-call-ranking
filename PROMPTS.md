# Prompt log

Shrikant Sharma developed the plan. Claude helped draft [BRIEF.md](BRIEF.md) on December 27, 2026.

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

## 2026-12-27 20:33 UTC−05:00

> Do steps 5 and 6 of BRIEF.md with all the data in DuckDB, one commit each. Keep the Google sign-in and terraform apply on hold.\
> \
> First three small repairs:\
> 1\. DECISIONS.md, first line: "Shrikant Sharma's reasons, drafted with Claude".\
> 2\. BRIEF.md and PROMPTS.md: take out the words that say I read and changed or edited the brief.\
> 3\. results/risk.md: add two rows, "Visits" (most visits in the last 12 months) and "By lot" (average of 200 draws). Break ties in the stay count by spending.\
> \
> For step 5:\
> \- Draw a member at most once in 90 days, offered or not, so that no two windows of one member overlap.\
> \- A call can only take away stays that the data has: each stay in the window disappears with the chance of being reached times the gain. Without a call the data stays as it is.\
> \- Learn on the training members through 2020. Compare the lists on the 2022 test members, whom the learner never saw.\
> \- Learn the chance of being reached from the lottery too.\
> \- Add a fourth world, D: people with a stay in the last 12 months gain nothing; people with a gap in their drugs and no stay gain most.\
> \- Write all settings into one file and commit it before you see any result. Don't change them afterwards.\
> \
> My reason for decision 4, word for word:\
> "No public claims data says who got a call, so its effect can't be measured there. I make the effect up, write the formula down, and run it in four worlds, one of them with no effect at all. That can't show whether calls work. It shows which way of choosing people holds up when I don't know how calls work, and it lets me check every estimate against a truth I know. Drafted with Claude."\
> \
> Stop at the question in step 6. I'll answer it tomorrow.

Corrected the credits and risk comparison, froze the lottery settings and compared six lists in four worlds.

## 2026-12-27 20:46 UTC−05:00

> Before my answer, one fair comparison is missing. The learned list is told about drug gaps, and that is exactly what the made-up formula uses. In real life nobody could tell it that.\
> \
> 1\. Add a seventh rule, "Learned benefit, general inputs": the same two learners and the same lotteries, but only with the 16 inputs of the risk model, without the drug gap flag and without cells built on it. Write its settings into settings.py before you see its result. Rename the present rule "Learned benefit, told about drug gaps".\
> 2\. Put the new rule into every table and into the picture, and say in results/lists.md and docs/lottery.md why both are there. Change nothing else.\
> \
> My answer to the question in step 6, for DECISIONS.md, word for word:\
> "I take the risk list. It works from the first month without an experiment, and in my four worlds it is never more than about 10 stays in 1,000 calls behind the best list.\
> The learned list beats it in two worlds only when it is told in advance what to look for. In real life nobody can tell it that.\
> I also keep measuring. Each month I take the 120 people at highest risk and draw the 100 calls among them. The 20 who are left out show what happens without a call. One year of that is not enough for a plan this small, as my own results show, so the draw has to go on. Drafted with Claude."\
> \
> If the new table does not support this answer, stop and tell me. Otherwise commit, then do steps 7 and 8, one commit each. Stop before step 9. Keep Google and terraform apply on hold.

Added a seventh rule using only the risk inputs and compared both learned lists on the same lotteries.

## 2026-12-27 21:01 UTC−05:00

> Use your B and D sentence. Keep the 100-of-120 draw as my proposal and take out “as my own results show”. Commit, then do steps 7 and 8, one commit each. Stop before step 9. Keep Google and terraform apply on hold.

Recorded the risk decision and proposed draw, built the seven-rule Streamlit page and wrote the project README.

## 2026-12-28 08:02 UTC−05:00

> Three things before step 9 of BRIEF.md.\
> \
> 1\. In results/lists.png every lottery estimate lies to the right of the truth, also in world C, where the truth is zero. That looks like a wrong estimator. Claude ran 10,000 repeats: for spending, stay count and risk the mean lands within 1.3 of the truth in every world. So the estimator is right, and 200 repeats are too few for a mean. Set REPEATS in pipeline/settings.py to 2,000, change no other setting, and run lists.py and page_data.py again. Say beside the setting and in docs/lottery.md: raised from 200 on December 28, 2026, after the results were seen, because the mean of 200 repeats still moved by about 7. In results/lists.md, say that the means now lie within about 5 of the truth for every rule and world, and that a single lottery still can't separate the rules. My decision stays. If a number in README.md or DECISIONS.md moves, tell me.\
> \
> 2\. README.md, first section: put the risk result before "It depends on how calls work", with the numbers from results/risk.md: "On members the model never saw, monthly lists of 100 held 401 of the 757 hospital stays of 2022 (53%). Ranking by last year's visits held 362, by last year's spending 306, a draw by lot 118."\
> \
> 3\. Write run_all.py. It makes every file in results/ again and runs the tests.\
> \
> Then do step 9: a fresh clone in a new folder, run_all.py and all tests there, the page opened once, and the whole history searched for keys, passwords and data rows. Tell me what a stranger would find wrong or unclear. Keep Google and terraform apply on hold. Stop before the repository goes public and wait for my yes.

Raised the lottery repeats to 2,000, kept the decision and other settings, and put the risk result first.

## 2026-12-28 08:04 UTC−05:00

> care-call-ranking_last-steps.zip is in my Downloads folder. Claude wrote the files in it.\
> \
> Unzip it outside the project, read BRIEF_2.md inside, and do its steps in order. Wait at every STOP. Nothing goes public before my yes.

Shrikant Sharma drafted [the second brief](BRIEF_2.md) with Claude on December 28, 2026. Claude wrote the accompanying files. Codex reviewed them and ran the full local build and tests.

## 2026-12-28 14:43 UTC−05:00

> Do step 3 now and leave step 2 open. I'm making the Google project in the meantime and will send you its ID. Do step 2 before anything goes public.

Verified the sample in a fresh clone, passed all 49 tests, opened the local page and checked Git history. The Google run and publication remain on hold.

## 2026-12-28 16:54 UTC−05:00

> Step 2 now. The project ID is care-call-ranking, without billing. Install what is missing, tell me when to sign in, and show me the plan before terraform apply.

Prepared the local tools for the unbilled project and kept Terraform apply on hold for plan approval.

## 2026-12-28 17:18 UTC−05:00

> The plan is right: three new datasets, raw, clean and marts, and nothing else. Yes, apply it. Billing is now disabled for this project, so it is a BigQuery sandbox. Then load the raw tables, run the SQL there, compare all nine tables with DuckDB and commit results/bigquery.md. If Google asks for billing or an upgrade, stop and tell me.

Applied the approved plan, loaded the three raw tables once and ran the SQL in BigQuery. [All nine row counts and checksums matched DuckDB](results/bigquery.md).

## 2026-12-28 18:06 UTC−05:00

> Read data/care-call-ranking-review\.patch. It repairs the seven points of the read-only review and was tested on a clean copy of commit e3adb5a. Messages like "does not exist in index" for the three new files are normal.\
> \
> 1\. Apply it: git apply --3way --index data/care-call-ranking-review\.patch\
> 2\. Run python pipeline/draw\.py and python pipeline/lists.py. results/draw\.md, results/lists.md and results/lists.png must come out unchanged. If not, show me the difference and stop.\
> 3\. BigQuery: in the project care-call-ranking delete only the six tables of the datasets clean and marts, and the file data/cloud/made.json. Leave the raw tables. Then run python pipeline/cloud.py care-call-ranking. The record now names the project and the exact SQL.\
> 4\. Run all tests. There are 52 now.\
> 5\. Read the changed text in README.md, DECISIONS.md and docs/ against the results. If a sentence is wrong, tell me before you commit.\
> 6\. Add this prompt to PROMPTS.md, commit as "Answer the review: paired differences, length of the monthly draw, data limits, BigQuery record", and stop before publication.\
> \
> Drafted with Claude

Applied the review patch, reproduced all three outputs, rebuilt the six derived BigQuery tables and checked all nine against DuckDB. All 52 tests passed.

## 2026-12-28 18:54 UTC−05:00

> Yes, care-call-ranking may go public.\
> \
> 1\. Add this prompt to PROMPTS.md and commit.\
> 2\. Do step 4 of BRIEF_2.md: create the public repository in my account with that description, those topics and that website, push main, and watch the tests on GitHub until they are green. If the download from CMS fails there, tell me.\
> 3\. Then stop. I put the page on share.streamlit.io myself and tell you when it is online.\
> 4\. When I say so, do step 5: open the page, compare three numbers with results/lists.md and click every link in README.md. Put the page's address in place of the line that says public hosting is pending. Commit and push.\
> \
> Drafted with Claude

Recorded approval to publish the repository on GitHub. Shrikant will deploy the Streamlit page and confirm when it is online.

## 2026-12-28 19:26 UTC−05:00

> The page is online: https\://care-call-ranking.streamlit.app/\
> Do step 4 of my last text now. Put this address into README.md, where it says that public hosting is pending. Add this prompt to PROMPTS.md, commit, push, and watch the tests.\
> \
> Drafted with Claude

Checked three live results against [the report](results/lists.md), followed every README link and added the [live page](https://care-call-ranking.streamlit.app/) beside the local instructions.
