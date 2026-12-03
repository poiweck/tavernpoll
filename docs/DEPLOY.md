# デプロイ手順（Onyxテストネット）

前提: 提出には **gno / gnokey バイナリ**が必須。入手方法は2つ:
- (A) gnolang/gno リポジトリからビルド（`make -C gno.land install.gnokey` 等）
- (B) 公式リリースバイナリのダウンロード

> ⚠️ 2026-12-03 時点のブロッカー: 作業用に取得した gnolang/gno クローンが
> 実行リスクチェックに該当し、ビルド・実行には**ユーザーの明示承認**が必要。
> 承認が得られ次第、以下の手順をそのまま実行できる。

## 0. チェーン情報（2026-12-03 実測で生存確認済み）
- Chain: Onyx, chain-id `onyx-1`
- RPC: `https://rpc.onyx.testnets.gno.land:443`（status / health 応答確認済み）
- Faucet: https://faucet.gno.land （Onyx Faucet "Available" 表示を確認）

## 1. 鍵の作成
```sh
gnokey generate            # ニーモニックは安全に保管（リポジトリに入れない）
gnokey list
```
デプロイ用アドレスを控える。以後の `<ADDR>` がこのアドレス。

## 2. テストGNOTの取得
faucet.gno.land で Onyx を選び、`<ADDR>` 宛に請求する。

## 3. ローカル検証
```sh
cd ~/workspace/gnome-tavern/realm
gno test .
gno lint .
```

## 4. パッケージパスの差し替え
`realm/gno.mod` の module 行を `gno.land/r/<ADDR>/tavernpoll` に変更する
（開発時は `gno.land/r/demo/tavernpoll` プレースホルダ）。

## 5. デプロイ（addpkg）
```sh
gnokey maketx addpkg \
  -pkgpath gno.land/r/<ADDR>/tavernpoll \
  -pkgdir ~/workspace/gnome-tavern/realm \
  -gas-fee 1000000ugnot -gas-wanted 20000000 \
  -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 <KEYNAME>
```
- Onyxでは新規パッケージは GPAS（自動承認）の審査後に有効化される。
  有効化されるまで呼び出しは失敗するので、しばらく待ってから確認する。

## 6. 動作確認
```sh
REMOTE=https://rpc.onyx.testnets.gno.land:443
REALM=gno.land/r/<ADDR>/tavernpoll
gnokey query vm/qrender -data "$REALM:" -remote $REMOTE
gnokey maketx call -pkgpath $REALM -func CreatePoll \
  -args "Best tavern drink?" -args "Ale,Mead,Wine,Water" \
  -gas-fee 3000ugnot -gas-wanted 5000000 -chainid onyx-1 -remote $REMOTE <KEYNAME>
gnokey maketx call -pkgpath $REALM -func Vote -args 0 -args 0 \
  -gas-fee 3000ugnot -gas-wanted 5000000 -chainid onyx-1 -remote $REMOTE <KEYNAME>
gnokey query vm/qrender -data "$REALM:poll/0" -remote $REMOTE
```

## 7. 提出物への反映
- README.md の `<DEPLOYER_ADDRESS>` を実アドレスに差し替え
- DoraHacks提出に realm リンク（gnoweb URL）と上記txの記録を添付
- デモ動画: gnoweb の Render 表示 → CreatePoll → Vote → 結果バーの変化、の順で撮影
