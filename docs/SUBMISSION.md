# DoraHacks提出文ドラフト（Gnome Tavern Hackathon）

## Project name
TavernPoll

## Short description
TavernPoll is a fully on-chain polling booth for Gno.land, built as a single
Gno realm. Anyone can create a poll with 2–6 options, vote once per poll (and
change their vote while the poll is open), and the creator can close the poll.
Results — tallies, percentages and bars — render as markdown directly in
gnoweb, so the whole product works with no frontend and no off-chain server.
It is a small, complete example of a stateful realm: caller-aware permissions
(only the creator can close), vote-moving with correct tally accounting, and
Render()-driven UI, covered by unit tests.

## Links（提出時に記入）
- Public repository: <GitHub URL — 公開リポジトリ作成後に記入>
- Live deployment (Onyx testnet): gno.land/r/<ADDR>/tavernpoll
- gnoweb: https://onyx.testnets.gno.land/r/<ADDR>/tavernpoll
- Demo video: <URL — 撮影後に記入>

## How it works
- `CreatePoll(title, optionsCSV)` — creates a poll, returns its ID
- `Vote(pollID, optionIndex)` — one vote per address; re-voting moves the vote
- `ClosePoll(pollID)` — creator only
- `Render("")` lists polls; `Render("poll/<id>")` shows results with
  percentage bars (integer math only)

## Tech
Gno realm (single package, `std` only), unit tests with `gno test`,
deployed on the Onyx testnet (chain-id `onyx-1`).
