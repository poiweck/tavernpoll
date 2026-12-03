# TavernPoll — on-chain polls for Gno.land

**TavernPoll** is a small, fully on-chain polling booth built as a single Gno
realm. Anyone can open a poll, anyone can vote once per poll (and change their
vote while the poll is open), and the poll's creator can close it. Results are
rendered as markdown directly in gnoweb — no frontend, no off-chain server.

Built for the **Gnome Tavern Hackathon** (Gno.land) on DoraHacks.

## Live deployment

- **Repository:** https://github.com/poiweck/tavernpoll
- **Network:** Gno.land testnet — Onyx (`onyx-1`)
- **Realm:** `gno.land/r/g19lwh39t36kx9mtuus4kvdy0h544tmj7ztlrxxl/tavernpoll`
- **gnoweb:** https://onyx.testnets.gno.land/r/g19lwh39t36kx9mtuus4kvdy0h544tmj7ztlrxxl/tavernpoll
- **RPC:** `https://rpc.onyx.testnets.gno.land:443`
- **Deploy tx (addpkg):** `N/Nw3NQnSWtXLw934BlLgppfBIQIUzziONfdWKjsb88=` (height 1585115, GPAS-activated)
- **First poll (CreatePoll):** `4ucmH4MUHebjukaa09dJ05fxC8oWtyABbpFbCrulzM8=` — "Best tavern drink?" (poll ID 0)
- **First vote (Vote):** `UPIhogT3yvv9j5KVzczv7DmdE1fX+F1ChS1JLanOyZY=`

> Testnet GNOT has no monetary value. On Onyx, newly added packages start
> inert and are enabled by the chain's automatic package approver (GPAS)
> after a review pass.

## What it does

| Function | Who | Description |
|---|---|---|
| `CreatePoll(title, optionsCSV)` | anyone | Create a poll with 2–6 comma-separated options. Returns the new poll ID. |
| `Vote(pollID, optionIndex)` | anyone | Vote once per poll. Voting again for a different option moves your vote; voting for the same option is a no-op. |
| `ClosePoll(pollID)` | poll creator | Close a poll. Closed polls reject new votes. |
| `Render(path)` | gnoweb | `""` lists all polls; `poll/<id>` shows one poll with tallies, percentages and bars. |

Read-only helpers: `PollCount`, `TitleOf`, `OptionsOf`, `TallyOf`, `IsClosed`,
`VoteOf` (the option an address voted for, or -1).

## Try it (gnokey)

```sh
REMOTE=https://rpc.onyx.testnets.gno.land:443
REALM=gno.land/r/g19lwh39t36kx9mtuus4kvdy0h544tmj7ztlrxxl/tavernpoll

# create a poll (options are comma-separated)
gnokey maketx call -pkgpath $REALM -func CreatePoll \
  -args "Best tavern drink?" -args "Ale,Mead,Wine,Water" \
  -gas-fee 3000ugnot -gas-wanted 5000000 -chainid onyx-1 -remote $REMOTE mykey

# vote for option 0 in poll 0
gnokey maketx call -pkgpath $REALM -func Vote \
  -args 0 -args 0 \
  -gas-fee 3000ugnot -gas-wanted 5000000 -chainid onyx-1 -remote $REMOTE mykey

# read results (no key or gas needed)
gnokey query vm/qrender -data "$REALM:" -remote $REMOTE
gnokey query vm/qrender -data "$REALM:poll/0" -remote $REMOTE
```

Get free test GNOT from <https://faucet.gno.land> (Onyx faucet).

## Run the tests

Requires the Gno toolchain (`gno` command from gnolang/gno).

```sh
cd realm
gno test .
gno lint .
```

## Repository layout

```
realm/            the TavernPoll realm (gnomod.toml, tavernpoll.gno, tavernpoll_test.gno)
docs/             hackathon requirements, deployment procedure, submission text
tools/            build tooling used during development (LLM codegen harness)
gno.land/p/       vendored test-only helper packages (urequire/uassert/ufmt/diff),
                  resolved through the gnowork.toml workspace at the repo root
```

## Design notes

- Single realm, no cross-realm dependencies beyond `std` — deliberately small
  and auditable.
- Percentages and result bars use integer math only (Gno has no floats in
  realms); the bar is capped at 20 blocks.
- Invalid input (empty title, <2 or >6 options, votes on closed or unknown
  polls, closing someone else's poll) panics with a descriptive message,
  which reverts the transaction.

## License

MIT
